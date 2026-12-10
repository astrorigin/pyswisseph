# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import pickle
from typing import get_type_hints
import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, constants, legacy
from swisseph.types import CalendarDateTime


class RevjulTests(unittest.TestCase):
    def test_defaults_and_keywords(self):
        self.assertEqual(swisseph.revjul(2451545), (2000, 1, 1, 12.0))
        self.assertEqual(legacy.revjul(jd=2451545), (2000, 1, 1, 12.0))
        self.assertEqual(swisseph.revjul(jd=2452288.5, cal=constants.SE_JUL_CAL),
                         (2002, 1, 1, 0.0))
        self.assertEqual(legacy.revjul(jd=2452288.5, cal=legacy.JUL_CAL),
                         (2002, 1, 1, 0.0))
        self.assertEqual(swisseph.revjul(1721057.5, constants.SE_JUL_CAL),
                         (0, 1, 1, 0.0))

    def test_roundtrip_and_calendar(self):
        for cal in (capi.SE_GREG_CAL, capi.SE_JUL_CAL):
            for date in ((2000, 1, 1, 12.0), (1582, 10, 4, 23.25),
                         (0, 1, 1, 6.5), (-500, 3, 1, 0.0)):
                with self.subTest(cal=cal, date=date):
                    jd = capi.swe_julday(*date, cal)
                    expected = capi.swe_revjul(jd, cal)
                    self.assertEqual(expected[:3], date[:3])
                    self.assertAlmostEqual(expected[3], date[3], places=7)
                    self.assertEqual(swisseph.revjul(jd, cal), expected)
                    self.assertEqual(legacy.revjul(jd, cal), expected)
                    self.assertAlmostEqual(swisseph.julday(*expected, cal), jd, places=8)
        self.assertNotEqual(swisseph.revjul(2299160.5, capi.SE_GREG_CAL),
                            swisseph.revjul(2299160.5, capi.SE_JUL_CAL))

    def test_named_result(self):
        self.assertIs(get_type_hints(swisseph.revjul)["return"], CalendarDateTime)
        for cal in (capi.SE_GREG_CAL, capi.SE_JUL_CAL):
            for date in ((2000, 1, 1, 12.0), (0, 1, 1, 6.5),
                         (-500, 3, 1, 23.25)):
                with self.subTest(cal=cal, date=date):
                    jd = swisseph.julday(*date, cal)
                    result = swisseph.revjul(jd, cal)
                    expected = capi.swe_revjul(jd, cal)
                    self.assertIs(type(result), CalendarDateTime)
                    self.assertIsInstance(result, tuple)
                    year, month, day, hour = result
                    self.assertEqual((year, month, day, hour), expected)
                    self.assertEqual((result.year, result.month, result.day,
                                      result.hour), expected)
                    self.assertEqual(result[0], expected[0])
                    self.assertEqual(result, expected)
                    self.assertEqual(hash(result), hash(expected))
                    restored = pickle.loads(pickle.dumps(result))
                    self.assertIs(type(restored), CalendarDateTime)
                    self.assertEqual(restored, result)

    def test_invalid_arguments(self):
        for cal in (-1, 2):
            with self.subTest(cal=cal):
                with self.assertRaises(ValueError):
                    swisseph.revjul(2451545, cal)
                with self.assertRaises(ValueError) as caught:
                    legacy.revjul(2451545, cal)
                self.assertEqual(str(caught.exception),
                                 "swisseph.revjul: invalid calendar (%d)" % cal)
        with patch.object(capi, "swe_revjul") as call:
            with self.assertRaises(ValueError):
                legacy.revjul(2451545, 2)
            call.assert_not_called()
        for fn in (swisseph.revjul, legacy.revjul):
            with self.assertRaises(TypeError):
                fn("2451545")
            with self.assertRaises(TypeError):
                fn(2451545, 1.0)
            with self.assertRaises(OverflowError):
                fn(2451545, 1 << 100)
        for jd in (math.nan, math.inf, -math.inf, 10**1000):
            error = OverflowError if jd == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.revjul(jd)

    def test_pythonic_date_bounds(self):
        limit = 365 * (2**31 - 10000)
        for jd in (-limit, limit):
            for cal in (capi.SE_JUL_CAL, capi.SE_GREG_CAL):
                with self.subTest(jd=jd, cal=cal):
                    self.assertEqual(swisseph.revjul(jd, cal), capi.swe_revjul(jd, cal))
        for jd in (-limit - 1, limit + 1):
            with self.assertRaises(ValueError):
                swisseph.revjul(jd)
