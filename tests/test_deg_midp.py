# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


class DegMidpTests(unittest.TestCase):

    def test_argument_order_at_exact_opposition(self):
        self.assertEqual(swisseph.deg_midp(0.0, 180.0), 270.0)
        self.assertEqual(swisseph.deg_midp(180.0, 0.0), 90.0)

    def test_keywords(self):
        self.assertEqual(swisseph.deg_midp(start=10.0, end=20.0), 15.0)

    def test_midpoint(self):
        self.assertEqual(swisseph.deg_midp(10.0, 20.0), 15.0)

    def test_normalizes_input_angles(self):
        self.assertEqual(swisseph.deg_midp(350.0, 730.0), 0.0)

    def test_rejects_non_finite_end(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "end must be finite"):
                    swisseph.deg_midp(0.0, value)

    def test_rejects_non_finite_start(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "start must be finite"):
                    swisseph.deg_midp(value, 0.0)

    def test_rejects_text(self):
        with self.assertRaisesRegex(TypeError, "start must be a real number"):
            swisseph.deg_midp("10", 20.0)
        with self.assertRaisesRegex(TypeError, "end must be a real number"):
            swisseph.deg_midp(10.0, "20")

    def test_return_type(self):
        self.assertIsInstance(swisseph.deg_midp(10, 20), float)

    def test_wraps_across_zero_degrees(self):
        self.assertEqual(swisseph.deg_midp(350.0, 10.0), 0.0)


if __name__ == "__main__":
    unittest.main()
