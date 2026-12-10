# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
from typing import get_type_hints
import unittest

import swisseph
from swisseph.types import DateConversionResult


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

        self.assertIs(type(result), DateConversionResult)
        self.assertIsInstance(result, tuple)
        self.assertIsInstance(result[0], bool)
        self.assertIsInstance(result[1], float)
        self.assertIs(get_type_hints(swisseph.date_conversion)["return"],
                      DateConversionResult)

    def test_named_result_in_both_calendars(self):
        for calendar in (swisseph.constants.SE_GREG_CAL,
                         swisseph.constants.SE_JUL_CAL):
            for month, valid in ((1, True), (13, False)):
                with self.subTest(calendar=calendar, month=month):
                    result = swisseph.date_conversion(
                        2002, month, 1, hour=0.0, cal=calendar
                    )
                    expected = (valid, swisseph.julday(
                        2002, month, 1, hour=0.0, cal=calendar
                    ))
                    is_valid, julian_day = result
                    self.assertEqual((is_valid, julian_day), expected)
                    self.assertEqual((result.is_valid, result.julian_day), expected)
                    self.assertEqual((result[0], result[1]), expected)
                    self.assertEqual(result, expected)
                    self.assertEqual(hash(result), hash(expected))
                    restored = pickle.loads(pickle.dumps(result))
                    self.assertIs(type(restored), DateConversionResult)
                    self.assertEqual(restored, result)


if __name__ == "__main__":
    unittest.main()
