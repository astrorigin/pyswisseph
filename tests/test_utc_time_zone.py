# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
from typing import get_type_hints
import unittest

import swisseph
from swisseph import capi, legacy
from swisseph.types import CivilDateTime


class UtcTimeZoneTests(unittest.TestCase):
    def test_named_result(self):
        self.assertIs(get_type_hints(swisseph.utc_time_zone)["return"], CivilDateTime)
        for offset in (5.75, 1 / 7200):
            with self.subTest(offset=offset):
                result = swisseph.utc_time_zone(2024, 1, 1, 0, 1, 0.25, offset)
                self.assertIs(type(result), CivilDateTime)
                self.assertIsInstance(result, tuple)
                year, month, day, hour, minute, second = result
                self.assertEqual((result.year, result.month, result.day, result.hour,
                                  result.minute, result.second),
                                 (year, month, day, hour, minute, second))
                self.assertEqual(result[0], year)
                self.assertEqual(hash(result), hash(tuple(result)))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), CivilDateTime)
                self.assertEqual(restored, result)

    def assertDateTimeAlmostEqual(self, actual, expected):
        self.assertEqual(actual[:5], expected[:5])
        self.assertAlmostEqual(actual[5], expected[5], places=7)
        self.assertTrue(all(isinstance(value, int) for value in actual[:5]))
        self.assertIsInstance(actual[5], float)

    def test_layers_and_rollovers(self):
        cases = (
            ((2000, 1, 1, 0, 0, 0, 7), (1999, 12, 31, 17, 0, 0)),
            ((2024, 3, 1, 0, 15, 0.25, 5.5), (2024, 2, 29, 18, 45, 0.25)),
            ((2023, 12, 31, 22, 30, 30.5, -5.75), (2024, 1, 1, 4, 15, 30.5)),
            ((0, 1, 1, 0, 0, 0, 1), (-1, 12, 31, 23, 0, 0)),
            ((2020, 2, 29, 12, 30, 0, 24), (2020, 2, 28, 12, 30, 0)),
            ((2020, 2, 29, 12, 30, 0, -24), (2020, 3, 1, 12, 30, 0)),
        )
        for args, expected in cases:
            with self.subTest(args=args):
                raw = capi.swe_utc_time_zone(*args)
                self.assertDateTimeAlmostEqual(raw, expected)
                self.assertEqual(swisseph.utc_time_zone(*args), expected)
                self.assertEqual(legacy.utc_time_zone(*args), raw)
                self.assertDateTimeAlmostEqual(swisseph.utc_time_zone(*raw, -args[-1]), args[:6])

    def test_keywords_and_leap_second(self):
        raw = capi.swe_utc_time_zone(2017, 1, 1, 0, 59, 60.5, 1)
        self.assertDateTimeAlmostEqual(raw, (2016, 12, 31, 23, 59, 60.5))
        self.assertEqual(swisseph.utc_time_zone(year=2017, month=1, day=1, hour=0,
                                                minute=59, second=60.5, offset=1),
                         (2016, 12, 31, 23, 59, 60.5))
        self.assertEqual(legacy.utc_time_zone(year=2017, month=1, day=1, hour=0,
                                             minutes=59, seconds=60.5, offset=1), raw)
        with self.assertRaises(TypeError):
            capi.swe_utc_time_zone(iyear=2017, imonth=1, iday=1, ihour=0,
                                   imin=59, dsec=60.5, d_timezone=1)
        with self.assertRaises(TypeError):
            legacy.utc_time_zone(year=2017, month=1, day=1, hour=0,
                                 minute=59, second=60.5, offset=1)

    def test_exact_minute_offsets_and_fractional_minute_fallback(self):
        self.assertEqual(swisseph.utc_time_zone(2024, 1, 1, 1, 1, 0, 0),
                         (2024, 1, 1, 1, 1, 0.0))
        second = 59.99999999999999
        self.assertEqual(swisseph.utc_time_zone(2024, 1, 1, 0, 1, second, 5.75),
                         (2023, 12, 31, 18, 16, second))
        args = (2024, 1, 1, 1, 1, 0.25, 1 / 7200)
        result = swisseph.utc_time_zone(*args)
        self.assertEqual(result, capi.swe_utc_time_zone(*args))
        self.assertDateTimeAlmostEqual(result, (2024, 1, 1, 1, 0, 59.75))

    def test_calendar_bounds_and_leap_years(self):
        for year in (-1000000, 0, 2000, 1000000):
            with self.subTest(year=year):
                self.assertEqual(swisseph.utc_time_zone(year, 2, 29, 12, 0, 0, 0)[:3],
                                 (year, 2, 29))
        invalid = (
            (1000001, 1, 1, 0, 0, 0, 0), (-1000001, 1, 1, 0, 0, 0, 0),
            (2000, 0, 1, 0, 0, 0, 0), (2000, 13, 1, 0, 0, 0, 0),
            (1900, 2, 29, 0, 0, 0, 0), (2024, 4, 31, 0, 0, 0, 0),
            (2024, 1, 0, 0, 0, 0, 0), (2024, 1, 1, 24, 0, 0, 0),
            (2024, 1, 1, 0, 60, 0, 0), (2024, 1, 1, 0, 0, 61, 0),
            (2024, 1, 1, 0, 0, -1, 0), (2024, 1, 1, 0, 0, 0, 24.1),
            (2024, 1, 1, 0, 0, 0, -24.1),
        )
        for args in invalid:
            with self.subTest(args=args), self.assertRaises(ValueError):
                swisseph.utc_time_zone(*args)
        for index in (5, 6):
            for value in (float('nan'), float('inf'), 10**1000):
                error = OverflowError if value == 10**1000 else ValueError
                args = [2000, 1, 1, 0, 0, 0, 0]
                args[index] = value
                with self.assertRaises(error):
                    swisseph.utc_time_zone(*args)
        with self.assertRaises(TypeError):
            swisseph.utc_time_zone(2000, 1, 1, 0, 0, '0', 0)
        with self.assertRaises(TypeError):
            swisseph.utc_time_zone(2000, 1.0, 1, 0, 0, 0, 0)
        with self.assertRaises(OverflowError):
            swisseph.utc_time_zone(2**31, 1, 1, 0, 0, 0, 0)
