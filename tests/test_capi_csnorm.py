# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


DEGREE = 360000
FULL_CIRCLE = 360 * DEGREE


class CapiCsnormTests(unittest.TestCase):

    def test_accepts_signed_32_bit_limits(self):
        self.assertEqual(capi.swe_csnorm(-(2**31)), (-(2**31)) % FULL_CIRCLE)
        self.assertEqual(capi.swe_csnorm(2**31 - 1), (2**31 - 1) % FULL_CIRCLE)

    def test_keeps_values_inside_cycle(self):
        self.assertEqual(capi.swe_csnorm(180 * DEGREE), 180 * DEGREE)
        self.assertEqual(capi.swe_csnorm(FULL_CIRCLE - 1), FULL_CIRCLE - 1)

    def test_normalizes_multiple_cycles(self):
        self.assertEqual(capi.swe_csnorm(540 * DEGREE), 180 * DEGREE)
        self.assertEqual(capi.swe_csnorm(-540 * DEGREE), 180 * DEGREE)

    def test_normalizes_negative_value(self):
        self.assertEqual(capi.swe_csnorm(-1), FULL_CIRCLE - 1)

    def test_normalizes_whole_cycles_to_zero(self):
        self.assertEqual(capi.swe_csnorm(FULL_CIRCLE), 0)
        self.assertEqual(capi.swe_csnorm(-2 * FULL_CIRCLE), 0)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_csnorm(p=0)

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            capi.swe_csnorm(2**31)
        with self.assertRaises(OverflowError):
            capi.swe_csnorm(-(2**31) - 1)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_csnorm(0.0)

    def test_returns_integer(self):
        self.assertIsInstance(capi.swe_csnorm(0), int)


if __name__ == "__main__":
    unittest.main()
