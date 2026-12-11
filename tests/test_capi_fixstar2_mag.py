# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from ephemeris_data import find_ephemeris_path

from swisseph import capi


class CapiFixstar2MagTests(unittest.TestCase):
    def test_empty_name(self):
        ret, name, magnitude, message = capi.swe_fixstar2_mag("")
        self.assertLess(ret, 0)
        self.assertEqual(name, "")
        self.assertEqual(magnitude, 0.0)
        self.assertIsInstance(magnitude, float)
        self.assertTrue(message)

    def test_invalid_inputs(self):
        for name in ("a\0b", "x" * (2 * capi.SE_MAX_STNAME + 1)):
            with self.assertRaises(ValueError):
                capi.swe_fixstar2_mag(name)
        with self.assertRaises(TypeError):
            capi.swe_fixstar2_mag(b"Spica")
        with self.assertRaises(TypeError):
            capi.swe_fixstar2_mag(star="Spica")

    def test_duplicate_traditional_name_uses_first_catalogue_record(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "sefstars.txt").write_text(
                "Sampled,cTst,ICRS,3,0,0,30,0,0,0,0,0,1,3.5\n"
                "Sample,aTst,ICRS,1,0,0,10,0,0,0,0,0,1,1.5\n"
                "Sample,bTst,ICRS,2,0,0,20,0,0,0,0,0,1,2.5\n",
                encoding="ascii",
            )
            env = {**os.environ, "SE_EPHE_PATH": directory}
            script = """
import json
import os
from swisseph import capi

capi.swe_set_ephe_path(os.environ["SE_EPHE_PATH"])
print(json.dumps([capi.swe_fixstar2_mag(name) for name in
                  ("Sample", "samp%", ",bTst", "Sampled")]))
"""
            result = subprocess.run(
                [sys.executable, "-c", script], env=env, check=True,
                capture_output=True, text=True, timeout=60,
            )
        self.assertEqual(json.loads(result.stdout), [
            [0, "Sample,aTst", 1.5, ""],
            [0, "Sample,aTst", 1.5, ""],
            [0, "Sample,bTst", 2.5, ""],
            [0, "Sampled,cTst", 3.5, ""],
        ])

    def test_catalogue_and_reload(self):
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
stars = [capi.swe_fixstar2_mag(s) for s in
         ("Aldebaran", "aldeb%", ",alTau", "not-a-real-star-xyz")]
capi.swe_close()
again = initialize()
reloaded = capi.swe_fixstar2_mag("Aldebaran")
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
            self.assertEqual(result[0], 0)
            self.assertEqual(result[1], "Aldebaran,alTau")
            self.assertIsInstance(result[2], float)
            self.assertAlmostEqual(result[2], stars[0][2])
            self.assertEqual(result[3], "")
        self.assertLess(stars[3][0], 0)
        self.assertEqual(stars[3][2], 0.0)
        self.assertTrue(stars[3][3])


if __name__ == "__main__":
    unittest.main()
