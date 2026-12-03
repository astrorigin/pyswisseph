# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import subprocess
import sys
import unittest

import swisseph
from swisseph import capi, legacy


class HousesExTests(unittest.TestCase):
    def test_tropical_and_interfaces(self):
        for method in ("P", "G", "g", "I"):
            with self.subTest(method=method):
                raw = capi.swe_houses_ex(2451545, 0, 47.37, 8.55, ord(method))
                extended = capi.swe_houses_ex2(2451545, 0, 47.37, 8.55, ord(method))
                plain = capi.swe_houses(2451545, 47.37, 8.55, ord(method))
                self.assertEqual(raw, plain)
                self.assertEqual(extended[:3], raw)
                self.assertEqual(len(raw[1]), 37 if method.lower() == "g" else 13)
                self.assertEqual(
                    swisseph.houses_ex(2451545, 47.37, 8.55, method),
                    (raw[0], raw[1][1:], raw[2]),
                )
                self.assertEqual(
                    swisseph.houses_ex2(2451545, 47.37, 8.55, method),
                    (extended[0], extended[1][1:], extended[2], extended[3][1:],
                     extended[4], extended[5]),
                )
                count = 36 if method == "G" else 12
                self.assertEqual(
                    legacy.houses_ex(2451545, 47.37, 8.55, method.encode()),
                    (raw[1][1:count + 1], raw[2][:8]),
                )
                self.assertEqual(
                    legacy.houses_ex2(2451545, 47.37, 8.55, method.encode()),
                    (extended[1][1:count + 1], extended[2][:8],
                     extended[3][1:count + 1], extended[4][:8]),
                )

    def test_radians_and_sunshine(self):
        for method in ("P", "G", "I"):
            with self.subTest(method=method):
                degrees = capi.swe_houses_ex2(2451545, 0, 47.37, 8.55, ord(method))
                radians = capi.swe_houses_ex2(
                    2451545, capi.SEFLG_RADIANS, 47.37, 8.55, ord(method)
                )
                self.assertEqual((degrees[0], radians[0]), (0, 0))
                for index in (1, 3):
                    for d, r in zip(degrees[index], radians[index]):
                        self.assertAlmostEqual(r, math.radians(d))
                for index in (2, 4):
                    for d, r in zip(degrees[index][:8], radians[index][:8]):
                        self.assertAlmostEqual(r, math.radians(d))
                self.assertEqual(degrees[2][9], radians[2][9])
                if method == "I":
                    self.assertGreater(abs(radians[2][9]), 1)

    def test_sidereal_fresh_process(self):
        script = """
from swisseph import capi
jd, lat, lon = 2451545.0, 47.37, 8.55
tropical = capi.swe_houses_ex(jd, 0, lat, lon, ord("P"))
sidereal = capi.swe_houses_ex(jd, capi.SEFLG_SIDEREAL, lat, lon, ord("P"))
extended = capi.swe_houses_ex2(jd, capi.SEFLG_SIDEREAL, lat, lon, ord("P"))
assert tropical[0] == sidereal[0] == extended[0] == 0
assert tropical[1] != sidereal[1]
assert sidereal == extended[:3]
"""
        subprocess.run([sys.executable, "-c", script], check=True)

    def test_polar_fallback_and_legacy_errors(self):
        for method in ("P", "G", "g"):
            with self.subTest(method=method):
                raw = capi.swe_houses_ex(2451545, 0, 80, 8.55, ord(method))
                extended = capi.swe_houses_ex2(2451545, 0, 80, 8.55, ord(method))
                self.assertEqual(raw[0], -1)
                self.assertEqual(extended[0], -1)
                self.assertTrue(any(raw[1][1:13]))
                self.assertTrue(extended[-1])
                self.assertEqual(swisseph.houses_ex(2451545, 80, 8.55, method)[0], -1)
                self.assertEqual(swisseph.houses_ex2(2451545, 80, 8.55, method)[0], -1)
                with self.assertRaises(legacy.Error):
                    legacy.houses_ex(2451545, 80, 8.55, method.encode())
                with self.assertRaises(legacy.Error):
                    legacy.houses_ex2(2451545, 80, 8.55, method.encode())

    def test_validation_and_legacy_keywords(self):
        self.assertEqual(
            legacy.houses_ex(tjdut=2451545, lat=47, lon=8),
            legacy.houses_ex(2451545, 47, 8, b"P", 0),
        )
        for function in (capi.swe_houses_ex, capi.swe_houses_ex2):
            with self.subTest(function=function), self.assertRaises(ValueError):
                function(2451545, 0, 0, 0, 256)
            with self.assertRaises(TypeError):
                function(tjd_ut=2451545, iflag=0, geolat=0, geolon=0, hsys=80)
        for function in (swisseph.houses_ex, swisseph.houses_ex2):
            with self.subTest(function=function), self.assertRaises(ValueError):
                function(2451545, 91, 0)
            with self.assertRaises(ValueError):
                function(float("nan"), 0, 0)
            with self.assertRaises(ValueError):
                function(2451545, 0, 0, "?")
        for function in (legacy.houses_ex, legacy.houses_ex2):
            with self.subTest(function=function), self.assertRaises(TypeError):
                function(2451545, 0, 0, "P")
