# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import swisseph
from swisseph import capi


class GetPlanetNameTests(unittest.TestCase):
    def test_known_names_and_keyword(self):
        self.assertEqual(swisseph.get_planet_name(planet=capi.SE_NEPTUNE), "Neptune")
        self.assertEqual(swisseph.get_planet_name(capi.SE_AST_OFFSET + 134340), "Pluto")
        self.assertEqual(swisseph.get_planet_name(-123), "-123")

    def test_argument_errors(self):
        for args in ((), (1, 2), (1.0,)):
            with self.subTest(args=args), self.assertRaises(TypeError):
                swisseph.get_planet_name(*args)
        with self.assertRaises(TypeError):
            swisseph.get_planet_name(ipl=0)
        with self.assertRaises(OverflowError):
            swisseph.get_planet_name(1 << 100)

    def test_asteroid_name_and_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "seasnam.txt").write_text(
                "(54321) Example asteroid\n", encoding="ascii"
            )
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
import swisseph
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

capi.swe_calc(2451545.0, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(swisseph.get_planet_name(planet=capi.SE_AST_OFFSET + 54321) == "Example asteroid")
missing = capi.SE_AST_OFFSET + 54322
result = swisseph.get_planet_name(planet=missing)
check("not found" in result and result == capi.swe_get_planet_name(missing))
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)
