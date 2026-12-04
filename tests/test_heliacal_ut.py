# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, constants


class HeliacalUtTests(unittest.TestCase):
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
        self.assertEqual(result, (code, dates, atmosphere, observer, message))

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

    def test_negative_two_is_preserved(self):
        result = (-2, (1.0,) * 50, (2.0,) * 4, (3.0,) * 6, "no event")
        with patch.object(capi, "swe_heliacal_ut", return_value=result):
            self.assertEqual(swisseph.heliacal_ut(2451545.0, (0, 0, 0), "venus", 1),
                             result)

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
