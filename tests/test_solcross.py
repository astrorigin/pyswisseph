# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import unittest
from unittest.mock import patch

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy


class SolcrossTests(unittest.TestCase):
    def test_crossing_and_interfaces(self):
        for suffix in ('', '_ut'):
            raw = getattr(capi, 'swe_solcross' + suffix)
            python = getattr(swisseph, 'solcross' + suffix)
            old = getattr(legacy, 'solcross' + suffix)
            calculate = getattr(capi, 'swe_calc' + suffix)
            date_name = 'tjd_ut' if suffix else 'tjd_et'
            legacy_date = 'tjdut' if suffix else 'tjdet'
            for coordinates in (0, capi.SEFLG_EQUATORIAL):
                for longitude in (0, 90, 450):
                    with self.subTest(suffix=suffix, coordinates=coordinates, longitude=longitude):
                        flags = capi.SEFLG_MOSEPH | coordinates
                        crossing, message = raw(longitude, 2451545, flags)
                        self.assertGreaterEqual(crossing, 2451545)
                        self.assertEqual(message, '')
                        status, position, warning = calculate(crossing, capi.SE_SUN, flags)
                        self.assertGreaterEqual(status, 0, warning)
                        self.assertLess(abs((position[0] - longitude + 180) % 360 - 180), 1 / 3600000)
                        self.assertEqual(python(longitude=longitude, flags=flags,
                                                **{date_name: 2451545}), (crossing, message))
                        self.assertEqual(old(x2cross=longitude, flags=flags,
                                             **{legacy_date: 2451545}), crossing)

    def test_historical_example(self):
        # Historical test used Swiss Ephemeris; Moshier should be very close.
        result, message = capi.swe_solcross(30, 2455334.0, capi.SEFLG_MOSEPH)
        self.assertAlmostEqual(result, 2455671.9295328567, delta=0.001)
        self.assertEqual(message, '')

    def test_failure_defaults_and_warning(self):
        for suffix in ('', '_ut'):
            raw = getattr(capi, 'swe_solcross' + suffix)
            python = getattr(swisseph, 'solcross' + suffix)
            old = getattr(legacy, 'solcross' + suffix)
            with self.subTest(suffix=suffix):
                start = 10000000.0
                crossing, message = raw(90, start, capi.SEFLG_MOSEPH)
                self.assertEqual(crossing, start - 1)
                self.assertIn('range', message)
                with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                    python(90, start, flags=capi.SEFLG_MOSEPH)
                self.assertEqual((caught.exception.return_code, caught.exception.xx, caught.exception.serr),
                                 (-1, (crossing,), message))
                with self.assertRaises(legacy.Error) as caught:
                    old(90, start, legacy.FLG_MOSEPH)
                self.assertEqual(str(caught.exception), 'swisseph.solcross%s: %s' % (suffix, message))
                with patch.object(capi, 'swe_solcross' + suffix,
                                  return_value=(2451546.0, 'warning')) as call:
                    self.assertEqual(python(90, 2451545), (2451546.0, 'warning'))
                    call.assert_called_with(90.0, 2451545.0, capi.SEFLG_SWIEPH)
                    self.assertEqual(old(90, 2451545), 2451546.0)
                with patch.object(capi, 'swe_solcross' + suffix,
                                  return_value=(2451544.5, 'failure')):
                    with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                        python(90, 2451545)
                    self.assertEqual((caught.exception.xx, caught.exception.serr),
                                     ((2451544.5,), 'failure'))

    def test_validation(self):
        for suffix in ('', '_ut'):
            python = getattr(swisseph, 'solcross' + suffix)
            raw = getattr(capi, 'swe_solcross' + suffix)
            for index in (0, 1):
                for value in (float('nan'), float('inf'), 10**1000):
                    error = OverflowError if value == 10**1000 else ValueError
                    args = [90, 2451545]
                    args[index] = value
                    with self.assertRaises(error):
                        python(*args)
            for flag in (capi.SEFLG_XYZ, capi.SEFLG_RADIANS,
                         capi.SEFLG_HELCTR, capi.SEFLG_BARYCTR):
                with self.subTest(suffix=suffix, flag=flag), self.assertRaises(ValueError):
                    python(90, 2451545, flags=flag)
            with self.assertRaises(TypeError):
                python('90', 2451545)
            with self.assertRaises(OverflowError):
                raw(90, 2451545, 1 << 100)
            with self.assertRaises(TypeError):
                raw(x2cross=90, flag=4, **{('jd_ut' if suffix else 'jd_et'): 2451545})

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

for suffix in ('', '_ut'):
    calculate = getattr(capi, 'swe_calc' + suffix)
    cross = getattr(capi, 'swe_solcross' + suffix)
    jd, message = cross(30, 2455334.0, capi.SEFLG_SWIEPH)
    check(jd > 2455334 and not message, (jd, message))
    status, position, warning = calculate(jd, capi.SE_SUN, capi.SEFLG_SWIEPH)
    check(status & capi.SEFLG_SWIEPH and not warning, (status, warning))
    check(abs(position[0] - 30) < 1 / 3600000)
    if not suffix:
        check(abs(jd - 2455671.9295328567) < 0.00001)
'''
        subprocess.run([sys.executable, '-c', script], env=env, check=True, timeout=60)
