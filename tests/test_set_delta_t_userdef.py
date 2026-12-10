# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, constants, legacy


class SetDeltaTUserdefTests(unittest.TestCase):
    def test_state_and_automatic_reset_in_fresh_processes(self):
        script = '''
import swisseph
from swisseph import capi, legacy, constants

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

setters = {
    "capi": capi.swe_set_delta_t_userdef,
    "pythonic": lambda x: swisseph.set_delta_t_userdef(delta_t=x),
    "legacy": lambda x: legacy.set_delta_t_userdef(acc=x),
}
setter = setters[__import__("sys").argv[1]]
jd, flags, value = 2451545.0, capi.SEFLG_MOSEPH, 0.125
automatic, _ = capi.swe_deltat_ex(jd, flags)
check(automatic != value)
check(setter(value) is None)
check(capi.swe_deltat(jd) == value)
check(capi.swe_deltat_ex(jd, flags)[0] == value)
check(swisseph.deltat(jd) == value)
check(swisseph.deltat_ex(jd, flags)[0] == value)
ut = capi.swe_calc_ut(jd, capi.SE_MARS, flags)
et = capi.swe_calc(jd + value, capi.SE_MARS, flags)
check(ut == et, (ut, et))
capi.swe_close()
check(capi.swe_deltat_ex(jd, flags)[0] == value)
check(setter(constants.SE_DELTAT_AUTOMATIC) is None)
check(capi.swe_deltat_ex(jd, flags)[0] == automatic)
check(setter(0.0) is None)
check(capi.swe_deltat_ex(jd, flags)[0] == 0.0)
check(setter(-0.25) is None)
check(capi.swe_deltat_ex(jd, flags)[0] == -0.25)
'''
        for layer in ("capi", "pythonic", "legacy"):
            with self.subTest(layer=layer):
                subprocess.run([sys.executable, "-c", script, layer], check=True,
                               timeout=60)

    def test_keyword_forwarding_and_validation(self):
        with patch.object(capi, "swe_set_delta_t_userdef", return_value=None) as call:
            self.assertIsNone(swisseph.set_delta_t_userdef(delta_t=0.5))
            call.assert_called_with(0.5)
            self.assertIsNone(legacy.set_delta_t_userdef(acc=0.25))
            call.assert_called_with(0.25)
            self.assertIsNone(swisseph.set_delta_t_userdef(constants.SE_DELTAT_AUTOMATIC))
            call.assert_called_with(constants.SE_DELTAT_AUTOMATIC)
        for value in (float("nan"), float("inf"), float("-inf"), 10**1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.set_delta_t_userdef(value)
        with self.assertRaises(TypeError):
            swisseph.set_delta_t_userdef("0.5")
        with self.assertRaises(TypeError):
            capi.swe_set_delta_t_userdef(dt=0.5)
        with self.assertRaises(TypeError):
            legacy.set_delta_t_userdef(delta_t=0.5)
