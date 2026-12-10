# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy


class GetDenumTests(unittest.TestCase):
    def test_interfaces(self):
        with patch.object(capi, 'swe_get_denum', return_value=431) as call:
            self.assertEqual(swisseph.get_denum(), 431)
            call.assert_called_once_with()
        self.assertIsInstance(capi.swe_get_denum(), int)
        with self.assertRaises(TypeError):
            capi.swe_get_denum(1)
        with self.assertRaises(TypeError):
            swisseph.get_denum(1)
        self.assertFalse(hasattr(legacy, 'get_denum'))

    def test_default_and_fallback_in_fresh_process(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env['SE_EPHE_PATH'] = directory
            script = '''
import swisseph
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

check(capi.swe_get_denum() == capi.SE_DE_NUMBER == swisseph.get_denum())
code, _, message = capi.swe_calc_ut(2451545, capi.SE_MARS, capi.SEFLG_SWIEPH)
check(code == capi.SEFLG_MOSEPH and "using Moshier eph." in message, (code, message))
check(capi.swe_get_denum() == capi.SE_DE_NUMBER)
capi.swe_close()
check(capi.swe_get_denum() == capi.SE_DE_NUMBER)
'''
            subprocess.run([sys.executable, '-c', script], env=env, check=True,
                           timeout=60)

    def test_planetary_file_in_fresh_process(self):
        data = find_ephemeris_path("sepl_18.se1")
        if data is None:
            self.skipTest('Swiss Ephemeris planetary data unavailable')
        env = os.environ.copy()
        env['SE_EPHE_PATH'] = str(data)
        script = '''
from swisseph import capi, get_denum

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

check(capi.swe_get_denum() == capi.SE_DE_NUMBER)
capi.swe_set_ephe_path(None)
code, _, message = capi.swe_calc_ut(2451545, capi.SE_MARS, capi.SEFLG_SWIEPH)
check(code & capi.SEFLG_SWIEPH and not message, (code, message))
path, start, end, denum = capi.swe_get_current_file_data(0)
check(path and start <= 2451545 <= end and denum > 0, (path, start, end, denum))
check(capi.swe_get_denum() == get_denum() == denum)
capi.swe_close()
check(capi.swe_get_denum() == capi.SE_DE_NUMBER)
'''
        subprocess.run([sys.executable, '-c', script], env=env, check=True, timeout=60)
