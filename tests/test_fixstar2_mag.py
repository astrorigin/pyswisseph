# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import subprocess
import sys
import unittest
from unittest import mock

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi


class Fixstar2MagTests(unittest.TestCase):
    def test_keyword_and_preserves_success_outputs(self):
        with mock.patch.object(capi, "swe_fixstar2_mag", return_value=(
            0, "Aldebaran,alTau", 0.85, "warning"
        )) as function:
            result = swisseph.fixstar2_mag(star="aldeb%")
        function.assert_called_once_with("aldeb%")
        self.assertEqual(result, (0, 0.85, "Aldebaran,alTau", "warning"))

    def test_fatal_error_preserves_outputs(self):
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.fixstar2_mag("")
        error = raised.exception
        self.assertEqual(error.function, "fixstar2_mag")
        self.assertEqual(error.return_code, -1)
        self.assertEqual(error.star, "")
        self.assertEqual(error.magnitude, 0.0)
        self.assertEqual(error.xx, (0.0,))
        self.assertIn("star name empty", error.serr)

    def test_invalid_name(self):
        with self.assertRaises(TypeError):
            swisseph.fixstar2_mag(b"Spica")
        with self.assertRaises(ValueError):
            swisseph.fixstar2_mag("a\0b")

    def test_catalogue(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1", "semo_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris star catalogue or data not installed")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
import json
import swisseph
from swisseph import capi
initial = capi.swe_calc(2451545.0, capi.SE_MOON, capi.SEFLG_SWIEPH)
result = swisseph.fixstar2_mag(star="aldeb%")
print(json.dumps([initial, result]))
'''
        initial, result = json.loads(subprocess.run(
            [sys.executable, "-c", script], env=env, check=True,
            capture_output=True, text=True, timeout=60,
        ).stdout)
        self.assertEqual(initial[0], capi.SEFLG_SWIEPH)
        self.assertEqual(initial[2], "")
        self.assertIsInstance(result[1], float)
        self.assertEqual(result[2], "Aldebaran,alTau")
        self.assertEqual(result[0], 0)
        self.assertEqual(result[3], "")


if __name__ == "__main__":
    unittest.main()
