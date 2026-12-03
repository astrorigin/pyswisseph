# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

import swisseph


class DayOfWeekTests(unittest.TestCase):

    def test_accepts_safe_range_boundaries(self):
        lower_result = swisseph.day_of_week(-2145050364.5)
        upper_result = swisseph.day_of_week(
            math.nextafter(2149916931.5, -math.inf)
        )

        self.assertIn(lower_result, range(7))
        self.assertIn(upper_result, range(7))

    def test_keywords(self):
        self.assertEqual(swisseph.day_of_week(julian_day=2452275.5), 1)

    def test_midnight_boundary(self):
        self.assertEqual(swisseph.day_of_week(2452275.499999), 0)
        self.assertEqual(swisseph.day_of_week(2452275.5), 1)

    def test_rejects_non_finite_value(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(
                    ValueError,
                    "julian_day must be finite",
                ):
                    swisseph.day_of_week(value)

    def test_rejects_out_of_range_value(self):
        with self.assertRaisesRegex(ValueError, "julian_day must be finite"):
            swisseph.day_of_week(math.nextafter(-2145050364.5, -math.inf))
        with self.assertRaisesRegex(ValueError, "julian_day must be finite"):
            swisseph.day_of_week(2149916931.5)

    def test_rejects_text(self):
        with self.assertRaisesRegex(
            TypeError,
            "julian_day must be a real number",
        ):
            swisseph.day_of_week("2452275.5")

    def test_return_type(self):
        self.assertIsInstance(swisseph.day_of_week(2452275.5), int)

    def test_seven_consecutive_days(self):
        self.assertEqual(
            [swisseph.day_of_week(2452274.5 + offset) for offset in range(7)],
            [0, 1, 2, 3, 4, 5, 6],
        )


if __name__ == "__main__":
    unittest.main()
