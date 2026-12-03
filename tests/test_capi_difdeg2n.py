# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

from swisseph import capi


class CapiDifdeg2nTests(unittest.TestCase):

    def test_subtracts_second_value_from_first(self):
        self.assertEqual(capi.swe_difdeg2n(120.0, 30.0), 90.0)
        self.assertEqual(capi.swe_difdeg2n(30.0, 120.0), -90.0)

    def test_normalizes_across_zero(self):
        self.assertAlmostEqual(capi.swe_difdeg2n(1.0, 359.0), 2.0)
        self.assertAlmostEqual(capi.swe_difdeg2n(359.0, 1.0), -2.0)

    def test_exact_positive_opposition_becomes_negative(self):
        self.assertEqual(capi.swe_difdeg2n(180.0, 0.0), -180.0)
        self.assertEqual(capi.swe_difdeg2n(0.0, -180.0), -180.0)

    def test_exact_negative_opposition_is_negative(self):
        self.assertEqual(capi.swe_difdeg2n(-180.0, 0.0), -180.0)
        self.assertEqual(capi.swe_difdeg2n(0.0, 180.0), -180.0)

    def test_normalizes_multiple_cycles(self):
        self.assertEqual(capi.swe_difdeg2n(810.0, 0.0), 90.0)
        self.assertEqual(capi.swe_difdeg2n(-810.0, 0.0), -90.0)

    def test_non_finite_values_preserve_libswe_result(self):
        self.assertTrue(math.isnan(capi.swe_difdeg2n(float("nan"), 0.0)))
        self.assertTrue(math.isnan(capi.swe_difdeg2n(float("inf"), 0.0)))
        self.assertTrue(math.isnan(capi.swe_difdeg2n(float("-inf"), 0.0)))

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_difdeg2n(p1=0.0, p2=0.0)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_difdeg2n("0.0", 0.0)
        with self.assertRaises(TypeError):
            capi.swe_difdeg2n(0.0, None)

    def test_returns_float(self):
        self.assertIsInstance(capi.swe_difdeg2n(0, 0), float)


if __name__ == "__main__":
    unittest.main()
