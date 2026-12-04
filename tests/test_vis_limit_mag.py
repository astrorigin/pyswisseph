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


class VisLimitMagTests(unittest.TestCase):
    jd = 2452275.5
    site = (121.34, 43.57, 100)
    atmosphere = (0,) * 4
    observer = (0,) * 6
    flags = capi.SEFLG_MOSEPH | capi.SE_HELFLAG_OPTICAL_PARAMS

    def test_venus_and_layers(self):
        code, details, name, atmo, observer, message = capi.swe_vis_limit_mag(
            self.jd, self.site, self.atmosphere, self.observer, 'Venus', self.flags)
        self.assertEqual(code, 0, message)
        self.assertEqual(name, 'venus')
        self.assertEqual((len(details), len(atmo), len(observer)), (10, 4, 6))
        self.assertAlmostEqual(details[0], -8.2162692365, delta=0.002)
        self.assertAlmostEqual(details[1], 5.4166638166, delta=0.002)
        self.assertAlmostEqual(details[2], 130.26229198, delta=0.002)
        self.assertEqual(details[8:], (0.0, 0.0))
        self.assertGreater(atmo[0], 0)
        self.assertEqual(observer[:4], (36.0, 1.0, 1.0, 1.0))
        self.assertEqual(swisseph.vis_limit_mag(tjd_ut=self.jd, geopos=self.site,
                         objectname='Venus', flags=self.flags),
                         (code, details, name, atmo, observer, message))
        old_code, old_details = legacy.vis_limit_mag(tjdut=self.jd, geopos=self.site,
            atmo=self.atmosphere, observer=self.observer, objname='Venus', flags=self.flags)
        self.assertIsInstance(old_code, float)
        self.assertEqual((old_code, old_details), (float(code), details))

    def test_below_horizon_and_sun(self):
        site = (-58, -35, 0)
        raw = capi.swe_vis_limit_mag(self.jd, site, self.atmosphere, self.observer, 'Venus', self.flags)
        self.assertEqual(raw[0], -2)
        self.assertEqual(raw[1][0], -100)
        self.assertIn('below', raw[5])
        self.assertEqual(swisseph.vis_limit_mag(self.jd, site, 'Venus', flags=self.flags), raw)
        self.assertEqual(legacy.vis_limit_mag(self.jd, site, self.atmosphere, self.observer,
                                              'Venus', self.flags), (-2.0, raw[1]))
        raw = capi.swe_vis_limit_mag(self.jd, self.site, self.atmosphere, self.observer, 'Sun', self.flags)
        self.assertEqual(raw[0], -1)
        self.assertEqual(raw[2], 'sun')
        with self.assertRaises(swisseph.SwissEphemerisError) as caught:
            swisseph.vis_limit_mag(self.jd, self.site, 'Sun', flags=self.flags)
        error = caught.exception
        self.assertEqual((error.return_code, error.xx, error.objectname, error.atmosphere,
                          error.observer, error.serr), raw)
        with self.assertRaises(legacy.Error) as caught:
            legacy.vis_limit_mag(self.jd, self.site, self.atmosphere, self.observer, 'Sun', self.flags)
        self.assertEqual(str(caught.exception), 'swisseph.vis_limit_mag: ' + raw[5])

    def test_defaults_error_outputs_and_keywords(self):
        result = (1, (1.0,) * 10, 'venus', (2.0,) * 4, (3.0,) * 6, 'warning')
        with patch.object(capi, 'swe_vis_limit_mag', return_value=result) as call:
            self.assertEqual(swisseph.vis_limit_mag(self.jd, self.site, 'Venus'), result)
            call.assert_called_with(self.jd, self.site, (0.0,) * 4, (0.0,) * 6,
                                    'Venus', capi.SEFLG_SWIEPH)
        error_result = (-1, *result[1:])
        with patch.object(capi, 'swe_vis_limit_mag', return_value=error_result):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.vis_limit_mag(self.jd, self.site, 'Venus')
            error = caught.exception
            self.assertEqual((error.return_code, error.xx, error.objectname, error.atmosphere,
                              error.observer, error.serr), error_result)
        with self.assertRaises(TypeError):
            capi.swe_vis_limit_mag(tjdut=self.jd, dgeo=self.site, datm=self.atmosphere,
                                  dobs=self.observer, objectname='Venus', helflag=self.flags)

    def test_name_and_argument_safety(self):
        for name in ('a\0b', 'a' * 256, '2147473648', '  +99999999999999999999999'):
            with self.subTest(name=name[:20]), self.assertRaises(ValueError):
                capi.swe_vis_limit_mag(self.jd, self.site, self.atmosphere, self.observer, name, self.flags)
            with self.assertRaises(ValueError):
                legacy.vis_limit_mag(self.jd, self.site, self.atmosphere, self.observer, name, self.flags)
        with self.assertRaises(UnicodeEncodeError):
            swisseph.vis_limit_mag(self.jd, self.site, 'Étoile')
        with self.assertRaises(TypeError):
            swisseph.vis_limit_mag(self.jd, (0, 0), 'Venus')
        for value in (float('nan'), float('inf'), 10**1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.vis_limit_mag(value, self.site, 'Venus')
        # A fixed-star name retains its comma designation's case.
        raw = capi.swe_vis_limit_mag(self.jd, self.site, self.atmosphere, self.observer,
                                      'Spica,alVir', self.flags)
        self.assertEqual(raw[2], 'spica,alVir')

    def test_observer_state_in_fresh_process(self):
        script = '''
from swisseph import capi
jd = 2451545.0
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(8, 47, 0)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
code, _, _, _, _, message = capi.swe_vis_limit_mag(2452275.5, (121.34,43.57,100), (0,)*4, (0,)*6, 'Venus', capi.SEFLG_MOSEPH)
assert code != -1, message
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
assert before != after
'''
        subprocess.run([sys.executable, '-c', script], check=True)

    def test_swiss_ephemeris_optional(self):
        data = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if data is None:
            self.skipTest('Swiss Ephemeris planetary and Moon data unavailable')
        env = os.environ.copy()
        env['SE_EPHE_PATH'] = str(data)
        script = '''
import os
from swisseph import capi
capi.swe_set_ephe_path(None)
flags, _, warning = capi.swe_calc_ut(2452275.5, capi.SE_VENUS, capi.SEFLG_SWIEPH)
assert flags & capi.SEFLG_SWIEPH and not warning, (flags, warning)
code, details, name, atmo, obs, message = capi.swe_vis_limit_mag(2452275.5, (121.34,43.57,100), (0,)*4, (0,)*6, 'Venus', capi.SEFLG_SWIEPH | capi.SE_HELFLAG_OPTICAL_PARAMS)
assert code == 0 and not message and abs(details[0] - (-8.2162692365)) < .002, (code, details, message)
if os.path.isfile(os.path.join(os.environ['SE_EPHE_PATH'], 'sefstars.txt')):
    star = capi.swe_vis_limit_mag(2452275.5, (121.34,43.57,100), (0,)*4, (0,)*6, 'Spica,alVir', capi.SEFLG_SWIEPH)
    assert star[0] != -1 and star[2] == 'spica,alVir', star
'''
        subprocess.run([sys.executable, '-c', script], env=env, check=True)
