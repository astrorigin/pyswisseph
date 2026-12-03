# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


DEGREE = 360000
HALF_CIRCLE = 180 * DEGREE
FULL_CIRCLE = 360 * DEGREE


class DifcsnTests(unittest.TestCase):

    def test_keywords(self):
        self.assertEqual(
            swisseph.difcsn(
                first=120 * DEGREE,
                second=30 * DEGREE,
            ),
            90 * DEGREE,
        )

    def test_subtracts_second_value_from_first(self):
        self.assertEqual(
            swisseph.difcsn(30 * DEGREE, 120 * DEGREE),
            270 * DEGREE,
        )

    def test_normalizes_across_zero(self):
        self.assertEqual(swisseph.difcsn(1, FULL_CIRCLE - 1), 2)
        self.assertEqual(swisseph.difcsn(FULL_CIRCLE - 1, 1), FULL_CIRCLE - 2)

    def test_exact_full_cycle_becomes_zero(self):
        self.assertEqual(swisseph.difcsn(FULL_CIRCLE, 0), 0)
        self.assertEqual(swisseph.difcsn(0, FULL_CIRCLE), 0)

    def test_exact_opposition_is_positive(self):
        self.assertEqual(swisseph.difcsn(HALF_CIRCLE, 0), HALF_CIRCLE)
        self.assertEqual(swisseph.difcsn(0, HALF_CIRCLE), HALF_CIRCLE)

    def test_accepts_signed_32_bit_bounds_with_safe_difference(self):
        self.assertEqual(swisseph.difcsn(-(2**31), -(2**31)), 0)
        self.assertEqual(swisseph.difcsn(2**31 - 1, 2**31 - 1), 0)

    def test_rejects_out_of_range_input(self):
        with self.assertRaisesRegex(
            ValueError,
            "first must be between -2147483648 and 2147483647",
        ):
            swisseph.difcsn(2**31, 0)
        with self.assertRaisesRegex(
            ValueError,
            "second must be between -2147483648 and 2147483647",
        ):
            swisseph.difcsn(0, -(2**31) - 1)

    def test_rejects_difference_that_would_overflow_libswe(self):
        with self.assertRaisesRegex(
            ValueError,
            "first - second must be between -2147483648 and 2147483647",
        ):
            swisseph.difcsn(2**31 - 1, -1)
        with self.assertRaisesRegex(
            ValueError,
            "first - second must be between -2147483648 and 2147483647",
        ):
            swisseph.difcsn(-(2**31), 1)

    def test_rejects_wrong_type(self):
        with self.assertRaisesRegex(TypeError, "first must be an integer"):
            swisseph.difcsn(0.0, 0)
        with self.assertRaisesRegex(TypeError, "second must be an integer"):
            swisseph.difcsn(0, "0")

    def test_returns_integer(self):
        self.assertIsInstance(swisseph.difcsn(0, 0), int)


if __name__ == "__main__":
    unittest.main()
