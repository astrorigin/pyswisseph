# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

from swisseph import legacy


class LegacyDifdeg2nTests(unittest.TestCase):

    def test_keywords_and_argument_order(self):
        self.assertEqual(legacy.difdeg2n(p1=30, p2=120), -90.0)

    def test_normalization_and_opposition(self):
        self.assertEqual(legacy.difdeg2n(359, 1), -2.0)
        self.assertEqual(legacy.difdeg2n(180, 0), -180.0)
        self.assertEqual(legacy.difdeg2n(810, 0), 90.0)

    def test_non_finite_values(self):
        self.assertTrue(math.isnan(legacy.difdeg2n(float("nan"), 0)))
        self.assertTrue(math.isnan(legacy.difdeg2n(float("inf"), 0)))

    def test_argument_types_and_return_type(self):
        self.assertIsInstance(legacy.difdeg2n(0, 0), float)
        with self.assertRaises(TypeError):
            legacy.difdeg2n("0", 0)
        with self.assertRaises(TypeError):
            legacy.difdeg2n(0, None)


if __name__ == "__main__":
    unittest.main()
