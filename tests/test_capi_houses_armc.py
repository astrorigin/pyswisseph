# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest

from swisseph import capi


class CapiHousesArmcTests(unittest.TestCase):
    def test_placidus_and_gauquelin(self):
        initial = (0.0,) * 10
        status, cusps, ascmc = capi.swe_houses_armc(120, 47, 23.4, ord("P"), initial)
        self.assertEqual(status, 0)
        self.assertEqual((len(cusps), len(ascmc)), (13, 10))
        self.assertEqual(cusps[0], 0.0)
        self.assertAlmostEqual(ascmc[capi.SE_ARMC], 120)
        self.assertAlmostEqual(cusps[1], ascmc[capi.SE_ASC])
        for code in ("G", "g"):
            status, cusps, _ = capi.swe_houses_armc(120, 47, 23.4, ord(code), initial)
            self.assertEqual(status, 0)
            self.assertEqual(len(cusps), 37)
            status, cusps, _ = capi.swe_houses_armc(120, 80, 23.4, ord(code), initial)
            self.assertEqual(status, -1)
            self.assertEqual(cusps[13:], (0.0,) * 24)

    def test_sunshine_input_saved_state_and_error(self):
        script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

f = capi.swe_houses_armc
empty = (0,) * 9
status, cusps, ascmc = f(120, 47, 23.4, ord("I"), empty + (10,))
check(status == 0 and ascmc[9] == 10, (status, ascmc))
again = f(120, 47, 23.4, ord("I"), empty + (99,))
check(again == (status, cusps, ascmc), again)
status, cusps, ascmc = f(120, 47, 23.4, ord("I"), empty + (25,))
check(status == -1 and cusps == (0.0,) * 13, (status, cusps))
check(ascmc == (0.0,) * 9 + (25.0,), ascmc)
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_arguments(self):
        function = capi.swe_houses_armc
        for ascmc in ((0,) * 9, (0,) * 9 + ("x",), None):
            with self.subTest(ascmc=ascmc), self.assertRaises(TypeError):
                function(120, 47, 23.4, ord("P"), ascmc)
        for code in (-2, 256):
            with self.subTest(code=code), self.assertRaises(ValueError):
                function(120, 47, 23.4, code, (0,) * 10)
        with self.assertRaises(OverflowError):
            function(120, 47, 23.4, 1 << 100, (0,) * 10)
        with self.assertRaises(TypeError):
            function(armc=120, geolat=47, eps=23.4, hsys=80, ascmc=(0,) * 10)
        self.assertEqual(
            function(120, 47, 23.4, ord("P"), (0,) * 10 + (None,)),
            function(120, 47, 23.4, ord("P"), (0,) * 10),
        )
