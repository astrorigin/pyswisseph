# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

import swisseph
from swisseph import capi, legacy


class RadAngleTests(unittest.TestCase):
    def test_radnorm(self):
        for angle, expected in ((0, 0), (math.pi, math.pi), (-math.pi, math.pi),
                                (5 * math.pi, math.pi), (-4 * math.pi, 0)):
            with self.subTest(angle=angle):
                self.assertAlmostEqual(capi.swe_radnorm(angle), expected)
                self.assertEqual(swisseph.radnorm(angle=angle), capi.swe_radnorm(angle))
                self.assertEqual(legacy.radnorm(x=angle), capi.swe_radnorm(angle))
        self.assertEqual(capi.swe_radnorm(0.5e-13), 0.0)
        self.assertEqual(capi.swe_radnorm(-0.5e-13), 0.0)
        self.assertEqual(capi.swe_radnorm(1e-13), 1e-13)
        self.assertGreater(capi.swe_radnorm(-1e-13), 6.0)
        self.assertEqual(math.copysign(1, capi.swe_radnorm(-0.0)), 1.0)

    def test_midpoint_and_argument_order(self):
        for start, end, expected in ((0, math.pi, 1.5 * math.pi),
                                      (math.pi, 0, 0.5 * math.pi),
                                      (1.9 * math.pi, 0.1 * math.pi, 0),
                                      (2 * math.pi + 0.2, 0.4, 0.3)):
            with self.subTest(start=start, end=end):
                raw = capi.swe_rad_midp(end, start)
                self.assertAlmostEqual(raw, expected)
                self.assertEqual(swisseph.rad_midp(start=start, end=end), raw)
                self.assertEqual(legacy.rad_midp(x=end, y=start), raw)
        # This tolerance is in degrees, unlike swe_radnorm's radian threshold.
        angle = math.radians(0.5e-13)
        self.assertEqual(capi.swe_rad_midp(angle, angle), 0.0)
        self.assertNotEqual(capi.swe_rad_midp(math.radians(2e-13), math.radians(2e-13)), 0.0)

    def test_nonfinite_and_types(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            self.assertTrue(math.isnan(capi.swe_radnorm(value)))
            self.assertTrue(math.isnan(capi.swe_rad_midp(value, 0)))
            self.assertTrue(math.isnan(legacy.radnorm(value)))
            with self.assertRaises(ValueError):
                swisseph.radnorm(value)
            with self.assertRaises(ValueError):
                swisseph.rad_midp(0, value)
        with self.assertRaises(TypeError):
            swisseph.rad_midp("1", 0)
        with self.assertRaises(TypeError):
            capi.swe_radnorm(x=1)
        with self.assertRaises(TypeError):
            capi.swe_rad_midp(x1=1, x0=0)
        with self.assertRaises(OverflowError):
            swisseph.radnorm(10**1000)
