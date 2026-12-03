# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


class LegacyDateConversionTests(unittest.TestCase):

    def test_defaults(self):
        self.assertEqual(
            legacy.date_conversion(2002, 1, 1),
            (True, 2452276.0, (2002, 1, 1, 12.0)),
        )

    def test_historical_invalid_date(self):
        self.assertEqual(
            legacy.date_conversion(2002, 13, 1, 0, b"g"),
            (False, 2452640.5, (2003, 1, 1, 0.0)),
        )

    def test_historical_valid_date(self):
        self.assertEqual(
            legacy.date_conversion(2002, 1, 1, 0, b"g"),
            (True, 2452275.5, (2002, 1, 1, 0.0)),
        )

    def test_julian_calendar(self):
        self.assertEqual(
            legacy.date_conversion(2002, 1, 1, 0, b"j"),
            (True, 2452288.5, (2002, 1, 1, 0.0)),
        )

    def test_keywords(self):
        self.assertEqual(
            legacy.date_conversion(
                year=2002,
                month=13,
                day=1,
                hour=0,
                cal=b"g",
            ),
            (False, 2452640.5, (2003, 1, 1, 0.0)),
        )

    def test_rejects_calendar_bytes_with_invalid_length(self):
        with self.assertRaises(TypeError):
            legacy.date_conversion(2002, 1, 1, 0, b"")
        with self.assertRaises(TypeError):
            legacy.date_conversion(2002, 1, 1, 0, b"gg")

    def test_rejects_invalid_calendar(self):
        with self.assertRaisesRegex(
            ValueError,
            "swisseph.date_conversion: invalid calendar b'z', "
            "must be b'g' or b'j'",
        ):
            legacy.date_conversion(2020, 4, 23, 23.654, b"z")

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            legacy.date_conversion(2**31, 1, 1)

    def test_rejects_text_calendar(self):
        with self.assertRaises(TypeError):
            legacy.date_conversion(2020, 4, 23, 23.654, "g")

    def test_return_types(self):
        result = legacy.date_conversion(2002, 1, 1)

        self.assertIsInstance(result[0], bool)
        self.assertIsInstance(result[1], float)
        self.assertIsInstance(result[2], tuple)
        self.assertIsInstance(result[2][0], int)
        self.assertIsInstance(result[2][1], int)
        self.assertIsInstance(result[2][2], int)
        self.assertIsInstance(result[2][3], float)


if __name__ == "__main__":
    unittest.main()
