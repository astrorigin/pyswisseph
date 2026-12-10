# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import tempfile
import unittest
from typing import get_type_hints
from unittest.mock import patch

import swisseph
from ephemeris_data import find_ephemeris_path
from swisseph import capi, constants, legacy
from swisseph.types import HeliocentricCrossingResult


class HelioCrossTests(unittest.TestCase):
    def test_ecl_nut_is_rejected_by_all_layers(self):
        # SWE-011. Isolate a regression that reaches the unbounded solver.
        script = """
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

args = (capi.SE_ECL_NUT, 90, 2451545)
for name in ("helio_cross", "helio_cross_ut"):
    raw = getattr(capi, "swe_" + name)
    pythonic = getattr(swisseph, name)
    historical = getattr(legacy, name)
    for extra in (0, capi.SEFLG_NONUT):
        flags = capi.SEFLG_MOSEPH | extra
        for layer in ("capi", "python", "legacy"):
            try:
                if layer == "capi":
                    raw(*args, flags, 1)
                elif layer == "python":
                    pythonic(*args, flags=flags)
                else:
                    historical(*args, flags)
            except ValueError as exc:
                check("SE_ECL_NUT" in str(exc), (name, layer, flags, exc))
            else:
                raise AssertionError((name, layer, flags))
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=10)

    def test_topocentric_flag_is_rejected_by_all_layers(self):
        # SWE-011. A regression could send Earth into the unbounded solver.
        script = """
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

for name in ("helio_cross", "helio_cross_ut"):
    for body in (capi.SE_EARTH, capi.SE_MARS):
        args = (body, 90, 2451545)
        for extra in (0, capi.SEFLG_HELCTR):
            flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR | extra
            for fn, positional, keywords in (
                (getattr(capi, "swe_" + name), (*args, flags, 1), {}),
                (getattr(swisseph, name), args, {"flags": flags}),
                (getattr(legacy, name), (*args, flags), {}),
            ):
                try:
                    fn(*positional, **keywords)
                except ValueError as exc:
                    check("compatible angular flags" in str(exc), (fn, flags, exc))
                else:
                    raise AssertionError((fn, body, flags))
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=10)

    def test_earth_heliocentric_crossing(self):
        jd, longitude = 2451545.0, 90.0
        for cross, calc in ((capi.swe_helio_cross, capi.swe_calc),
                            (capi.swe_helio_cross_ut, capi.swe_calc_ut)):
            with self.subTest(function=cross.__name__):
                code, crossing, message = cross(
                    capi.SE_EARTH, longitude, jd, capi.SEFLG_MOSEPH, 1,
                )
                self.assertEqual(code, 0, message)
                self.assertGreater(crossing, jd)
                flags, position, message = calc(
                    crossing, capi.SE_EARTH, capi.SEFLG_MOSEPH | capi.SEFLG_HELCTR,
                )
                self.assertGreaterEqual(flags, 0, message)
                self.assertTrue(flags & capi.SEFLG_HELCTR)
                self.assertAlmostEqual(position[0], longitude, places=5)

    def test_sun_block_is_rejected_by_all_layers(self):
        # SWE-011. Bound a regression that enters the native search.
        script = """
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

mask = capi.SEFLG_TEST_PLMOON
for name in ("helio_cross", "helio_cross_ut"):
    for offset in (0, 1, 42, 99):
        args = (capi.SE_PLMOON_OFFSET + offset, 90, 2451545)
        for extra in (0, mask, mask & ~capi.SEFLG_HELCTR, mask & ~capi.SEFLG_ICRS):
            flags = capi.SEFLG_MOSEPH | extra
            for fn, positional, keywords in (
                (getattr(capi, "swe_" + name), (*args, flags, 1), {}),
                (getattr(swisseph, name), args, {"flags": flags}),
                (getattr(legacy, name), (*args, flags), {}),
            ):
                try:
                    fn(*positional, **keywords)
                except ValueError as exc:
                    check("9000 to 9099" in str(exc), (fn, args, flags, exc))
                else:
                    raise AssertionError((fn, args, flags))
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=10)

    def test_center_and_numbered_asteroid_crossings(self):
        mercury_center = capi.SE_PLMOON_OFFSET + 100 * capi.SE_MERCURY + 99
        numbered_pluto = capi.SE_AST_OFFSET + 134340
        jd, longitude = 2451545.0, 90.0
        for cross, calc in ((capi.swe_helio_cross, capi.swe_calc),
                            (capi.swe_helio_cross_ut, capi.swe_calc_ut)):
            for body in (mercury_center, numbered_pluto):
                with self.subTest(function=cross.__name__, body=body):
                    code, crossing, message = cross(
                        body, longitude, jd, capi.SEFLG_MOSEPH, 1,
                    )
                    self.assertEqual(code, 0, message)
                    self.assertGreater(crossing, jd)
                    flags, position, message = calc(
                        crossing, body, capi.SEFLG_MOSEPH | capi.SEFLG_HELCTR,
                    )
                    self.assertGreaterEqual(flags, 0, message)
                    self.assertAlmostEqual(position[0], longitude, places=5)

    def test_io_heliocentric_crossing(self):
        path = find_ephemeris_path("sepl_18.se1", "sat/sepm9501.se1")
        if path is None:
            path = find_ephemeris_path("sepl_18.se1", "sepm9501.se1")
        if path is None:
            self.skipTest("Io and planetary ephemeris files unavailable")
        script = """
