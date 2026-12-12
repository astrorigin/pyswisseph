# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import tempfile
import unittest
import warnings
from typing import get_type_hints
from unittest.mock import patch

from ephemeris_data import find_ephemeris_path
import swisseph
from swisseph import capi, constants, legacy
from swisseph.types import HeliacalPhenomena, HeliacalPhenomenaResult


class HeliacalPhenoTests(unittest.TestCase):
    def test_named_result(self):
        fn = swisseph.heliacal_pheno_ut
        self.assertIs(get_type_hints(fn)["return"], HeliacalPhenomenaResult)
        site = (8.55, 47.37, 400.0)
        flags = constants.SEFLG_MOSEPH | constants.SE_HELFLAG_NO_DETAILS
        result = fn(2451545.0, site, "venus", constants.SE_HELIACAL_RISING, flags=flags)
        raw = capi.swe_heliacal_pheno_ut(2451545.0, site, (0,) * 4, (0,) * 6,
                                         "venus", constants.SE_HELIACAL_RISING, flags)
        self.assertIs(type(result), HeliacalPhenomenaResult)
        expected = (raw[0], raw[1][:28], *raw[2:])
        self.assertIs(type(result.atmosphere), swisseph.types.AtmosphericConditions)
        self.assertIs(type(result.observer), swisseph.types.ObserverParameters)
        code, details, atmosphere, observer, message = result
        self.assertEqual((result.return_code, result.details, result.atmosphere,
                          result.observer, result.message), expected)
        self.assertEqual((code, details, atmosphere, observer, message), expected)
        self.assertEqual((len(details), len(atmosphere), len(observer)), (28, 4, 6))
        self.assertIs(type(details), HeliacalPhenomena)
        self.assertEqual(result[1], details)
        self.assertEqual(len(raw[1]), 50)
        self.assertEqual(raw[1][28:], (0.,) * 22)
        self.assertEqual(hash(result), hash(expected))
        restored = pickle.loads(pickle.dumps(result))
        self.assertIs(type(restored), HeliacalPhenomenaResult)
        self.assertIs(type(restored.details), HeliacalPhenomena)
        self.assertIs(type(restored.atmosphere), swisseph.types.AtmosphericConditions)
        self.assertIs(type(restored.observer), swisseph.types.ObserverParameters)
        self.assertEqual(restored, result)
        sentinel_details = tuple(capi.TJD_INVALID if i in (12, 13, 14, 15)
                                 else float(i) for i in range(50))
        with patch.object(capi, "swe_heliacal_pheno_ut",
                          return_value=(0, sentinel_details, (2.0,) * 4,
                                        (3.0,) * 6, "warning")):
            named = fn(2451545, site, "venus", 1)
            self.assertEqual((named.details, named.message), (sentinel_details[:28], "warning"))
            d = named.details
            self.assertEqual((
                d.object_true_altitude, d.object_apparent_altitude,
                d.object_geocentric_altitude, d.object_azimuth,
                d.sun_true_altitude, d.sun_azimuth, d.topocentric_arcus_visionis,
                d.geocentric_arcus_visionis, d.sun_minus_object_azimuth,
                d.arcus_separation, d.extinction_coefficient,
                d.minimum_topocentric_arcus_visionis, d.vr_first_julian_day,
                d.vr_optimum_julian_day, d.vr_last_julian_day,
                d.yallop_best_julian_day, d.lunar_crescent_width, d.yallop_q,
                d.yallop_category, d.altitude_parallax, d.object_magnitude,
                d.object_rise_set_julian_day, d.sun_rise_set_julian_day,
                d.rise_set_lag_days, d.visibility_duration_days,
                d.lunar_crescent_length, d.elongation, d.illuminated_percent,
            ), (*map(float, range(12)), *((capi.TJD_INVALID,) * 4),
                *map(float, range(16, 28))))

    def test_vr_estimates_pass_through_without_warning(self):
        invalid = capi.TJD_INVALID
        site = (121.34, 43.57, 100.)
        jd = 2452275.5
        # Synthetic native outputs protect the wrapper contract even if
        # libswe changes the estimates or their availability (SWE-013).
        for body, event, dates, duration in (
            ("Venus", capi.SE_HELIACAL_SETTING, (invalid, invalid, 1e-6), invalid),
            ("Venus", capi.SE_HELIACAL_RISING, (jd - 1e-6, jd, invalid), invalid),
            ("Moon", capi.SE_EVENING_FIRST, (jd + 0.5, invalid, jd), -0.5),
            ("Mars", capi.SE_EVENING_FIRST, (invalid,) * 3, 0.),
            ("Venus", capi.SE_HELIACAL_SETTING, (jd, jd + 0.125, jd + 0.25), 0.25),
        ):
            with self.subTest(body=body, dates=dates):
                slots = [0.] * 50
                slots[12:15] = dates
                slots[24] = duration
                raw = (0, tuple(slots), (1013., 15., 40., 0.), (36., 1., 0., 0., 0., 0.),
                       "native diagnostic")
                with patch.object(capi, "swe_heliacal_pheno_ut", return_value=raw), \
                        warnings.catch_warnings():
                    warnings.simplefilter("error")
                    result = swisseph.heliacal_pheno_ut(jd, site, body, event)
                    old = legacy.heliacal_pheno_ut(
                        jd, site, (0.,) * 4, (0.,) * 6, body, event, capi.SEFLG_SWIEPH)
                self.assertEqual(result, (0, raw[1][:28], *raw[2:]))
                self.assertEqual(old, raw[1])
                d = result.details
                self.assertEqual((d.vr_first_julian_day, d.vr_optimum_julian_day,
                                  d.vr_last_julian_day, d.visibility_duration_days),
                                 (*dates, duration))

    def test_keywords_and_capi_outputs(self):
        site = (8.55, 47.37, 400.0)
        flags = constants.SEFLG_MOSEPH | constants.SE_HELFLAG_NO_DETAILS
        result = swisseph.heliacal_pheno_ut(
            tjd_ut=2451545.0, geopos=site, objectname="venus",
            event_type=constants.SE_HELIACAL_RISING, flags=flags,
        )
        code, details, atmosphere, observer, message = capi.swe_heliacal_pheno_ut(
            2451545.0, site, (0,) * 4, (0,) * 6, "venus",
            constants.SE_HELIACAL_RISING, flags,
        )
        self.assertEqual(result, (code, details[:28], atmosphere, observer, message))

    def test_error_preserves_modified_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
