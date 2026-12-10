# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import subprocess
import sys
import unittest

import swisseph
from swisseph import capi


class HousesArmcEx2Tests(unittest.TestCase):
    def test_default_and_capi(self):
        result = swisseph.houses_armc_ex2(armc=120, geolat=47, eps=23.4)
        code, cusps, ascmc, speeds, ascmc_speeds, message = capi.swe_houses_armc_ex2(
            120, 47, 23.4, ord("P"), (0,) * 10
        )
        self.assertEqual(result, (code, cusps[1:], ascmc, speeds[1:], ascmc_speeds[:8], message))
        self.assertEqual((len(result[1]), len(result[2]), len(result[3]), len(result[4])),
                         (12, 10, 12, 8))

    def test_gauquelin_polar_fallback(self):
        fallback = swisseph.houses_armc_ex2(120, 80, 23.4, "g")
        porphyry = swisseph.houses_armc_ex2(120, 80, 23.4, "O")
        self.assertEqual(porphyry.return_code, 0)
        self.assertEqual(fallback.return_code, -1)
        self.assertTrue(fallback.message)
        self.assertEqual(fallback.cusps, porphyry.cusps + (0.,) * 24)
        self.assertEqual(fallback.cusp_speeds, porphyry.cusp_speeds + (0.,) * 24)
        self.assertEqual(len(fallback.ascmc), 10)
        self.assertEqual(len(fallback.ascmc_speeds), 8)
        restored = pickle.loads(pickle.dumps(fallback))
        self.assertIs(type(restored), swisseph.types.HousesWithSpeedsResult)
        self.assertIs(type(restored.ascmc), swisseph.types.HouseAngles)
        self.assertIs(type(restored.ascmc_speeds), swisseph.types.HouseAngleSpeeds)
        self.assertEqual(restored, fallback)

    def test_sunshine_saved_declination(self):
        script = """
import swisseph

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

for method in ("I", "i"):
    first = swisseph.houses_armc_ex2(120, 47, 23.4, method, sun_declination=10)
    second = swisseph.houses_armc_ex2(120, 47, 23.4, method, sun_declination=99)
    check(first == second and first.ascmc.sunshine_solar_declination == 10)
    check(first.return_code == 0)
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_validation(self):
        for code in ("I", "i"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                swisseph.houses_armc_ex2(120, 47, 23.4, code)
        for value in (-25, 25, float("nan")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                swisseph.houses_armc_ex2(120, 47, 23.4, "I", sun_declination=value)
        for args in ((float("inf"), 47, 23.4), (120, 91, 23.4), (120, 47, float("nan"))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                swisseph.houses_armc_ex2(*args)
        with self.assertRaises(ValueError):
            swisseph.houses_armc_ex2(120, 47, 23.4, "?")
        with self.assertRaises(TypeError):
            swisseph.houses_armc_ex2("120", 47, 23.4)
