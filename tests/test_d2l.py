# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


class D2lTests(unittest.TestCase):

    def test_accepts_integer_input(self):
        self.assertEqual(swisseph.d2l(90), 90)

    def test_keywords(self):
        self.assertEqual(swisseph.d2l(value=90.5), 91)

    def test_negative_half_rounds_away_from_zero(self):
        self.assertEqual(swisseph.d2l(-90.5), -91)

    def test_negative_value_below_half_rounds_towards_zero(self):
        self.assertEqual(swisseph.d2l(-90.4), -90)

    def test_positive_half_rounds_away_from_zero(self):
        self.assertEqual(swisseph.d2l(90.5), 91)

    def test_positive_value_below_half_rounds_down(self):
        self.assertEqual(swisseph.d2l(90.4), 90)

    def test_rejects_exact_unsafe_bounds(self):
        message = (
            "value must be finite and strictly between "
            "-2147483647.5 and 2147483647.5"
        )
        with self.assertRaisesRegex(ValueError, message):
            swisseph.d2l(-2147483647.5)
        with self.assertRaisesRegex(ValueError, message):
            swisseph.d2l(2147483647.5)

    def test_rejects_huge_integer(self):
        with self.assertRaisesRegex(ValueError, "value must be finite"):
            swisseph.d2l(2**1024)

    def test_rejects_non_finite_value(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "value must be finite"):
                    swisseph.d2l(value)

    def test_rejects_text(self):
        with self.assertRaisesRegex(TypeError, "value must be a real number"):
            swisseph.d2l("90.5")

    def test_returns_integer(self):
        self.assertIsInstance(swisseph.d2l(0.0), int)


if __name__ == "__main__":
    unittest.main()
