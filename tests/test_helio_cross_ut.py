# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest

import swisseph
from swisseph import capi, constants, legacy


class HelioCrossUtTests(unittest.TestCase):
    def test_crossings_and_interfaces(self):
        for direction in (-1, 0, 1):
            with self.subTest(direction=direction):
                code, crossing, message = capi.swe_helio_cross_ut(
                    capi.SE_MARS, 90, 2451545, capi.SEFLG_MOSEPH, direction
                )
                self.assertEqual(code, 0, message)
                self.assertEqual(message, "")
                self.assertEqual(crossing < 2451545, direction < 0)
                status, position, warning = capi.swe_calc_ut(
                    crossing, capi.SE_MARS, capi.SEFLG_MOSEPH | capi.SEFLG_HELCTR
                )
                self.assertGreaterEqual(status, 0, warning)
                self.assertAlmostEqual(position[0], 90, places=5)
                self.assertEqual(
                    swisseph.helio_cross_ut(
                        body=capi.SE_MARS, longitude=90, tjd_ut=2451545,
                        flags=capi.SEFLG_MOSEPH, backwards=direction < 0,
                    ),
                    (code, crossing, message),
                )
                self.assertEqual(
                    legacy.helio_cross_ut(
                        planet=legacy.MARS, x2cross=90, tjdut=2451545,
                        flags=legacy.FLG_MOSEPH, backwards=-2 if direction < 0 else 0,
                    ),
                    crossing,
                )

    def test_saturn_historical_reference(self):
        code, crossing, message = capi.swe_helio_cross_ut(
            capi.SE_SATURN, 30, 2455334.0, capi.SEFLG_MOSEPH, 1
        )
        self.assertEqual(code, 0, message)
        self.assertAlmostEqual(crossing, 2461855.379534041, delta=0.01)

    def test_errors_and_messages(self):
        code, crossing, message = capi.swe_helio_cross_ut(
            capi.SE_SUN, 90, 2451545, capi.SEFLG_MOSEPH, 1
        )
        self.assertEqual((code, crossing), (-1, 0.0))
        self.assertIn("swe_helio_cross: not possible", message)
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.helio_cross_ut(capi.SE_SUN, 90, 2451545, flags=capi.SEFLG_MOSEPH)
        error = raised.exception
        self.assertEqual((error.return_code, error.xx, error.serr),
                         (code, (crossing,), message))
        with self.assertRaises(legacy.Error) as raised:
            legacy.helio_cross_ut(legacy.SUN, 90, 2451545, flags=legacy.FLG_MOSEPH)
        self.assertEqual(str(raised.exception), "swisseph.helio_cross_ut: " + message)

    def test_argument_validation(self):
        with self.assertRaises(TypeError):
            capi.swe_helio_cross_ut(ipl=1, x2cross=90, jd_ut=2451545, iflag=4, dir=1)
        with self.assertRaises(OverflowError):
            capi.swe_helio_cross_ut(1 << 100, 90, 2451545, 4, 1)
        for index in (1, 2):
            for value in (float("nan"), float("inf"), 10 ** 1000):
                error = OverflowError if value == 10**1000 else ValueError
                args = [constants.SE_MARS, 90, 2451545]
                args[index] = value
                with self.subTest(index=index, value=str(value)[:20]):
                    with self.assertRaises(error):
                        swisseph.helio_cross_ut(*args)
        for flag in (constants.SEFLG_XYZ, constants.SEFLG_EQUATORIAL,
                     constants.SEFLG_RADIANS):
            with self.subTest(flag=flag), self.assertRaises(ValueError):
                swisseph.helio_cross_ut(constants.SE_MARS, 90, 2451545, flags=flag)
        with self.assertRaises(TypeError):
            swisseph.helio_cross_ut(constants.SE_MARS, 90, 2451545, backwards=1)
        with self.assertRaises(TypeError):
            legacy.helio_cross_ut(legacy.MARS, 90, 2451545, backwards=1.0)
        with self.assertRaises(OverflowError):
            legacy.helio_cross_ut(legacy.MARS, 90, 2451545, backwards=1 << 100)

    def test_defaults_and_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

code, crossing, message = capi.swe_helio_cross_ut(
    capi.SE_MARS, 90, 2451545, capi.SEFLG_SWIEPH, 1)
check(code == 0 and "Moshier" in message, (code, message))
check(swisseph.helio_cross_ut(capi.SE_MARS, 90, 2451545) == (code, crossing, message))
check(legacy.helio_cross_ut(legacy.MARS, 90, 2451545) == crossing)
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)
