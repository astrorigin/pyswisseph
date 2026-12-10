# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, legacy


class SetAstroModelsTests(unittest.TestCase):
    def test_defaults_and_interfaces(self):
        with patch.object(capi, 'swe_set_astro_models', return_value=None) as call:
            self.assertIsNone(swisseph.set_astro_models(models='SE2.06'))
            call.assert_called_with('SE2.06', capi.SEFLG_SWIEPH)
            self.assertIsNone(swisseph.set_astro_models('', flags=capi.SEFLG_MOSEPH))
            call.assert_called_with('', capi.SEFLG_MOSEPH)
        self.assertFalse(hasattr(legacy, 'set_astro_models'))
        with self.assertRaises(TypeError):
            capi.swe_set_astro_models(samod='', iflag=4)
        with self.assertRaises(TypeError):
            swisseph.set_astro_models('', 4)

    def test_shared_validation(self):
        for name in ('a\0b', 'a' * 256, '99999999999999999999',
                     '1,99999999999999999999', '1,-1', '7,0,0,0,0,0,0,0',
                     '1,0,0,0,99,0,0,0'):
            for function in (capi.swe_set_astro_models, capi.swe_get_astro_models):
                with self.subTest(name=name[:20], function=function.__name__):
                    with self.assertRaises(ValueError):
                        function(name, capi.SEFLG_MOSEPH)
        for function in (capi.swe_set_astro_models, capi.swe_get_astro_models):
            with self.assertRaises(UnicodeEncodeError):
                function('é', 4)
            with self.assertRaises(TypeError):
                function(None, 4)
            with self.assertRaises(OverflowError):
                function('', 2**31)

    def test_state_in_fresh_process(self):
        script = '''
from swisseph import capi, set_astro_models

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

flags = capi.SEFLG_MOSEPH
check(capi.swe_set_astro_models('1,3,1,1,1,0,0,1', flags) is None)
_, details = capi.swe_get_astro_models('?', flags)
check('1984' in details and 'Williams' in details, details)
check(set_astro_models('SE2.06', flags=flags) is None)
_, details = capi.swe_get_astro_models('?', flags)
check('2016' in details, details)
before = details
capi.swe_set_astro_models('unrecognized', flags)
check(capi.swe_get_astro_models('?', flags)[1] == before)
capi.swe_set_tid_acc(-20)
capi.swe_set_astro_models('SE1.80', flags)
check(capi.swe_get_tid_acc() == capi.SE_TIDAL_DE406)
_, details = capi.swe_get_astro_models('?', flags)
check('2006' in details, details)
capi.swe_set_astro_models('', flags)
_, details = capi.swe_get_astro_models('?', flags)
check('2020' in details, details)
'''
        subprocess.run([sys.executable, '-c', script], check=True, timeout=60)
