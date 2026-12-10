# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import subprocess
import sys
import unittest
from unittest import mock

from ephemeris_data import find_ephemeris_path

from swisseph import capi, legacy


class LegacyFixstar2MagTests(unittest.TestCase):
    def test_keywords_and_warning_discarded(self):
        with mock.patch.object(capi, "swe_fixstar2_mag", return_value=(
            0, "Aldebaran,alTau", 0.85, "warning"
        )) as function:
            self.assertEqual(legacy.fixstar2_mag(star="aldeb%"),
                             (0.85, "Aldebaran,alTau"))
        function.assert_called_once_with("aldeb%")

    def test_historical_error(self):
        with self.assertRaisesRegex(legacy.Error, "swisseph.fixstar2_mag: .*star name empty"):
            legacy.fixstar2_mag("")

    def test_invalid_inputs(self):
        with self.assertRaises(TypeError):
            legacy.fixstar2_mag(b"Spica")
        with self.assertRaises(ValueError):
            legacy.fixstar2_mag("a\0b")

    def test_rejects_long_utf8_name(self):
        name = "Spica" + "x" * (2 * legacy.MAX_STNAME - 6) + "é"
        with self.assertRaises(ValueError):
            legacy.fixstar2_mag(name)

    def test_catalogue(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1", "semo_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris star catalogue or data not installed")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
import json
from swisseph import capi, legacy
initial = capi.swe_calc(2451545.0, capi.SE_MOON, capi.SEFLG_SWIEPH)
result = legacy.fixstar2_mag(star="aldeb%")
print(json.dumps([initial, result]))
'''
        initial, result = json.loads(subprocess.run(
            [sys.executable, "-c", script], env=env, check=True,
            capture_output=True, text=True, timeout=60,
        ).stdout)
        self.assertEqual(initial[0], capi.SEFLG_SWIEPH)
        self.assertEqual(initial[2], "")
        self.assertIsInstance(result[0], float)
        self.assertEqual(result[1], "Aldebaran,alTau")


if __name__ == "__main__":
    unittest.main()
