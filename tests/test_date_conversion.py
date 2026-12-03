# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


class DateConversionTests(unittest.TestCase):

    def test_astronomical_year_numbering(self):
        is_valid, julian_day = swisseph.date_conversion(
            0,
            1,
            1,
            hour=0.0,
            cal=swisseph.constants.SE_JUL_CAL,
        )

        self.assertTrue(is_valid)
        self.assertIsInstance(julian_day, float)

    def test_defaults(self):
        self.assertEqual(
            swisseph.date_conversion(2002, 1, 1),
            (True, 2452276.0),
        )

    def test_invalid_date_returns_normalized_julian_day(self):
        self.assertEqual(
            swisseph.date_conversion(2002, 13, 1, hour=0.0),
            (False, 2452640.5),
        )

    def test_julian_calendar(self):
        self.assertEqual(
            swisseph.date_conversion(
                2002,
                1,
                1,
                hour=0.0,
                cal=swisseph.constants.SE_JUL_CAL,
            ),
            (True, 2452288.5),
        )

    def test_keywords(self):
        self.assertEqual(
            swisseph.date_conversion(
                year=2002,
                month=1,
                day=1,
                hour=0.0,
                cal=swisseph.constants.SE_GREG_CAL,
            ),
            (True, 2452275.5),
        )

    def test_rejects_invalid_calendar(self):
        with self.assertRaisesRegex(
            ValueError,
            "cal must be constants.SE_JUL_CAL or constants.SE_GREG_CAL",
        ):
            swisseph.date_conversion(2002, 1, 1, cal=2)

    def test_rejects_non_finite_hour(self):
        for hour in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(hour=hour):
                with self.assertRaisesRegex(ValueError, "hour must be finite"):
                    swisseph.date_conversion(2002, 1, 1, hour=hour)

    def test_rejects_text_hour(self):
        with self.assertRaisesRegex(TypeError, "hour must be a real number"):
            swisseph.date_conversion(2002, 1, 1, hour="12")

    def test_return_types(self):
        result = swisseph.date_conversion(2002, 1, 1)

        self.assertIsInstance(result, tuple)
        self.assertIsInstance(result[0], bool)
        self.assertIsInstance(result[1], float)


if __name__ == "__main__":
    unittest.main()
