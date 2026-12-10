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

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

def check_tid_acc(expected):
    values = (capi.swe_get_tid_acc(), swisseph.get_tid_acc(), legacy.get_tid_acc())
    check(all(type(value) is float for value in values), values)
    check(values == (expected, expected, expected), values)

check_tid_acc(0.0)
delta_t, message = capi.swe_deltat_ex(2451545.0, capi.SEFLG_MOSEPH)
check(isinstance(delta_t, float) and not message, (delta_t, message))
check_tid_acc(capi.SE_TIDAL_MOSEPH)
capi.swe_close()
check_tid_acc(capi.SE_TIDAL_DEFAULT)
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)
