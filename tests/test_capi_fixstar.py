# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import subprocess
import sys
import unittest

from ephemeris_data import find_ephemeris_path

from swisseph import capi


class CapiFixstarTests(unittest.TestCase):
    def test_builtin_spica(self):
        ret, name, xx, message = capi.swe_fixstar(
            "Spica", 2451545.0, capi.SEFLG_MOSEPH | capi.SEFLG_SPEED
        )
        self.assertEqual(ret, capi.SEFLG_MOSEPH | capi.SEFLG_SPEED)
        self.assertEqual(name, "Spica,alVir")
        self.assertEqual(len(xx), 6)
        self.assertTrue(all(isinstance(value, float) for value in xx))
        self.assertGreater(xx[0], 180)
        self.assertIsInstance(message, str)

    def test_empty_name_preserves_error(self):
        ret, name, xx, message = capi.swe_fixstar("", 2451545.0, capi.SEFLG_MOSEPH)
        self.assertLess(ret, 0)
        self.assertEqual(name, "")
        self.assertEqual(xx, (0.0,) * 6)
        self.assertIn("star name empty", message)

    def test_name_validation(self):
        for name in ("x\0y", "x" * (2 * capi.SE_MAX_STNAME + 1)):
            with self.subTest(name=name), self.assertRaises(ValueError):
                capi.swe_fixstar(name, 2451545.0, 0)
        with self.assertRaises(TypeError):
            capi.swe_fixstar(b"Spica", 2451545.0, 0)
        with self.assertRaises(TypeError):
            capi.swe_fixstar(star="Spica", tjd_et=2451545.0, iflag=0)

    def test_catalogue_search_and_missing_star(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1", "semo_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris star catalogue or ephemeris data is not installed")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
import json
from swisseph import capi
initial = capi.swe_calc(2451545.0, capi.SE_MOON, capi.SEFLG_SWIEPH)
stars = [capi.swe_fixstar(s, 2451545.0, capi.SEFLG_MOSEPH)
         for s in ("aldeb", ",alTau", "not-a-real-star-xyz")]
print(json.dumps([initial, stars]))
'''
        result = json.loads(subprocess.run(
            [sys.executable, "-c", script], env=env, check=True,
            capture_output=True, text=True, timeout=60,
        ).stdout)
        initial, result = result
        self.assertEqual(initial[0], capi.SEFLG_SWIEPH)
        self.assertEqual(initial[2], "")
        for ret, name, xx, message in result[:2]:
            self.assertGreaterEqual(ret, 0)
            self.assertEqual(name, "Aldebaran,alTau")
            self.assertEqual(len(xx), 6)
        self.assertLess(result[2][0], 0)
        self.assertEqual(result[2][2], [0.0] * 6)
        self.assertTrue(result[2][3])


if __name__ == "__main__":
    unittest.main()
