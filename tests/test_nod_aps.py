# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import os
import subprocess
import sys
import unittest
from unittest.mock import patch

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy


class NodApsTests(unittest.TestCase):
    def test_layers_methods_and_speed(self):
        for suffix in ("", "_ut"):
            raw_fn = getattr(capi, "swe_nod_aps" + suffix)
            py_fn = getattr(swisseph, "nod_aps" + suffix)
            old_fn = getattr(legacy, "nod_aps" + suffix)
            for method in (0, capi.SE_NODBIT_MEAN, capi.SE_NODBIT_OSCU,
                           capi.SE_NODBIT_OSCU_BAR,
                           capi.SE_NODBIT_MEAN | capi.SE_NODBIT_FOPOINT):
                for speed in (0, capi.SEFLG_SPEED):
                    with self.subTest(suffix=suffix, method=method, speed=speed):
                        flags = capi.SEFLG_MOSEPH | speed
                        raw = raw_fn(2451545, capi.SE_MARS, flags, method)
                        self.assertEqual(raw[0], 0, raw[-1])
                        self.assertEqual(raw[-1], "")
                        self.assertTrue(all(len(row) == 6 for row in raw[1:5]))
                        self.assertTrue(all(isinstance(x, float) for row in raw[1:5] for x in row))
                        if not speed:
                            self.assertTrue(all(row[3:] == (0.0,) * 3 for row in raw[1:5]))
                        self.assertEqual(py_fn(2451545, capi.SE_MARS, flags=flags, method=method),
                                         raw)
                        self.assertEqual(old_fn(2451545, legacy.MARS, method, flags), raw[1:5])
            base = raw_fn(2451545, capi.SE_MARS, capi.SEFLG_MOSEPH, capi.SE_NODBIT_MEAN)
            osc = raw_fn(2451545, capi.SE_MARS, capi.SEFLG_MOSEPH, capi.SE_NODBIT_OSCU)
            focus = raw_fn(2451545, capi.SE_MARS, capi.SEFLG_MOSEPH,
                           capi.SE_NODBIT_MEAN | capi.SE_NODBIT_FOPOINT)
            self.assertNotEqual(base[1:5], osc[1:5])
            self.assertEqual(base[1:4], focus[1:4])
            self.assertNotEqual(base[4], focus[4])

    def test_coordinate_flags(self):
        flags = capi.SEFLG_MOSEPH | capi.SEFLG_SPEED
        for suffix in ("", "_ut"):
            fn = getattr(capi, "swe_nod_aps" + suffix)
            deg = fn(2451545, capi.SE_MARS, flags, capi.SE_NODBIT_OSCU)
            rad = fn(2451545, capi.SE_MARS, flags | capi.SEFLG_RADIANS, capi.SE_NODBIT_OSCU)
            xyz = fn(2451545, capi.SE_MARS, flags | capi.SEFLG_XYZ, capi.SE_NODBIT_OSCU)
            self.assertEqual((deg[0], rad[0], xyz[0]), (0, 0, 0))
            for d, r, x in zip(deg[1:5], rad[1:5], xyz[1:5]):
                for idx in (0, 1, 3, 4):
                    self.assertAlmostEqual(math.radians(d[idx]), r[idx], places=10)
                self.assertAlmostEqual(d[2], math.sqrt(sum(v * v for v in x[:3])), places=10)

    def test_ut_matches_tt_with_delta_t(self):
        flags = capi.SEFLG_MOSEPH | capi.SEFLG_SPEED
        delta, message = capi.swe_deltat_ex(2451545, flags)
        self.assertEqual(message, "")
        ut = capi.swe_nod_aps_ut(2451545, capi.SE_MARS, flags, capi.SE_NODBIT_OSCU)
        et = capi.swe_nod_aps(2451545 + delta, capi.SE_MARS, flags, capi.SE_NODBIT_OSCU)
        self.assertEqual(ut, et)

    def test_failure_preserves_outputs(self):
        for suffix in ("", "_ut"):
            raw_fn = getattr(capi, "swe_nod_aps" + suffix)
            py_fn = getattr(swisseph, "nod_aps" + suffix)
            old_fn = getattr(legacy, "nod_aps" + suffix)
            raw = raw_fn(2451545, capi.SE_TRUE_NODE, capi.SEFLG_MOSEPH, 1)
            self.assertEqual(raw[0], -1)
            self.assertEqual(raw[1:5], ((0.0,) * 6,) * 4)
            self.assertIn("not implemented", raw[-1])
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                py_fn(2451545, capi.SE_TRUE_NODE, flags=capi.SEFLG_MOSEPH)
            self.assertEqual((caught.exception.return_code, caught.exception.xx, caught.exception.serr),
                             (raw[0], raw[1:5], raw[-1]))
            with self.assertRaises(legacy.Error) as caught:
                old_fn(2451545, legacy.TRUE_NODE, flags=legacy.FLG_MOSEPH)
            self.assertEqual(str(caught.exception), "swisseph.nod_aps%s: %s" % (suffix, raw[-1]))
            synthetic = (-1, *((float(i),) * 6 for i in range(4)), "failure")
            with patch.object(capi, "swe_nod_aps" + suffix, return_value=synthetic):
                with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                    py_fn(2451545, capi.SE_MARS)
            self.assertEqual((caught.exception.xx, caught.exception.serr), (synthetic[1:5], "failure"))

    def test_defaults_and_validation(self):
        result = (0, *((0.0,) * 6 for _ in range(4)), "")
        for suffix in ("", "_ut"):
            py_fn = getattr(swisseph, "nod_aps" + suffix)
            old_fn = getattr(legacy, "nod_aps" + suffix)
            with patch.object(capi, "swe_nod_aps" + suffix, return_value=result) as call:
                py_fn(2451545, capi.SE_MARS)
                self.assertEqual(call.call_args.args, (2451545.0, capi.SE_MARS,
                                 capi.SEFLG_SWIEPH | capi.SEFLG_SPEED, capi.SE_NODBIT_MEAN))
                old_fn(2451545, legacy.MARS)
                self.assertEqual(call.call_args.args, (2451545, capi.SE_MARS,
                                 capi.SEFLG_SWIEPH | capi.SEFLG_SPEED, capi.SE_NODBIT_MEAN))
            for value in (float("nan"), float("inf"), 10**1000):
                error = OverflowError if value == 10**1000 else ValueError
                with self.assertRaises(error):
                    py_fn(value, capi.SE_MARS)
            with self.assertRaises(TypeError):
                py_fn("2451545", capi.SE_MARS)
            with self.assertRaises(TypeError):
                getattr(capi, "swe_nod_aps" + suffix)(tjd_et=2451545, ipl=4, iflag=4, method=1)
            with self.assertRaises(OverflowError):
                raw_fn = getattr(capi, "swe_nod_aps" + suffix)
                raw_fn(2451545, capi.SE_MARS, 4, 1 << 100)

    def test_swiss_ephemeris_in_fresh_process(self):
        path = find_ephemeris_path("sepl_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris planetary data unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

status, _, message = capi.swe_calc(2451545, capi.SE_MARS, capi.SEFLG_SWIEPH)
check(status & capi.SEFLG_SWIEPH and not message, (status, message))
for f in (capi.swe_nod_aps, capi.swe_nod_aps_ut):
    result = f(2451545, capi.SE_MARS, capi.SEFLG_SWIEPH | capi.SEFLG_SPEED, capi.SE_NODBIT_OSCU)
    check(result[0] == 0 and not result[-1], result)
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
