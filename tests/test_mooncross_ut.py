# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import unittest
from unittest.mock import patch

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy


class MooncrossUtTests(unittest.TestCase):
    def test_uses_universal_time(self):
        flags = capi.SEFLG_MOSEPH
        ut, message = capi.swe_mooncross_ut(90, 2451545, flags)
        et, _ = capi.swe_mooncross(90, 2451545, flags)
        self.assertNotAlmostEqual(ut, et, places=5)
        self.assertEqual(swisseph.mooncross_ut(90, 2451545, flags=flags), (ut, message))
        self.assertEqual(legacy.mooncross_ut(90, 2451545, flags), ut)

    def test_crossing_and_interfaces(self):
        for coordinates in (0, capi.SEFLG_EQUATORIAL):
            for longitude in (0, 90, 450):
                with self.subTest(coordinates=coordinates, longitude=longitude):
                    flags = capi.SEFLG_MOSEPH | coordinates
                    crossing, message = capi.swe_mooncross_ut(longitude, 2451545, flags)
                    self.assertGreaterEqual(crossing, 2451545)
                    self.assertEqual(message, "")
                    status, position, warning = capi.swe_calc_ut(crossing, capi.SE_MOON, flags)
                    self.assertGreaterEqual(status, 0, warning)
                    difference = (position[0] - longitude + 180) % 360 - 180
                    self.assertLess(abs(difference), 1 / 3600000)
                    self.assertEqual(swisseph.mooncross_ut(
                        longitude=longitude, tjd_ut=2451545, flags=flags
                    ), (crossing, message))
                    self.assertEqual(legacy.mooncross_ut(
                        x2cross=longitude, tjdut=2451545, flags=flags
                    ), crossing)

    def test_libswe_failure(self):
        jd = 10000000.0
        crossing, message = capi.swe_mooncross_ut(90, jd, capi.SEFLG_MOSEPH)
        self.assertEqual(crossing, jd - 1)
        self.assertIn("range", message)
        with self.assertRaises(swisseph.SwissEphemerisError) as caught:
            swisseph.mooncross_ut(90, jd, flags=capi.SEFLG_MOSEPH)
        self.assertEqual((caught.exception.return_code, caught.exception.xx, caught.exception.serr),
                         (-1, (crossing,), message))
        with self.assertRaises(legacy.Error) as caught:
            legacy.mooncross_ut(90, jd, legacy.FLG_MOSEPH)
        self.assertEqual(str(caught.exception), "mooncross_ut: " + message)

    def test_defaults_and_preserve_message(self):
        with patch.object(capi, "swe_mooncross_ut", return_value=(2451546.0, "warning")) as call:
            self.assertEqual(swisseph.mooncross_ut(90, 2451545), (2451546.0, "warning"))
            self.assertEqual(call.call_args.args, (90.0, 2451545.0, capi.SEFLG_SWIEPH))
            self.assertEqual(legacy.mooncross_ut(90, 2451545), 2451546.0)
            self.assertEqual(call.call_args.args, (90, 2451545, capi.SEFLG_SWIEPH))
        with patch.object(capi, "swe_mooncross_ut", return_value=(2451544.5, "failed")):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.mooncross_ut(90, 2451545)
            self.assertEqual((caught.exception.xx, caught.exception.serr), ((2451544.5,), "failed"))

    def test_validation(self):
        for index in (0, 1):
            for value in (float("nan"), float("inf"), 10 ** 1000):
                error = OverflowError if value == 10**1000 else ValueError
                args = [90, 2451545]
                args[index] = value
                with self.subTest(index=index, value=str(value)[:15]), self.assertRaises(error):
                    swisseph.mooncross_ut(*args)
        for flag in (capi.SEFLG_XYZ, capi.SEFLG_RADIANS):
            with self.subTest(flag=flag), self.assertRaises(ValueError):
                swisseph.mooncross_ut(90, 2451545, flags=flag)
        with self.assertRaises(TypeError):
            capi.swe_mooncross_ut(x2cross=90, jd_ut=2451545, flag=4)
        with self.assertRaises(OverflowError):
            capi.swe_mooncross_ut(90, 2451545, 1 << 100)
        with self.assertRaises(TypeError):
            swisseph.mooncross_ut("90", 2451545)

    def test_swiss_ephemeris_in_fresh_process(self):
        path = find_ephemeris_path("semo_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris Moon data unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

status, _, message = capi.swe_calc_ut(2451545, capi.SE_MOON, capi.SEFLG_SWIEPH)
check(status & capi.SEFLG_SWIEPH and not message, (status, message))
crossing, message = capi.swe_mooncross_ut(90, 2451545, capi.SEFLG_SWIEPH)
check(crossing >= 2451545 and not message, (crossing, message))
status, position, warning = capi.swe_calc_ut(crossing, capi.SE_MOON, capi.SEFLG_SWIEPH)
check(status & capi.SEFLG_SWIEPH and not warning and abs(position[0] - 90) < 1/3600000)
check(swisseph.mooncross_ut(90, 2451545) == (crossing, message))
check(legacy.mooncross_ut(90, 2451545) == crossing)
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
