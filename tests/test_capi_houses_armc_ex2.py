# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import subprocess
import sys
import unittest

from swisseph import capi


class CapiHousesArmcEx2Tests(unittest.TestCase):
    def test_positions_and_speeds(self):
        initial = (0.0,) * 10
        code, cusps, ascmc, cusp_speed, ascmc_speed, message = (
            capi.swe_houses_armc_ex2(120, 47, 23.4, ord("P"), initial)
        )
        simple_code, simple_cusps, simple_ascmc = capi.swe_houses_armc(
            120, 47, 23.4, ord("P"), initial
        )
        self.assertEqual((code, cusps, ascmc), (simple_code, simple_cusps, simple_ascmc))
        self.assertEqual(message, "")
        self.assertEqual((len(cusp_speed), len(ascmc_speed)), (13, 10))
        self.assertEqual(cusp_speed[0], 0.0)
        self.assertTrue(all(math.isfinite(value) for value in cusp_speed + ascmc_speed))
        self.assertAlmostEqual(cusp_speed[1], ascmc_speed[capi.SE_ASC])
        self.assertAlmostEqual(cusp_speed[10], ascmc_speed[capi.SE_MC])
        self.assertGreater(abs(cusp_speed[1]), 1)

    def test_gauquelin_and_polar_fallback(self):
        for method in ("G", "g"):
            with self.subTest(method=method):
                result = capi.swe_houses_armc_ex2(120, 47, 23.4, ord(method), (0,) * 10)
                self.assertEqual(result[0], 0, result[-1])
                self.assertEqual((len(result[1]), len(result[3])), (37, 37))
                result = capi.swe_houses_armc_ex2(120, 80, 23.4, ord(method), (0,) * 10)
                self.assertEqual(result[0], -1)
                self.assertEqual(result[1][13:], (0.0,) * 24)
                self.assertEqual(result[3][13:], (0.0,) * 24)
                self.assertTrue(result[-1])

    def test_sunshine_declination_and_error(self):
        script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

f = capi.swe_houses_armc_ex2
initial = (0,) * 9
first = f(120, 47, 23.4, ord("I"), initial + (10,))
check(first[0] == 0 and first[2][9] == 10, first)
check(f(120, 47, 23.4, ord("I"), initial + (99,)) == first)
error = f(120, 47, 23.4, ord("I"), initial + (25,))
check(error[0] == -1 and "declination" in error[5], error)
check(error[1] == (0.0,) * 13 and error[3] == (0.0,) * 13)
check(error[2] == (0.0,) * 9 + (25.0,) and error[4] == (0.0,) * 10)
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_arguments(self):
        f = capi.swe_houses_armc_ex2
        for value in ((0,) * 9, (0,) * 9 + ("x",), None):
            with self.subTest(value=value), self.assertRaises(TypeError):
                f(120, 47, 23.4, ord("P"), value)
        for code in (-2, 256):
            with self.subTest(code=code), self.assertRaises(ValueError):
                f(120, 47, 23.4, code, (0,) * 10)
        with self.assertRaises(TypeError):
            f(armc=120, geolat=47, eps=23.4, hsys=80, ascmc=(0,) * 10)
        with self.assertRaises(OverflowError):
            f(120, 47, 23.4, 1 << 100, (0,) * 10)
