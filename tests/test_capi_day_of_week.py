# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiDayOfWeekTests(unittest.TestCase):

    def test_accepts_integer_input(self):
        self.assertEqual(capi.swe_day_of_week(0), 0)

    def test_historical_dates(self):
        self.assertEqual(capi.swe_day_of_week(2452275.5), 1)
        self.assertEqual(capi.swe_day_of_week(2459444.0), 1)

    def test_midnight_boundary(self):
        self.assertEqual(capi.swe_day_of_week(2452275.499999), 0)
        self.assertEqual(capi.swe_day_of_week(2452275.5), 1)

    def test_rejects_integer_too_large_for_double(self):
        with self.assertRaises(OverflowError):
            capi.swe_day_of_week(2**1024)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_day_of_week(jd=2452275.5)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_day_of_week("2452275.5")

    def test_returns_integer(self):
        self.assertIsInstance(capi.swe_day_of_week(2452275.5), int)

    def test_seven_consecutive_days(self):
        self.assertEqual(
            [capi.swe_day_of_week(2452274.5 + offset) for offset in range(7)],
            [0, 1, 2, 3, 4, 5, 6],
        )


if __name__ == "__main__":
    unittest.main()