import math
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

capi.swe_set_ephe_path(None)
jd = 2451545.0
body = capi.SE_PLMOON_OFFSET + 100 * capi.SE_JUPITER + 1
flags = capi.SEFLG_SWIEPH
for cross, calc in ((capi.swe_helio_cross, capi.swe_calc),
                    (capi.swe_helio_cross_ut, capi.swe_calc_ut)):
    start = calc(jd, body, flags | capi.SEFLG_HELCTR | capi.SEFLG_SPEED)
    target_jd = jd + 0.25
    target = calc(target_jd, body, flags | capi.SEFLG_HELCTR | capi.SEFLG_SPEED)
    for status, values, message in (start, target):
        engine_mask = capi.SEFLG_SWIEPH | capi.SEFLG_JPLEPH | capi.SEFLG_MOSEPH
        check(status >= 0 and status & engine_mask == flags, (status, message))
        check(math.isfinite(values[0]) and math.isfinite(values[3]))
        check(values[3] > 0, values)
    longitude = target[1][0]
    check(abs(longitude - start[1][0]) > 1e-4)
    status, crossing, message = cross(body, longitude, jd, flags, 1)
    check(status == 0 and crossing > jd, (status, crossing, message))
    check(abs(crossing - target_jd) < 1e-5, (target_jd, crossing, message))
