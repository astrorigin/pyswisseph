# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, legacy


class SetTopoAndSidtimeTests(unittest.TestCase):
    def test_topo_layers_and_close_in_fresh_process(self):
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
    "capi": lambda: capi.swe_set_topo(8.55, 47.37, 400),
    "pythonic": lambda: swisseph.set_topo(longitude=8.55, latitude=47.37, altitude=400),
    "legacy": lambda: legacy.set_topo(lon=8.55, lat=47.37, alt=400),
}
args = (2451545.0, capi.SE_MOON, capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR)
capi.swe_set_ephe_path(None)
check(capi.swe_calc_ut(*args)[0] == -1)         # ERR: no observer
check(setters[sys.argv[1]]() is None)
actual = capi.swe_calc_ut(*args)
check(actual[0] == args[2], actual)             # the flags passed
capi.swe_set_topo(8.55, 47.37, 400)
check(capi.swe_calc_ut(*args) == actual)
# SWE-027: check both the immediate reset and the documented restart sequence.
closers = {"capi": capi.swe_close, "pythonic": swisseph.close,
           "legacy": legacy.close}
check(closers[sys.argv[1]]() is None)
after_close = capi.swe_calc_ut(*args)
check(after_close == (-1, (0.0,) * 6, "geographic position has not been set"),
      after_close)
capi.swe_set_ephe_path(None)
check(capi.swe_calc_ut(*args) == after_close, "observer after restart")
check(setters[sys.argv[1]]() is None)
check(capi.swe_calc_ut(*args) == actual, "restored observer")
'''
        for layer in ("capi", "pythonic", "legacy"):
            with self.subTest(layer=layer):
                subprocess.run([sys.executable, "-c", script, layer], check=True,
                               timeout=60)

    def test_topo_defaults_and_validation(self):
        with patch.object(capi, "swe_set_topo", return_value=None) as call:
            self.assertIsNone(swisseph.set_topo(longitude=8, latitude=47))
            call.assert_called_with(8.0, 47.0, 0.0)
            self.assertIsNone(legacy.set_topo(lon=8, lat=47))
            call.assert_called_with(8, 47, 0.0)
        for position in ((0, 91, 0), (0, -91, 0), (float("nan"), 0, 0),
                         (0, 0, float("inf")), (10**1000, 0, 0)):
            error = OverflowError if position[0] == 10**1000 else ValueError
            with self.subTest(position=str(position)[:25]), self.assertRaises(error):
                swisseph.set_topo(*position)
        with self.assertRaises(TypeError):
            swisseph.set_topo("8", 47)

    def test_sidtime_and_house_armc(self):
        for jd in (2451545.0, 2460482.5, 2415020.5):
            with self.subTest(jd=jd):
                result = capi.swe_sidtime(jd)
                self.assertIsInstance(result, float)
                self.assertGreaterEqual(result, 0)
                self.assertLess(result, 24)
                self.assertEqual(swisseph.sidtime(tjd_ut=jd), result)
                self.assertEqual(legacy.sidtime(tjdut=jd), result)
                status, _, ascmc = capi.swe_houses(jd, 47.0, 0.0, ord("P"))
                self.assertEqual(status, 0)
                self.assertAlmostEqual(ascmc[2], result * 15, places=8)

    def test_sidtime_fixed_delta_t_in_fresh_process(self):
        script = '''
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd = 2451545.0
before = capi.swe_sidtime(jd)
capi.swe_set_delta_t_userdef(100.0)
after = capi.swe_sidtime(jd)
check(before != after, (before, after))
capi.swe_set_delta_t_userdef(capi.SE_DELTAT_AUTOMATIC)
check(capi.swe_sidtime(jd) == before)
'''
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_sidtime_validation(self):
        for jd in (float("nan"), float("inf"), -float("inf"), 10**1000):
            error = OverflowError if jd == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.sidtime(jd)
        with self.assertRaises(TypeError):
            swisseph.sidtime("2451545")
        with self.assertRaises(TypeError):
            capi.swe_sidtime(tjd_ut=2451545)
        with self.assertRaises(TypeError):
            legacy.sidtime(tjd_ut=2451545)
