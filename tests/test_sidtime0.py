# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph
from swisseph import capi, legacy


class Sidtime0Tests(unittest.TestCase):
    def test_matches_sidtime_with_calculated_angles(self):
        for jd in (2451545.0, 2460482.5, 2415020.5):
            with self.subTest(jd=jd):
                delta, _ = capi.swe_deltat_ex(jd, -1)
                code, angles, message = capi.swe_calc(jd + delta, capi.SE_ECL_NUT, 0)
                self.assertGreaterEqual(code, 0, message)
                result = capi.swe_sidtime0(jd, angles[0], angles[2])
                self.assertIsInstance(result, float)
                self.assertGreaterEqual(result, 0)
                self.assertLess(result, 24)
                self.assertAlmostEqual(result, capi.swe_sidtime(jd), places=10)
                self.assertEqual(swisseph.sidtime0(tjd_ut=jd, obliquity=angles[0],
                                                  nutation=angles[2]), result)
                self.assertEqual(legacy.sidtime0(tjdut=jd, eps=angles[0],
                                                 nutation=angles[2]), result)

    def test_supplied_angles_affect_result(self):
        jd = 2451545.0
        baseline = capi.swe_sidtime0(jd, 23.4, 1.0)
        self.assertNotEqual(baseline, capi.swe_sidtime0(jd, 24.4, 1.0))
        self.assertNotEqual(baseline, capi.swe_sidtime0(jd, 23.4, 0.0))

    def test_validation(self):
        for index in range(3):
            for value in (float("nan"), float("inf"), -float("inf"), 10**1000):
                error = OverflowError if value == 10**1000 else ValueError
                args = [2451545.0, 23.4, 0.0]
                args[index] = value
                with self.subTest(index=index, value=str(value)[:15]), self.assertRaises(error):
                    swisseph.sidtime0(*args)
        with self.assertRaises(TypeError):
            swisseph.sidtime0(2451545, "23.4", 0)
        with self.assertRaises(TypeError):
            capi.swe_sidtime0(tjd_ut=2451545, eps=23.4, nut=0)
        with self.assertRaises(TypeError):
            legacy.sidtime0(tjd_ut=2451545, eps=23.4, nutation=0)
