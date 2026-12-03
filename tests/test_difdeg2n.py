# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


class Difdeg2nTests(unittest.TestCase):

    def test_keywords(self):
        self.assertEqual(
            swisseph.difdeg2n(first=120.0, second=30.0),
            90.0,
        )

    def test_subtracts_second_value_from_first(self):
        self.assertEqual(swisseph.difdeg2n(30.0, 120.0), -90.0)

    def test_normalizes_across_zero(self):
        self.assertAlmostEqual(swisseph.difdeg2n(1.0, 359.0), 2.0)
        self.assertAlmostEqual(swisseph.difdeg2n(359.0, 1.0), -2.0)

    def test_exact_positive_opposition_becomes_negative(self):
        self.assertEqual(swisseph.difdeg2n(180.0, 0.0), -180.0)

    def test_normalizes_multiple_cycles(self):
        self.assertEqual(swisseph.difdeg2n(810.0, 0.0), 90.0)
        self.assertEqual(swisseph.difdeg2n(-810.0, 0.0), -90.0)

    def test_accepts_integer_input(self):
        self.assertEqual(swisseph.difdeg2n(120, 30), 90.0)

    def test_rejects_non_finite_input(self):
        for name, value in (
            ("first", float("nan")),
            ("first", float("inf")),
            ("second", float("-inf")),
        ):
            with self.subTest(name=name, value=value):
                arguments = [120.0, 30.0]
                arguments[0 if name == "first" else 1] = value
                with self.assertRaisesRegex(ValueError, name + " must be finite"):
                    swisseph.difdeg2n(*arguments)

    def test_rejects_difference_that_would_overflow(self):
        with self.assertRaisesRegex(ValueError, "first - second must be finite"):
            swisseph.difdeg2n(1.7e308, -1.7e308)

    def test_rejects_text(self):
        with self.assertRaisesRegex(TypeError, "first must be a real number"):
            swisseph.difdeg2n("120.0", 30.0)
        with self.assertRaisesRegex(TypeError, "second must be a real number"):
            swisseph.difdeg2n(120.0, "30.0")

    def test_returns_float(self):
        self.assertIsInstance(swisseph.difdeg2n(0.0, 0.0), float)


if __name__ == "__main__":
    unittest.main()
