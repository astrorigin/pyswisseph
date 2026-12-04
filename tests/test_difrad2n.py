# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

import swisseph
from swisseph import capi, legacy


class Difrad2nTests(unittest.TestCase):

    def test_all_layers_normalize_and_subtract_in_order(self):
        for function in (capi.swe_difrad2n, swisseph.difrad2n, legacy.difrad2n):
            with self.subTest(function=function):
                self.assertAlmostEqual(function(0.1, 2 * math.pi - 0.1), 0.2)
                self.assertAlmostEqual(function(0, math.pi / 2), -math.pi / 2)
                self.assertAlmostEqual(function(5 * math.pi / 2, 0), math.pi / 2)
                self.assertAlmostEqual(function(math.pi, 0), -math.pi)
                self.assertEqual(math.copysign(1.0, function(-1e-14, 0)), 1.0)
                self.assertEqual(function(-1e-14, 0), 0.0)

    def test_keyword_interfaces(self):
        self.assertAlmostEqual(swisseph.difrad2n(first=1, second=0), 1.0)
        self.assertAlmostEqual(legacy.difrad2n(p1=1, p2=0), 1.0)
        with self.assertRaises(TypeError):
            capi.swe_difrad2n(p1=1, p2=0)

    def test_non_finite_values(self):
        for function in (capi.swe_difrad2n, legacy.difrad2n):
            self.assertTrue(math.isnan(function(float("nan"), 0)))
            self.assertTrue(math.isnan(function(0, float("inf"))))
            self.assertTrue(math.isnan(function(1.7e308, -1.7e308)))
        for first, second in ((float("nan"), 0), (0, float("inf")),
                              (1.7e308, -1.7e308), (2**1024, 0)):
            error = OverflowError if first == 2**1024 else ValueError
            with self.subTest(first=first, second=second):
                with self.assertRaises(error):
                    swisseph.difrad2n(first, second)

    def test_types(self):
        for function in (capi.swe_difrad2n, swisseph.difrad2n, legacy.difrad2n):
            self.assertIsInstance(function(0, 0), float)
            with self.assertRaises(TypeError):
                function("0", 0)
            with self.assertRaises(TypeError):
                function(0, None)


if __name__ == "__main__":
    unittest.main()
