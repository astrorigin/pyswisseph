# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


DEGREE = 360000
HALF_CIRCLE = 180 * DEGREE
FULL_CIRCLE = 360 * DEGREE


class LegacyDifcsnTests(unittest.TestCase):

    def test_keywords(self):
        self.assertEqual(
            legacy.difcsn(p1=120 * DEGREE, p2=30 * DEGREE),
            90 * DEGREE,
        )

    def test_subtracts_second_value_from_first(self):
        self.assertEqual(
            legacy.difcsn(30 * DEGREE, 120 * DEGREE),
            270 * DEGREE,
        )

    def test_normalizes_across_zero(self):
        self.assertEqual(legacy.difcsn(1, FULL_CIRCLE - 1), 2)
        self.assertEqual(legacy.difcsn(FULL_CIRCLE - 1, 1), FULL_CIRCLE - 2)

    def test_exact_full_cycle_becomes_zero(self):
        self.assertEqual(legacy.difcsn(FULL_CIRCLE, 0), 0)
        self.assertEqual(legacy.difcsn(0, FULL_CIRCLE), 0)

    def test_exact_opposition_is_positive(self):
        self.assertEqual(legacy.difcsn(HALF_CIRCLE, 0), HALF_CIRCLE)
        self.assertEqual(legacy.difcsn(0, HALF_CIRCLE), HALF_CIRCLE)

    def test_accepts_signed_32_bit_bounds_with_safe_difference(self):
        self.assertEqual(legacy.difcsn(-(2**31), -(2**31)), 0)
        self.assertEqual(legacy.difcsn(2**31 - 1, 2**31 - 1), 0)

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            legacy.difcsn(2**31, 0)
        with self.assertRaises(OverflowError):
            legacy.difcsn(0, -(2**31) - 1)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            legacy.difcsn(0.0, 0)
        with self.assertRaises(TypeError):
            legacy.difcsn(0, "0")

    def test_returns_integer(self):
        self.assertIsInstance(legacy.difcsn(0, 0), int)


if __name__ == "__main__":
    unittest.main()
