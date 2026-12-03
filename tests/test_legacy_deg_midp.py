# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

from swisseph import legacy


class LegacyDegMidpTests(unittest.TestCase):

    def test_historical_argument_order_at_exact_opposition(self):
        self.assertEqual(legacy.deg_midp(0, 180), 90.0)
        self.assertEqual(legacy.deg_midp(180, 0), 270.0)

    def test_keywords(self):
        self.assertEqual(legacy.deg_midp(x1=20.0, x2=10.0), 15.0)

    def test_non_finite_input_returns_nan(self):
        self.assertTrue(math.isnan(legacy.deg_midp(float("nan"), 0.0)))
        self.assertTrue(math.isnan(legacy.deg_midp(float("inf"), 0.0)))

    def test_normalizes_input_angles(self):
        self.assertEqual(legacy.deg_midp(730.0, 350.0), 0.0)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            legacy.deg_midp("20", 10.0)

    def test_return_type(self):
        self.assertIsInstance(legacy.deg_midp(20, 10), float)

    def test_wraps_across_zero_degrees(self):
        self.assertEqual(legacy.deg_midp(10.0, 350.0), 0.0)


if __name__ == "__main__":
    unittest.main()
