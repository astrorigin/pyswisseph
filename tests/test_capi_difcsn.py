# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


DEGREE = 360000
HALF_CIRCLE = 180 * DEGREE
FULL_CIRCLE = 360 * DEGREE


class CapiDifcsnTests(unittest.TestCase):

    def test_subtracts_second_value_from_first(self):
        self.assertEqual(capi.swe_difcsn(120 * DEGREE, 30 * DEGREE), 90 * DEGREE)
        self.assertEqual(capi.swe_difcsn(30 * DEGREE, 120 * DEGREE), 270 * DEGREE)

    def test_normalizes_across_zero(self):
        self.assertEqual(capi.swe_difcsn(1, FULL_CIRCLE - 1), 2)
        self.assertEqual(capi.swe_difcsn(FULL_CIRCLE - 1, 1), FULL_CIRCLE - 2)

    def test_exact_full_cycle_becomes_zero(self):
        self.assertEqual(capi.swe_difcsn(FULL_CIRCLE, 0), 0)
        self.assertEqual(capi.swe_difcsn(0, FULL_CIRCLE), 0)

    def test_exact_opposition_is_positive(self):
        self.assertEqual(capi.swe_difcsn(HALF_CIRCLE, 0), HALF_CIRCLE)
        self.assertEqual(capi.swe_difcsn(0, HALF_CIRCLE), HALF_CIRCLE)

    def test_result_is_in_documented_half_open_interval(self):
        values = (-FULL_CIRCLE, -HALF_CIRCLE, -1, 0, 1, HALF_CIRCLE, FULL_CIRCLE)
        for p1 in values:
            for p2 in values:
                with self.subTest(p1=p1, p2=p2):
                    result = capi.swe_difcsn(p1, p2)
                    self.assertGreaterEqual(result, 0)
                    self.assertLess(result, FULL_CIRCLE)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_difcsn(p1=0, p2=0)

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            capi.swe_difcsn(2**31, 0)
        with self.assertRaises(OverflowError):
            capi.swe_difcsn(0, -(2**31) - 1)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_difcsn(0.0, 0)
        with self.assertRaises(TypeError):
            capi.swe_difcsn(0, "0")

    def test_returns_integer(self):
        self.assertIsInstance(capi.swe_difcsn(0, 0), int)


if __name__ == "__main__":
    unittest.main()
