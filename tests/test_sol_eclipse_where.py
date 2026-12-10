# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import unittest
from unittest.mock import patch
from typing import get_type_hints

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy
from swisseph.types import SolarEclipseLocation


class SolEclipseWhereTests(unittest.TestCase):
    def test_named_location(self):
        fn = swisseph.sol_eclipse_where
        self.assertIs(get_type_hints(fn)["return"], SolarEclipseLocation)
        for jd in (2460409.262, 2451545.0):
            with self.subTest(jd=jd):
                result = fn(jd, flags=capi.SEFLG_MOSEPH)
                raw = capi.swe_sol_eclipse_where(jd, capi.SEFLG_MOSEPH)
                expected = (raw[0], raw[1][:2], raw[2][:11], raw[3])
                self.assertIs(type(result), SolarEclipseLocation)
                flags, geopos, attributes, message = result
                self.assertEqual((result.return_flags, result.geopos,
                                  result.attributes, result.message), expected)
                self.assertEqual((flags, geopos, attributes, message), expected)
                self.assertEqual((len(geopos), len(attributes)), (2, 11))
                self.assertEqual(raw[1][2:], (0.0,) * 8)
                if flags == 0:
                    self.assertNotEqual(geopos[:2], (0.0, 0.0))
                self.assertEqual(result[1], geopos)
                self.assertEqual(hash(result), hash(expected))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), SolarEclipseLocation)
                self.assertEqual(restored, result)
        with patch.object(capi, "swe_sol_eclipse_where",
                          return_value=(0, (1.0,) * 10, (2.0,) * 20, "warning")):
            result = fn(2451545)
            self.assertEqual((result.return_flags, result.geopos, result.attributes,
                              result.message), (0, (1.0,) * 2, (2.0,) * 11, "warning"))

    def test_eclipse_and_no_eclipse(self):
        for jd in (2460409.262, 2451545.0):
            with self.subTest(jd=jd):
                code, position, attr, message = capi.swe_sol_eclipse_where(jd, capi.SEFLG_MOSEPH)
                self.assertEqual(len(position), 10)
                self.assertEqual(len(attr), 20)
                self.assertTrue(all(isinstance(value, float) for value in position + attr))
                self.assertEqual(position[2:], (0.0,) * 8)
                self.assertEqual(attr[11:], (0.0,) * 9)
                self.assertEqual(swisseph.sol_eclipse_where(tjd_ut=jd, flags=capi.SEFLG_MOSEPH),
                                 (code, position[:2], attr[:11], message))
                self.assertEqual(legacy.sol_eclipse_where(tjdut=jd, flags=legacy.FLG_MOSEPH),
                                 (code, position, attr))
                if jd == 2460409.262:
                    self.assertTrue(code & capi.SE_ECL_TOTAL, message)
                    self.assertTrue(code & capi.SE_ECL_CENTRAL)
                    self.assertAlmostEqual(position[0], -104.2, delta=0.1)
                    self.assertAlmostEqual(position[1], 25.26, delta=0.1)
                    self.assertGreater(attr[0], 1)
                else:
                    self.assertEqual(code, 0)
                    self.assertIn('no solar eclipse', message)
                    self.assertNotEqual(position[:2], (0.0, 0.0))

    def test_defaults_errors_and_validation(self):
        position = (1.0,) * 10
        attr = (2.0,) * 20
        with patch.object(capi, 'swe_sol_eclipse_where',
                          return_value=(5, position, attr, 'warning')) as call:
            self.assertEqual(swisseph.sol_eclipse_where(2451545), (5, position[:2], attr[:11], 'warning'))
            call.assert_called_with(2451545.0, capi.SEFLG_SWIEPH)
            self.assertEqual(legacy.sol_eclipse_where(2451545), (5, position, attr))
            call.assert_called_with(2451545.0, legacy.FLG_SWIEPH)
        with patch.object(capi, 'swe_sol_eclipse_where',
                          return_value=(-1, position, attr, 'failure')):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.sol_eclipse_where(2451545)
            self.assertEqual((caught.exception.return_code, caught.exception.xx,
                              caught.exception.attributes, caught.exception.serr),
                             (-1, position, attr, 'failure'))
            with self.assertRaises(legacy.Error) as caught:
                legacy.sol_eclipse_where(2451545)
            self.assertEqual(str(caught.exception), 'swisseph.sol_eclipse_where: failure')
        for value in (float('nan'), float('inf'), -float('inf'), 10**1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.sol_eclipse_where(value)
        for function in (swisseph.sol_eclipse_where, legacy.sol_eclipse_where):
            with self.assertRaises(TypeError):
                function('2451545')
            with self.assertRaises(OverflowError):
                function(2451545, flags=2**31)
        with self.assertRaises(TypeError):
            capi.swe_sol_eclipse_where(tjd_ut=2451545, ifl=4)
        with self.assertRaises(TypeError):
            swisseph.sol_eclipse_where(2451545, 4)
        with self.assertRaises(TypeError):
            legacy.sol_eclipse_where(tjd_ut=2451545)

    def test_observer_state_in_fresh_process(self):
        script = '''
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd = 2451545.0
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(8, 47, 0)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
code, _, _, message = capi.swe_sol_eclipse_where(2460409.262, capi.SEFLG_MOSEPH)
check(code & capi.SE_ECL_TOTAL, message)
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
check(before != after)
'''
        subprocess.run([sys.executable, '-c', script], check=True, timeout=60)

    def test_swiss_ephemeris_optional(self):
        data = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if data is None:
            self.skipTest('Swiss Ephemeris planetary and Moon data unavailable')
        env = os.environ.copy()
        env['SE_EPHE_PATH'] = str(data)
        script = '''
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

flags, _, message = capi.swe_calc(2460409.262, capi.SE_MOON, capi.SEFLG_SWIEPH)
check(flags & capi.SEFLG_SWIEPH and not message)
code, position, attr, message = capi.swe_sol_eclipse_where(2460409.262, capi.SEFLG_SWIEPH)
check(code & capi.SE_ECL_TOTAL and abs(position[0] + 104.2) < 0.1 and not message)
'''
        subprocess.run([sys.executable, '-c', script], env=env, check=True, timeout=60)
