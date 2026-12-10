# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import subprocess
import sys
import unittest

import swisseph
from swisseph import capi, legacy


class GetAyanamsaNameTests(unittest.TestCase):
    def test_names_null_and_option_bits(self):
        mode = capi.SE_SIDM_FAGAN_BRADLEY
        name = capi.swe_get_ayanamsa_name(mode)
        self.assertIsInstance(name, str)
        self.assertTrue(name)
        self.assertEqual(swisseph.get_ayanamsa_name(sidmode=mode), name)
        self.assertEqual(legacy.get_ayanamsa_name(sidmode=mode), name)
        self.assertEqual(capi.swe_get_ayanamsa_name(mode | capi.SE_SIDBIT_ECL_T0), name)
        self.assertIsNone(capi.swe_get_ayanamsa_name(capi.SE_SIDM_USER))
        self.assertIsNone(swisseph.get_ayanamsa_name(capi.SE_SIDM_USER))
        self.assertEqual(legacy.get_ayanamsa_name(capi.SE_SIDM_USER), "")

    def test_negative_remainders_and_boundaries(self):
        for function in (capi.swe_get_ayanamsa_name, swisseph.get_ayanamsa_name,
                         legacy.get_ayanamsa_name):
            with self.subTest(function=function):
                with self.assertRaises(ValueError):
                    function(-1)
                self.assertEqual(function(-capi.SE_SIDBITS), function(0))
                with self.assertRaises(OverflowError):
                    function(2**31)
                with self.assertRaises(TypeError):
                    function(1.0)

    def test_capi_positional(self):
        with self.assertRaises(TypeError):
            capi.swe_get_ayanamsa_name(isidmode=0)


class GetAyanamsaUtTests(unittest.TestCase):
    def test_legacy_and_pythonic_in_fresh_process(self):
        script = '''
import json
import swisseph
from swisseph import capi, legacy
jd = 2451545.0
delta = capi.swe_deltat(jd)
print(json.dumps([capi.swe_get_ayanamsa_ut(jd),
                  swisseph.get_ayanamsa_ut(tjd_ut=jd),
                  legacy.get_ayanamsa_ut(tjdut=jd),
                  capi.swe_get_ayanamsa(jd + delta)]))
'''
        completed = subprocess.run([sys.executable, "-c", script], check=True,
                                   capture_output=True, text=True, timeout=60)
        values = json.loads(completed.stdout)
        for value in values:
            self.assertIsInstance(value, float)
            self.assertGreater(value, 24)
            self.assertLess(value, 26)
            self.assertAlmostEqual(value, values[0], places=8)

    def test_invalid_arguments(self):
        for value in (float("nan"), float("inf"), float("-inf"), 2**1024):
            error = OverflowError if value == 2**1024 else ValueError
            with self.subTest(value=value), self.assertRaises(error):
                swisseph.get_ayanamsa_ut(value)
        for function in (capi.swe_get_ayanamsa_ut, swisseph.get_ayanamsa_ut,
                         legacy.get_ayanamsa_ut):
            with self.subTest(function=function), self.assertRaises(TypeError):
                function("2451545")
        with self.assertRaises(TypeError):
            capi.swe_get_ayanamsa_ut(tjd_ut=2451545.0)
        with self.assertRaises(TypeError):
            legacy.get_ayanamsa_ut(tjd_ut=2451545.0)


if __name__ == "__main__":
    unittest.main()
