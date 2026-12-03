# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiRevjulTests(unittest.TestCase):

    def test_arbitrary_flag_selects_julian_calendar(self):
        self.assertEqual(
            capi.swe_revjul(2452288.5, 2),
            capi.swe_revjul(2452288.5, capi.SE_JUL_CAL),
        )

    def test_astronomical_year_numbering(self):
        self.assertEqual(
            capi.swe_revjul(1721057.5, capi.SE_JUL_CAL),
            (0, 1, 1, 0.0),
        )

    def test_gregorian_date(self):
        self.assertEqual(
            capi.swe_revjul(2452275.5, capi.SE_GREG_CAL),
            (2002, 1, 1, 0.0),
        )

    def test_julian_date(self):
        self.assertEqual(
            capi.swe_revjul(2452288.5, capi.SE_JUL_CAL),
            (2002, 1, 1, 0.0),
        )

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_revjul(jd=2452275.5, gregflag=capi.SE_GREG_CAL)

    def test_rejects_missing_argument(self):
        with self.assertRaises(TypeError):
            capi.swe_revjul(2452275.5)

    def test_rejects_out_of_range_flag(self):
        with self.assertRaises(OverflowError):
            capi.swe_revjul(2452275.5, 2**31)

    def test_return_types(self):
        result = capi.swe_revjul(2452275.5, capi.SE_GREG_CAL)

        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 4)
        self.assertIsInstance(result[0], int)
        self.assertIsInstance(result[1], int)
        self.assertIsInstance(result[2], int)
        self.assertIsInstance(result[3], float)


if __name__ == "__main__":
    unittest.main()
