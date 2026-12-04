# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest

import swisseph
from swisseph import capi, constants


class HelioCrossTests(unittest.TestCase):
    def test_directions_and_keywords(self):
        for backwards in (False, True):
            with self.subTest(backwards=backwards):
                result = swisseph.helio_cross(
                    body=constants.SE_MARS, longitude=90, tjd_et=2451545,
                    flags=constants.SEFLG_MOSEPH, backwards=backwards,
                )
                code, crossing, message = capi.swe_helio_cross(
                    constants.SE_MARS, 90, 2451545, constants.SEFLG_MOSEPH,
                    -1 if backwards else 1,
                )
                self.assertEqual(result, (code, crossing, message))
                self.assertEqual(crossing < 2451545, backwards)

    def test_error_preserves_output(self):
        args = (constants.SE_SUN, 90, 2451545, constants.SEFLG_MOSEPH, 1)
        code, crossing, message = capi.swe_helio_cross(*args)
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.helio_cross(args[0], args[1], args[2], flags=args[3])
        error = raised.exception
        self.assertEqual((error.return_code, error.xx, error.serr),
                         (code, (crossing,), message))

    def test_validation(self):
        for index in (1, 2):
            for value in (float("nan"), float("inf"), 10 ** 1000):
                error = OverflowError if value == 10**1000 else ValueError
                args = [constants.SE_MARS, 90, 2451545]
                args[index] = value
                with self.subTest(index=index, value=str(value)[:20]):
                    with self.assertRaises(error):
                        swisseph.helio_cross(*args)
        for flag in (constants.SEFLG_XYZ, constants.SEFLG_EQUATORIAL,
                     constants.SEFLG_RADIANS):
            with self.subTest(flag=flag), self.assertRaises(ValueError):
                swisseph.helio_cross(constants.SE_MARS, 90, 2451545, flags=flag)
        with self.assertRaises(TypeError):
            swisseph.helio_cross(constants.SE_MARS, 90, 2451545, backwards=1)
        with self.assertRaises(OverflowError):
            swisseph.helio_cross(constants.SE_MARS, 90, 2451545, flags=1 << 100)

    def test_fallback_warning(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
import swisseph
from swisseph import constants
code, crossing, message = swisseph.helio_cross(constants.SE_MARS, 90, 2451545)
assert code == 0 and crossing > 2451545
assert "Moshier" in message, message
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True)
