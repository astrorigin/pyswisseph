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
from swisseph.types import TimeEquationResult


class TimeEquTests(unittest.TestCase):
    def test_named_result(self):
        self.assertIs(get_type_hints(swisseph.time_equ)["return"], TimeEquationResult)
        result = swisseph.time_equ(2451545.0)
        expected = capi.swe_time_equ(2451545.0)
        self.assertIs(type(result), TimeEquationResult)
        code, equation, message = result
        self.assertEqual((result.return_code, result.equation_days,
                          result.message), (code, equation, message))
        self.assertEqual(result[1], equation)
        self.assertEqual(result, expected)
        self.assertEqual(hash(result), hash(expected))
        restored = pickle.loads(pickle.dumps(result))
        self.assertIs(type(restored), TimeEquationResult)
        self.assertEqual(restored, result)

    def test_reference_and_layers(self):
        jd = 2452275.5
        code, equation, message = capi.swe_time_equ(jd)
        self.assertEqual(code, 0)
        self.assertIsInstance(equation, float)
        self.assertIsInstance(message, str)
        self.assertAlmostEqual(equation, -0.0022853565661411796, delta=0.000001)
        self.assertEqual(swisseph.time_equ(tjd_ut=jd), (code, equation, message))
        self.assertEqual(legacy.time_equ(tjdut=jd), equation)

    def test_relation_to_local_solar_time(self):
        jd_ut = 2452275.5
        for longitude in (0, 8.5, -75):
            with self.subTest(longitude=longitude):
                code, equation, _ = capi.swe_time_equ(jd_ut)
                lmt = jd_ut + longitude / 360.0
                status, lat, _ = capi.swe_lmt_to_lat(lmt, longitude)
                self.assertEqual((code, status), (0, 0))
                self.assertAlmostEqual(lat - lmt, equation, delta=1e-9)
                status, back, _ = capi.swe_lat_to_lmt(lat, longitude)
                self.assertEqual(status, 0)
                self.assertAlmostEqual(back, lmt, delta=1e-9)

    def test_errors_and_warnings(self):
        with patch.object(capi, 'swe_time_equ', return_value=(0, 0.125, 'warning')):
            self.assertEqual(swisseph.time_equ(2451545), (0, 0.125, 'warning'))
            self.assertEqual(swisseph.time_equ(2451545).message, 'warning')
            self.assertEqual(legacy.time_equ(2451545), 0.125)
        with patch.object(capi, 'swe_time_equ', return_value=(-3, 0.25, 'failure')):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.time_equ(2451545)
            self.assertEqual((caught.exception.return_code, caught.exception.xx, caught.exception.serr),
                             (-3, (0.25,), 'failure'))
            with self.assertRaises(legacy.Error) as caught:
                legacy.time_equ(2451545)
            self.assertEqual(str(caught.exception), 'swisseph.time_equ: failure')
        code, value, message = capi.swe_time_equ(10000000)
        self.assertLess(code, 0)
        self.assertEqual(value, 0.0)
        self.assertTrue(message)

    def test_validation(self):
        for value in (float('nan'), float('inf'), -float('inf'), 10**1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.time_equ(value)
        for value in ('2451545', b'2451545'):
            with self.assertRaises(TypeError):
                swisseph.time_equ(value)
        with self.assertRaises(TypeError):
            capi.swe_time_equ(tjd=2451545)
        with self.assertRaises(TypeError):
            legacy.time_equ(tjd_ut=2451545)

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

code, equation, message = capi.swe_time_equ(2452275.5)
check(code == 0 and abs(equation + 0.0022853565661411796) < 0.000001)
check('Moshier' in message, message)
flags, _, warning = capi.swe_calc_ut(2452275.5, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(flags == capi.SEFLG_MOSEPH and "using Moshier eph." in warning, (flags, warning))
'''
            subprocess.run([sys.executable, '-c', script], env=env, check=True,
                           timeout=60)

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
flags, _, warning = capi.swe_calc_ut(2452275.5, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(flags & capi.SEFLG_SWIEPH and not warning, (flags, warning))
code, equation, message = capi.swe_time_equ(2452275.5)
check(code == 0 and not message, (code, message))
check(abs(equation - (-0.0022853565661411796)) < 0.0000001, equation)
'''
        subprocess.run([sys.executable, '-c', script], env=env, check=True, timeout=60)
