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


class UtcToJdTests(unittest.TestCase):
    def test_reference_and_layers(self):
        args = (2000, 1, 1, 0, 0, 0)
        code, dates, message = capi.swe_utc_to_jd(*args, capi.SE_GREG_CAL)
        self.assertEqual(code, 0)
        self.assertEqual(message, '')
        self.assertAlmostEqual(dates[0], 2451544.5007428704)
        self.assertAlmostEqual(dates[1], 2451544.5000041146)
        self.assertTrue(all(isinstance(value, float) for value in dates))
        self.assertEqual(swisseph.utc_to_jd(year=2000, month=1, day=1, hour=0,
                                            minute=0, second=0), (code, dates, message))
        self.assertEqual(legacy.utc_to_jd(year=2000, month=1, day=1, hour=0,
                                         minutes=0, seconds=0), dates)

    def test_calendars_and_reverse(self):
        for cal, date in ((capi.SE_GREG_CAL, (1900, 3, 13)),
                          (capi.SE_JUL_CAL, (1900, 2, 29))):
            with self.subTest(cal=cal):
                code, dates, message = swisseph.utc_to_jd(*date, 12, 34, 56.25, cal)
                self.assertEqual((code, message), (0, ''))
                # Before 1972 the input is interpreted as UT1.
                self.assertAlmostEqual(dates[1], capi.swe_julday(*date,
                    12 + 34 / 60 + 56.25 / 3600, cal), places=8)
                for result in (capi.swe_jdet_to_utc(dates[0], cal),
                               capi.swe_jdut1_to_utc(dates[1], cal)):
                    self.assertEqual(result[:5], (*date, 12, 34))
                    self.assertAlmostEqual(result[5], 56.25, delta=0.001)

    def test_invalid_inputs_and_errors(self):
        for args in ((2023, 2, 29, 0, 0, 0, 1), (2000, 1, 1, 24, 0, 0, 1),
                     (2017, 1, 1, 23, 59, 60, 1)):
            with self.subTest(args=args):
                code, dates, message = capi.swe_utc_to_jd(*args)
                self.assertLess(code, 0)
                self.assertEqual(dates, (0.0, 0.0))
                self.assertTrue(message)
                with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                    swisseph.utc_to_jd(*args)
                self.assertEqual((caught.exception.return_code, caught.exception.xx, caught.exception.serr),
                                 (code, dates, message))
                with self.assertRaises(legacy.Error) as caught:
                    legacy.utc_to_jd(*args)
                self.assertEqual(str(caught.exception), 'swisseph.utc_to_jd: ' + message)
        with patch.object(capi, 'swe_utc_to_jd', return_value=(-3, (1.0, 2.0), 'failure')):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.utc_to_jd(2000, 1, 1, 0, 0, 0)
            self.assertEqual((caught.exception.return_code, caught.exception.xx, caught.exception.serr),
                             (-3, (1.0, 2.0), 'failure'))
        with patch.object(capi, 'swe_utc_to_jd', return_value=(0, (1.0, 2.0), 'warning')):
            self.assertEqual(swisseph.utc_to_jd(2000, 1, 1, 0, 0, 0), (0, (1.0, 2.0), 'warning'))
            self.assertEqual(legacy.utc_to_jd(2000, 1, 1, 0, 0, 0), (1.0, 2.0))

    def test_validation(self):
        for year in (-100001, 100001):
            with self.assertRaises(ValueError):
                swisseph.utc_to_jd(year, 1, 1, 0, 0, 0)
        for value in (float('nan'), float('inf'), 10**1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.utc_to_jd(2000, 1, 1, 0, 0, value)
        with self.assertRaises(ValueError):
            swisseph.utc_to_jd(2000, 1, 1, 0, 0, 0, cal=2)
        with self.assertRaisesRegex(ValueError, 'swisseph.utc_to_jd: invalid calendar'):
            legacy.utc_to_jd(2000, 1, 1, 0, 0, 0, cal=2)
        with self.assertRaises(TypeError):
            swisseph.utc_to_jd(2000, 1, 1, 0, 0, '0')
        with self.assertRaises(OverflowError):
            swisseph.utc_to_jd(2000, 2**31, 1, 0, 0, 0)
        with self.assertRaises(TypeError):
            capi.swe_utc_to_jd(iyear=2000, imonth=1, iday=1, ihour=0,
                               imin=0, dsec=0, gregflag=1)
        with self.assertRaises(TypeError):
            legacy.utc_to_jd(year=2000, month=1, day=1, hour=0, minute=0, second=0)

    def test_leap_second_in_fresh_process(self):
        script = '''
from swisseph import capi, utc_to_jd
for date in ((2016, 12, 31, 23, 59, 60.5), (2017, 1, 1, 0, 0, 0)):
    code, dates, message = utc_to_jd(*date)
    assert code == 0, message
    result = capi.swe_jdet_to_utc(dates[0], capi.SE_GREG_CAL)
    assert result[:5] == date[:5] and abs(result[5] - date[5]) < 0.001, result
'''
        env = os.environ.copy()
        env.pop('SE_EPHE_PATH', None)
        subprocess.run([sys.executable, '-c', script], env=env, check=True)

    def test_data_optional(self):
        data = find_ephemeris_path("sepl_18.se1")
        if data is None:
            self.skipTest('Swiss Ephemeris planetary data unavailable')
        env = os.environ.copy()
        env['SE_EPHE_PATH'] = str(data)
        script = '''
from swisseph import capi
capi.swe_set_ephe_path(None)
flag, _, warning = capi.swe_calc_ut(2451544.5, capi.SE_SUN, capi.SEFLG_SWIEPH)
assert flag & capi.SEFLG_SWIEPH and not warning
code, dates, message = capi.swe_utc_to_jd(2000, 1, 1, 0, 0, 0, capi.SE_GREG_CAL)
assert code == 0 and not message and abs(dates[0] - 2451544.5007428704) < 1e-8
'''
        subprocess.run([sys.executable, '-c', script], env=env, check=True)
