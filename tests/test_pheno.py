# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import os
import pickle
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from typing import get_type_hints

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy
from swisseph.types import PhenomenaResult, PlanetaryPhenomena


class PhenoTests(unittest.TestCase):
    def test_named_result(self):
        for suffix in ("", "_ut"):
            fn = getattr(swisseph, "pheno" + suffix)
            raw_fn = getattr(capi, "swe_pheno" + suffix)
            with self.subTest(suffix=suffix):
                self.assertIs(get_type_hints(fn)["return"], PhenomenaResult)
                result = fn(2451545, capi.SE_MOON, flags=capi.SEFLG_MOSEPH)
                raw = raw_fn(2451545, capi.SE_MOON, capi.SEFLG_MOSEPH)
                self.assertIs(type(result), PhenomenaResult)
                flags, attributes, message = result
                self.assertIs(type(attributes), PlanetaryPhenomena)
                expected = (raw[0], raw[1][:6], raw[2])
                self.assertEqual((result.return_flags, result.attributes,
                                  result.message), expected)
                self.assertEqual((flags, attributes, message), expected)
                self.assertTrue(result.return_flags & capi.SEFLG_MOSEPH)
                self.assertEqual(len(result.attributes), 6)
                self.assertEqual(result[1], attributes)
                self.assertEqual(hash(result), hash(expected))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), PhenomenaResult)
                self.assertIs(type(restored.attributes), PlanetaryPhenomena)
                self.assertEqual(restored, result)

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
                                     (code, attr[:6], message))
                    self.assertEqual(old_fn(2451545, body, capi.SEFLG_MOSEPH), attr)

    def test_inapplicable_fields(self):
        for fn in (swisseph.pheno, swisseph.pheno_ut):
            for body in (capi.SE_SUN, capi.SE_EARTH):
                with self.subTest(function=fn.__name__, body=body):
                    a = fn(2451545, body, flags=capi.SEFLG_MOSEPH).attributes
                    self.assertEqual((a.phase_angle, a.illuminated_fraction,
                                      a.elongation, a.lunar_parallax), (0.,) * 4)
            self.assertEqual(fn(2451545, capi.SE_EARTH, flags=capi.SEFLG_MOSEPH)
                             .attributes.apparent_diameter, 180.)
            node = fn(2451545, capi.SE_MEAN_NODE, flags=capi.SEFLG_MOSEPH).attributes
            self.assertEqual((node.apparent_diameter, node.magnitude), (0., 0.))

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
        self.assertEqual(swisseph.pheno_ut(2451545, capi.SE_MOON, flags=flags),
                         swisseph.pheno(2451545 + delta, capi.SE_MOON, flags=flags))

    def test_lunar_topocentric_parallax(self):
        script = '''
import swisseph
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

capi.swe_set_topo(8.55, 47.37, 400)
for raw_fn, fn in ((capi.swe_pheno, swisseph.pheno),
                   (capi.swe_pheno_ut, swisseph.pheno_ut)):
    geo = fn(2451545, capi.SE_MOON, flags=capi.SEFLG_MOSEPH)
    flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
    topo = fn(2451545, capi.SE_MOON, flags=flags)
    raw = raw_fn(2451545, capi.SE_MOON, flags)
    check(topo.return_flags & capi.SEFLG_TOPOCTR)
    check(topo.attributes.lunar_parallax == raw[1][5])
    check(geo.attributes.lunar_parallax > 0 and topo.attributes.lunar_parallax > 0)
    check(geo.attributes.lunar_parallax != topo.attributes.lunar_parallax)
'''
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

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
                              return_value=(4, tuple(map(float, range(20))), "warning")) as call:
                result = py_fn(2451545, capi.SE_MARS)
                a = result.attributes
                self.assertEqual((a.phase_angle, a.illuminated_fraction, a.elongation,
                                  a.apparent_diameter, a.magnitude, a.lunar_parallax),
                                 (0., 1., 2., 3., 4., 5.))
                self.assertEqual(result, (4, (0., 1., 2., 3., 4., 5.), "warning"))
                self.assertEqual((result.return_flags, result.message), (4, "warning"))
                self.assertEqual(call.call_args.args, (2451545.0, capi.SE_MARS, capi.SEFLG_SWIEPH))
                self.assertEqual(old_fn(2451545, capi.SE_MARS), tuple(map(float, range(20))))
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
import swisseph
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

for fn, py_fn in ((capi.swe_pheno, swisseph.pheno),
                  (capi.swe_pheno_ut, swisseph.pheno_ut)):
    code, attr, message = fn(2451545, capi.SE_MARS, capi.SEFLG_SWIEPH)
    check(code & capi.SEFLG_MOSEPH and not code & capi.SEFLG_SWIEPH, (code, message))
    result = py_fn(2451545, capi.SE_MARS, flags=capi.SEFLG_SWIEPH)
    check(result == (code, attr[:6], message) and result.return_flags == code)
'''
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)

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

for fn in (capi.swe_pheno, capi.swe_pheno_ut):
    code, attr, message = fn(2451545, capi.SE_MARS, capi.SEFLG_SWIEPH)
    check(code & capi.SEFLG_SWIEPH and not message, (code, message))
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
