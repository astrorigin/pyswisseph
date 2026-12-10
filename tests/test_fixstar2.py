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


class Fixstar2Tests(unittest.TestCase):
    def test_keywords_and_defaults(self):
        code, xx, name, message = swisseph.fixstar2(star="Spica", tjd_et=2451545.0)
        self.assertEqual(name, "Spica,alVir")
        self.assertEqual(code, capi.SEFLG_SWIEPH | capi.SEFLG_SPEED)
        self.assertEqual(len(xx), 6)
        self.assertTrue(all(isinstance(value, float) for value in xx))
        self.assertIsInstance(message, str)

    def test_preserves_warning(self):
        xx = (1.0, 2.0, 3.0, 4.0, 5.0, 6.0)
        with mock.patch.object(capi, "swe_fixstar2", return_value=(4, "name", xx, "warning")):
            self.assertEqual(swisseph.fixstar2("name", 2451545.0, 4),
                             (4, xx, "name", "warning"))

    def test_fatal_error(self):
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.fixstar2("", 2451545.0, capi.SEFLG_MOSEPH)
        error = raised.exception
        self.assertEqual(error.function, "fixstar2")
        self.assertEqual(error.return_code, -1)
        self.assertEqual(error.xx, (0.0,) * 6)
        self.assertEqual(error.star, "")
        self.assertIn("star name empty", error.serr)

    def test_invalid_name(self):
        with self.assertRaises(ValueError):
            swisseph.fixstar2("a\0b", 2451545.0)

    def test_catalogue_prefix(self):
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
found = swisseph.fixstar2("aldeb%", 2451545.0, capi.SEFLG_MOSEPH)
try:
    swisseph.fixstar2("aldeb", 2451545.0, capi.SEFLG_MOSEPH)
except swisseph.SwissEphemerisError as error:
    failure = [error.return_code, error.star, error.serr]
else:
    failure = None
print(json.dumps([initial, found, failure]))
'''
        initial, found, failure = json.loads(subprocess.run(
            [sys.executable, "-c", script], env=env, check=True,
            capture_output=True, text=True, timeout=60,
        ).stdout)
        self.assertEqual(initial[0], capi.SEFLG_SWIEPH)
        self.assertEqual(initial[2], "")
        self.assertEqual(found[2], "Aldebaran,alTau")
        self.assertLess(failure[0], 0)
        self.assertEqual(failure[1], "aldeb")
        self.assertTrue(failure[2])


if __name__ == "__main__":
    unittest.main()
