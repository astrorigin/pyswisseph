# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import tempfile
import unittest
from typing import get_type_hints
from unittest.mock import patch

import swisseph
from ephemeris_data import find_ephemeris_path

from swisseph import capi, constants, legacy
from swisseph.types import OrbitalElements, OrbitalElementsResult


class GetOrbitalElementsTests(unittest.TestCase):
    def test_named_result_and_partial_error(self):
        self.assertIs(get_type_hints(swisseph.get_orbital_elements)["return"],
                      OrbitalElementsResult)
        result = swisseph.get_orbital_elements(2451545, capi.SE_MARS, capi.SEFLG_MOSEPH)
        raw = capi.swe_get_orbital_elements(2451545, capi.SE_MARS, capi.SEFLG_MOSEPH)
        self.assertIs(type(result), OrbitalElementsResult)
        code, elements, message = result
        self.assertIs(type(elements), OrbitalElements)
        expected = (raw[0], raw[1][:17], raw[2])
        self.assertEqual((result.return_code, result.elements, result.message), expected)
        self.assertEqual((code, elements, message), expected)
        self.assertEqual(len(result.elements), 17)
        self.assertEqual(result[1], elements)
        self.assertEqual(hash(result), hash(expected))
        restored = pickle.loads(pickle.dumps(result))
        self.assertIs(type(restored), OrbitalElementsResult)
        self.assertIs(type(restored.elements), OrbitalElements)
        self.assertEqual(restored, result)
        partial = tuple(float(i) for i in range(50))
        with patch.object(capi, "swe_get_orbital_elements",
                          return_value=(0, partial, "warning")):
            result = swisseph.get_orbital_elements(2451545, capi.SE_MARS)
            self.assertEqual((result.return_code, result.elements, result.message),
                             (0, partial[:17], "warning"))
            e = result.elements
            self.assertEqual((
                e.semimajor_axis, e.eccentricity, e.inclination,
                e.ascending_node_longitude, e.argument_of_periapsis,
                e.periapsis_longitude, e.mean_anomaly, e.true_anomaly,
                e.eccentric_anomaly, e.mean_longitude, e.sidereal_period,
                e.mean_daily_motion, e.tropical_period, e.synodic_period,
                e.periapsis_julian_day, e.periapsis_distance, e.apoapsis_distance,
            ), partial[:17])
        with patch.object(capi, "swe_get_orbital_elements",
                          return_value=(-1, partial, "failure")):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.get_orbital_elements(2451545, capi.SE_MARS)
            self.assertEqual((caught.exception.return_code, caught.exception.xx,
                              caught.exception.serr), (-1, partial, "failure"))

    def test_keywords_and_capi_result(self):
        result = swisseph.get_orbital_elements(
            tjd_et=2451545.0, body=constants.SE_MARS, flags=constants.SEFLG_MOSEPH
        )
        code, elements, message = capi.swe_get_orbital_elements(
            2451545.0, constants.SE_MARS, constants.SEFLG_MOSEPH
        )
        self.assertEqual(result, (code, elements[:17], message))
        self.assertEqual(legacy.get_orbital_elements(2451545, capi.SE_MARS,
                                                     capi.SEFLG_MOSEPH), elements)
        self.assertEqual(elements[17:], (0.,) * 33)
        self.assertEqual(len(elements), 50)

    def test_error_preserves_capi_outputs(self):
        code, elements, message = capi.swe_get_orbital_elements(
            2451545.0, constants.SE_SUN, constants.SEFLG_MOSEPH
        )
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.get_orbital_elements(2451545.0, constants.SE_SUN,
                                         constants.SEFLG_MOSEPH)
        self.assertEqual(raised.exception.function, "get_orbital_elements")
        self.assertEqual(raised.exception.return_code, code)
        self.assertEqual(raised.exception.xx, elements)
        self.assertEqual(raised.exception.serr, message)

    def test_orbital_meaning_and_flags(self):
        jd = 2451545.
        flags = capi.SEFLG_MOSEPH
        for body in (capi.SE_MARS, capi.SE_MOON, capi.SE_EARTH):
            with self.subTest(body=body):
                result = swisseph.get_orbital_elements(jd, body, flags)
                e = result.elements
                self.assertEqual(result.return_code, 0)
                self.assertAlmostEqual(e.periapsis_distance,
                                       e.semimajor_axis * (1 - e.eccentricity))
                self.assertAlmostEqual(e.apoapsis_distance,
                                       e.semimajor_axis * (1 + e.eccentricity))
                self.assertAlmostEqual(e.periapsis_julian_day,
                                       jd - e.mean_anomaly / e.mean_daily_motion)
                self.assertAlmostEqual(e.periapsis_longitude,
                                       (e.ascending_node_longitude +
                                        e.argument_of_periapsis) % 360)
                self.assertEqual(
                    swisseph.get_orbital_elements(
                        jd, body, flags | capi.SEFLG_RADIANS | capi.SEFLG_EQUATORIAL
                    ).elements, e,
                )
                if body == capi.SE_MOON:
                    self.assertLess(e.synodic_period, 0)
                elif body == capi.SE_EARTH:
                    self.assertEqual(e.synodic_period, 0)
                else:
                    self.assertGreater(e.synodic_period, 0)
                    aa = swisseph.get_orbital_elements(
                        jd, body, flags | capi.SEFLG_ORBEL_AA
                    )
                    self.assertEqual(aa.return_code, 0)
                    self.assertNotEqual(aa.elements.semimajor_axis, e.semimajor_axis)

    def test_neptune_barycentric_elements_with_data(self):
        path = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris planetary and lunar data unavailable")
        script = """
import swisseph
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

axes = []
for flag in (capi.SEFLG_HELCTR, capi.SEFLG_BARYCTR):
    flags = capi.SEFLG_SWIEPH | flag
    raw = capi.swe_get_orbital_elements(2451545, capi.SE_NEPTUNE, flags)
    result = swisseph.get_orbital_elements(2451545, capi.SE_NEPTUNE, flags)
    if not (raw[0] == 0 and not raw[2]):
        raise AssertionError(raw[2])
    check(result == (raw[0], raw[1][:17], raw[2]))
    axes.append(result.elements.semimajor_axis)
check(axes[0] != axes[1], axes)
"""
        subprocess.run([sys.executable, "-c", script],
                       env=dict(os.environ, SE_EPHE_PATH=str(path)), check=True,
                       timeout=60)

    def test_bad_arguments(self):
        for value in (float("nan"), float("inf"), -float("inf"), 10 ** 1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.subTest(value=str(value)[:20]), self.assertRaises(error):
                swisseph.get_orbital_elements(value, constants.SE_MARS)
        for value in ("2451545.0", None):
            with self.subTest(value=value), self.assertRaises(TypeError):
                swisseph.get_orbital_elements(value, constants.SE_MARS)
        with self.assertRaises(TypeError):
            swisseph.get_orbital_elements(2451545.0, 1.0)
        with self.assertRaises(OverflowError):
            swisseph.get_orbital_elements(2451545.0, constants.SE_MARS, 1 << 100)

    def test_default_and_fallback_warning(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
import swisseph
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

result = swisseph.get_orbital_elements(2451545.0, capi.SE_MARS)
code, elements, message = result
check(code == 0 and len(elements) == 17)
check("Moshier" in message, message)
check(result.return_code == code and result.elements == elements and result.message == message)
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)
