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


class HeliacalAngleTests(unittest.TestCase):
    jd = 2452275.5
    site = (121.34, 43.57, 100)
    scalars = (-3.9, 130.0, 127.0, 291.0, 9.0)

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
capi.swe_set_tid_acc(capi.SE_TIDAL_AUTOMATIC)
code, angles, atmo, obs, msg = capi.swe_heliacal_angle(2452275.5, (121.34,43.57,100), (0,)*4, (0,)*6, capi.SEFLG_MOSEPH, -3.9, 130, 127, 291, 9)
assert code == 0, msg
assert capi.swe_get_tid_acc() != 0
'''
        subprocess.run([sys.executable, '-c', script], check=True)

    def test_swiss_ephemeris_optional(self):
        data = find_ephemeris_path("sepl_18.se1")
        if data is None:
            self.skipTest('Swiss Ephemeris planetary data unavailable')
        env = os.environ.copy()
        env['SE_EPHE_PATH'] = str(data)
        script = '''
from swisseph import capi
capi.swe_set_ephe_path(None)
status, _, warning = capi.swe_calc_ut(2452275.5, capi.SE_SUN, capi.SEFLG_SWIEPH)
assert status & capi.SEFLG_SWIEPH and not warning, (status, warning)
code, angles, atm, obs, msg = capi.swe_heliacal_angle(2452275.5, (121.34,43.57,100), (0,)*4, (0,)*6, capi.SEFLG_SWIEPH, -3.9, 130, 127, 291, 9)
assert code == 0 and not msg and abs(angles[0] - angles[1] - angles[2]) < 1e-10, (code, msg, angles)
'''
        subprocess.run([sys.executable, '-c', script], env=env, check=True)
