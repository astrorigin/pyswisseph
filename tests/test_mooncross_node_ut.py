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


class MooncrossNodeUtTests(unittest.TestCase):
    def test_crossings_and_interfaces(self):
        flags = capi.SEFLG_MOSEPH
        for start in (2451545.0, 2460000.0):
            with self.subTest(start=start):
                crossing, longitude, latitude, message = capi.swe_mooncross_node_ut(start, flags)
                self.assertGreater(crossing, start)
                self.assertEqual(message, "")
                self.assertLess(abs(latitude), 1 / 3600000)
                status, position, warning = capi.swe_calc_ut(crossing, capi.SE_MOON, flags)
                self.assertGreaterEqual(status, 0, warning)
                self.assertAlmostEqual(longitude, position[0], places=8)
                self.assertAlmostEqual(latitude, position[1], places=8)
                self.assertEqual(swisseph.mooncross_node_ut(tjd_ut=start, flags=flags),
                                 (crossing, longitude, latitude, message))
                self.assertEqual(legacy.mooncross_node_ut(tjdut=start, flags=flags),
                                 (crossing, longitude, latitude))
                # A crossing within the first day is detected by comparing
                # the starting latitude with the next daily sample.
                nearby = capi.swe_mooncross_node_ut(crossing - 0.5, flags)[0]
                self.assertAlmostEqual(nearby, crossing, places=6)

    def test_legacy_uses_ut_not_historical_et(self):
        flags = capi.SEFLG_MOSEPH
        ut = capi.swe_mooncross_node_ut(2451545, flags)
        et = capi.swe_mooncross_node(2451545, flags)
        self.assertNotAlmostEqual(ut[0], et[0], places=5)
        self.assertEqual(legacy.mooncross_node_ut(2451545, flags), ut[:3])
        self.assertNotEqual(legacy.mooncross_node_ut(2451545, flags), et[:3])

    def test_libswe_failure(self):
        start = 10000000.0
        crossing, longitude, latitude, message = capi.swe_mooncross_node_ut(start, capi.SEFLG_MOSEPH)
        self.assertEqual((crossing, longitude, latitude), (start - 1, 0.0, 0.0))
        self.assertIn("range", message)
        with self.assertRaises(swisseph.SwissEphemerisError) as caught:
            swisseph.mooncross_node_ut(start, flags=capi.SEFLG_MOSEPH)
        self.assertEqual((caught.exception.return_code, caught.exception.xx, caught.exception.serr),
                         (-1, (crossing, longitude, latitude), message))
        with self.assertRaises(legacy.Error) as caught:
            legacy.mooncross_node_ut(start, legacy.FLG_MOSEPH)
        self.assertEqual(str(caught.exception), "mooncross_node_ut: " + message)

    def test_defaults_and_preserve_outputs(self):
        with patch.object(capi, "swe_mooncross_node_ut",
                          return_value=(2451546.0, 12.0, 0.0, "warning")) as call:
            self.assertEqual(swisseph.mooncross_node_ut(2451545), (2451546.0, 12.0, 0.0, "warning"))
            self.assertEqual(call.call_args.args, (2451545.0, capi.SEFLG_SWIEPH))
            self.assertEqual(legacy.mooncross_node_ut(2451545), (2451546.0, 12.0, 0.0))
            self.assertEqual(call.call_args.args, (2451545, capi.SEFLG_SWIEPH))
        with patch.object(capi, "swe_mooncross_node_ut",
                          return_value=(2451544.5, 12.0, -0.5, "failed")):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.mooncross_node_ut(2451545)
        self.assertEqual((caught.exception.xx, caught.exception.serr),
                         ((2451544.5, 12.0, -0.5), "failed"))

    def test_validation(self):
        for value in (float("nan"), float("inf"), 10 ** 1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.subTest(value=str(value)[:15]), self.assertRaises(error):
                swisseph.mooncross_node_ut(value)
        for flag in (capi.SEFLG_EQUATORIAL, capi.SEFLG_XYZ, capi.SEFLG_RADIANS):
            with self.subTest(flag=flag), self.assertRaises(ValueError):
                swisseph.mooncross_node_ut(2451545, flags=flag)
        with self.assertRaises(TypeError):
            capi.swe_mooncross_node_ut(jd_ut=2451545, flag=4)
        with self.assertRaises(OverflowError):
            capi.swe_mooncross_node_ut(2451545, 1 << 100)
        with self.assertRaises(TypeError):
            swisseph.mooncross_node_ut("2451545")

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
result = capi.swe_mooncross_node_ut(2451545, capi.SEFLG_SWIEPH)
crossing, longitude, latitude, message = result
check(crossing > 2451545 and abs(latitude) < 1/3600000 and not message, result)
status, position, warning = capi.swe_calc_ut(crossing, capi.SE_MOON, capi.SEFLG_SWIEPH)
check(status & capi.SEFLG_SWIEPH and not warning)
check(abs(position[0] - longitude) < 1e-8 and abs(position[1] - latitude) < 1e-8)
check(swisseph.mooncross_node_ut(2451545) == result)
check(legacy.mooncross_node_ut(2451545) == result[:3])
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
