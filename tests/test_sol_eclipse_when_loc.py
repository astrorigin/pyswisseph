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
from swisseph.types import LocalSolarEclipseResult


class SolEclipseWhenLocTests(unittest.TestCase):
    def test_named_result(self):
        fn = swisseph.sol_eclipse_when_loc
        self.assertIs(get_type_hints(fn)["return"], LocalSolarEclipseResult)
        site = (-96.8, 32.78, 130)
        for backwards in (False, True):
            start = 2460410 if backwards else 2460400
            with self.subTest(backwards=backwards):
                result = fn(start, site, flags=capi.SEFLG_MOSEPH, backwards=backwards)
                raw = capi.swe_sol_eclipse_when_loc(start, capi.SEFLG_MOSEPH,
                                                     site, int(backwards))
                expected = (raw[0], raw[1][:7], raw[2][:11], raw[3])
                self.assertIs(type(result), LocalSolarEclipseResult)
                flags, times, attributes, message = result
                self.assertEqual((result.return_flags, result.julian_days,
                                  result.attributes, result.message), expected)
                self.assertEqual((flags, times, attributes, message), expected)
                self.assertEqual((len(times), len(attributes)), (7, 11))
                self.assertTrue(times[1] < times[2] < times[0] < times[3] < times[4])
                self.assertEqual(raw[1][7:], (0.0,) * 3)
                self.assertEqual(result[1], times)
                self.assertEqual(hash(result), hash(expected))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), LocalSolarEclipseResult)
                self.assertEqual(restored, result)
        with patch.object(capi, "swe_sol_eclipse_when_loc",
                          return_value=(1, (1.0,) * 10, (2.0,) * 20, "warning")):
            self.assertEqual(fn(2451545, (0, 0, 0)).message, "warning")

    def test_eclipse_and_directions(self):
        site = (-96.8, 32.78, 130)
        for backwards in (False, True):
            start = 2460400 if not backwards else 2460410
            with self.subTest(backwards=backwards):
                code, times, attr, message = capi.swe_sol_eclipse_when_loc(
                    start, capi.SEFLG_MOSEPH, site, int(backwards))
                self.assertTrue(code & capi.SE_ECL_TOTAL, message)
                self.assertTrue(code & capi.SE_ECL_VISIBLE)
                self.assertAlmostEqual(times[0], 2460409.28, delta=0.02)
                self.assertLess(times[1], times[2])
                self.assertLess(times[2], times[0])
                self.assertLess(times[0], times[3])
                self.assertLess(times[3], times[4])
                self.assertEqual((len(times), len(attr)), (10, 20))
                self.assertTrue(all(isinstance(x, float) for x in times + attr))
                self.assertEqual(swisseph.sol_eclipse_when_loc(
                    tjd_start=start, geopos=site, flags=capi.SEFLG_MOSEPH,
                    backwards=backwards), (code, times[:7], attr[:11], message))
                self.assertEqual(legacy.sol_eclipse_when_loc(
                    tjdut=start, geopos=site, flags=legacy.FLG_MOSEPH,
                    backwards=int(backwards)), (code, times, attr))

    def test_errors_and_validation(self):
        code, times, attr, message = capi.swe_sol_eclipse_when_loc(
            2451545, capi.SEFLG_MOSEPH, (0, 0, 25001), 0)
        self.assertEqual((code, times, attr), (-1, (0.0,) * 10, (0.0,) * 20))
        self.assertIn('location for eclipses', message)
        with self.assertRaises(legacy.Error) as error:
            legacy.sol_eclipse_when_loc(2451545, (0, 0, 25001), legacy.FLG_MOSEPH)
        self.assertEqual(str(error.exception), 'swisseph.sol_eclipse_when_loc: ' + message)
        with patch.object(capi, 'swe_sol_eclipse_when_loc',
                          return_value=(-1, (2.0,) * 10, (3.0,) * 20, 'failure')):
            with self.assertRaises(swisseph.SwissEphemerisError) as error:
                swisseph.sol_eclipse_when_loc(2451545, (0, 0, 0))
        self.assertEqual((error.exception.return_code, error.exception.xx,
                          error.exception.attributes, error.exception.serr),
                         (-1, (2.0,) * 10, (3.0,) * 20, 'failure'))
        for date in (float('nan'), float('inf'), 1e200, 10**1000):
            error = OverflowError if date == 10**1000 else ValueError
            with self.subTest(date=date), self.assertRaises(error):
                swisseph.sol_eclipse_when_loc(date, (0, 0, 0))
        for site in ((0, 91, 0), (0, 0, 25001), (0, 0, -501), (float('nan'), 0, 0)):
            with self.subTest(site=site), self.assertRaises(ValueError):
                swisseph.sol_eclipse_when_loc(2451545, site)
        with self.assertRaises(TypeError):
            swisseph.sol_eclipse_when_loc(2451545, (0, 0))
        with self.assertRaises(TypeError):
            swisseph.sol_eclipse_when_loc(2451545, (0, 0, 0), backwards=1)
        with self.assertRaises(TypeError):
            capi.swe_sol_eclipse_when_loc(tjd_start=2451545, ifl=4, geopos=(0, 0, 0), backward=0)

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
code, _, _, message = capi.swe_sol_eclipse_when_loc(2460400, capi.SEFLG_MOSEPH, (-96.8, 32.78, 130), 0)
# 2024-04-08 eclipse seen total from Dallas, libswe 2.10.04.
check(code == (capi.SE_ECL_TOTAL | capi.SE_ECL_VISIBLE | capi.SE_ECL_MAX_VISIBLE
              | capi.SE_ECL_1ST_VISIBLE | capi.SE_ECL_2ND_VISIBLE
              | capi.SE_ECL_3RD_VISIBLE | capi.SE_ECL_4TH_VISIBLE), (code, message))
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

flags, _, message = capi.swe_calc(2460400, capi.SE_MOON, capi.SEFLG_SWIEPH)
check(flags & capi.SEFLG_SWIEPH and not message)
code, times, attributes, message = capi.swe_sol_eclipse_when_loc(2460400, capi.SEFLG_SWIEPH, (-96.8, 32.78, 130), 0)
check(code & capi.SE_ECL_TOTAL and abs(times[0] - 2460409.28) < 0.02 and not message)
'''
        subprocess.run([sys.executable, '-c', script], env=env, check=True, timeout=60)
