# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import unittest
from unittest.mock import patch

from ephemeris_data import find_ephemeris_path
import swisseph
from swisseph import capi, types


GLOBAL_SOLAR = (
    (0, "maximum_julian_day"), (1, "ra_conjunction_julian_day"),
    (2, "eclipse_begin_julian_day"), (3, "eclipse_end_julian_day"),
    (4, "core_shadow_begin_julian_day"), (5, "core_shadow_end_julian_day"),
    (6, "central_line_begin_julian_day"), (7, "central_line_end_julian_day"),
)
GLOBAL_OCCULT = (
    (0, "maximum_or_retry_julian_day"), (1, "ra_conjunction_julian_day"),
    (2, "occultation_begin_julian_day"), (3, "occultation_end_julian_day"),
    *GLOBAL_SOLAR[4:],
)
CONTACTS = (
    (1, "first_contact_julian_day"), (2, "second_contact_julian_day"),
    (3, "third_contact_julian_day"), (4, "fourth_contact_julian_day"),
)
LOCAL_SOLAR = (
    (0, "maximum_julian_day"), *CONTACTS,
    (5, "sunrise_julian_day"), (6, "sunset_julian_day"),
)
LOCAL_OCCULT = (
    (0, "maximum_or_retry_julian_day"), *CONTACTS,
    (5, "object_rise_julian_day"), (6, "object_set_julian_day"),
)
LUNAR_TIMES = (
    (0, "maximum_julian_day"), (1, "reserved_1"),
    (2, "partial_begin_julian_day"),
    (3, "partial_end_julian_day"), (4, "totality_begin_julian_day"),
    (5, "totality_end_julian_day"), (6, "penumbral_begin_julian_day"),
    (7, "penumbral_end_julian_day"),
)
LOCAL_LUNAR = (*LUNAR_TIMES, (8, "moonrise_julian_day"), (9, "moonset_julian_day"))
SOLAR_ATTRIBUTES = (
    (0, "diameter_magnitude"), (1, "moon_to_sun_diameter_ratio"),
    (2, "obscuration"), (3, "core_shadow_diameter_km"), (4, "sun_azimuth"),
    (5, "sun_true_altitude"), (6, "sun_apparent_altitude"),
    (7, "moon_sun_separation"), (8, "nasa_magnitude"), (9, "saros_series"),
    (10, "saros_member"),
)
OCCULT_ATTRIBUTES = (
    (0, "diameter_magnitude"), (1, "moon_to_object_diameter_ratio"),
    (2, "obscuration"), (3, "core_shadow_diameter_km"), (4, "object_azimuth"),
    (5, "object_true_altitude"), (6, "object_apparent_altitude"),
    (7, "moon_object_separation"), *SOLAR_ATTRIBUTES[8:],
)
LUNAR_ATTRIBUTES = (
    (0, "umbral_magnitude"), (1, "penumbral_magnitude"),
    (2, "reserved_2"), (3, "reserved_3"), (4, "moon_azimuth"),
    (5, "moon_true_altitude"), (6, "moon_apparent_altitude"),
    (7, "distance_from_opposition"), (8, "eclipse_magnitude"),
    (9, "saros_series"), (10, "saros_member"),
)
LOCATION = ((0, "longitude"), (1, "latitude"))


