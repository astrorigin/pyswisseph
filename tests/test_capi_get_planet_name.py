# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from swisseph import capi


class CapiGetPlanetNameTests(unittest.TestCase):
    def test_known_objects_and_aliases(self):
        self.assertEqual(capi.swe_get_planet_name(capi.SE_SUN), "Sun")
        self.assertEqual(capi.swe_get_planet_name(capi.SE_NEPTUNE), "Neptune")
        self.assertEqual(capi.swe_get_planet_name(capi.SE_AST_OFFSET + 134340), "Pluto")
        self.assertEqual(capi.swe_get_planet_name(capi.SE_AST_OFFSET + 2060), "Chiron")

    def test_argument_validation(self):
        function = capi.swe_get_planet_name
        for args in ((), (1, 2), (1.0,)):
            with self.subTest(args=args), self.assertRaises(TypeError):
                function(*args)
        with self.assertRaises(TypeError):
            function(ipl=0)
        with self.assertRaises(OverflowError):
            function(1 << 100)

    def test_unknown_objects_and_asteroid_names_file(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "seasnam.txt").write_text(
                "(54321) Example asteroid\n", encoding="ascii"
            )
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

capi.swe_calc(2451545.0, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(capi.swe_get_planet_name(-123) == "-123")
check(capi.swe_get_planet_name(capi.SE_AST_OFFSET + 54321) == "Example asteroid")
check("not found" in capi.swe_get_planet_name(capi.SE_AST_OFFSET + 54322))
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)
