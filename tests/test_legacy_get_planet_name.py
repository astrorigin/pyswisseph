# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from swisseph import legacy


class LegacyGetPlanetNameTests(unittest.TestCase):
    def test_known_and_unknown_names(self):
        self.assertEqual(legacy.get_planet_name(planet=legacy.NEPTUNE), "Neptune")
        self.assertEqual(legacy.get_planet_name(-123), "")

    def test_arguments(self):
        for args in ((), (1, 2), (1.0,)):
            with self.subTest(args=args), self.assertRaises(TypeError):
                legacy.get_planet_name(*args)
        with self.assertRaises(TypeError):
            legacy.get_planet_name(ipl=0)
        with self.assertRaises(OverflowError):
            legacy.get_planet_name(1 << 100)

    def test_asteroid_names_and_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "seasnam.txt").write_text(
                "(54321) Example asteroid\n(54323) not found here\n",
                encoding="ascii",
            )
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

capi.swe_calc(2451545.0, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(legacy.get_planet_name(planet=legacy.AST_OFFSET + 54321) == "Example asteroid")
check(legacy.get_planet_name(legacy.AST_OFFSET + 54322) == "")
check(legacy.get_planet_name(legacy.AST_OFFSET + 54323) == "")
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)