class EclipseDetailTypesTests(unittest.TestCase):
    def test_independent_native_index_maps(self):
        dates = tuple(map(float, range(10)))
        geo = tuple(map(float, range(10, 20)))
        attr = (*map(float, range(20, 29)), -99999999., -99999999.,
                *map(float, range(31, 40)))
        jd, site, sun = 2460400., (-96.8, 32.8, 130), capi.SE_SUN
        message = "native diagnostic"
        solar = ("attributes", types.SolarEclipseAttributes, SOLAR_ATTRIBUTES, attr)
        lunar = ("attributes", types.LunarEclipseAttributes, LUNAR_ATTRIBUTES, attr)
        occult = ("attributes", types.OccultationAttributes, OCCULT_ATTRIBUTES, attr)
        position = ("geopos", types.ShadowLocation, LOCATION, geo)
        cases = (
            ("sol_eclipse_where", (jd,), (0, geo, attr, message), (position, solar)),
            ("sol_eclipse_how", (jd, site), (0, attr, message), (solar,)),
            ("sol_eclipse_when_glob", (jd,), (5, dates, message),
             (("julian_days", types.GlobalSolarEclipseTimes, GLOBAL_SOLAR, dates),)),
            ("sol_eclipse_when_loc", (jd, site), (5, dates, attr, message),
             (("julian_days", types.LocalSolarEclipseTimes, LOCAL_SOLAR, dates), solar)),
            ("lun_eclipse_how", (jd,), (0, attr, message), (lunar,)),
            ("lun_eclipse_when", (jd,), (4, dates, message),
             (("julian_days", types.LunarEclipseTimes, LUNAR_TIMES, dates),)),
            ("lun_eclipse_when_loc", (jd, site), (4, dates, attr, message),
             (("julian_days", types.LocalLunarEclipseTimes, LOCAL_LUNAR, dates), lunar)),
            ("lun_occult_where", (jd, "Spica"), (0, "Spica,alVir", geo, attr, message),
             (position, occult)),
            ("lun_occult_when_glob", (jd, sun), (0, "", dates, message),
             (("julian_days", types.GlobalOccultationTimes, GLOBAL_OCCULT, dates),)),
            ("lun_occult_when_loc", (jd, sun, site), (0, "", dates, attr, message),
             (("julian_days", types.LocalOccultationTimes, LOCAL_OCCULT, dates), occult)),
        )
        for name, args, raw, parts in cases:
            with self.subTest(function=name):
                with patch.object(capi, "swe_" + name, return_value=raw):
                    result = getattr(swisseph, name)(*args)
                restored = pickle.loads(pickle.dumps(result))
                self.assertEqual(len(result), len(raw))
                self.assertEqual(result.return_flags, raw[0])
                self.assertEqual(result.message, message)
                self.assertEqual(restored, result)
                for field, cls, mapping, native in parts:
                    value = getattr(result, field)
                    expected = tuple(native[index] for index, _ in mapping)
                    self.assertIs(type(value), cls)
                    self.assertIs(type(getattr(restored, field)), cls)
                    self.assertEqual(len(value), len(mapping))
                    self.assertEqual(value, expected)
                    self.assertEqual(hash(value), hash(expected))
                    self.assertEqual(value[0], expected[0])
                    self.assertEqual(tuple(getattr(value, key) for _, key in mapping), expected)

    def test_marginal_global_event_preserves_native_placeholder_dates(self):
        maximum = 2451580.
        flags = capi.SE_ECL_PARTIAL | capi.SE_ECL_NONCENTRAL
        dates = (maximum, 0., 0., 0., maximum, maximum, 0., 0., 0., 0.)
        for fn, args, native, cls in (
            (swisseph.sol_eclipse_when_glob, (), (flags, dates, ""),
             types.GlobalSolarEclipseTimes),
            (swisseph.lun_occult_when_glob, (capi.SE_SUN,), (flags, "", dates, ""),
             types.GlobalOccultationTimes),
        ):
            with self.subTest(function=fn.__name__):
                with patch.object(capi, "swe_" + fn.__name__, return_value=native):
                    result = fn(2451545., *args)
                self.assertEqual(result.return_flags, flags)
                self.assertIs(type(result.julian_days), cls)
                self.assertEqual(result.julian_days, dates[:8])
                self.assertEqual(result.julian_days.core_shadow_begin_julian_day,
                                 maximum)
                self.assertEqual(result.julian_days.core_shadow_end_julian_day,
                                 maximum)

    def test_zero_flag_location_preserves_native_obscuration(self):
        geo = (20., -10., *(0.,) * 8)
        attrs = (-2., 0.5, 1., *(0.,) * 17)
        message = "no event"
        for fn, args, native in (
            (swisseph.sol_eclipse_where, (), (0, geo, attrs, message)),
            (swisseph.lun_occult_where, (capi.SE_MARS,),
             (0, "", geo, attrs, message)),
        ):
            with self.subTest(function=fn.__name__):
                with patch.object(capi, "swe_" + fn.__name__, return_value=native):
                    result = fn(2451545., *args)
                self.assertEqual(result.return_flags, 0)
                self.assertEqual(result.attributes.obscuration, 1.)
                self.assertEqual(result.geopos, (20., -10.))
                self.assertEqual(result.message, message)

    def test_solar_and_lunar_reference_events(self):
        flags = capi.SEFLG_MOSEPH
        for start, kind, centrality, jd in (
            (2460400, capi.SE_ECL_TOTAL, capi.SE_ECL_CENTRAL, 2460409.262),
            (2460200, capi.SE_ECL_ANNULAR, capi.SE_ECL_CENTRAL, 2460232.250),
            (2451545, capi.SE_ECL_PARTIAL, capi.SE_ECL_NONCENTRAL, 2451580.034),
        ):
            with self.subTest(solar=kind):
                event = swisseph.sol_eclipse_when_glob(start, flags=flags, eclipse_type=kind)
                self.assertTrue(event.return_flags & kind)
                self.assertTrue(event.return_flags & centrality)
                t = event.julian_days
                self.assertAlmostEqual(t.maximum_julian_day, jd, delta=.01)
                self.assertLess(t.eclipse_begin_julian_day, t.maximum_julian_day)
                self.assertLess(t.maximum_julian_day, t.eclipse_end_julian_day)
                if kind == capi.SE_ECL_PARTIAL:
                    self.assertEqual(t.central_line_begin_julian_day, 0.)
                else:
                    self.assertLess(t.central_line_begin_julian_day, t.maximum_julian_day)
                    self.assertLess(t.maximum_julian_day, t.central_line_end_julian_day)
                where = swisseph.sol_eclipse_where(t.maximum_julian_day, flags=flags)
                raw = capi.swe_sol_eclipse_where(t.maximum_julian_day, flags)
                self.assertEqual(where.attributes.obscuration, raw[2][2])
                self.assertEqual(where.attributes.saros_series, raw[2][9])
                if kind == capi.SE_ECL_TOTAL:
                    equatorial = flags | capi.SEFLG_EQUATORIAL
                    _, sun, _ = capi.swe_calc_ut(
                        t.ra_conjunction_julian_day, capi.SE_SUN, equatorial
                    )
                    _, moon, _ = capi.swe_calc_ut(
                        t.ra_conjunction_julian_day, capi.SE_MOON, equatorial
                    )
                    self.assertAlmostEqual((sun[0] - moon[0] + 180) % 360 - 180,
                                           0., delta=0.01)
        for kind, jd in ((capi.SE_ECL_TOTAL, 2459891.958),
                         (capi.SE_ECL_PARTIAL, 2460246.343),
                         (capi.SE_ECL_PENUMBRAL, 2460070.224)):
            with self.subTest(lunar=kind):
                event = swisseph.lun_eclipse_when(2459800, flags=flags, eclipse_type=kind)
                self.assertEqual(event.return_flags, kind)
                t = event.julian_days
                self.assertAlmostEqual(t.maximum_julian_day, jd, delta=.01)
                self.assertLess(t.penumbral_begin_julian_day, t.maximum_julian_day)
                self.assertLess(t.maximum_julian_day, t.penumbral_end_julian_day)
                if kind == capi.SE_ECL_PENUMBRAL:
                    self.assertEqual(t.partial_begin_julian_day, 0.)

    def test_fixed_star_contact_pairs(self):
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
flags = capi.SEFLG_MOSEPH
event = swisseph.lun_occult_when_glob(2460500, "Spica", flags=flags, one_try=True)
# Occultation of Spica, 2024-07: regression pin, Moshier, libswe 2.10.04.
check(event.return_flags == capi.SE_ECL_CENTRAL | capi.SE_ECL_TOTAL, event)
check(abs(event.julian_days.maximum_or_retry_julian_day - 2460505.639) < .01)
site = (-106.875, 44.289, 0)
local = swisseph.lun_occult_when_loc(2460505, "Spica", site, flags=flags, one_try=True)
check(local.return_flags & capi.SE_ECL_VISIBLE, local)
check(local.star_name == "Spica,alVir", local)
t = local.julian_days
check(t.first_contact_julian_day == t.second_contact_julian_day)
check(t.third_contact_julian_day == t.fourth_contact_julian_day)
check(t.first_contact_julian_day < t.maximum_or_retry_julian_day < t.fourth_contact_julian_day)
check(local.attributes.nasa_magnitude == 0)
"""
        subprocess.run([sys.executable, "-c", script],
                       env=dict(os.environ, SE_EPHE_PATH=str(path)), check=True,
                       timeout=15)
