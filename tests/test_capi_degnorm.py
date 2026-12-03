# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

from swisseph import capi


class CapiDegnormTests(unittest.TestCase):

    def test_historical_values(self):
        self.assertEqual(capi.swe_degnorm(0), 0.0)
        self.assertEqual(capi.swe_degnorm(360), 0.0)
        self.assertEqual(capi.swe_degnorm(-1), 359.0)

    def test_multiple_cycles(self):
        self.assertEqual(capi.swe_degnorm(720.0), 0.0)
        self.assertEqual(capi.swe_degnorm(-721.0), 359.0)

    def test_non_finite_input_returns_nan(self):
        self.assertTrue(math.isnan(capi.swe_degnorm(float("nan"))))
        self.assertTrue(math.isnan(capi.swe_degnorm(float("inf"))))
        self.assertTrue(math.isnan(capi.swe_degnorm(float("-inf"))))

    def test_rejects_integer_too_large_for_double(self):
        with self.assertRaises(OverflowError):
            capi.swe_degnorm(2**1024)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_degnorm(x=-1.0)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_degnorm("-1")

    def test_return_type(self):
        self.assertIsInstance(capi.swe_degnorm(0), float)

    def test_snaps_small_remainder_to_positive_zero(self):
        positive = capi.swe_degnorm(0.5e-13)
        negative = capi.swe_degnorm(-0.5e-13)

        self.assertEqual(positive, 0.0)
        self.assertEqual(negative, 0.0)
        self.assertEqual(math.copysign(1.0, positive), 1.0)
        self.assertEqual(math.copysign(1.0, negative), 1.0)


if __name__ == "__main__":
    unittest.main()
