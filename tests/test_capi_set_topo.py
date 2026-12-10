# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest

from swisseph import capi


class CapiSetTopoTests(unittest.TestCase):
    def test_requires_three_positional_numbers(self):
        with self.assertRaises(TypeError):
            capi.swe_set_topo(8.55, 47.37)
        with self.assertRaises(TypeError):
            capi.swe_set_topo(geolon=8.55, geolat=47.37, geoalt=400)
        with self.assertRaises(TypeError):
            capi.swe_set_topo("8.55", 47.37, 400)

    def test_topocentric_position_and_close(self):
        script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
args = (2451545.0, capi.SE_MOON, flags)
before = capi.swe_calc_ut(*args)
check(before[0] == -1, before)                  # ERR
check(capi.swe_set_topo(8.55, 47.37, 400) is None)
first = capi.swe_calc_ut(*args)
check(first[0] == flags, first)                 # the flags passed
capi.swe_close()
after_close = capi.swe_calc_ut(*args)
check(after_close[0] == -1, after_close)
check("geographic position has not been set" in after_close[2], after_close)
check(capi.swe_set_topo(-87.65, 41.88, 180) is None)
other = capi.swe_calc_ut(*args)
check(other[0] == flags and other[1] != first[1], other)
"""
        completed = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