"""
        result = subprocess.run(
            [sys.executable, "-c", script],
            env=dict(os.environ, SE_EPHE_PATH=str(path)), timeout=10,
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unknown_body_preserves_native_error(self):
        args = (-2, 90, 2451545)
        flags = capi.SEFLG_MOSEPH
        for name in ("helio_cross", "helio_cross_ut"):
            with self.subTest(function=name):
                raw = getattr(capi, "swe_" + name)
                code, crossing, message = raw(*args, flags, 1)
                self.assertLess(code, 0)
                self.assertIn("illegal planet number", message)
                with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                    getattr(swisseph, name)(*args, flags=flags)
                error = caught.exception
                self.assertEqual((error.return_code, error.xx, error.serr),
                                 (code, (crossing,), message))
                with self.assertRaises(legacy.Error) as caught:
                    getattr(legacy, name)(*args, flags)
                self.assertIn(message, str(caught.exception))

    def test_named_results(self):
        for name in ("helio_cross", "helio_cross_ut"):
            fn = getattr(swisseph, name)
            raw_fn = getattr(capi, "swe_" + name)
            self.assertIs(get_type_hints(fn)["return"], HeliocentricCrossingResult)
            for backwards in (False, True):
                with self.subTest(function=name, backwards=backwards):
                    result = fn(capi.SE_MARS, 90, 2451545,
                                flags=capi.SEFLG_MOSEPH, backwards=backwards)
                    raw = raw_fn(capi.SE_MARS, 90, 2451545,
                                 capi.SEFLG_MOSEPH, -1 if backwards else 1)
                    self.assertIs(type(result), HeliocentricCrossingResult)
                    code, jd, message = result
                    self.assertEqual((result.return_code, result.julian_day,
                                      result.message), raw)
                    self.assertEqual((code, jd, message), raw)
                    self.assertEqual(result[1], jd)
                    self.assertEqual(hash(result), hash(raw))
                    restored = pickle.loads(pickle.dumps(result))
                    self.assertIs(type(restored), HeliocentricCrossingResult)
                    self.assertEqual(restored, result)
            with patch.object(capi, "swe_" + name,
                              return_value=(0, 2451546.0, "fallback warning")):
                self.assertEqual(fn(capi.SE_MARS, 90, 2451545).message,
                                 "fallback warning")
            with patch.object(capi, "swe_" + name,
                              return_value=(-1, 42.0, "failure")):
                with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                    fn(capi.SE_MARS, 90, 2451545)
                self.assertEqual((caught.exception.return_code, caught.exception.xx,
                                  caught.exception.serr), (-1, (42.0,), "failure"))

    def test_directions_and_keywords(self):
        for backwards in (False, True):
            with self.subTest(backwards=backwards):
                result = swisseph.helio_cross(
                    body=constants.SE_MARS, longitude=90, tjd_et=2451545,
                    flags=constants.SEFLG_MOSEPH, backwards=backwards,
                )
                code, crossing, message = capi.swe_helio_cross(
                    constants.SE_MARS, 90, 2451545, constants.SEFLG_MOSEPH,
                    -1 if backwards else 1,
                )
                self.assertEqual(result, (code, crossing, message))
                self.assertEqual(crossing < 2451545, backwards)

    def test_error_preserves_output(self):
        args = (constants.SE_SUN, 90, 2451545, constants.SEFLG_MOSEPH, 1)
        code, crossing, message = capi.swe_helio_cross(*args)
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.helio_cross(args[0], args[1], args[2], flags=args[3])
        error = raised.exception
        self.assertEqual((error.return_code, error.xx, error.serr),
                         (code, (crossing,), message))

    def test_validation(self):
        for index in (1, 2):
            for value in (float("nan"), float("inf"), 10 ** 1000):
                error = OverflowError if value == 10**1000 else ValueError
                args = [constants.SE_MARS, 90, 2451545]
                args[index] = value
                with self.subTest(index=index, value=str(value)[:20]):
                    with self.assertRaises(error):
                        swisseph.helio_cross(*args)
        for flag in (constants.SEFLG_XYZ, constants.SEFLG_EQUATORIAL,
                     constants.SEFLG_RADIANS):
            with self.subTest(flag=flag), self.assertRaises(ValueError):
                swisseph.helio_cross(constants.SE_MARS, 90, 2451545, flags=flag)
        with self.assertRaises(TypeError):
            swisseph.helio_cross(constants.SE_MARS, 90, 2451545, backwards=1)
        with self.assertRaises(OverflowError):
            swisseph.helio_cross(constants.SE_MARS, 90, 2451545, flags=1 << 100)

    def test_fallback_warning(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
import swisseph
from swisseph import constants

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

code, crossing, message = swisseph.helio_cross(constants.SE_MARS, 90, 2451545)
check(code == 0 and crossing > 2451545)
check("Moshier" in message, message)
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)
