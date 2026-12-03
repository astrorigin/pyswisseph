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

flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
args = (2451545.0, capi.SE_MOON, flags)
before = capi.swe_calc_ut(*args)
assert before[0] < 0, before
assert capi.swe_set_topo(8.55, 47.37, 400) is None
first = capi.swe_calc_ut(*args)
assert first[0] >= 0, first
capi.swe_close()
after_close = capi.swe_calc_ut(*args)
assert after_close[0] < 0, after_close
assert "geographic position has not been set" in after_close[2], after_close
assert capi.swe_set_topo(-87.65, 41.88, 180) is None
other = capi.swe_calc_ut(*args)
assert other[0] >= 0 and other[1] != first[1], other
"""
        completed = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
