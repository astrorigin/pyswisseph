# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest

import swisseph
from swisseph import capi, legacy


class GetTidAccTests(unittest.TestCase):
    def test_rejects_arguments(self):
        for function in (capi.swe_get_tid_acc, swisseph.get_tid_acc, legacy.get_tid_acc):
            with self.subTest(function=function):
                with self.assertRaises(TypeError):
                    function(1)
                with self.assertRaises(TypeError):
                    function(value=1)

    def test_current_state_in_fresh_process(self):
        script = """
import swisseph
from swisseph import capi, legacy

def check(expected):
    values = (capi.swe_get_tid_acc(), swisseph.get_tid_acc(), legacy.get_tid_acc())
    assert all(type(value) is float for value in values), values
    assert values == (expected, expected, expected), values

check(0.0)
delta_t, message = capi.swe_deltat_ex(2451545.0, capi.SEFLG_MOSEPH)
assert isinstance(delta_t, float) and not message, (delta_t, message)
check(capi.SE_TIDAL_MOSEPH)
capi.swe_close()
check(capi.SE_TIDAL_DEFAULT)
"""
        subprocess.run([sys.executable, "-c", script], check=True)
