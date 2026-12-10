# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from typing import get_type_hints

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy
from swisseph.types import ArcusVisionisResult


class TopoArcusVisionisTests(unittest.TestCase):
    jd = 2452275.5
    site = (121.34, 43.57, 100)
    scalars = (-4.0, 130.0, 10.0, 127.0, 291.0, 9.0)

    def test_named_result(self):
        fn = swisseph.topo_arcus_visionis
        self.assertIs(get_type_hints(fn)["return"], ArcusVisionisResult)
        result = fn(self.jd, self.site, *self.scalars, flags=capi.SEFLG_MOSEPH)
        raw = capi.swe_topo_arcus_visionis(self.jd, self.site, (0,) * 4, (0,) * 6,
                                           capi.SEFLG_MOSEPH, *self.scalars)
        self.assertIs(type(result), ArcusVisionisResult)
        self.assertIs(type(result.atmosphere), swisseph.types.AtmosphericConditions)
        self.assertIs(type(result.observer), swisseph.types.ObserverParameters)
        code, arcus, atmosphere, observer, message = result
        self.assertEqual((result.return_code, result.arcus, result.atmosphere,
                          result.observer, result.message), raw)
        self.assertEqual((code, arcus, atmosphere, observer, message), raw)
        self.assertEqual((len(atmosphere), len(observer)), (4, 6))
        self.assertEqual(result[1], arcus)
        self.assertEqual(hash(result), hash(raw))
        restored = pickle.loads(pickle.dumps(result))
        self.assertIs(type(restored), ArcusVisionisResult)
        self.assertIs(type(restored.atmosphere), swisseph.types.AtmosphericConditions)
        self.assertIs(type(restored.observer), swisseph.types.ObserverParameters)
        self.assertEqual(restored, result)
        raw = (0, 99.0, (2.0,) * 4, (3.0,) * 6, "warning")
        with patch.object(capi, "swe_topo_arcus_visionis", return_value=raw):
            result = fn(self.jd, self.site, *self.scalars)
            self.assertEqual((result.arcus, result.message), (99.0, "warning"))

    def test_calculation_and_defaults(self):
        raw = capi.swe_topo_arcus_visionis(self.jd, self.site, (0,) * 4, (0,) * 6,
                                            capi.SEFLG_MOSEPH, *self.scalars)
        code, arcus, atm, obs, message = raw
        self.assertEqual(code, 0, message)
        self.assertIsInstance(arcus, float)
        self.assertAlmostEqual(arcus, 12.13955, delta=0.01)
        self.assertGreaterEqual(arcus, self.scalars[2])
        self.assertEqual((len(atm), len(obs)), (4, 6))
        self.assertGreater(atm[0], 0)
        self.assertEqual(obs[:4], (36.0, 1.0, 1.0, 1.0))
        self.assertEqual(swisseph.topo_arcus_visionis(
            tjd_ut=self.jd, geopos=self.site, magnitude=self.scalars[0],
            object_azimuth=self.scalars[1], object_altitude=self.scalars[2],
            sun_azimuth=self.scalars[3], moon_azimuth=self.scalars[4],
            moon_altitude=self.scalars[5], flags=capi.SEFLG_MOSEPH), raw)
        self.assertFalse(hasattr(legacy, 'topo_arcus_visionis'))
        with patch.object(capi, 'swe_topo_arcus_visionis', return_value=raw) as call:
            self.assertEqual(swisseph.topo_arcus_visionis(self.jd, self.site, *self.scalars), raw)
            call.assert_called_with(self.jd, tuple(map(float, self.site)), (0.0,) * 4,
                                    (0.0,) * 6, capi.SEFLG_SWIEPH, *self.scalars)

    def test_no_solution_and_error_outputs(self):
        raw = capi.swe_topo_arcus_visionis(self.jd, self.site, (0,) * 4, (0,) * 6,
                                            capi.SEFLG_MOSEPH, 10, *self.scalars[1:])
        self.assertEqual((raw[0], raw[1]), (0, 99.0))
        fake = (-1, 2.5, (2.0,) * 4, (3.0,) * 6, 'failure')
        with patch.object(capi, 'swe_topo_arcus_visionis', return_value=fake):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.topo_arcus_visionis(self.jd, self.site, *self.scalars)
        error = caught.exception
        self.assertEqual((error.return_code, error.xx, error.atmosphere, error.observer, error.serr),
                         (-1, (2.5,), fake[2], fake[3], 'failure'))

    def test_validation(self):
        for site in ((0, 91, 0), (0, -91, 0), (0, 0, 25001), (0, 0, -501),
                     (float('nan'), 0, 0)):
            with self.subTest(site=site), self.assertRaises(ValueError):
                swisseph.topo_arcus_visionis(self.jd, site, *self.scalars)
        for value in (float('nan'), float('inf'), 10**1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.topo_arcus_visionis(value, self.site, *self.scalars)
            with self.assertRaises(error):
                swisseph.topo_arcus_visionis(self.jd, self.site, value, *self.scalars[1:])
            with self.assertRaises(error):
                swisseph.topo_arcus_visionis(self.jd, self.site, *self.scalars,
                                              atmosphere=(value, 0, 0, 0))
        with self.assertRaises(TypeError):
            swisseph.topo_arcus_visionis(self.jd, (0, 0), *self.scalars)
        with self.assertRaises(TypeError):
            swisseph.topo_arcus_visionis(self.jd, self.site, *self.scalars, observer=(0,))
        with self.assertRaises(OverflowError):
            capi.swe_topo_arcus_visionis(self.jd, self.site, (0,) * 4, (0,) * 6,
                                          2**31, *self.scalars)
        with self.assertRaises(TypeError):
            capi.swe_topo_arcus_visionis(tjdut=self.jd)

    def test_fallback_in_fresh_process(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env['SE_EPHE_PATH'] = directory
            script = '''
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

status, _, warning = capi.swe_calc_ut(2452275.5, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(status == capi.SEFLG_MOSEPH and "using Moshier eph." in warning, (status, warning))
code, arcus, atm, obs, message = capi.swe_topo_arcus_visionis(2452275.5, (121.34,43.57,100), (0,)*4, (0,)*6, capi.SEFLG_SWIEPH, -4, 130, 10, 127, 291, 9)
check((code == 0 and arcus >= 10) or (code == -1 and message), (code, message))
'''
            subprocess.run([sys.executable, '-c', script], env=env, check=True,
                           timeout=60)

    def test_tidal_state_in_fresh_process(self):
        script = '''
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

capi.swe_set_tid_acc(capi.SE_TIDAL_AUTOMATIC)
code, arcus, atmo, obs, msg = capi.swe_topo_arcus_visionis(2452275.5, (121.34,43.57,100), (0,)*4, (0,)*6, capi.SEFLG_MOSEPH, -4, 130, 10, 127, 291, 9)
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
code, arcus, atm, obs, msg = capi.swe_topo_arcus_visionis(2452275.5, (121.34,43.57,100), (0,)*4, (0,)*6, capi.SEFLG_SWIEPH, -4, 130, 10, 127, 291, 9)
check(code == 0 and not msg and arcus >= 10, (code, msg, arcus))
'''
        subprocess.run([sys.executable, '-c', script], env=env, check=True, timeout=60)
