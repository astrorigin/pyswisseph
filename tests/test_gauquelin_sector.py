# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import subprocess
import sys
import unittest
from unittest import mock
from typing import get_type_hints

import swisseph
from swisseph import capi
from swisseph.types import GauquelinSectorResult


class GauquelinSectorTests(unittest.TestCase):
    def test_named_result(self):
        fn = swisseph.gauquelin_sector
        self.assertIs(get_type_hints(fn)["return"], GauquelinSectorResult)
        site = (8.55, 47.37, 400)
        for body in (capi.SE_MOON, "Spica"):
            with self.subTest(body=body):
                result = fn(2451545, body, 0, site, flags=capi.SEFLG_MOSEPH)
                ipl, star = (0, body) if isinstance(body, str) else (body, None)
                code, name, sector, message = capi.swe_gauquelin_sector(
                    2451545, ipl, star, capi.SEFLG_MOSEPH, 0, site, 0, 15)
                expected = (code, sector, name, message)
                self.assertIs(type(result), GauquelinSectorResult)
                self.assertEqual((result.return_code, result.sector,
                                  result.star_name, result.message), expected)
                self.assertEqual(tuple(result), expected)
                self.assertTrue(1 <= result.sector < 37)
                self.assertEqual(hash(result), hash(expected))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), GauquelinSectorResult)
                self.assertEqual(restored, result)
        with mock.patch.object(capi, "swe_gauquelin_sector",
                               return_value=(0, "Star,abc", 2.5, "warning")):
            result = fn(2451545, "Star", 0, site)
            self.assertEqual((result.sector, result.star_name, result.message),
                             (2.5, "Star,abc", "warning"))
        with mock.patch.object(capi, "swe_gauquelin_sector",
                               return_value=(-1, "Star,abc", 2.5, "failure")):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                fn(2451545, "Star", 0, site)
            self.assertEqual((caught.exception.return_code, caught.exception.xx,
                              caught.exception.star, caught.exception.sector,
                              caught.exception.serr),
                             (-1, (2.5,), "Star,abc", 2.5, "failure"))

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

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

site = (8.55, 47.37, 400)
flags = c.SEFLG_MOSEPH | c.SEFLG_TOPOCTR
try:
    swisseph.gauquelin_sector(2451545, c.SE_MOON, 0, site, flags=flags)
except swisseph.SwissEphemerisError as error:
    check("geographic position has not been set" in error.serr)
else:
    raise AssertionError("observer was unexpectedly initialized")
swisseph.gauquelin_sector(2451545, c.SE_MOON, 2, site, flags=c.SEFLG_MOSEPH)
check(swisseph.gauquelin_sector(2451545, c.SE_MOON, 0, site, flags=flags)[0] == 0)
'''
        completed = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True,
                                   timeout=60)
        self.assertEqual(completed.returncode, 0, completed.stderr)


if __name__ == "__main__":
    unittest.main()
