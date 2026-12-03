# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

import swisseph


class DegnormTests(unittest.TestCase):

    def test_historical_values(self):
        self.assertEqual(swisseph.degnorm(0), 0.0)
        self.assertEqual(swisseph.degnorm(360), 0.0)
        self.assertEqual(swisseph.degnorm(-1), 359.0)

    def test_keywords(self):
        self.assertEqual(swisseph.degnorm(angle=-1), 359.0)

    def test_multiple_cycles(self):
        self.assertEqual(swisseph.degnorm(720.0), 0.0)
        self.assertEqual(swisseph.degnorm(-721.0), 359.0)

    def test_rejects_non_finite_value(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "angle must be finite"):
                    swisseph.degnorm(value)

    def test_rejects_text(self):
        with self.assertRaisesRegex(TypeError, "angle must be a real number"):
            swisseph.degnorm("-1")

    def test_return_type(self):
        self.assertIsInstance(swisseph.degnorm(0), float)

    def test_snaps_small_remainder_to_positive_zero(self):
        positive = swisseph.degnorm(0.5e-13)
        negative = swisseph.degnorm(-0.5e-13)

        self.assertEqual(positive, 0.0)
        self.assertEqual(negative, 0.0)
        self.assertEqual(math.copysign(1.0, positive), 1.0)
        self.assertEqual(math.copysign(1.0, negative), 1.0)


if __name__ == "__main__":
    unittest.main()
