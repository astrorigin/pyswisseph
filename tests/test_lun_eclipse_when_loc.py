# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from typing import get_type_hints

import swisseph
from swisseph import capi, legacy
from swisseph.types import LocalLunarEclipseResult


class LunEclipseWhenLocTests(unittest.TestCase):
    def test_named_result(self):
        fn = swisseph.lun_eclipse_when_loc
        self.assertIs(get_type_hints(fn)["return"], LocalLunarEclipseResult)
        for backwards in (False, True):
            with self.subTest(backwards=backwards):
                start, site = 2459884.5, (-122, 37, 0)
                result = fn(start, site, flags=capi.SEFLG_MOSEPH, backwards=backwards)
                raw = capi.swe_lun_eclipse_when_loc(start, capi.SEFLG_MOSEPH,
                                                     site, int(backwards))
                expected = (raw[0], raw[1], raw[2][:11], raw[3])
                self.assertIs(type(result), LocalLunarEclipseResult)
                flags, times, attributes, message = result
                self.assertEqual((result.return_flags, result.julian_days,
                                  result.attributes, result.message), expected)
                self.assertEqual((flags, times, attributes, message), expected)
                self.assertEqual((len(times), len(attributes)), (10, 11))
                self.assertEqual(result[1], times)
                self.assertEqual(hash(result), hash(expected))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), LocalLunarEclipseResult)
                self.assertEqual(restored, result)
        with patch.object(capi, "swe_lun_eclipse_when_loc",
                          return_value=(1, (1.0,) * 10, (2.0,) * 20, "warning")):
            self.assertEqual(fn(2451545, (0, 0, 0)).message, "warning")

    def test_visible_and_directions(self):
        start = 2459884.5
        site = (-122, 37, 0)
        for backwards in (False, True):
            with self.subTest(backwards=backwards):
                code, times, attr, message = capi.swe_lun_eclipse_when_loc(
                    start, capi.SEFLG_MOSEPH, site, int(backwards)
                )
                self.assertTrue(code & capi.SE_ECL_VISIBLE, message)
                self.assertEqual(times[0] < start, backwards)
                self.assertEqual((len(times), len(attr)), (10, 20))
                self.assertEqual(
                    swisseph.lun_eclipse_when_loc(
                        tjd_start=start, geopos=site, flags=capi.SEFLG_MOSEPH,
                        backwards=backwards,
                    ),
                    (code, times, attr[:11], message),
                )
                self.assertEqual(
                    legacy.lun_eclipse_when_loc(
                        tjdut=start, geopos=site, flags=legacy.FLG_MOSEPH,
                        backwards=int(backwards),
                    ),
                    (code, times, attr),
                )
                self.assertEqual(attr[11:], (0.0,) * 9)

    def test_moonset_during_eclipse(self):
        code, times, attr, message = capi.swe_lun_eclipse_when_loc(
            2459884.5, capi.SEFLG_MOSEPH, (-60, 35, 0), 0
        )
        self.assertTrue(code & capi.SE_ECL_VISIBLE, message)
        self.assertAlmostEqual(times[9], 2459891.936, delta=0.01)
        self.assertEqual(times[0], times[9])
        self.assertEqual(times[7], 0.0)
        self.assertEqual(len(attr), 20)
        result = swisseph.lun_eclipse_when_loc(
            2459884.5, (-60, 35, 0), flags=capi.SEFLG_MOSEPH)
        self.assertEqual(result, (code, times, attr[:11], message))
        self.assertEqual(result.julian_days.maximum_julian_day, result.julian_days.moonset_julian_day)
        self.assertEqual(result.julian_days.penumbral_end_julian_day, 0.0)

    def test_errors_and_validation(self):
        code, times, attr, message = capi.swe_lun_eclipse_when_loc(
            2451545, capi.SEFLG_MOSEPH, (0, 0, 25001), 0
        )
        self.assertEqual(code, -1)
        self.assertEqual(times, (0.0,) * 10)
        self.assertEqual(attr, (0.0,) * 20)
        self.assertIn("25000", message)
        with self.assertRaises(legacy.Error) as raised:
            legacy.lun_eclipse_when_loc(2451545, (0, 0, 25001), legacy.FLG_MOSEPH)
        self.assertEqual(str(raised.exception), "swisseph.lun_eclipse_when_loc: " + message)
        with patch.object(capi, "swe_lun_eclipse_when_loc",
                          return_value=(-1, (1.0,) * 10, (2.0,) * 20, "failure")):
            with self.assertRaises(swisseph.SwissEphemerisError) as raised:
                swisseph.lun_eclipse_when_loc(2451545, (0, 0, 0))
        error = raised.exception
        self.assertEqual((error.return_code, error.xx, error.attributes, error.serr),
                         (-1, (1.0,) * 10, (2.0,) * 20, "failure"))
        for position in (None, (0, 0), (0, "x", 0)):
            with self.subTest(position=position), self.assertRaises(TypeError):
                capi.swe_lun_eclipse_when_loc(2451545, 4, position, 0)
        for position in ((0, 91, 0), (0, 0, 25001), (float("nan"), 0, 0)):
            with self.subTest(position=position), self.assertRaises(ValueError):
                swisseph.lun_eclipse_when_loc(2451545, position)
        with self.assertRaises(TypeError):
            swisseph.lun_eclipse_when_loc(2451545, (0, 0, 0), backwards=1)
        with self.assertRaises(TypeError):
            capi.swe_lun_eclipse_when_loc(tjd_start=2451545, ifl=4, geopos=(0, 0, 0), backward=0)

    def test_topocentric_state_and_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd, site = 2459884.5, (-122, 37, 0)
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(8.55, 47.37, 400)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
status, _, _, message = capi.swe_lun_eclipse_when_loc(jd, capi.SEFLG_SWIEPH, site, 0)
check(status & capi.SE_ECL_VISIBLE, (status, message))
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_set_topo(*site)
check(after != before and after == capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1])
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)

    def test_legacy_topo_before_altitude_error(self):
        script = """
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd, site = 2451545.0, (8.55, 47.37, 25001)
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(-70, -30, 0)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
try:
    legacy.lun_eclipse_when_loc(jd, site, flags)
except legacy.Error:
    pass
else:
    raise AssertionError("expected altitude error")
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_set_topo(*site)
check(before != after and after == capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1])
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)
