# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

from swisseph import legacy


class LegacyDifdegnTests(unittest.TestCase):

    def test_keywords_and_normalization(self):
        self.assertEqual(legacy.difdegn(p1=30, p2=120), 270.0)
        self.assertEqual(legacy.difdegn(1, 359), 2.0)
        self.assertEqual(legacy.difdegn(0, 360), 0.0)

    def test_non_finite_values(self):
        self.assertTrue(math.isnan(legacy.difdegn(float("nan"), 0)))
        self.assertTrue(math.isnan(legacy.difdegn(0, float("inf"))))

    def test_argument_and_return_types(self):
        self.assertIsInstance(legacy.difdegn(0, 0), float)
        with self.assertRaises(TypeError):
            legacy.difdegn("0", 0)
        with self.assertRaises(TypeError):
            legacy.difdegn(0, None)


if __name__ == "__main__":
    unittest.main()
