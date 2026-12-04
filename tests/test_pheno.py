# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy


class PhenoTests(unittest.TestCase):
    def test_layers_and_attributes(self):
        for suffix in ("", "_ut"):
            raw_fn = getattr(capi, "swe_pheno" + suffix)
            py_fn = getattr(swisseph, "pheno" + suffix)
            old_fn = getattr(legacy, "pheno" + suffix)
            for body in (capi.SE_SUN, capi.SE_MOON, capi.SE_MARS):
                with self.subTest(suffix=suffix, body=body):
                    code, attr, message = raw_fn(2451545, body, capi.SEFLG_MOSEPH)
                    self.assertTrue(code & capi.SEFLG_MOSEPH, message)
                    self.assertEqual(len(attr), 20)
                    self.assertTrue(all(isinstance(x, float) for x in attr))
                    self.assertEqual(attr[6:], (0.0,) * 14)
                    self.assertGreater(attr[3], 0)
                    if body != capi.SE_SUN:
                        self.assertAlmostEqual(attr[1], (1 + math.cos(math.radians(attr[0]))) / 2)
                        self.assertGreater(attr[2], 0)
                    if body == capi.SE_MOON:
                        self.assertGreater(attr[5], 0)
                    self.assertEqual(py_fn(2451545, body, flags=capi.SEFLG_MOSEPH),
                                     (code, attr, message))
                    self.assertEqual(old_fn(2451545, body, capi.SEFLG_MOSEPH), attr)

    def test_flags_and_ut_to_tt(self):
        flags = capi.SEFLG_MOSEPH | capi.SEFLG_TRUEPOS
        for fn in (capi.swe_pheno, capi.swe_pheno_ut):
            base = fn(2451545, capi.SE_MARS, flags)
            ignored = fn(2451545, capi.SE_MARS, flags | capi.SEFLG_HELCTR | capi.SEFLG_XYZ)
            self.assertEqual(base, ignored)
            self.assertTrue(base[0] & capi.SEFLG_TRUEPOS)
        delta, message = capi.swe_deltat_ex(2451545, flags)
        self.assertEqual(message, "")
        self.assertEqual(capi.swe_pheno_ut(2451545, capi.SE_MOON, flags),
                         capi.swe_pheno(2451545 + delta, capi.SE_MOON, flags))

    def test_lunar_topocentric_parallax(self):
        script = '''
from swisseph import capi
capi.swe_set_topo(8.55, 47.37, 400)
geo = capi.swe_pheno_ut(2451545, capi.SE_MOON, capi.SEFLG_MOSEPH)
topo = capi.swe_pheno_ut(2451545, capi.SE_MOON, capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR)
assert topo[0] & capi.SEFLG_TOPOCTR
assert geo[1][5] > 0 and topo[1][5] > 0 and geo[1][5] != topo[1][5]
'''
        subprocess.run([sys.executable, "-c", script], check=True)

    def test_errors_defaults_and_validation(self):
        for suffix in ("", "_ut"):
            raw_fn = getattr(capi, "swe_pheno" + suffix)
            py_fn = getattr(swisseph, "pheno" + suffix)
            old_fn = getattr(legacy, "pheno" + suffix)
            raw = raw_fn(2451545, 999999, capi.SEFLG_MOSEPH)
            self.assertLess(raw[0], 0)
            self.assertTrue(raw[2])
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                py_fn(2451545, 999999, flags=capi.SEFLG_MOSEPH)
            self.assertEqual((caught.exception.return_code, caught.exception.xx, caught.exception.serr), raw)
            with self.assertRaises(legacy.Error) as caught:
                old_fn(2451545, 999999, capi.SEFLG_MOSEPH)
            self.assertEqual(str(caught.exception), "swisseph.pheno%s: %s" % (suffix, raw[2]))
            with patch.object(capi, "swe_pheno" + suffix,
                              return_value=(-1, (3.0,) * 20, "failed")):
                with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                    py_fn(2451545, capi.SE_MARS)
                self.assertEqual((caught.exception.xx, caught.exception.serr), ((3.0,) * 20, "failed"))
            with patch.object(capi, "swe_pheno" + suffix,
                              return_value=(4, (0.0,) * 20, "warning")) as call:
                self.assertEqual(py_fn(2451545, capi.SE_MARS), (4, (0.0,) * 20, "warning"))
                self.assertEqual(call.call_args.args, (2451545.0, capi.SE_MARS, capi.SEFLG_SWIEPH))
                self.assertEqual(old_fn(2451545, capi.SE_MARS), (0.0,) * 20)
                self.assertEqual(call.call_args.args, (2451545, capi.SE_MARS, capi.SEFLG_SWIEPH))
            for value in (float("nan"), float("inf"), 10**1000):
                error = OverflowError if value == 10**1000 else ValueError
                with self.assertRaises(error):
                    py_fn(value, capi.SE_MARS)
            with self.assertRaises(TypeError):
                raw_fn(tjd_et=2451545, ipl=4, iflag=4)
            with self.assertRaises(OverflowError):
                raw_fn(2451545, 4, 1 << 100)

    def test_fallback_in_fresh_process(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = '''
from swisseph import capi
for fn in (capi.swe_pheno, capi.swe_pheno_ut):
    code, attr, message = fn(2451545, capi.SE_MARS, capi.SEFLG_SWIEPH)
    assert code & capi.SEFLG_MOSEPH and not code & capi.SEFLG_SWIEPH, (code, message)
'''
            subprocess.run([sys.executable, "-c", script], env=env, check=True)

    def test_swiss_ephemeris_in_fresh_process(self):
        path = find_ephemeris_path("sepl_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris planetary data unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
from swisseph import capi
for fn in (capi.swe_pheno, capi.swe_pheno_ut):
    code, attr, message = fn(2451545, capi.SE_MARS, capi.SEFLG_SWIEPH)
    assert code & capi.SEFLG_SWIEPH and not message, (code, message)
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True)
