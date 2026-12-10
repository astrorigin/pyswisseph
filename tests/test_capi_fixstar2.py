# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import subprocess
import sys
import unittest

from ephemeris_data import find_ephemeris_path

from swisseph import capi


class CapiFixstar2Tests(unittest.TestCase):
    def test_builtin_and_errors(self):
        ret, name, xx, message = capi.swe_fixstar2("Spica", 2451545.0, capi.SEFLG_MOSEPH)
        self.assertEqual(ret, capi.SEFLG_MOSEPH)
        self.assertEqual(name, "Spica,alVir")
        self.assertEqual(len(xx), 6)
        self.assertTrue(all(isinstance(x, float) for x in xx))
        self.assertIsInstance(message, str)
        ret, name, xx, message = capi.swe_fixstar2("", 2451545.0, 0)
        self.assertLess(ret, 0)
        self.assertEqual(xx, (0.0,) * 6)
        self.assertTrue(message)

    def test_arguments(self):
        for name in ("a\0b", "x" * (2 * capi.SE_MAX_STNAME + 1)):
            with self.assertRaises(ValueError):
                capi.swe_fixstar2(name, 2451545.0, 0)
        with self.assertRaises(TypeError):
            capi.swe_fixstar2(b"Spica", 2451545.0, 0)
        with self.assertRaises(TypeError):
            capi.swe_fixstar2(star="Spica", tjd_et=2451545.0, iflag=0)

    def test_catalogue_search_and_reload(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1", "semo_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris star catalogue or data not installed")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
import json
from swisseph import capi
def initialize():
    return capi.swe_calc(2451545.0, capi.SE_MOON, capi.SEFLG_SWIEPH)
initial = initialize()
stars = [capi.swe_fixstar2(s, 2451545.0, capi.SEFLG_MOSEPH)
         for s in ("Aldebaran", "aldeb%", ",alTau", "aldeb")]
capi.swe_close()
again = initialize()
reloaded = capi.swe_fixstar2("Aldebaran", 2451545.0, capi.SEFLG_MOSEPH)
print(json.dumps([initial, stars, again, reloaded]))
'''
        initial, stars, again, reloaded = json.loads(subprocess.run(
            [sys.executable, "-c", script], env=env, check=True,
            capture_output=True, text=True, timeout=60,
        ).stdout)
        for value in (initial, again):
            self.assertEqual(value[0], capi.SEFLG_SWIEPH)
            self.assertEqual(value[2], "")
        for result in stars[:3] + [reloaded]:
            self.assertGreaterEqual(result[0], 0)
            self.assertEqual(result[1], "Aldebaran,alTau")
            self.assertEqual(len(result[2]), 6)
        self.assertLess(stars[3][0], 0)
        self.assertEqual(stars[3][2], [0.0] * 6)
        self.assertTrue(stars[3][3])


if __name__ == "__main__":
    unittest.main()
