# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import unittest
from unittest.mock import patch
from typing import get_type_hints

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy
from swisseph.types import SolarEclipseCircumstances


class SolEclipseHowTests(unittest.TestCase):
    def test_named_circumstances(self):
        fn = swisseph.sol_eclipse_how
        self.assertIs(get_type_hints(fn)["return"], SolarEclipseCircumstances)
        jd = 2460409.262
        for site in ((-104.2, 25.25, 0), (8.55, 47.37, 400)):
            with self.subTest(site=site):
                result = fn(jd, site, flags=capi.SEFLG_MOSEPH)
                raw = capi.swe_sol_eclipse_how(jd, capi.SEFLG_MOSEPH, site)
                expected = (raw[0], raw[1][:11], raw[2])
                self.assertIs(type(result), SolarEclipseCircumstances)
                flags, attributes, message = result
                self.assertEqual((result.return_flags, result.attributes,
                                  result.message), expected)
                self.assertEqual((flags, attributes, message), expected)
                self.assertEqual(len(attributes), 11)
                if flags == 0:
                    self.assertEqual(attributes[:4], (0.0,) * 4)
                    self.assertEqual(attributes[8:11], (0.0,) * 3)
                    self.assertLess(attributes[6], 0)
                    self.assertGreater(attributes[7], 0)
                self.assertEqual(result[1], attributes)
                self.assertEqual(hash(result), hash(expected))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), SolarEclipseCircumstances)
                self.assertEqual(restored, result)
        with patch.object(capi, "swe_sol_eclipse_how",
                          return_value=(0, (1.0,) * 20, "warning")):
            result = fn(2451545, (0, 0, 0))
            self.assertEqual((result.return_flags, result.attributes, result.message),
                             (0, (1.0,) * 11, "warning"))

    def test_visible_and_hidden(self):
        jd = 2460409.262
        for site, visible in (((-104.2, 25.25, 0), True), ((8.55, 47.37, 400), False)):
            with self.subTest(site=site):
                code, attributes, message = capi.swe_sol_eclipse_how(jd, capi.SEFLG_MOSEPH, site)
                self.assertEqual(code != 0, visible)
                self.assertEqual(len(attributes), 20)
                self.assertTrue(all(isinstance(x, float) for x in attributes))
                self.assertEqual(attributes[11:], (0.0,) * 9)
                if visible:
                    self.assertTrue(code & capi.SE_ECL_TOTAL)
                    self.assertGreater(attributes[0], 1)
                    self.assertEqual(attributes[9:11], (139.0, 30.0))
                else:
                    self.assertEqual(attributes[:4], (0.0,) * 4)
                    self.assertEqual(attributes[8:11], (0.0,) * 3)
                    self.assertLess(attributes[6], 0)
                    self.assertGreater(attributes[7], 0)
                self.assertEqual(swisseph.sol_eclipse_how(
                    tjd_ut=jd, geopos=site, flags=capi.SEFLG_MOSEPH
                ), (code, attributes[:11], message))
                self.assertEqual(legacy.sol_eclipse_how(
                    tjdut=jd, geopos=site, flags=legacy.FLG_MOSEPH
                ), (code, attributes))

    def test_errors_and_validation(self):
        jd, site = 2451545.0, (0, 0, 25001)
        code, attributes, message = capi.swe_sol_eclipse_how(jd, capi.SEFLG_MOSEPH, site)
        self.assertEqual((code, attributes), (-1, (0.0,) * 20))
        self.assertIn("25000", message)
        with self.assertRaises(legacy.Error) as caught:
            legacy.sol_eclipse_how(jd, site, legacy.FLG_MOSEPH)
        self.assertEqual(str(caught.exception), "swisseph.sol_eclipse_how: " + message)
        with patch.object(capi, "swe_sol_eclipse_how", return_value=(-1, (3.0,) * 20, "failure")):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.sol_eclipse_how(jd, (0, 0, 0))
        self.assertEqual((caught.exception.return_code, caught.exception.xx, caught.exception.serr),
                         (-1, (3.0,) * 20, "failure"))
        for position in (None, (0, 0), (0, "x", 0)):
            with self.subTest(position=position), self.assertRaises(TypeError):
                capi.swe_sol_eclipse_how(jd, 4, position)
        for position in ((0, 91, 0), (0, 0, 25001), (float("nan"), 0, 0)):
            with self.subTest(position=position), self.assertRaises(ValueError):
                swisseph.sol_eclipse_how(jd, position)
        with self.assertRaises(TypeError):
            capi.swe_sol_eclipse_how(tjd_ut=jd, ifl=4, geopos=(0, 0, 0))
        with self.assertRaises(OverflowError):
            capi.swe_sol_eclipse_how(jd, 1 << 100, (0, 0, 0))
        with patch.object(capi, "swe_sol_eclipse_how", return_value=(0, (0.0,) * 20, "")) as call:
            swisseph.sol_eclipse_how(jd, (0, 0, 0))
            self.assertEqual(call.call_args.args, (jd, capi.SEFLG_SWIEPH, (0.0, 0.0, 0.0)))
            legacy.sol_eclipse_how(jd, (0, 0, 0))
            self.assertEqual(call.call_args.args[1], capi.SEFLG_SWIEPH)

    def test_topocentric_state_and_legacy_pre_call(self):
        script = '''
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd, site = 2451545.0, (8.55, 47.37, 400)
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(-70, -30, 0)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_sol_eclipse_how(jd, capi.SEFLG_MOSEPH, site)
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_set_topo(*site)
check(before != after and after == capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1])
bad = (8.55, 47.37, 25001)
capi.swe_set_topo(-70, -30, 0)
try:
    legacy.sol_eclipse_how(jd, bad, flags)
except legacy.Error:
    pass
else:
    raise AssertionError("expected altitude error")
after_error = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_set_topo(*bad)
check(after_error == capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1])
'''
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_swiss_ephemeris_optional(self):
        data = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if data is None:
            self.skipTest("Swiss Ephemeris planetary and Moon data unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(data)
        script = '''
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

status, _, warning = capi.swe_calc(2460409.262, capi.SE_MOON, capi.SEFLG_SWIEPH)
check(status & capi.SEFLG_SWIEPH and not warning)
code, attr, message = capi.swe_sol_eclipse_how(2460409.262, capi.SEFLG_SWIEPH, (-104.2, 25.25, 0))
check(code & capi.SE_ECL_TOTAL and not message, (code, message))
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
