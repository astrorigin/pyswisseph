# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


DEGREE = 360000
FULL_CIRCLE = 360 * DEGREE


class LegacyCsnormTests(unittest.TestCase):

    def test_accepts_signed_32_bit_limits(self):
        self.assertEqual(legacy.csnorm(-(2**31)), (-(2**31)) % FULL_CIRCLE)
        self.assertEqual(legacy.csnorm(2**31 - 1), (2**31 - 1) % FULL_CIRCLE)

    def test_keywords(self):
        self.assertEqual(legacy.csnorm(cs=540 * DEGREE), 180 * DEGREE)

    def test_negative_value(self):
        self.assertEqual(legacy.csnorm(-1), FULL_CIRCLE - 1)

    def test_normalizes_whole_cycles_to_zero(self):
        self.assertEqual(legacy.csnorm(FULL_CIRCLE), 0)
        self.assertEqual(legacy.csnorm(-2 * FULL_CIRCLE), 0)

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            legacy.csnorm(2**31)
        with self.assertRaises(OverflowError):
            legacy.csnorm(-(2**31) - 1)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            legacy.csnorm(0.0)

    def test_returns_integer(self):
        self.assertIsInstance(legacy.csnorm(0), int)


if __name__ == "__main__":
    unittest.main()
