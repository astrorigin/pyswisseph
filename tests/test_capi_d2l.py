# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiD2lTests(unittest.TestCase):

    def test_accepts_integer_input(self):
        self.assertEqual(capi.swe_d2l(90), 90)

    def test_negative_half_rounds_away_from_zero(self):
        self.assertEqual(capi.swe_d2l(-90.5), -91)

    def test_negative_value_below_half_rounds_towards_zero(self):
        self.assertEqual(capi.swe_d2l(-90.4), -90)

    def test_positive_half_rounds_away_from_zero(self):
        self.assertEqual(capi.swe_d2l(90.5), 91)

    def test_positive_value_below_half_rounds_down(self):
        self.assertEqual(capi.swe_d2l(90.4), 90)

    def test_rejects_integer_too_large_for_double(self):
        with self.assertRaises(OverflowError):
            capi.swe_d2l(2**1024)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_d2l(x=90.5)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_d2l("90.5")

    def test_returns_integer(self):
        self.assertIsInstance(capi.swe_d2l(0.0), int)


if __name__ == "__main__":
    unittest.main()
