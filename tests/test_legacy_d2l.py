# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


class LegacyD2lTests(unittest.TestCase):

    def test_accepts_integer_input(self):
        self.assertEqual(legacy.d2l(90), 90)

    def test_historical_half_rounds_up(self):
        self.assertEqual(legacy.d2l(90.5), 91)

    def test_historical_value_below_half_rounds_down(self):
        self.assertEqual(legacy.d2l(90.4), 90)

    def test_keywords(self):
        self.assertEqual(legacy.d2l(d=90.5), 91)

    def test_negative_half_rounds_away_from_zero(self):
        self.assertEqual(legacy.d2l(-90.5), -91)

    def test_negative_value_below_half_rounds_towards_zero(self):
        self.assertEqual(legacy.d2l(-90.4), -90)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            legacy.d2l("90.5")

    def test_returns_integer(self):
        self.assertIsInstance(legacy.d2l(0.0), int)


if __name__ == "__main__":
    unittest.main()
