# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import pickle
import unittest
from typing import get_type_hints
from unittest.mock import patch

import swisseph
from ephemeris_data import find_ephemeris_path
from swisseph import capi, legacy, types
from swisseph.types import CalculationResult


class CalculationResultTests(unittest.TestCase):
    def test_calculations_and_coordinate_flags(self):
        for name in ("calc", "calc_ut", "calc_pctr"):
            fn = getattr(swisseph, name)
            raw_fn = getattr(capi, "swe_" + name)
            self.assertIs(get_type_hints(fn)["return"], CalculationResult)
            for extra, coord_type, fields in (
                (0, types.SphericalCoordinates,
                 ("longitude", "latitude", "distance",
                  "longitude_speed", "latitude_speed", "radial_speed")),
                (capi.SEFLG_SPEED, types.SphericalCoordinates,
                 ("longitude", "latitude", "distance",
                  "longitude_speed", "latitude_speed", "radial_speed")),
                (capi.SEFLG_EQUATORIAL | capi.SEFLG_RADIANS,
                 types.EquatorialCoordinates,
                 ("right_ascension", "declination", "distance",
                  "right_ascension_speed", "declination_speed", "radial_speed")),
                (capi.SEFLG_XYZ | capi.SEFLG_SPEED, types.CartesianCoordinates,
                 ("x", "y", "z", "x_speed", "y_speed", "z_speed")),
            ):
                with self.subTest(function=name, flags=extra):
                    base = capi.SEFLG_SWIEPH if name == "calc_pctr" else capi.SEFLG_MOSEPH
                    flags = base | extra
                    args = (2452275.5, capi.SE_MOON)
                    if name == "calc_pctr":
                        args += (capi.SE_MERCURY,)
                    raw = raw_fn(*args, flags)
                    self.assertGreaterEqual(raw[0], 0, raw[2])
                    result = fn(*args, flags)
                    self.assertIs(type(result), CalculationResult)
                    self.assertEqual(result, raw)
                    self.assertEqual((result.return_flags, result.coordinates,
                                      result.message), raw)
                    self.assertIs(type(result.coordinates), coord_type)
                    self.assertEqual(tuple(getattr(result.coordinates, f) for f in fields),
                                     raw[1])
                    self.assertIs(type(raw[1]), tuple)
                    legacy_result = getattr(legacy, name)(*args, flags)
                    self.assertIs(type(legacy_result[0]), tuple)
                    self.assertEqual(legacy_result, (raw[1], raw[0]))
                    self.assertEqual(hash(result), hash(raw))
                    restored = pickle.loads(pickle.dumps(result))
                    self.assertIs(type(restored), CalculationResult)
                    self.assertEqual(restored, result)
                    self.assertIs(type(restored.coordinates), coord_type)

    def test_obliquity_and_nutation(self):
        for name in ("calc", "calc_ut"):
            fn = getattr(swisseph, name)
            raw_fn = getattr(capi, "swe_" + name)
            results = {}
            for extra in (0, capi.SEFLG_RADIANS, capi.SEFLG_SPEED,
                          capi.SEFLG_XYZ, capi.SEFLG_EQUATORIAL,
                          capi.SEFLG_NONUT, capi.SEFLG_J2000, capi.SEFLG_SIDEREAL):
                with self.subTest(function=name, flags=extra):
                    capi.swe_close()
                    flags = capi.SEFLG_MOSEPH | extra
                    raw = raw_fn(2451545, capi.SE_ECL_NUT, flags)
                    if raw[0] < 0:
                        with self.assertRaises(swisseph.SwissEphemerisError):
                            fn(2451545, capi.SE_ECL_NUT, flags)
                        continue
                    result = fn(2451545, capi.SE_ECL_NUT, flags)
                    if extra in (0, capi.SEFLG_RADIANS, capi.SEFLG_SPEED):
                        angles = result.coordinates
                        self.assertIs(type(angles), types.ObliquityNutation)
                        self.assertEqual((angles.true_obliquity, angles.mean_obliquity,
                                          angles.nutation_longitude,
                                          angles.nutation_obliquity), raw[1][:4])
                        self.assertEqual(result, (raw[0], raw[1][:4], raw[2]))
                        self.assertIs(type(pickle.loads(pickle.dumps(angles))), type(angles))
                        self.assertEqual(hash(angles), hash(raw[1][:4]))
                    else:
                        self.assertIs(type(result.coordinates), tuple)
                        self.assertEqual(result, raw)
                    if extra in (0, capi.SEFLG_RADIANS):
                        self.assertGreaterEqual(result.return_flags, 0)
                        self.assertEqual(result.return_flags & extra, extra)
                        self.assertEqual(result.message, "")
                        results[extra] = result.coordinates
            degrees = results[0]
            self.assertGreater(degrees[0], 23.0)
            self.assertLess(degrees[0], 24.0)
            self.assertEqual(len(degrees), 4)
            self.assertAlmostEqual(degrees.true_obliquity,
                                   degrees.mean_obliquity + degrees.nutation_obliquity)
            for degree, radian in zip(degrees[:4], results[capi.SEFLG_RADIANS][:4]):
                self.assertAlmostEqual(radian, math.radians(degree), places=12)

    def test_cartesian_polar_and_speed_relations(self):
        jd, body = 2451545.0, capi.SE_MARS
        base = capi.SEFLG_MOSEPH | capi.SEFLG_EQUATORIAL | capi.SEFLG_SPEED
        for fn in (swisseph.calc, swisseph.calc_ut):
            with self.subTest(function=fn.__name__):
                degrees = fn(jd, body, base).coordinates
                radians = fn(jd, body, base | capi.SEFLG_RADIANS).coordinates
                xyz = fn(jd, body, base | capi.SEFLG_XYZ).coordinates
                xyz_radians = fn(jd, body, base | capi.SEFLG_XYZ
                                 | capi.SEFLG_RADIANS).coordinates
                self.assertIs(type(xyz_radians), types.CartesianCoordinates)
                self.assertEqual(xyz_radians, xyz)
                ra = radians.right_ascension
                dec = radians.declination
                self.assertAlmostEqual(ra, math.radians(degrees.right_ascension))
                self.assertAlmostEqual(dec, math.radians(degrees.declination))
                self.assertAlmostEqual(radians.right_ascension_speed,
                                       math.radians(degrees.right_ascension_speed))
                self.assertAlmostEqual(xyz.x, radians.distance * math.cos(dec) * math.cos(ra))
                self.assertAlmostEqual(xyz.y, radians.distance * math.cos(dec) * math.sin(ra))
                self.assertAlmostEqual(xyz.z, radians.distance * math.sin(dec))
                self.assertAlmostEqual(sum(p * v for p, v in zip(xyz[:3], xyz[3:]))
                                       / radians.distance, radians.radial_speed)
                no_speed = fn(jd, body, base & ~capi.SEFLG_SPEED).coordinates
                self.assertEqual(no_speed[3:], (0.0, 0.0, 0.0))
                slow = fn(jd, body, (base & ~capi.SEFLG_SPEED) | capi.SEFLG_SPEED3)
                self.assertTrue(slow.return_flags & capi.SEFLG_SPEED3)
                self.assertNotEqual(slow.coordinates[3:], (0.0, 0.0, 0.0))
                both = fn(jd, body, base | capi.SEFLG_SPEED3)
                self.assertEqual(both.coordinates, degrees)
                self.assertFalse(both.return_flags & capi.SEFLG_SPEED3)

    def test_origins_and_reference_frames(self):
        path = find_ephemeris_path("sepl_18.se1")
        if path is None:
            self.skipTest("Swiss planetary data unavailable")
        capi.swe_close()
        self.addCleanup(capi.swe_close)
        capi.swe_set_ephe_path(str(path))
        jd, body = 2451545.0, capi.SE_MARS
        flags = (capi.SEFLG_SWIEPH | capi.SEFLG_XYZ | capi.SEFLG_EQUATORIAL
                 | capi.SEFLG_J2000 | capi.SEFLG_ICRS | capi.SEFLG_TRUEPOS)
        bary = flags | capi.SEFLG_BARYCTR
        target = swisseph.calc(jd, body, bary)
        jupiter = swisseph.calc(jd, capi.SE_JUPITER, bary)
        relative = swisseph.calc_pctr(jd, body, capi.SE_JUPITER, flags)
        self.assertIs(type(relative.coordinates), types.CartesianCoordinates)
        self.assertTrue(target.return_flags & capi.SEFLG_BARYCTR)
        self.assertTrue(target.return_flags & capi.SEFLG_NONUT)
        for actual, a, b in zip(relative.coordinates, target.coordinates,
                                jupiter.coordinates):
            self.assertAlmostEqual(actual, a - b, places=10)
        capi.swe_set_topo(12.0, 45.0, 80.0)
        conflict = swisseph.calc(jd, body, bary | capi.SEFLG_HELCTR | capi.SEFLG_TOPOCTR)
        self.assertTrue(conflict.return_flags & capi.SEFLG_TOPOCTR)
        self.assertFalse(conflict.return_flags & (capi.SEFLG_BARYCTR | capi.SEFLG_HELCTR))
        self.assertNotEqual(conflict.coordinates, target.coordinates)
        helio_sun = swisseph.calc(jd, capi.SE_SUN, flags | capi.SEFLG_HELCTR)
        self.assertEqual(helio_sun.coordinates, (0.0,) * 6)

    def test_raw_fallback_preserves_output_and_converts_identifiers_once(self):
        class Body:
            calls = 0

            def __index__(self):
                self.calls += 1
                return capi.SE_ECL_NUT

        data = (2.0, 3.0, 4.0, 5.0, 6.0, 7.0)
        for body, center, code in (
            (Body(), capi.SE_MARS, 0),
            (capi.SE_MARS, Body(), capi.SEFLG_EQUATORIAL),
            (capi.SE_MARS, capi.SE_JUPITER, capi.SEFLG_XYZ | capi.SEFLG_RADIANS),
        ):
            with self.subTest(body=body, center=center, flags=code):
                with patch.object(capi, "swe_calc_pctr", return_value=(code, data, "warning")):
                    result = swisseph.calc_pctr(2451545.0, body, center)
                self.assertIs(type(result.coordinates), tuple)
                self.assertEqual(result, (code, data, "warning"))
                for operand in (body, center):
                    if isinstance(operand, Body):
                        self.assertEqual(operand.calls, 1)
        body = Body()
        self.assertIs(type(swisseph.calc(2451545.0, body).coordinates),
                      types.ObliquityNutation)
        self.assertEqual(body.calls, 1)

    def test_warning_and_error_outputs(self):
        coordinates = (1.0, 2.0, 3.0, 4.0, 5.0, 6.0)
        for name in ("calc", "calc_ut", "calc_pctr"):
            fn = getattr(swisseph, name)
            args = (2451545, capi.SE_MARS)
            if name == "calc_pctr":
                args += (capi.SE_EARTH,)
            with self.subTest(function=name):
                with patch.object(capi, "swe_" + name,
                                  return_value=(capi.SEFLG_JPLEPH, coordinates,
                                                "fallback warning")):
                    result = fn(*args)
                    self.assertEqual((result.return_flags, result.coordinates,
                                      result.message),
                                     (capi.SEFLG_JPLEPH, coordinates, "fallback warning"))
                with patch.object(capi, "swe_" + name,
                                  return_value=(-1, coordinates, "failure")):
                    with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                        fn(*args)
                    self.assertEqual((caught.exception.return_code, caught.exception.xx,
                                      caught.exception.serr), (-1, coordinates, "failure"))
