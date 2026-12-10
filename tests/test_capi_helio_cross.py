# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest

from swisseph import capi


class CapiHelioCrossTests(unittest.TestCase):
    def test_forward_and_backward_crossings(self):
        jd = 2451545.0
        target = 90.0
        for direction in (-1, 0, 1):
            with self.subTest(direction=direction):
                code, crossing, message = capi.swe_helio_cross(
                    capi.SE_MARS, target, jd, capi.SEFLG_MOSEPH, direction
                )
                self.assertEqual(code, 0, message)
                self.assertEqual(message, "")
                self.assertIsInstance(crossing, float)
                if direction < 0:
                    self.assertLess(crossing, jd)
                else:
                    self.assertGreater(crossing, jd)
                retcode, coordinates, message = capi.swe_calc(
                    crossing, capi.SE_MARS, capi.SEFLG_MOSEPH | capi.SEFLG_HELCTR
                )
                self.assertGreaterEqual(retcode, 0, message)
                self.assertAlmostEqual(coordinates[0], target, places=5)

    def test_rejected_objects(self):
        for body in (capi.SE_SUN, capi.SE_MOON, capi.SE_MEAN_NODE):
            with self.subTest(body=body):
                code, crossing, message = capi.swe_helio_cross(
                    body, 90.0, 2451545.0, capi.SEFLG_MOSEPH, 1
                )
                self.assertEqual(code, -1)
                self.assertEqual(crossing, 0.0)
                self.assertIn("not possible", message)

    def test_argument_conversion(self):
        function = capi.swe_helio_cross
        for args in ((), (1, 90, 2451545, 4), (1.0, 90, 2451545, 4, 1),
                     (1, "90", 2451545, 4, 1)):
            with self.subTest(args=args), self.assertRaises(TypeError):
                function(*args)
        with self.assertRaises(TypeError):
            function(ipl=1, x2cross=90, jd_et=2451545, iflag=4, dir=1)
        with self.assertRaises(OverflowError):
            function(1 << 100, 90, 2451545, 4, 1)

    def test_fallback_warning(self):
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

code, crossing, message = capi.swe_helio_cross(
    capi.SE_MARS, 90, 2451545, capi.SEFLG_SWIEPH, 1)
check(code == 0 and crossing > 2451545, (code, crossing, message))
check("Moshier" in message, message)
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)
