# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, legacy


class SetLapseRateTests(unittest.TestCase):
    def test_effect_reset_and_close_in_fresh_processes(self):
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
    "capi": capi.swe_set_lapse_rate,
    "pythonic": lambda x: swisseph.set_lapse_rate(lapse_rate=x),
    "legacy": lambda x: legacy.set_lapse_rate(lrate=x),
}
setter = setters[sys.argv[1]]
args = (2460482.5, capi.SE_SUN, None, capi.SEFLG_MOSEPH, capi.SE_CALC_RISE,
        (8.55, 47.37, 400), 1010, 10, -100)
baseline = capi.swe_rise_trans_true_hor(*args)
explicit = capi.swe_refrac_extended(0, 400, 1010, 10, 0.0065, capi.SE_TRUE_TO_APP)
check(baseline[0] == 0, baseline)
check(setter(0.02) is None)
changed = capi.swe_rise_trans_true_hor(*args)
check(changed[0] == 0 and changed[2] != baseline[2], (baseline, changed))
check(capi.swe_refrac_extended(0, 400, 1010, 10, 0.0065, capi.SE_TRUE_TO_APP) == explicit)
capi.swe_close()
check(capi.swe_rise_trans_true_hor(*args)[2] == changed[2])
check(setter(0.0065) is None)
check(capi.swe_rise_trans_true_hor(*args)[2] == baseline[2])
'''
        for layer in ("capi", "pythonic", "legacy"):
            with self.subTest(layer=layer):
                subprocess.run([sys.executable, "-c", script, layer], check=True,
                               timeout=60)

    def test_keyword_forwarding_and_validation(self):
        with patch.object(capi, "swe_set_lapse_rate", return_value=None) as call:
            self.assertIsNone(swisseph.set_lapse_rate(lapse_rate=0.0065))
            call.assert_called_with(0.0065)
            self.assertIsNone(legacy.set_lapse_rate(lrate=0.02))
            call.assert_called_with(0.02)
        for value in (float("nan"), float("inf"), float("-inf"), 10**1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.set_lapse_rate(value)
        with self.assertRaises(TypeError):
            swisseph.set_lapse_rate("0.0065")
        with self.assertRaises(TypeError):
            capi.swe_set_lapse_rate(lapse_rate=0.0065)
        with self.assertRaises(TypeError):
            legacy.set_lapse_rate(lapse_rate=0.0065)
