# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import os
import subprocess
import sys
import tempfile
import unittest

from swisseph import capi


class CapiGetOrbitalElementsTests(unittest.TestCase):
    def test_moshier_planet_and_moon(self):
        for body in (capi.SE_MARS, capi.SE_MOON):
            with self.subTest(body=body):
                code, elements, message = capi.swe_get_orbital_elements(
                    2451545.0, body, capi.SEFLG_MOSEPH
                )
                self.assertEqual(code, 0)
                self.assertEqual(message, "")
                self.assertEqual(len(elements), 50)
                self.assertTrue(all(type(value) is float for value in elements))
                self.assertTrue(all(math.isfinite(value) for value in elements))
                self.assertGreater(elements[0], 0)
                self.assertEqual(elements[17:], (0.0,) * 33)
                self.assertAlmostEqual(elements[15], elements[0] * (1 - elements[1]))
                self.assertAlmostEqual(elements[16], elements[0] * (1 + elements[1]))

    def test_invalid_objects(self):
        for body in (capi.SE_SUN, capi.SE_MEAN_NODE):
            with self.subTest(body=body):
                code, elements, message = capi.swe_get_orbital_elements(
                    2451545.0, body, capi.SEFLG_MOSEPH
                )
                self.assertEqual(code, -1)
                self.assertEqual(elements, (0.0,) * 50)
                self.assertIn("not valid", message)

    def test_argument_conversion(self):
        function = capi.swe_get_orbital_elements
        for args in ((), (2451545.0, 1), (2451545.0, 1, 1, 1), ("x", 1, 1),
                     (2451545.0, 1.0, 1)):
            with self.subTest(args=args), self.assertRaises(TypeError):
                function(*args)
        with self.assertRaises(TypeError):
            function(tjd_et=2451545.0, ipl=1, iflag=1)
        with self.assertRaises(OverflowError):
            function(2451545.0, 1 << 100, 0)

    def test_missing_swiss_files_preserves_fallback_message(self):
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

code, elements, message = capi.swe_get_orbital_elements(
    2451545.0, capi.SE_MARS, capi.SEFLG_SWIEPH
)
check(code == 0, (code, message))
check(len(elements) == 50)
check(message and "Moshier" in message, message)
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)
