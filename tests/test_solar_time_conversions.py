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

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy
from swisseph.types import SolarTimeResult


class SolarTimeConversionTests(unittest.TestCase):
    def test_named_results(self):
        for name in ("lat_to_lmt", "lmt_to_lat"):
            function = getattr(swisseph, name)
            raw = getattr(capi, "swe_" + name)
            with self.subTest(name=name):
                self.assertIs(get_type_hints(function)["return"], SolarTimeResult)
                result = function(2451545.0, 8.55)
                expected = raw(2451545.0, 8.55)
                self.assertIs(type(result), SolarTimeResult)
                code, julian_day, message = result
                self.assertEqual((result.return_code, result.julian_day,
                                  result.message), (code, julian_day, message))
                self.assertEqual(result[1], julian_day)
                self.assertEqual(result, expected)
                self.assertEqual(hash(result), hash(expected))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), SolarTimeResult)
                self.assertEqual(restored, result)
                with patch.object(capi, "swe_" + name,
                                  return_value=(0, 42.0, "warning")):
                    self.assertEqual(function(2451545, 0).message, "warning")

    def test_historical_examples(self):
        code, lmt, message = swisseph.lat_to_lmt(tjd_lat=2452275.4978254, geolon=121.34)
        self.assertEqual(code, 0, message)
        self.assertAlmostEqual(lmt, 2452275.500000003, places=6)
        code, lat, message = swisseph.lmt_to_lat(tjd_lmt=2452275.5, geolon=121.34)
        self.assertEqual(code, 0, message)
        self.assertAlmostEqual(lat, 2452275.497825397, places=6)
        self.assertEqual(legacy.lat_to_lmt(tjdlat=2452275.4978254, geolon=121.34), lmt)
        self.assertEqual(legacy.lmt_to_lat(tjdlmt=2452275.5, geolon=121.34), lat)

    def test_round_trip(self):
        for longitude in (-170, -45, 0, 121.34, 180):
            with self.subTest(longitude=longitude):
                code, apparent, message = capi.swe_lmt_to_lat(2451545.0, longitude)
                self.assertEqual(code, 0, message)
                code, mean, message = capi.swe_lat_to_lmt(apparent, longitude)
                self.assertEqual(code, 0, message)
                self.assertAlmostEqual(mean, 2451545.0, places=7)

    def test_validation_and_negative_result(self):
        for name in ("lat_to_lmt", "lmt_to_lat"):
            raw = getattr(capi, "swe_" + name)
            pythonic = getattr(swisseph, name)
            old = getattr(legacy, name)
            with self.subTest(name=name):
                with self.assertRaises(TypeError):
                    raw(tjd_lat=2451545, geolon=0)
                with self.assertRaises(TypeError):
                    raw(2451545)
                for value in (float("nan"), float("inf")):
                    with self.assertRaises(ValueError):
                        pythonic(value, 0)
                    with self.assertRaises(ValueError):
                        pythonic(2451545, value)
                with patch.object(capi, "swe_" + name, return_value=(-1, 42.0, "failure")):
                    with self.assertRaises(swisseph.SwissEphemerisError) as raised:
                        pythonic(2451545, 0)
                    error = raised.exception
                    self.assertEqual((error.return_code, error.xx, error.serr),
                                     (-1, (42.0,), "failure"))
                    with self.assertRaises(legacy.Error) as raised:
                        old(2451545, 0)
                    self.assertEqual(str(raised.exception), "swisseph.%s: failure" % name)

    def test_fallback_and_optional_swiss_files(self):
        with tempfile.TemporaryDirectory() as directory:
            script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

for function in (capi.swe_lat_to_lmt, capi.swe_lmt_to_lat):
    code, result, message = function(2451545.0, 8.55)
    check(code == 0 and isinstance(result, float), (code, result, message))
    check("using Moshier eph." in message, (code, result, message))
"""
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)
        path = find_ephemeris_path("sepl_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris planetary data unavailable")
        env["SE_EPHE_PATH"] = str(path)
        script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

code, _, message = capi.swe_calc(2451545.0, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(code & capi.SEFLG_SWIEPH and not message, (code, message))
for function in (capi.swe_lat_to_lmt, capi.swe_lmt_to_lat):
    code, result, message = function(2451545.0, 8.55)
    check(code == 0 and isinstance(result, float), (code, result, message))
"""
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
