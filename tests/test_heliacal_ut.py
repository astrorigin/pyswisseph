# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import unittest
from typing import get_type_hints
from unittest.mock import patch

import swisseph
from swisseph import capi, constants, legacy
from swisseph.types import HeliacalVisibilityTimes, HeliacalSearchResult


class HeliacalUtTests(unittest.TestCase):
    def test_named_result(self):
        self.assertIs(get_type_hints(swisseph.heliacal_ut)["return"], HeliacalSearchResult)
        site = (121.34, 43.57, 100)
        flags = constants.SEFLG_MOSEPH | constants.SE_HELFLAG_OPTICAL_PARAMS
        result = swisseph.heliacal_ut(2452275.5, site, "Venus",
                                     constants.SE_HELIACAL_RISING, flags=flags)
        raw = capi.swe_heliacal_ut(2452275.5, site, (0,) * 4, (0,) * 6,
                                    "Venus", constants.SE_HELIACAL_RISING, flags)
        self.assertIs(type(result), HeliacalSearchResult)
        expected = (raw[0], raw[1][:3], *raw[2:])
        self.assertIs(type(result.atmosphere), swisseph.types.AtmosphericConditions)
        self.assertIs(type(result.observer), swisseph.types.ObserverParameters)
        code, dates, atmosphere, observer, message = result
        self.assertEqual((result.return_code, result.julian_days, result.atmosphere,
                          result.observer, result.message), expected)
        self.assertEqual((code, dates, atmosphere, observer, message), expected)
        self.assertEqual((len(dates), len(atmosphere), len(observer)), (3, 4, 6))
        self.assertIs(type(dates), HeliacalVisibilityTimes)
        self.assertEqual(result[1], dates)
        self.assertEqual(len(raw[1]), 50)
        self.assertEqual(raw[1][3:], (0.,) * 47)
        self.assertEqual(hash(result), hash(expected))
        restored = pickle.loads(pickle.dumps(result))
        self.assertIs(type(restored), HeliacalSearchResult)
        self.assertIs(type(restored.julian_days), HeliacalVisibilityTimes)
        self.assertIs(type(restored.atmosphere), swisseph.types.AtmosphericConditions)
        self.assertIs(type(restored.observer), swisseph.types.ObserverParameters)
        self.assertEqual(restored, result)
        with patch.object(capi, "swe_heliacal_ut",
                          return_value=(0, (1.0,) * 50, (2.0,) * 4,
                                        (3.0,) * 6, "warning")):
            self.assertEqual(swisseph.heliacal_ut(2451545, (0, 0, 0), "venus", 1).message,
                             "warning")

    def test_keywords_and_capi_outputs(self):
        site = (121.34, 43.57, 100)
        flags = constants.SEFLG_MOSEPH | constants.SE_HELFLAG_OPTICAL_PARAMS
        result = swisseph.heliacal_ut(
            tjd_start=2452275.5, geopos=site, objectname="Venus",
            event_type=constants.SE_HELIACAL_RISING, flags=flags,
        )
        code, dates, atmosphere, observer, message = capi.swe_heliacal_ut(
            2452275.5, site, (0,) * 4, (0,) * 6, "Venus",
            constants.SE_HELIACAL_RISING, flags,
        )
        self.assertEqual(result, (code, dates[:3], atmosphere, observer, message))

    def test_error_preserves_outputs(self):
        args = (2452275.5, (121.34, 43.57, 100), (0,) * 4, (0,) * 6,
                "moon", 1, constants.SEFLG_MOSEPH)
        code, dates, atmosphere, observer, message = capi.swe_heliacal_ut(*args)
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.heliacal_ut(args[0], args[1], args[4], args[5], flags=args[6])
        error = raised.exception
        self.assertEqual(
            (error.return_code, error.xx, error.atmosphere, error.observer, error.serr),
            (code, dates, atmosphere, observer, message),
        )
        self.assertGreater(error.atmosphere[0], 0)
        restored = pickle.loads(pickle.dumps(error))
        self.assertIsInstance(restored, swisseph.SwissEphemerisError)
        self.assertEqual(str(restored), str(error))
        self.assertEqual(restored.__dict__, error.__dict__)

    def test_event_types_and_search_methods(self):
        jd, site = 2452275.5, (121.34, 43.57, 100)
        cases = (
            ("Venus", 1, 0), ("Venus", 2, 0), ("Venus", 3, 0),
            ("Venus", 4, 0), ("Venus", 1, capi.SE_HELFLAG_NO_DETAILS),
            ("Venus", 1, capi.SE_HELFLAG_AVKIND_MIN7),
            ("Moon", 3, 0), ("Moon", 4, 0),
            ("Moon", 3, capi.SE_HELFLAG_NO_DETAILS),
            ("Moon", 4, capi.SE_HELFLAG_NO_DETAILS),
            ("Moon", 4, capi.SE_HELFLAG_AVKIND_VR | capi.SE_HELFLAG_NO_DETAILS),
            ("Moon", 4, capi.SE_HELFLAG_AVKIND_VR),
        )
        for body, event, method in cases:
            with self.subTest(body=body, event=event, method=method):
                flags = capi.SEFLG_MOSEPH | method
                args = (jd, site, (0.,) * 4, (0.,) * 6, body, event, flags)
                raw = capi.swe_heliacal_ut(*args)
                self.assertEqual(raw[0], 0, raw[-1])
                result = swisseph.heliacal_ut(jd, site, body, event, flags=flags)
                self.assertEqual(result, (raw[0], raw[1][:3], *raw[2:]))
                self.assertEqual(legacy.heliacal_ut(*args), raw[1][:3])
                dates = result.julian_days
                self.assertGreater(dates.primary_julian_day, jd)
                if method & capi.SE_HELFLAG_AVKIND or (
                    body == "Venus" and method == capi.SE_HELFLAG_NO_DETAILS
                ):
                    self.assertEqual((dates.optimum_julian_day, dates.end_julian_day),
                                     (0., 0.))
                elif body == "Venus":
                    self.assertLessEqual(dates.primary_julian_day, dates.optimum_julian_day)
                    self.assertLessEqual(dates.optimum_julian_day, dates.end_julian_day)

    def test_no_details_preserves_lunar_dates_and_flag(self):
        # SWE-015: accept both the current lunar window and a backend
        # returning a single estimate. Do not derive either from the other.
        jd, site = 2452275.5, (121.34, 43.57, 100.)
        flags = capi.SEFLG_SWIEPH | capi.SE_HELFLAG_NO_DETAILS
        args = (jd, site, (0.,) * 4, (0.,) * 6, "Moon", capi.SE_EVENING_FIRST, flags)
        for dates in ((jd + 1, jd + 1.1, jd + 1.2), (jd + 1.05, 0., 0.)):
            with self.subTest(dates=dates):
                raw = (0, dates + (0.,) * 47, (1.,) * 4, (2.,) * 6, "warning")
                with patch.object(capi, "swe_heliacal_ut", return_value=raw) as call:
                    result = swisseph.heliacal_ut(
                        jd, site, "Moon", capi.SE_EVENING_FIRST, flags=flags)
                    call.assert_called_once_with(*args)
                    self.assertEqual(result, (0, dates, *raw[2:]))
                    call.reset_mock()
                    self.assertEqual(legacy.heliacal_ut(*args), dates)
                    call.assert_called_once_with(*args)

    def test_negative_two_is_preserved(self):
        result = (-2, (2451545., capi.TJD_INVALID, 0.) + (0.,) * 47, (2.0,) * 4, (3.0,) * 6, "no event")
        with patch.object(capi, "swe_heliacal_ut", return_value=result):
            named = swisseph.heliacal_ut(2451545.0, (0, 0, 0), "venus", 1)
            expected = (-2, result[1][:3], *result[2:])
            self.assertEqual(named, expected)
            self.assertIs(type(named), HeliacalSearchResult)
            self.assertEqual((named.return_code, named.julian_days, named.atmosphere,
                              named.observer, named.message), expected)
            d = named.julian_days
            self.assertEqual((d.primary_julian_day, d.optimum_julian_day,
                              d.end_julian_day), (2451545., capi.TJD_INVALID, 0.))

    def test_bad_arguments(self):
        for value in (float("nan"), float("inf"), 10 ** 1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.subTest(value=str(value)[:20]), self.assertRaises(error):
                swisseph.heliacal_ut(value, (0, 0, 0), "venus", 1)
        with self.assertRaises(TypeError):
            swisseph.heliacal_ut("2451545", (0, 0, 0), "venus", 1)
        with self.assertRaises(TypeError):
            swisseph.heliacal_ut(2451545, (0, 0), "venus", 1)
        with self.assertRaises(UnicodeEncodeError):
            swisseph.heliacal_ut(2451545, (0, 0, 0), "Vénus", 1)
