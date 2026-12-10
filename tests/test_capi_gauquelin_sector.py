# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest

from swisseph import capi


JD = 2451545.0
SITE = (8.55, 47.37, 400.0)


class CapiGauquelinSectorTests(unittest.TestCase):
    def test_planet_with_null_or_empty_name(self):
        args = (capi.SEFLG_MOSEPH, 0, SITE, 0.0, 15.0)
        null = capi.swe_gauquelin_sector(JD, capi.SE_MOON, None, *args)
        empty = capi.swe_gauquelin_sector(JD, capi.SE_MOON, "", *args)
        self.assertEqual(null, (0, None, empty[2], ""))
        self.assertEqual(empty, (0, "", null[2], ""))
        self.assertIsInstance(null[2], float)
        self.assertTrue(1 <= null[2] < 37)

    def test_star_overrides_planet(self):
        for method in (0, 1, 2):
            with self.subTest(method=method):
                code, name, sector, message = capi.swe_gauquelin_sector(
                    JD, -999, "Spica", capi.SEFLG_MOSEPH, method,
                    SITE, 0.0, 15.0,
                )
                self.assertEqual(code, 0, message)
                self.assertEqual(name, "Spica,alVir")
                self.assertTrue(1 <= sector < 37)

    def test_invalid_method_preserves_outputs(self):
        self.assertEqual(
            capi.swe_gauquelin_sector(JD, 0, "Spica", 0, 6, SITE, 0, 0),
            (-1, "Spica", 0.0, "invalid method: 6"),
        )

    def test_input_conversion(self):
        function = capi.swe_gauquelin_sector
        for name in (b"Spica", 42):
            with self.subTest(name=name), self.assertRaises(TypeError):
                function(JD, 0, name, 0, 0, SITE, 0, 0)
        for name in ("a\0b", "é" * (capi.SE_MAX_STNAME + 1)):
            with self.subTest(name=name), self.assertRaises(ValueError):
                function(JD, 0, name, 0, 0, SITE, 0, 0)
        for site in ((0, 0), (0, 0, "400")):
            with self.subTest(site=site), self.assertRaises(TypeError):
                function(JD, 0, None, 0, 0, site, 0, 0)
        self.assertEqual(
            function(JD, 0, None, 0, 6, (*SITE, None), 0, 0)[3],
            "invalid method: 6",
        )

    def test_topocentric_state_in_fresh_process(self):
        script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd = 2451545.0
site = (8.55, 47.37, 400.0)
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR

def sector(method, flags):
    return capi.swe_gauquelin_sector(
        jd, capi.SE_MOON, None, flags, method, site, 0.0, 15.0
    )

for method in (0, 1):
    before = sector(method, flags)
    check(before[0] == -1, before)
    check("geographic position has not been set" in before[3], before)
rise_set = sector(2, capi.SEFLG_MOSEPH)
check(rise_set[0] == 0 and 1 <= rise_set[2] < 37, rise_set)
after = sector(0, flags)
check(after[0] == 0 and 1 <= after[2] < 37, after)
"""
        completed = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
