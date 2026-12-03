# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


DEGREE = 360000
FULL_CIRCLE = 360 * DEGREE


class CsnormTests(unittest.TestCase):

    def test_accepts_signed_32_bit_limits(self):
        self.assertEqual(swisseph.csnorm(-(2**31)), (-(2**31)) % FULL_CIRCLE)
        self.assertEqual(swisseph.csnorm(2**31 - 1), (2**31 - 1) % FULL_CIRCLE)

    def test_keywords(self):
        self.assertEqual(
            swisseph.csnorm(centiseconds=540 * DEGREE),
            180 * DEGREE,
        )

    def test_normalizes_negative_value(self):
        self.assertEqual(swisseph.csnorm(-1), FULL_CIRCLE - 1)

    def test_normalizes_whole_cycles_to_zero(self):
        self.assertEqual(swisseph.csnorm(FULL_CIRCLE), 0)
        self.assertEqual(swisseph.csnorm(-2 * FULL_CIRCLE), 0)

    def test_rejects_out_of_range_value(self):
        message = "centiseconds must be between -2147483648 and 2147483647"
        with self.assertRaisesRegex(ValueError, message):
            swisseph.csnorm(2**31)
        with self.assertRaisesRegex(ValueError, message):
            swisseph.csnorm(-(2**31) - 1)

    def test_rejects_wrong_type(self):
        with self.assertRaisesRegex(
            TypeError,
            "centiseconds must be an integer",
        ):
            swisseph.csnorm(0.0)

    def test_returns_integer(self):
        self.assertIsInstance(swisseph.csnorm(0), int)


if __name__ == "__main__":
    unittest.main()
