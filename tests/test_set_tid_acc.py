# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, constants, legacy


class SetTidAccTests(unittest.TestCase):
    def test_manual_automatic_and_resets_in_fresh_processes(self):
        script = '''
import sys
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

setters = {
    "capi": capi.swe_set_tid_acc,
    "pythonic": lambda x: swisseph.set_tid_acc(acceleration=x),
    "legacy": lambda x: legacy.set_tid_acc(acc=x),
}
setter = setters[sys.argv[1]]
directory = sys.argv[2]
# A setter call alone does not initialize libswe.
check(setter(-30.0) is None)
check(capi.swe_get_tid_acc() == -30.0)
capi.swe_set_sid_mode(capi.SE_SIDM_FAGAN_BRADLEY, 0, 0)
check(capi.swe_get_tid_acc() == capi.SE_TIDAL_DEFAULT)
check(setter(-20.0) is None)
delta1, _ = capi.swe_deltat_ex(1000000, capi.SEFLG_MOSEPH)
check(capi.swe_get_tid_acc() == -20.0)
check(setter(-30.0) is None)
delta2, _ = capi.swe_deltat_ex(1000000, capi.SEFLG_MOSEPH)
check(delta1 != delta2 and capi.swe_get_tid_acc() == -30.0)
check(setter(capi.SE_TIDAL_AUTOMATIC) is None)
check(capi.swe_get_tid_acc() == capi.SE_TIDAL_DEFAULT)
capi.swe_deltat_ex(1000000, capi.SEFLG_MOSEPH)
check(capi.swe_get_tid_acc() == capi.SE_TIDAL_DE404)
for reset in (lambda: capi.swe_close(),
              lambda: capi.swe_set_ephe_path(directory),
              lambda: capi.swe_set_jpl_file("absent.eph")):
    setter(-30.0)
    check(capi.swe_get_tid_acc() == -30.0)
    reset()
    check(capi.swe_get_tid_acc() != -30.0)
    capi.swe_deltat_ex(1000000, capi.SEFLG_MOSEPH)
    check(capi.swe_get_tid_acc() == capi.SE_TIDAL_DE404)
'''
        with tempfile.TemporaryDirectory() as directory:
            for layer in ("capi", "pythonic", "legacy"):
                with self.subTest(layer=layer):
                    subprocess.run([sys.executable, "-c", script, layer, directory], check=True,
                                   timeout=60)

    def test_keyword_forwarding_and_validation(self):
        with patch.object(capi, "swe_set_tid_acc", return_value=None) as call:
            self.assertIsNone(swisseph.set_tid_acc(acceleration=-25.8))
            call.assert_called_with(-25.8)
            self.assertIsNone(swisseph.set_tid_acc(constants.SE_TIDAL_AUTOMATIC))
            call.assert_called_with(float(constants.SE_TIDAL_AUTOMATIC))
            self.assertIsNone(legacy.set_tid_acc(acc=-25.8))
            call.assert_called_with(-25.8)
        for value in (float("nan"), float("inf"), -float("inf"), 10**1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.set_tid_acc(value)
        with self.assertRaises(TypeError):
            swisseph.set_tid_acc("-25")
        with self.assertRaises(TypeError):
            capi.swe_set_tid_acc(t_acc=-25)
        with self.assertRaises(TypeError):
            legacy.set_tid_acc(acceleration=-25)
