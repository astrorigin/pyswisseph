# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

import swisseph


class DifdegnTests(unittest.TestCase):

    def test_keywords_and_direction(self):
        self.assertEqual(swisseph.difdegn(first=30, second=120), 270.0)
        self.assertEqual(swisseph.difdegn(120, 30), 90.0)

    def test_cycles_and_small_remainders(self):
        self.assertEqual(swisseph.difdegn(1, 359), 2.0)
        self.assertEqual(swisseph.difdegn(0, 360), 0.0)
        result = swisseph.difdegn(-1e-14, 0)
        self.assertEqual(result, 0.0)
        self.assertEqual(math.copysign(1.0, result), 1.0)

    def test_invalid_inputs(self):
        for first, second in ((float('nan'), 0), (0, float('inf')),
                              (1.7e308, -1.7e308), (2**1024, 0)):
            error = OverflowError if first == 2**1024 else ValueError
            with self.subTest(first=first, second=second):
                with self.assertRaises(error):
                    swisseph.difdegn(first, second)
        for first, second in (('0', 0), (0, None)):
            with self.assertRaises(TypeError):
                swisseph.difdegn(first, second)

    def test_returns_float(self):
        self.assertIsInstance(swisseph.difdegn(0, 0), float)


if __name__ == "__main__":
    unittest.main()
