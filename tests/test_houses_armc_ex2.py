# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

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
        self.assertEqual(result, (code, cusps[1:], ascmc, speeds[1:], ascmc_speeds, message))
        self.assertEqual((len(result[1]), len(result[2]), len(result[3]), len(result[4])),
                         (12, 10, 12, 10))

    def test_gauquelin_polar_fallback(self):
        code, cusps, ascmc, speeds, ascmc_speeds, message = (
            swisseph.houses_armc_ex2(120, 80, 23.4, "g")
        )
        self.assertEqual((len(cusps), len(ascmc), len(speeds), len(ascmc_speeds)),
                         (36, 10, 36, 10))
        self.assertEqual(code, -1)
        self.assertTrue(message)
        self.assertEqual(cusps[12:], (0.0,) * 24)
        self.assertEqual(speeds[12:], (0.0,) * 24)

    def test_sunshine_saved_declination(self):
        script = """
import swisseph
first = swisseph.houses_armc_ex2(120, 47, 23.4, "I", sun_declination=10)
second = swisseph.houses_armc_ex2(120, 47, 23.4, "I", sun_declination=99)
assert first == second and first[2][9] == 10 and first[0] == 0
"""
        subprocess.run([sys.executable, "-c", script], check=True)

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
