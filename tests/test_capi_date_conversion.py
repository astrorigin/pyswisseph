# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiDateConversionTests(unittest.TestCase):

    def test_arbitrary_calendar_byte_selects_julian_calendar(self):
        self.assertEqual(
            capi.swe_date_conversion(2002, 1, 1, 0.0, b"x"),
            capi.swe_date_conversion(2002, 1, 1, 0.0, b"j"),
        )

    def test_astronomical_year_numbering(self):
        return_code, tjd = capi.swe_date_conversion(0, 1, 1, 0.0, b"j")

        self.assertEqual(return_code, 0)
        self.assertIsInstance(tjd, float)

    def test_gregorian_date(self):
        self.assertEqual(
            capi.swe_date_conversion(2002, 1, 1, 0.0, b"g"),
            (0, 2452275.5),
        )

    def test_invalid_month_returns_error_and_normalized_julian_day(self):
        self.assertEqual(
            capi.swe_date_conversion(2002, 13, 1, 0.0, b"g"),
            (-1, 2452640.5),
        )

    def test_julian_date(self):
        return_code, tjd = capi.swe_date_conversion(2002, 1, 1, 0.0, b"j")

        self.assertEqual(return_code, 0)
        self.assertEqual(tjd, 2452288.5)

    def test_rejects_calendar_with_invalid_length(self):
        with self.assertRaises(TypeError):
            capi.swe_date_conversion(2002, 1, 1, 0.0, b"")
        with self.assertRaises(TypeError):
            capi.swe_date_conversion(2002, 1, 1, 0.0, b"gg")

    def test_rejects_calendar_with_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_date_conversion(2002, 1, 1, 0.0, "g")

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_date_conversion(y=2002, m=1, d=1, utime=0.0, c=b"g")

    def test_rejects_missing_argument(self):
        with self.assertRaises(TypeError):
            capi.swe_date_conversion(2002, 1, 1, 0.0)

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            capi.swe_date_conversion(2**31, 1, 1, 0.0, b"g")

    def test_return_types(self):
        result = capi.swe_date_conversion(2002, 1, 1, 12.5, b"g")

        self.assertIsInstance(result, tuple)
        self.assertIsInstance(result[0], int)
        self.assertIsInstance(result[1], float)


if __name__ == "__main__":
    unittest.main()
