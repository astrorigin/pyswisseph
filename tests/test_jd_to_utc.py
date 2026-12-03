# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest

import swisseph
from swisseph import capi, constants, legacy


class JulianDayToUtcTests(unittest.TestCase):
    def test_historical_examples_and_keywords(self):
        examples = (
            (capi.swe_jdet_to_utc, swisseph.jdet_to_utc, legacy.jdet_to_utc,
             "tjd_et", "tjdet", 2452275.5),
            (capi.swe_jdut1_to_utc, swisseph.jdut1_to_utc, legacy.jdut1_to_utc,
             "tjd_ut", "tjdut", 2452275.499255786),
        )
        for raw, pythonic, old, python_name, old_name, jd in examples:
            with self.subTest(function=raw):
                result = raw(jd, capi.SE_GREG_CAL)
                self.assertEqual(result[:5], (2001, 12, 31, 23, 58))
                self.assertAlmostEqual(result[5], 55.8159989, places=4)
                self.assertEqual(tuple(map(type, result)),
                                 (int, int, int, int, int, float))
                self.assertEqual(pythonic(**{python_name: jd}), result)
                self.assertEqual(old(**{old_name: jd}), result)
                self.assertEqual(
                    pythonic(jd, cal=constants.SE_JUL_CAL),
                    raw(jd, capi.SE_JUL_CAL),
                )
                self.assertEqual(
                    old(jd, cal=legacy.JUL_CAL), raw(jd, capi.SE_JUL_CAL)
                )

    def test_calendars_before_and_after_1972(self):
        for function in (capi.swe_jdet_to_utc, capi.swe_jdut1_to_utc):
            early = capi.swe_julday(1950, 1, 1, 12, capi.SE_GREG_CAL)
            late = capi.swe_julday(2000, 1, 1, 12, capi.SE_GREG_CAL)
            self.assertEqual(function(early, 2), function(early, capi.SE_JUL_CAL))
            self.assertEqual(function(late, 2), function(late, capi.SE_GREG_CAL))
            self.assertEqual(function(early, capi.SE_GREG_CAL)[:3], (1950, 1, 1))
            self.assertEqual(function(early, capi.SE_JUL_CAL)[:3], (1949, 12, 19))

    def test_leap_second_in_fresh_process(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
from swisseph import capi
midnight = capi.swe_julday(2017, 1, 1, 0, capi.SE_GREG_CAL)
tt = midnight + 68.684 / 86400.0
result = capi.swe_jdet_to_utc(tt, capi.SE_GREG_CAL)
assert result[:5] == (2016, 12, 31, 23, 59), result
assert 60.49 < result[5] < 60.51, result
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True)

    def test_argument_validation(self):
        for raw, pythonic, old in (
            (capi.swe_jdet_to_utc, swisseph.jdet_to_utc, legacy.jdet_to_utc),
            (capi.swe_jdut1_to_utc, swisseph.jdut1_to_utc, legacy.jdut1_to_utc),
        ):
            with self.subTest(function=raw):
                with self.assertRaises(TypeError):
                    raw(tjd_et=2451545, gregflag=1)
                with self.assertRaises(TypeError):
                    raw(2451545)
                with self.assertRaises(OverflowError):
                    raw(2451545, 1 << 100)
                for value in (float("nan"), float("inf"), -float("inf")):
                    with self.assertRaises(ValueError):
                        pythonic(value)
                with self.assertRaises(TypeError):
                    pythonic("2451545")
                with self.assertRaises(ValueError):
                    pythonic(2451545, 2)
                with self.assertRaises(ValueError):
                    old(2451545, 2)
                with self.assertRaises(TypeError):
                    old(2451545, 1.0)
