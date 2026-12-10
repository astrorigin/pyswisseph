# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import subprocess
import sys
import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, legacy


class SetInterpolateNutTests(unittest.TestCase):
    def test_interfaces(self):
        with patch.object(capi, 'swe_set_interpolate_nut', return_value=None) as call:
            self.assertIsNone(swisseph.set_interpolate_nut(enabled=True))
            call.assert_called_with(1)
            self.assertIsNone(swisseph.set_interpolate_nut(False))
            call.assert_called_with(0)
        self.assertFalse(hasattr(legacy, 'set_interpolate_nut'))
        for value in (0, 1, None, 'yes'):
            with self.subTest(value=value), self.assertRaises(TypeError):
                swisseph.set_interpolate_nut(value)
        with self.assertRaises(TypeError):
            capi.swe_set_interpolate_nut(do_interpolate=1)
        with self.assertRaises(OverflowError):
            capi.swe_set_interpolate_nut(2**31)

    def test_interpolation_initialization_and_close(self):
        script = '''
import json, sys
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

mode = sys.argv[1]
if mode == 'before_init':
    capi.swe_set_interpolate_nut(1)
else:
    capi.swe_set_ephe_path(None)
    if mode in ('enabled', 'after_close', 'nonzero'):
        capi.swe_set_interpolate_nut(-5 if mode == 'nonzero' else 1)
    if mode == 'after_close':
        capi.swe_close()
# Without swe_set_ephe_path(), libswe's first calculation warns once.
uninitialized = ('Please call swe_set_ephe_path() or swe_set_jplfile() '
                 'before calling swe_calc() or swe_calc_ut()')
for jd in (2451545.0, 2451545.4):
    status, values, message = capi.swe_calc(jd, capi.SE_ECL_NUT, 0)
    first = mode == 'before_init' and jd == 2451545.0
    check(status == 0 and message == (uninitialized if first else ''), (status, message))
    if jd > 2451545:
        print(json.dumps(values[2:4]))
'''
        values = {}
        for mode in ('disabled', 'enabled', 'before_init', 'after_close', 'nonzero'):
            with self.subTest(mode=mode):
                result = subprocess.run([sys.executable, '-c', script, mode], check=True,
                                        capture_output=True, text=True, timeout=60)
                values[mode] = json.loads(result.stdout)
        self.assertEqual(values['before_init'], values['disabled'])
        self.assertEqual(values['after_close'], values['enabled'])
        self.assertEqual(values['nonzero'], values['enabled'])
        differences = [abs(x - y) for x, y in zip(values['enabled'], values['disabled'])]
        self.assertTrue(any(delta > 1e-12 for delta in differences))
        self.assertTrue(all(delta < 3 / 3600000 for delta in differences))

    def test_capi_accepts_nonzero(self):
        # Isolate actual setter calls from other tests' libswe state.
        script = '''
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

check(capi.swe_set_interpolate_nut(2) is None)
check(capi.swe_set_interpolate_nut(0) is None)
'''
        subprocess.run([sys.executable, '-c', script], check=True, timeout=60)
