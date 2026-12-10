# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import pickle
import subprocess
import sys
import unittest
from unittest.mock import patch
from typing import get_type_hints

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy, types
from swisseph.types import HeliacalAngleResult


class HeliacalAngleTests(unittest.TestCase):
    jd = 2452275.5
    site = (121.34, 43.57, 100)
    scalars = (-3.9, 130.0, 127.0, 291.0, 9.0)

    def test_named_result(self):
        fn = swisseph.heliacal_angle
        self.assertIs(get_type_hints(fn)["return"], HeliacalAngleResult)
        result = fn(self.jd, self.site, *self.scalars, flags=capi.SEFLG_MOSEPH)
        raw = capi.swe_heliacal_angle(self.jd, self.site, (0,) * 4, (0,) * 6,
                                      capi.SEFLG_MOSEPH, *self.scalars)
        self.assertIs(type(result), HeliacalAngleResult)
        self.assertIs(type(result.atmosphere), swisseph.types.AtmosphericConditions)
        self.assertIs(type(result.observer), swisseph.types.ObserverParameters)
        code, angles, atmosphere, observer, message = result
        self.assertEqual((result.return_code, result.angles, result.atmosphere,
                          result.observer, result.message), raw)
        self.assertEqual((code, angles, atmosphere, observer, message), raw)
        self.assertEqual((len(angles), len(atmosphere), len(observer)), (3, 4, 6))
        self.assertEqual(result[1], angles)
        self.assertEqual(hash(result), hash(raw))
        restored = pickle.loads(pickle.dumps(result))
        self.assertIs(type(restored), HeliacalAngleResult)
        self.assertIs(type(restored.atmosphere), swisseph.types.AtmosphericConditions)
        self.assertIs(type(restored.observer), swisseph.types.ObserverParameters)
        self.assertEqual(restored, result)
        raw = (0, (99.0, 99.0, 99.0), (2.0,) * 4, (3.0,) * 6, "warning")
        with patch.object(capi, "swe_heliacal_angle", return_value=raw):
            result = fn(self.jd, self.site, *self.scalars)
            self.assertEqual((result.angles, result.message), (raw[1], "warning"))

    def test_native_field_order_and_serialization(self):
        raw = (0, (15.0, 30.0, -15.0), (950.0, 12.0, 45.0, 20.0),
               (42.0, 0.9, 0.0, 7.0, 50.0, 0.8), "warning")
        with patch.object(capi, "swe_heliacal_angle", return_value=raw):
            result = swisseph.heliacal_angle(self.jd, self.site, *self.scalars)
        angles = result.angles
        conditions = result.atmosphere
        observer = result.observer
        self.assertIs(type(angles), types.HeliacalAngles)
        self.assertEqual((angles.object_altitude, angles.arcus_visionis,
                          angles.sun_altitude), raw[1])
        self.assertEqual((conditions.pressure, conditions.temperature,
                          conditions.relative_humidity, conditions.visibility),
                         raw[2])
        self.assertEqual((observer.age, observer.visual_acuity, observer.binocular,
                          observer.magnification, observer.aperture,
                          observer.transmission), raw[3])
        for nested, expected in zip(result[1:4], raw[1:4]):
            self.assertEqual(nested, expected)
            self.assertEqual(nested[0], expected[0])
            self.assertEqual(hash(nested), hash(expected))
            restored = pickle.loads(pickle.dumps(nested))
            self.assertIs(type(restored), type(nested))
            self.assertEqual(restored, expected)
        self.assertEqual(json.loads(json.dumps(result)),
                         [0, list(raw[1]), list(raw[2]), list(raw[3]), "warning"])

    def test_conditions_as_sequences_for_all_five_functions(self):
        conditions = types.AtmosphericConditions(950, 12, 45, 20)
        observer = types.ObserverParameters(42, 0.9, 0, 7, 50, 0.8)
        args = (self.jd, self.site)
        cases = (
            ("heliacal_angle", self.scalars, (15., 30., -15.), 0),
            ("heliacal_pheno_ut", ("Venus", 1), (0.,) * 50, 0),
            ("heliacal_ut", ("Venus", 1), (0.,) * 50, -2),
            ("topo_arcus_visionis", (-4., 130., 10., 127., 291., 9.), 99., 0),
            ("vis_limit_mag", ("Venus",), (-100.,) + (0.,) * 9, -2),
        )
        for name, extra, data, code in cases:
            result_data = (data, "venus") if name == "vis_limit_mag" else (data,)
            raw = (code, *result_data, tuple(conditions), tuple(observer), "")
            variants = (
                (conditions, observer),
                (tuple(conditions), tuple(observer)),
                ([*conditions, None], [*observer, None]),
            )
            for atm, obs in variants:
                with self.subTest(function=name, input_type=type(atm).__name__):
                    with patch.object(capi, "swe_" + name, return_value=raw) as call:
                        result = getattr(swisseph, name)(
                            *args, *extra, atmosphere=atm, observer=obs,
                        )
                    self.assertEqual(call.call_args.args[2:4], raw[-3:-1])
                    sizes = {"heliacal_pheno_ut": 28, "heliacal_ut": 3,
                             "vis_limit_mag": 8}
                    expected = (raw[0], data[:sizes[name]], *raw[2:]) if name in sizes else raw
                    self.assertEqual(result, expected)
                    self.assertIs(type(result.atmosphere), types.AtmosphericConditions)
                    self.assertIs(type(result.observer), types.ObserverParameters)

    def test_native_condition_adjustments(self):
        for visibility, humidity in ((0., 0.), (0.5, 100.), (1., 45.)):
            for optical in (0, capi.SE_HELFLAG_OPTICAL_PARAMS):
                with self.subTest(visibility=visibility, optical=optical):
                    flags = capi.SEFLG_MOSEPH | optical
                    atm = types.AtmosphericConditions(1000., 0., humidity, visibility)
                    obs = types.ObserverParameters(0., 0., 0., 1., 50., 0.8)
                    raw = capi.swe_heliacal_angle(
                        self.jd, self.site, atm, obs, flags, *self.scalars,
                    )
                    result = swisseph.heliacal_angle(
                        self.jd, self.site, *self.scalars,
                        atmosphere=atm, observer=obs, flags=flags,
                    )
                    self.assertEqual(result.return_code, 0)
                    self.assertEqual(result[1:4], raw[1:4])
                    self.assertEqual(result.atmosphere, (1000., 0., humidity, visibility))
                    optics = (0., 1., 50., 0.8) if optical else (1., 1., 0., 0.)
                    self.assertEqual(result.observer, (36., 1., *optics))

    def test_calculation_and_defaults(self):
        raw = capi.swe_heliacal_angle(self.jd, self.site, (0,) * 4, (0,) * 6,
                                       capi.SEFLG_MOSEPH, *self.scalars)
        code, angles, atmosphere, observer, message = raw
        self.assertEqual(code, 0, message)
        self.assertEqual((len(angles), len(atmosphere), len(observer)), (3, 4, 6))
        self.assertTrue(all(isinstance(x, float) for x in angles + atmosphere + observer))
        self.assertAlmostEqual(angles[0] - angles[1], angles[2])
        self.assertAlmostEqual(angles[0], 2.84375, delta=0.1)
        self.assertGreater(atmosphere[0], 0)
        self.assertAlmostEqual(atmosphere[1], 14.35)
        self.assertEqual(atmosphere[2:], (40., 0.))
        self.assertEqual(observer[:4], (36.0, 1.0, 1.0, 1.0))
        self.assertEqual(swisseph.heliacal_angle(
            tjd_ut=self.jd, geopos=self.site, magnitude=self.scalars[0],
            object_azimuth=self.scalars[1], sun_azimuth=self.scalars[2],
            moon_azimuth=self.scalars[3], moon_altitude=self.scalars[4],
            flags=capi.SEFLG_MOSEPH), raw)
        self.assertFalse(hasattr(legacy, 'heliacal_angle'))
        with patch.object(capi, 'swe_heliacal_angle', return_value=raw) as call:
            self.assertEqual(swisseph.heliacal_angle(self.jd, self.site, *self.scalars), raw)
            call.assert_called_with(self.jd, tuple(map(float, self.site)), (0.0,) * 4,
                                    (0.0,) * 6, capi.SEFLG_SWIEPH, *self.scalars)

    def test_errors_and_preserved_outputs(self):
        raw = capi.swe_heliacal_angle(self.jd, (0, 0, 25001), (0,) * 4, (0,) * 6,
                                       capi.SEFLG_MOSEPH, *self.scalars)
        self.assertEqual(raw[:4], (-1, (0.0,) * 3, (0.0,) * 4, (0.0,) * 6))
        self.assertIn('between -500 and 25000', raw[4])
        fake = (-1, (1.0,) * 3, (2.0,) * 4, (3.0,) * 6, 'failure')
        with patch.object(capi, 'swe_heliacal_angle', return_value=fake):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.heliacal_angle(self.jd, self.site, *self.scalars)
        error = caught.exception
        self.assertEqual((error.return_code, error.xx, error.atmosphere, error.observer, error.serr), fake)

    def test_validation(self):
        for site in ((0, 91, 0), (0, -91, 0), (0, 0, 25001), (0, 0, -501),
                     (float('nan'), 0, 0)):
            with self.subTest(site=site), self.assertRaises(ValueError):
                swisseph.heliacal_angle(self.jd, site, *self.scalars)
        for value in (float('nan'), float('inf'), 10**1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.heliacal_angle(value, self.site, *self.scalars)
            with self.assertRaises(error):
                swisseph.heliacal_angle(self.jd, self.site, value, *self.scalars[1:])
            with self.assertRaises(error):
                swisseph.heliacal_angle(self.jd, self.site, *self.scalars,
                                         atmosphere=(value, 0, 0, 0))
        with self.assertRaises(TypeError):
            swisseph.heliacal_angle(self.jd, (0, 0), *self.scalars)
        with self.assertRaises(TypeError):
            swisseph.heliacal_angle(self.jd, self.site, *self.scalars, observer=(0,))
        with self.assertRaises(OverflowError):
            capi.swe_heliacal_angle(self.jd, self.site, (0,) * 4, (0,) * 6,
                                    2**31, *self.scalars)
        with self.assertRaises(TypeError):
            capi.swe_heliacal_angle(tjdut=self.jd)

    def test_tidal_state_in_fresh_process(self):
        script = '''
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

capi.swe_set_tid_acc(capi.SE_TIDAL_AUTOMATIC)
code, angles, atmo, obs, msg = capi.swe_heliacal_angle(2452275.5, (121.34,43.57,100), (0,)*4, (0,)*6, capi.SEFLG_MOSEPH, -3.9, 130, 127, 291, 9)
check(code == 0, msg)
check(capi.swe_get_tid_acc() == capi.SE_TIDAL_MOSEPH)   # automatic, Moshier
'''
        subprocess.run([sys.executable, '-c', script], check=True, timeout=60)

    def test_swiss_ephemeris_optional(self):
        data = find_ephemeris_path("sepl_18.se1")
        if data is None:
            self.skipTest('Swiss Ephemeris planetary data unavailable')
        env = os.environ.copy()
        env['SE_EPHE_PATH'] = str(data)
        script = '''
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

capi.swe_set_ephe_path(None)
status, _, warning = capi.swe_calc_ut(2452275.5, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(status & capi.SEFLG_SWIEPH and not warning, (status, warning))
code, angles, atm, obs, msg = capi.swe_heliacal_angle(2452275.5, (121.34,43.57,100), (0,)*4, (0,)*6, capi.SEFLG_SWIEPH, -3.9, 130, 127, 291, 9)
check(code == 0 and not msg and abs(angles[0] - angles[1] - angles[2]) < 1e-10, (code, msg, angles))
'''
        subprocess.run([sys.executable, '-c', script], env=env, check=True, timeout=60)
