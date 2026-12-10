# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import subprocess
import sys
import unittest

from ephemeris_data import find_ephemeris_path

from swisseph import capi


class CapiFixstar2UtTests(unittest.TestCase):
    def test_moshier_matches_explicit_delta_t(self):
        flags = capi.SEFLG_MOSEPH | capi.SEFLG_SPEED
        jd = 2451545.0
        delta, message = capi.swe_deltat_ex(jd, capi.SEFLG_MOSEPH)
        ut = capi.swe_fixstar2_ut("Spica", jd, flags)
        tt = capi.swe_fixstar2("Spica", jd + delta, flags)
        self.assertEqual(message, "")
        self.assertEqual(ut[0], flags)
        self.assertEqual(ut[1], "Spica,alVir")
        for actual, expected in zip(ut[2], tt[2]):
            self.assertAlmostEqual(actual, expected, places=10)
        self.assertIsInstance(ut[3], str)

    def test_empty_name_and_arguments(self):
        ret, name, xx, message = capi.swe_fixstar2_ut("", 2451545.0, capi.SEFLG_MOSEPH)
        self.assertLess(ret, 0)
        self.assertEqual(name, "")
        self.assertEqual(xx, (0.0,) * 6)
        self.assertTrue(message)
        for star in ("a\0b", "x" * (2 * capi.SE_MAX_STNAME + 1)):
            with self.assertRaises(ValueError):
                capi.swe_fixstar2_ut(star, 2451545.0, 0)
        with self.assertRaises(TypeError):
            capi.swe_fixstar2_ut(star="Spica", tjd_ut=2451545.0, iflag=0)
        with self.assertRaises(TypeError):
            capi.swe_fixstar2_ut(b"Spica", 2451545.0, 0)

    def test_catalogue_in_fresh_process(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1", "semo_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris star catalogue or data not installed")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
import json
from swisseph import capi
initial = capi.swe_calc(2451545.0, capi.SE_MOON, capi.SEFLG_SWIEPH)
result = capi.swe_fixstar2_ut("aldeb%", 2451545.0, capi.SEFLG_SWIEPH)
print(json.dumps([initial, result]))
'''
        initial, result = json.loads(subprocess.run(
            [sys.executable, "-c", script], env=env, check=True,
            capture_output=True, text=True, timeout=60,
        ).stdout)
        self.assertEqual(initial[0], capi.SEFLG_SWIEPH)
        self.assertEqual(initial[2], "")
        self.assertEqual(result[0] & capi.SEFLG_SWIEPH, capi.SEFLG_SWIEPH)
        self.assertEqual(result[1], "Aldebaran,alTau")
        self.assertEqual(result[3], "")


if __name__ == "__main__":
    unittest.main()
