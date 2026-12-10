# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""The longitude crossing searches convert their arguments once.

Each search checks that libswe did not return a date before the start
date. The start date it compares with must be the one given to libswe:
the arguments are converted once, with the conversion and the messages of
the CAPI "d" format, then passed on as floats.
"""

from decimal import Decimal
from fractions import Fraction
import math
import unittest

import swisseph as swe
from swisseph import capi
from swisseph.constants import SEFLG_MOSEPH

JD = 2451545.0
# Public function, CAPI function, arguments before the date (a longitude
# or nothing). All six searches return a date after JD.
SEARCHES = (
    ("mooncross", capi.swe_mooncross, (0.0,)),
    ("mooncross_ut", capi.swe_mooncross_ut, (0.0,)),
    ("mooncross_node", capi.swe_mooncross_node, ()),
    ("mooncross_node_ut", capi.swe_mooncross_node_ut, ()),
    ("solcross", capi.swe_solcross, (0.0,)),
    ("solcross_ut", capi.swe_solcross_ut, (0.0,)),
)


class CountingFloat:
    def __init__(self, value):
        self.value = value
        self.calls = 0

    def __float__(self):
        self.calls += 1
        return self.value


class CountingIndex:
    def __init__(self, value):
        self.value = value
        self.calls = 0

    def __index__(self):
        self.calls += 1
        return self.value


class Drifting:
    """A date whose conversion moves 1000 days later after the first."""

    def __init__(self):
        self.calls = 0

    def __float__(self):
        self.calls += 1
        return JD if self.calls == 1 else JD + 1000.0


class FloatSubclass(float):
    # The CAPI reads a float's value without calling __float__.
    def __float__(self):
        return 0.0


class TextWithFloat(str):
    # A str subclass with __float__ is accepted by the CAPI.
    def __float__(self):
        return JD


class NonFloat:
    def __float__(self):
        return 1


class HugeIndex:
    def __index__(self):
        return 10**400


# Date values: (label, factory). The CAPI is the reference for each.
DATES = (
    ("float", lambda: JD),
    ("float subclass", lambda: FloatSubclass(JD)),
    ("int", lambda: 2451545),
    ("bool", lambda: True),
    ("Fraction", lambda: Fraction(4903091, 2)),
    ("Decimal", lambda: Decimal("2451545.5")),
    ("__index__ only", lambda: CountingIndex(2451545)),
    ("str subclass with __float__", lambda: TextWithFloat("x")),
    ("numeric str", lambda: "2451545"),
    ("bytes", lambda: b"2451545"),
    ("bytearray", lambda: bytearray(b"2451545")),
    ("None", lambda: None),
    ("__float__ returning int", NonFloat),
    ("index too large", HugeIndex),
    ("nan", lambda: math.nan),
)


def outcome(call):
    """The native search result as (date, message), or the exception.

    The Python layer raises SwissEphemerisError for a date before the start,
    where the CAPI returns it; both give the same native result.
    """
    try:
        result = call()
    except swe.SwissEphemerisError as error:
        return "search", (error.xx[0], error.serr)
    except Exception as error:
        return type(error).__name__, str(error)
    return "search", (result[0], result[-1])


class CrossingDateConversionTests(unittest.TestCase):
    def call(self, name, before, date):
        return getattr(swe, name)(*before, date, flags=SEFLG_MOSEPH)

    def test_date_converted_once(self):
        for name, _, before in SEARCHES:
            expected = self.call(name, before, JD)
            for date in (CountingFloat(JD), CountingIndex(2451545)):
                with self.subTest(name=name, date=type(date).__name__):
                    self.assertEqual(self.call(name, before, date), expected)
                    self.assertEqual(date.calls, 1)

    def test_check_uses_the_date_given_to_libswe(self):
        # Converted twice, the date would read JD + 1000 in the check and
        # reject a crossing found after JD.
        for name, _, before in SEARCHES:
            with self.subTest(name=name):
                date = Drifting()
                self.assertEqual(self.call(name, before, date),
                                 self.call(name, before, JD))
                self.assertEqual(date.calls, 1)

    def test_conversion_matches_capi(self):
        for name, native, before in SEARCHES:
            for label, factory in DATES:
                with self.subTest(name=name, date=label):
                    self.assertEqual(
                        outcome(lambda: self.call(name, before, factory())),
                        outcome(lambda: native(*before, factory(),
                                               SEFLG_MOSEPH)))

    def test_longitude_converted_first(self):
        # Both arguments invalid: the longitude is reported, as by the CAPI.
        for name, native, before in SEARCHES:
            if not before:
                continue
            for longitude in (None, CountingFloat(0.0)):
                with self.subTest(name=name, longitude=longitude):
                    self.assertEqual(
                        outcome(lambda: self.call(name, (longitude,), "x")),
                        outcome(lambda: native(longitude, "x", SEFLG_MOSEPH)))
            longitude = CountingFloat(0.0)
            with self.subTest(name=name, longitude="counted"):
                self.call(name, (longitude,), JD)
                self.assertEqual(longitude.calls, 1)


if __name__ == "__main__":
    unittest.main()
