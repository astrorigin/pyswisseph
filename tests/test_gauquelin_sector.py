# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest
from unittest import mock

import swisseph
from swisseph import capi


class GauquelinSectorTests(unittest.TestCase):
    def test_planet_and_star_keywords(self):
        for body, expected in ((capi.SE_MOON, None), ("Spica", "Spica,alVir")):
            with self.subTest(body=body):
                code, sector, name, message = swisseph.gauquelin_sector(
                    tjd_ut=2451545.0, body=body, method=0,
                    geopos=(8.55, 47.37, 400), flags=capi.SEFLG_MOSEPH,
                )
                self.assertEqual(name, expected)
                self.assertEqual(code, 0)
                self.assertTrue(1 <= sector < 37)
                self.assertIsInstance(message, str)

    def test_warning_and_outputs_preserved(self):
        with mock.patch.object(capi, "swe_gauquelin_sector", return_value=(0, "name", 2.5, "warning")):
            self.assertEqual(swisseph.gauquelin_sector(2451545, "name", 0, (0, 0, 0)),
                             (0, 2.5, "name", "warning"))

    def test_error_preserves_outputs(self):
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.gauquelin_sector(2451545, "Spica", 6, (0, 0, 0))
        error = raised.exception
        self.assertEqual((error.function, error.return_code, error.star),
                         ("gauquelin_sector", -1, "Spica"))
        self.assertEqual((error.sector, error.xx, error.serr),
                         (0.0, (0.0,), "invalid method: 6"))

    def test_invalid_body(self):
        with self.assertRaises(ValueError):
            swisseph.gauquelin_sector(2451545, "", 0, (0, 0, 0))
        with self.assertRaises(TypeError):
            swisseph.gauquelin_sector(2451545, b"Spica", 0, (0, 0, 0))

    def test_topocentric_state(self):
        script = '''
import swisseph
from swisseph import constants as c
site = (8.55, 47.37, 400)
flags = c.SEFLG_MOSEPH | c.SEFLG_TOPOCTR
try:
    swisseph.gauquelin_sector(2451545, c.SE_MOON, 0, site, flags=flags)
except swisseph.SwissEphemerisError as error:
    assert "geographic position has not been set" in error.serr
else:
    raise AssertionError("observer was unexpectedly initialized")
swisseph.gauquelin_sector(2451545, c.SE_MOON, 2, site, flags=c.SEFLG_MOSEPH)
assert swisseph.gauquelin_sector(2451545, c.SE_MOON, 0, site, flags=flags)[0] == 0
'''
        completed = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True)
        self.assertEqual(completed.returncode, 0, completed.stderr)


if __name__ == "__main__":
    unittest.main()
