# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

from swisseph import legacy


class LegacyDegnormTests(unittest.TestCase):

    def test_historical_values(self):
        self.assertEqual(legacy.degnorm(0), 0.0)
        self.assertEqual(legacy.degnorm(360), 0.0)
        self.assertEqual(legacy.degnorm(-1), 359.0)

    def test_keywords(self):
        self.assertEqual(legacy.degnorm(x=-1), 359.0)

    def test_multiple_cycles(self):
        self.assertEqual(legacy.degnorm(720.0), 0.0)
        self.assertEqual(legacy.degnorm(-721.0), 359.0)

    def test_non_finite_input_returns_nan(self):
        self.assertTrue(math.isnan(legacy.degnorm(float("nan"))))
        self.assertTrue(math.isnan(legacy.degnorm(float("inf"))))
        self.assertTrue(math.isnan(legacy.degnorm(float("-inf"))))

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            legacy.degnorm("-1")

    def test_return_type(self):
        self.assertIsInstance(legacy.degnorm(0), float)

    def test_snaps_small_remainder_to_positive_zero(self):
        value = legacy.degnorm(-0.5e-13)

        self.assertEqual(value, 0.0)
        self.assertEqual(math.copysign(1.0, value), 1.0)


if __name__ == "__main__":
    unittest.main()
