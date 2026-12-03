# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

from swisseph import capi


class CapiDifdegnTests(unittest.TestCase):

    def test_direction_and_cycles(self):
        self.assertEqual(capi.swe_difdegn(120, 30), 90.0)
        self.assertEqual(capi.swe_difdegn(30, 120), 270.0)
        self.assertEqual(capi.swe_difdegn(1, 359), 2.0)
        self.assertEqual(capi.swe_difdegn(0, 360), 0.0)

    def test_small_remainders_become_positive_zero(self):
        for value in (1e-14, -1e-14):
            result = capi.swe_difdegn(value, 0)
            self.assertEqual(result, 0.0)
            self.assertEqual(math.copysign(1.0, result), 1.0)

    def test_non_finite_and_overflowing_difference(self):
        for first, second in ((float('nan'), 0), (0, float('inf')),
                              (1.7e308, -1.7e308)):
            self.assertTrue(math.isnan(capi.swe_difdegn(first, second)))

    def test_argument_conversion(self):
        self.assertIsInstance(capi.swe_difdegn(0, 0), float)
        with self.assertRaises(TypeError):
            capi.swe_difdegn(p1=0, p2=0)
        with self.assertRaises(TypeError):
            capi.swe_difdegn('0', 0)
        with self.assertRaises(OverflowError):
            capi.swe_difdegn(2**1024, 0)


if __name__ == "__main__":
    unittest.main()
