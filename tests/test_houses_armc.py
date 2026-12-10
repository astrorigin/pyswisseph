# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest

import swisseph
from swisseph import capi


class HousesArmcTests(unittest.TestCase):
    def test_defaults_keywords_and_capi(self):
        result = swisseph.houses_armc(armc=120, geolat=47, eps=23.4)
        code, cusps, ascmc = capi.swe_houses_armc(120, 47, 23.4, ord("P"), (0,) * 10)
        self.assertEqual(result, (code, cusps[1:], ascmc))
        self.assertEqual((len(result[1]), len(result[2]), result[0]), (12, 10, 0))

    def test_gauquelin_polar_fallback(self):
        code, cusps, ascmc = swisseph.houses_armc(120, 80, 23.4, "g")
        self.assertEqual((len(cusps), len(ascmc), code), (36, 10, -1))
        self.assertTrue(any(cusps[:12]))
        self.assertEqual(cusps[12:], (0.0,) * 24)

    def test_sunshine_and_saved_declination(self):
        script = """
import swisseph

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

first = swisseph.houses_armc(120, 47, 23.4, "I", sun_declination=10)
second = swisseph.houses_armc(120, 47, 23.4, "I", sun_declination=99)
check(first == second and first[2][9] == 10 and first[0] == 0)
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_validation(self):
        for code in ("I", "i"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                swisseph.houses_armc(120, 47, 23.4, code)
        for value in (-25, 25, float("nan")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                swisseph.houses_armc(120, 47, 23.4, "I", sun_declination=value)
        for args in ((float("inf"), 47, 23.4), (120, 91, 23.4), (120, 47, float("nan"))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                swisseph.houses_armc(*args)
        with self.assertRaises(ValueError):
            swisseph.houses_armc(120, 47, 23.4, "?")
        with self.assertRaises(TypeError):
            swisseph.houses_armc("120", 47, 23.4)
