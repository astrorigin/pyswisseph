# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

from swisseph import capi


class CapiDegMidpTests(unittest.TestCase):

    def test_argument_order_at_exact_opposition(self):
        self.assertEqual(capi.swe_deg_midp(0.0, 180.0), 90.0)
        self.assertEqual(capi.swe_deg_midp(180.0, 0.0), 270.0)

    def test_midpoint(self):
        self.assertEqual(capi.swe_deg_midp(20.0, 10.0), 15.0)

    def test_non_finite_input_returns_nan(self):
        self.assertTrue(math.isnan(capi.swe_deg_midp(float("nan"), 0.0)))
        self.assertTrue(math.isnan(capi.swe_deg_midp(float("inf"), 0.0)))
        self.assertTrue(math.isnan(capi.swe_deg_midp(0.0, float("-inf"))))

    def test_normalizes_input_angles(self):
        self.assertEqual(capi.swe_deg_midp(730.0, 350.0), 0.0)

    def test_rejects_integer_too_large_for_double(self):
        with self.assertRaises(OverflowError):
            capi.swe_deg_midp(2**1024, 0.0)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_deg_midp(x1=20.0, x0=10.0)

    def test_rejects_missing_argument(self):
        with self.assertRaises(TypeError):
            capi.swe_deg_midp(20.0)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_deg_midp("20", 10.0)

    def test_return_type(self):
        self.assertIsInstance(capi.swe_deg_midp(20, 10), float)

    def test_wraps_across_zero_degrees(self):
        self.assertEqual(capi.swe_deg_midp(10.0, 350.0), 0.0)


if __name__ == "__main__":
    unittest.main()
