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
                     extended[4][:8], extended[5]),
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
        for method in ("P", "G", "I", "i"):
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
                if method in ("I", "i"):
                    self.assertGreater(abs(radians[2][9]), 1)
                for flags, raw in ((0, degrees), (capi.SEFLG_RADIANS, radians)):
                    plain = swisseph.houses_ex(2451545, 47.37, 8.55, method, flags)
                    extended = swisseph.houses_ex2(2451545, 47.37, 8.55, method, flags)
                    self.assertEqual(plain, (0, raw[1][1:], raw[2]))
                    self.assertEqual(extended.ascmc, plain.ascmc)
                    self.assertEqual(extended.ascmc_speeds, raw[4][:8])
                    self.assertEqual(extended.cusp_speeds, raw[3][1:])
                    self.assertEqual(extended.ascmc.sunshine_solar_declination,
                                     degrees[2][9])

    def test_sidereal_house_codes_and_native_slots(self):
        """SWE-028: preserve the requested code and native array contents."""
        self.addCleanup(capi.swe_close)
        capi.swe_set_ephe_path(None)
        site = (2451545.0, 47.0, 8.0)
        for projection in (0, capi.SE_SIDBIT_ECL_T0, capi.SE_SIDBIT_SSY_PLANE):
            capi.swe_set_sid_mode(capi.SE_SIDM_LAHIRI | projection, 0, 0)
            for unit in (0, capi.SEFLG_RADIANS):
                flags = capi.SEFLG_SIDEREAL | unit
                for code in ("N", "n", "W", "P", "I", "i"):
                    with self.subTest(projection=projection, flags=flags, code=code):
                        args = (site[0], flags, *site[1:], ord(code))
                        raw = capi.swe_houses_ex2(*args)
                        status, cusps, angles, speeds, rates, message = raw
                        self.assertEqual((status, message), (0, ""))
                        self.assertEqual(tuple(map(len, raw[1:5])), (13, 10, 13, 10))
                        self.assertEqual(capi.swe_houses_ex(*args), raw[:3])
                        plain = swisseph.houses_ex(*site, code, flags)
                        full = swisseph.houses_ex2(*site, code, flags)
                        self.assertEqual(plain, (0, cusps[1:], angles))
                        self.assertEqual(full, (*plain, speeds[1:], rates[:8], ""))
                        for result in (plain, full):
                            self.assertEqual(result.ascmc.reserved_8, angles[8])
                            self.assertEqual(result.ascmc.sunshine_solar_declination, angles[9])
                        old = (*site, code.encode("ascii"), flags)
                        self.assertEqual(legacy.houses_ex(*old), (cusps[1:], angles[:8]))
                        self.assertEqual(legacy.houses_ex2(*old),
                                         (cusps[1:], angles[:8], speeds[1:], rates[:8]))

    def test_sidereal_fresh_process(self):
        script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd, lat, lon = 2451545.0, 47.37, 8.55
tropical = capi.swe_houses_ex(jd, 0, lat, lon, ord("P"))
sidereal = capi.swe_houses_ex(jd, capi.SEFLG_SIDEREAL, lat, lon, ord("P"))
extended = capi.swe_houses_ex2(jd, capi.SEFLG_SIDEREAL, lat, lon, ord("P"))
check(tropical[0] == sidereal[0] == extended[0] == 0)
check(tropical[1] != sidereal[1])
check(sidereal == extended[:3])
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_polar_fallback_and_legacy_errors(self):
        porphyry = swisseph.houses_ex2(2451545, 80, 8.55, "O")
        self.assertEqual(porphyry.return_code, 0)
        for method in ("P", "K", "G", "g"):
            with self.subTest(method=method):
                raw = capi.swe_houses_ex(2451545, 0, 80, 8.55, ord(method))
                extended = capi.swe_houses_ex2(2451545, 0, 80, 8.55, ord(method))
                self.assertEqual(raw[0], -1)
                self.assertEqual(extended[0], -1)
                self.assertTrue(any(raw[1][1:13]))
                self.assertTrue(extended[-1])
                self.assertEqual(swisseph.houses_ex(2451545, 80, 8.55, method)[0], -1)
                result = swisseph.houses_ex2(2451545, 80, 8.55, method)
                self.assertEqual(result.return_code, -1)
                self.assertEqual(result.message, extended[-1])
                self.assertEqual(result.cusps[:12], porphyry.cusps)
                self.assertEqual(result.cusp_speeds[:12], porphyry.cusp_speeds)
                self.assertEqual(result.ascmc, porphyry.ascmc)
                self.assertEqual(result.ascmc_speeds, porphyry.ascmc_speeds)
                if method.upper() == "G":
                    self.assertEqual(result.cusps[12:], (0.,) * 24)
                    self.assertEqual(result.cusp_speeds[12:], (0.,) * 24)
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
