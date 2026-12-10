# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import unittest
from typing import get_type_hints
from unittest import mock

import swisseph
from swisseph import capi
from swisseph.types import AyanamsaResult


class GetAyanamsaExTests(unittest.TestCase):
    def test_named_results(self):
        for name in ("get_ayanamsa_ex", "get_ayanamsa_ex_ut"):
            fn = getattr(swisseph, name)
            raw_fn = getattr(capi, "swe_" + name)
            self.assertIs(get_type_hints(fn)["return"], AyanamsaResult)
            for extra in (0, capi.SEFLG_NONUT):
                with self.subTest(function=name, flags=extra):
                    flags = capi.SEFLG_MOSEPH | extra
                    result = fn(2451545, flags)
                    raw = raw_fn(2451545, flags)
                    self.assertIs(type(result), AyanamsaResult)
                    returned_flags, angle, message = result
                    self.assertEqual((result.return_flags, result.ayanamsa,
                                      result.message), raw)
                    self.assertEqual((returned_flags, angle, message), raw)
                    self.assertEqual(result[1], angle)
                    self.assertEqual(hash(result), hash(raw))
                    restored = pickle.loads(pickle.dumps(result))
                    self.assertIs(type(restored), AyanamsaResult)
                    self.assertEqual(restored, result)
            with mock.patch.object(capi, "swe_" + name,
                                   return_value=(4, 25.0, "warning")):
                self.assertEqual(fn(2451545, 4).message, "warning")
            with mock.patch.object(capi, "swe_" + name,
                                   return_value=(-65, 1.25, "error")):
                with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                    fn(2451545, 4)
                self.assertEqual((caught.exception.return_code, caught.exception.xx,
                                  caught.exception.serr), (-65, (1.25,), "error"))

    def test_keywords_and_success(self):
        flags, angle, message = swisseph.get_ayanamsa_ex(
            tjd_et=2451545.0, flags=capi.SEFLG_MOSEPH | capi.SEFLG_NONUT,
        )
        self.assertIsInstance(angle, float)
        self.assertGreaterEqual(flags, 0)
        self.assertEqual(message, "")
        self.assertGreater(angle, 24)
        self.assertLess(angle, 26)

    def test_default_ephemeris_in_both_time_scales(self):
        for name in ("get_ayanamsa_ex", "get_ayanamsa_ex_ut"):
            with self.subTest(name=name):
                function = getattr(swisseph, name)
                with mock.patch.object(capi, "swe_" + name, return_value=(2, 25.0, "")) as raw:
                    self.assertEqual(function(2451545.0), (2, 25.0, ""))
                    raw.assert_called_once_with(2451545.0, capi.SEFLG_SWIEPH)

    def test_preserves_warning(self):
        with mock.patch.object(capi, "swe_get_ayanamsa_ex", return_value=(4, 25.0, "warning")):
            self.assertEqual(swisseph.get_ayanamsa_ex(2451545.0, 4),
                             (4, 25.0, "warning"))

    def test_preserves_fatal_outputs(self):
        with mock.patch.object(capi, "swe_get_ayanamsa_ex", return_value=(-65, 1.25, "error")):
            with self.assertRaises(swisseph.SwissEphemerisError) as raised:
                swisseph.get_ayanamsa_ex(2451545.0, 4)
        error = raised.exception
        self.assertEqual((error.function, error.return_code, error.xx, error.serr),
                         ("get_ayanamsa_ex", -65, (1.25,), "error"))

    def test_invalid_inputs(self):
        for value in (float("nan"), float("inf"), float("-inf"), 2**1024):
            error = OverflowError if value == 2**1024 else ValueError
            with self.subTest(value=value), self.assertRaises(error):
                swisseph.get_ayanamsa_ex(value, 0)
        for value in ("2451545", b"2451545", None):
            with self.subTest(value=value), self.assertRaises(TypeError):
                swisseph.get_ayanamsa_ex(value, 0)
        with self.assertRaises(TypeError):
            swisseph.get_ayanamsa_ex(2451545.0, 1.0)
        with self.assertRaises(OverflowError):
            swisseph.get_ayanamsa_ex(2451545.0, 2**31)


if __name__ == "__main__":
    unittest.main()