import swisseph
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

site = (8.55, 47.37, 400.0)
args = (2451545.0, site, (0,) * 4, (0,) * 6, "zzunknown", 1, capi.SEFLG_MOSEPH)
code, details, atmosphere, observer, message = capi.swe_heliacal_pheno_ut(*args)
try:
    swisseph.heliacal_pheno_ut(2451545.0, site, "zzunknown", 1, flags=capi.SEFLG_MOSEPH)
except swisseph.SwissEphemerisError as error:
    check((error.return_code, error.xx, error.atmosphere, error.observer, error.serr) == (
        code, details, atmosphere, observer, message))
    check(atmosphere[0] > 0 and observer[0] == 36)
else:
    raise AssertionError("expected SwissEphemerisError")
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)

    def test_venus_mars_and_moon_native_slots(self):
        jd, site = 2452275.5, (121.34, 43.57, 100)
        flags = capi.SEFLG_MOSEPH
        for body, event in (("Venus", 1), ("Venus", 2), ("Mars", 3), ("Moon", 3)):
            with self.subTest(body=body, event=event):
                args = (jd, site, (0.,) * 4, (0.,) * 6, body, event, flags)
                raw = capi.swe_heliacal_pheno_ut(*args)
                self.assertEqual(raw[0], 0, raw[-1])
                result = swisseph.heliacal_pheno_ut(jd, site, body, event, flags=flags)
                self.assertEqual(result, (raw[0], raw[1][:28], *raw[2:]))
                self.assertEqual(legacy.heliacal_pheno_ut(*args), raw[1])
                d = result.details
                self.assertAlmostEqual(d.altitude_parallax,
                                       d.object_geocentric_altitude - d.object_true_altitude)
                self.assertAlmostEqual(d.topocentric_arcus_visionis,
                                       d.object_true_altitude - d.sun_true_altitude)
                self.assertAlmostEqual(d.sun_minus_object_azimuth,
                                       d.sun_azimuth - d.object_azimuth)
                self.assertAlmostEqual(d.rise_set_lag_days,
                                       d.object_rise_set_julian_day - d.sun_rise_set_julian_day)
                if body == "Moon":
                    self.assertGreater(d.lunar_crescent_width, 0.)
                    self.assertAlmostEqual(d.yallop_best_julian_day,
                                           (4 * d.object_rise_set_julian_day +
                                            5 * d.sun_rise_set_julian_day) / 9)
                else:
                    self.assertEqual((d.lunar_crescent_width, d.lunar_crescent_length),
                                     (0., 0.))
                    self.assertEqual(d.yallop_best_julian_day, capi.TJD_INVALID)
                if body == "Mars":
                    self.assertEqual(d[12:15], (capi.TJD_INVALID,) * 3)
                    self.assertEqual(d.visibility_duration_days, 0.)

    def test_no_details_keeps_vr_estimates(self):
        args = (2452330.5, (121.34, 43.57, 100.), "Venus", capi.SE_HELIACAL_SETTING)
        flags = capi.SEFLG_MOSEPH
        self.addCleanup(capi.swe_close)
        capi.swe_close()
        full = swisseph.heliacal_pheno_ut(*args, flags=flags)
        self.assertEqual((full.return_code, full.message), (0, ""))
        first, best, last = full.details[12:15]
        self.assertLess(first, best)
        self.assertLess(best, last)
        self.assertEqual(full.details.visibility_duration_days, last - first)
        capi.swe_close()
        flagged = swisseph.heliacal_pheno_ut(*args, flags=flags | capi.SE_HELFLAG_NO_DETAILS)
        self.assertEqual(flagged, full)

    def test_fixed_star_results(self):
        path = find_ephemeris_path("sefstars.txt")
        if path is None:
            self.skipTest("Swiss Ephemeris fixed-star catalogue unavailable")
        script = """
import swisseph
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

capi.swe_set_ephe_path(None)
jd, site = 2452275.5, (121.34, 43.57, 100)
flags = capi.SEFLG_MOSEPH
atmo, observer = (0.,) * 4, (0.,) * 6
raw = capi.swe_heliacal_pheno_ut(jd, site, atmo, observer, "Sirius", 4, flags)
result = swisseph.heliacal_pheno_ut(jd, site, "Sirius", 4, flags=flags)
check(result == (0, raw[1][:28], *raw[2:]))
check(result.details.elongation == result.details.arcus_separation)
check(result.details.illuminated_percent == 100.)
flags |= capi.SE_HELFLAG_NO_DETAILS
raw = capi.swe_heliacal_ut(jd, site, atmo, observer, "Sirius", 1, flags)
result = swisseph.heliacal_ut(jd, site, "Sirius", 1, flags=flags)
check(result == (0, raw[1][:3], *raw[2:]))
check(result.julian_days.primary_julian_day > jd)
raw = capi.swe_vis_limit_mag(jd + .5, site, atmo, observer, "Sirius", flags)
result = swisseph.vis_limit_mag(jd + .5, site, "Sirius", flags=flags)
check(result == (raw[0], raw[1][:8], *raw[2:]))
check(result.return_code == 0 and -2. < result.details.object_magnitude < -1.)
"""
        subprocess.run([sys.executable, "-c", script],
                       env=dict(os.environ, SE_EPHE_PATH=str(path)), check=True,
                       timeout=15)

    def test_bad_arguments(self):
        for value in (float("nan"), float("inf"), 10 ** 1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.subTest(value=str(value)[:20]), self.assertRaises(error):
                swisseph.heliacal_pheno_ut(value, (0, 0, 0), "venus", 1)
        with self.assertRaises(TypeError):
            swisseph.heliacal_pheno_ut("2451545", (0, 0, 0), "venus", 1)
        with self.assertRaises(TypeError):
            swisseph.heliacal_pheno_ut(2451545, (0, 0), "venus", 1)
        with self.assertRaises(UnicodeEncodeError):
            swisseph.heliacal_pheno_ut(2451545, (0, 0, 0), "Vénus", 1)
