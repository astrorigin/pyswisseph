# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import unittest
from unittest.mock import patch
from typing import get_type_hints

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy
from swisseph.types import OrbitalDistanceResult


class OrbitMaxMinTrueDistanceTests(unittest.TestCase):
    def test_named_result(self):
        self.assertIs(get_type_hints(swisseph.orbit_max_min_true_distance)["return"],
                      OrbitalDistanceResult)
        flags = capi.SEFLG_MOSEPH | capi.SEFLG_HELCTR
        result = swisseph.orbit_max_min_true_distance(2451545, capi.SE_MARS,
                                                     flags=flags)
        raw = capi.swe_orbit_max_min_true_distance(2451545, capi.SE_MARS, flags)
        self.assertIs(type(result), OrbitalDistanceResult)
        code, maximum, minimum, current, message = result
        self.assertEqual((result.return_code, result.maximum, result.minimum,
                          result.current, result.message), raw)
        self.assertEqual((code, maximum, minimum, current, message), raw)
        self.assertEqual(result[1], maximum)
        self.assertEqual(hash(result), hash(raw))
        restored = pickle.loads(pickle.dumps(result))
        self.assertIs(type(restored), OrbitalDistanceResult)
        self.assertEqual(restored, result)

    def test_layers_and_centers(self):
        for body in (capi.SE_MARS, capi.SE_SUN, capi.SE_MOON):
            for center in (0, capi.SEFLG_HELCTR):
                with self.subTest(body=body, center=center):
                    flags = capi.SEFLG_MOSEPH | center
                    code, maximum, minimum, current, message = (
                        capi.swe_orbit_max_min_true_distance(2451545, body, flags)
                    )
                    self.assertEqual(code, 0, message)
                    self.assertEqual(message, "")
                    self.assertTrue(all(isinstance(x, float) for x in (maximum, minimum, current)))
                    self.assertLessEqual(minimum, current)
                    self.assertLessEqual(current, maximum)
                    self.assertEqual(swisseph.orbit_max_min_true_distance(
                        tjd_et=2451545, body=body, flags=flags
                    ), (code, maximum, minimum, current, message))
                    self.assertEqual(legacy.orbit_max_min_true_distance(
                        tjdet=2451545, planet=body, flags=flags
                    ), (maximum, minimum, current))
                    if center or body in (capi.SE_SUN, capi.SE_MOON):
                        planet = capi.SE_EARTH if body == capi.SE_SUN else body
                        status, elements, warning = capi.swe_get_orbital_elements(
                            2451545, planet, flags
                        )
                        self.assertEqual(status, 0, warning)
                        self.assertEqual((maximum, minimum), (elements[16], elements[15]))

    def test_error_and_preserved_outputs(self):
        fn = capi.swe_orbit_max_min_true_distance
        raw = fn(2451545, capi.SE_TRUE_NODE, capi.SEFLG_MOSEPH)
        self.assertEqual(raw[:4], (-1, 0.0, 0.0, 0.0))
        self.assertTrue(raw[4])
        with self.assertRaises(swisseph.SwissEphemerisError) as caught:
            swisseph.orbit_max_min_true_distance(2451545, capi.SE_TRUE_NODE, flags=capi.SEFLG_MOSEPH)
        self.assertEqual((caught.exception.return_code, caught.exception.xx, caught.exception.serr),
                         (raw[0], raw[1:4], raw[4]))
        with self.assertRaises(legacy.Error) as caught:
            legacy.orbit_max_min_true_distance(2451545, capi.SE_TRUE_NODE, capi.SEFLG_MOSEPH)
        self.assertEqual(str(caught.exception), "swisseph.orbit_max_min_true_distance: " + raw[4])
        with patch.object(capi, "swe_orbit_max_min_true_distance",
                          return_value=(-1, 1.0, 2.0, 3.0, "failed")):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.orbit_max_min_true_distance(2451545, capi.SE_MARS)
        self.assertEqual((caught.exception.xx, caught.exception.serr), ((1.0, 2.0, 3.0), "failed"))
        with patch.object(capi, "swe_orbit_max_min_true_distance",
                          return_value=(1, 1.0, 2.0, 3.0, "nonzero")):
            with self.assertRaises(legacy.Error):
                legacy.orbit_max_min_true_distance(2451545, capi.SE_MARS, capi.SEFLG_MOSEPH)

    def test_defaults_and_validation(self):
        with patch.object(capi, "swe_orbit_max_min_true_distance",
                          return_value=(0, 3.0, 1.0, 2.0, "warning")) as call:
            result = swisseph.orbit_max_min_true_distance(2451545, capi.SE_MARS)
            self.assertEqual(result, (0, 3.0, 1.0, 2.0, "warning"))
            self.assertEqual(result.message, "warning")
            self.assertEqual(call.call_args.args, (2451545.0, capi.SE_MARS, capi.SEFLG_SWIEPH))
        with self.assertRaises(TypeError):
            legacy.orbit_max_min_true_distance(2451545, legacy.MARS)
        with self.assertRaises(TypeError):
            capi.swe_orbit_max_min_true_distance(tjd_et=2451545, ipl=4, iflag=4)
        for value in (float("nan"), float("inf"), 10**1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.orbit_max_min_true_distance(value, capi.SE_MARS)
        with self.assertRaises(TypeError):
            swisseph.orbit_max_min_true_distance("2451545", capi.SE_MARS)
        with self.assertRaises(OverflowError):
            capi.swe_orbit_max_min_true_distance(2451545, capi.SE_MARS, 1 << 100)

    def test_swiss_ephemeris_in_fresh_process(self):
        path = find_ephemeris_path("sepl_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris planetary data unavailable")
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

status, _, warning = capi.swe_calc(2451545, capi.SE_MARS, capi.SEFLG_SWIEPH)
check(status & capi.SEFLG_SWIEPH and not warning, (status, warning))
flags = capi.SEFLG_SWIEPH | capi.SEFLG_HELCTR
raw = capi.swe_orbit_max_min_true_distance(2451545, capi.SE_MARS, flags)
check(raw[0] == 0 and not raw[4], raw)
check(swisseph.orbit_max_min_true_distance(2451545, capi.SE_MARS, flags=flags) == raw)
check(legacy.orbit_max_min_true_distance(2451545, capi.SE_MARS, flags) == raw[1:4])
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
