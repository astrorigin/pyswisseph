# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import unittest
from typing import get_type_hints
from unittest.mock import patch

import swisseph
from swisseph import capi
from swisseph.types import (
    HouseAngles, HouseAngleSpeeds, HousesResult, HousesWithSpeedsResult,
)


class HousesResultTests(unittest.TestCase):
    def assert_angle_mapping(self, result, native):
        self.assertEqual((result.ascendant, result.midheaven, result.armc,
                          result.vertex, result.equatorial_ascendant,
                          result.koch_coascendant, result.munkasey_coascendant,
                          result.polar_ascendant), native[:8])

    def assert_angles(self, result, native):
        self.assertIs(type(result), HouseAngles)
        self.assert_angle_mapping(result, native)
        self.assertEqual((result.reserved_8, result.sunshine_solar_declination),
                         (native[8], native[9]))
        self.assertEqual(len(result), 10)
        self.assertEqual(result[9], result.sunshine_solar_declination)

    def test_named_results_with_speeds(self):
        for name in ("houses_armc_ex2", "houses_ex2"):
            fn = getattr(swisseph, name)
            self.assertIs(get_type_hints(fn)["return"], HousesWithSpeedsResult)
            for hsys, lat in (("P", 47.37), ("G", 47.37), ("P", 80.0),
                              ("G", 80.0), ("I", 47.37), ("i", 47.37)):
                with self.subTest(function=name, system=hsys, latitude=lat):
                    if name == "houses_armc_ex2":
                        declination = 10.0 if hsys in ("I", "i") else 0.0
                        result = fn(120, lat, 23.4, hsys,
                                    sun_declination=declination)
                        raw = capi.swe_houses_armc_ex2(120, lat, 23.4, ord(hsys),
                                                       (0.0,) * 9 + (declination,))
                    else:
                        result = fn(2451545, lat, 8.55, hsys, capi.SEFLG_RADIANS)
                        raw = capi.swe_houses_ex2(2451545, capi.SEFLG_RADIANS,
                                                  lat, 8.55, ord(hsys))
                    expected = (raw[0], raw[1][1:], raw[2], raw[3][1:], raw[4][:8], raw[5])
                    self.assertIs(type(result), HousesWithSpeedsResult)
                    code, cusps, ascmc, cusp_speed, ascmc_speed, message = result
                    self.assertEqual((result.return_code, result.cusps, result.ascmc,
                                      result.cusp_speeds, result.ascmc_speeds,
                                      result.message), expected)
                    self.assertEqual((code, cusps, ascmc, cusp_speed, ascmc_speed,
                                      message), expected)
                    self.assertEqual((cusps[0], cusp_speed[0]), (raw[1][1], raw[3][1]))
                    self.assertEqual(len(cusps), 36 if hsys == "G" else 12)
                    self.assertEqual(len(cusp_speed), len(cusps))
                    self.assertIs(type(cusps), tuple)
                    self.assertIs(type(cusp_speed), tuple)
                    self.assert_angles(ascmc, raw[2])
                    self.assertIs(type(ascmc_speed), HouseAngleSpeeds)
                    self.assert_angle_mapping(ascmc_speed, raw[4])
                    self.assertEqual(len(ascmc_speed), 8)
                    self.assertEqual(raw[4][8:], (0., 0.))
                    self.assertEqual(hash(ascmc_speed), hash(raw[4][:8]))
                    self.assertEqual(hash(ascmc), hash(raw[2]))
                    if lat == 80.0:
                        self.assertLess(code, 0)
                        self.assertTrue(any(cusps[:12]))
                        self.assertTrue(message)
                    if hsys in ("I", "i") and name == "houses_armc_ex2":
                        self.assertEqual(ascmc[9], 10.0)
                    self.assertEqual(hash(result), hash(expected))
                    restored = pickle.loads(pickle.dumps(result))
                    self.assertIs(type(restored), HousesWithSpeedsResult)
                    self.assertIs(type(restored.ascmc_speeds), HouseAngleSpeeds)
                    self.assertIs(type(restored.ascmc), HouseAngles)
                    self.assertEqual(restored, result)
        raw = (0, (0.0,) * 13, (*map(float, range(8)), 0., 9.),
               (0.0,) * 13, (*map(float, range(10, 18)), 0., 0.), "warning")
        with patch.object(capi, "swe_houses_ex2", return_value=raw):
            result = swisseph.houses_ex2(2451545, 47, 8)
        self.assertEqual(result.message, "warning")
        self.assert_angles(result.ascmc, raw[2])
        self.assert_angle_mapping(result.ascmc_speeds, raw[4])

    def test_named_results_and_cusp_indexing(self):
        for name in ("houses", "houses_armc", "houses_ex"):
            fn = getattr(swisseph, name)
            self.assertIs(get_type_hints(fn)["return"], HousesResult)
            for hsys, lat in (("P", 47.37), ("G", 47.37), ("P", 80.0),
                              ("G", 80.0), ("I", 47.37), ("i", 47.37)):
                with self.subTest(function=name, system=hsys, latitude=lat):
                    if name == "houses_armc":
                        declination = 10.0 if hsys in ("I", "i") else 0.0
                        result = fn(120, lat, 23.4, hsys,
                                    sun_declination=declination)
                        raw = capi.swe_houses_armc(120, lat, 23.4, ord(hsys),
                                                   (0.0,) * 9 + (declination,))
                    elif name == "houses_ex":
                        result = fn(2451545, lat, 8.55, hsys, capi.SEFLG_RADIANS)
                        raw = capi.swe_houses_ex(2451545, capi.SEFLG_RADIANS,
                                                 lat, 8.55, ord(hsys))
                    else:
                        result = fn(2451545, lat, 8.55, hsys)
                        raw = capi.swe_houses(2451545, lat, 8.55, ord(hsys))
                    expected = (raw[0], raw[1][1:], raw[2])
                    self.assertIs(type(result), HousesResult)
                    code, cusps, ascmc = result
                    self.assertEqual((result.return_code, result.cusps, result.ascmc),
                                     expected)
                    self.assertEqual((code, cusps, ascmc), expected)
                    self.assertEqual(cusps[0], raw[1][1])
                    self.assertIs(type(cusps), tuple)
                    self.assert_angles(ascmc, raw[2])
                    self.assertEqual(len(cusps), 36 if hsys == "G" else 12)
                    if lat == 80.0:
                        self.assertLess(code, 0)
                        self.assertTrue(any(cusps[:12]))
                    if hsys in ("I", "i") and name == "houses_armc":
                        self.assertEqual(ascmc[9], 10.0)
                    self.assertEqual(hash(result), hash(expected))
                    restored = pickle.loads(pickle.dumps(result))
                    self.assertIs(type(restored), HousesResult)
                    self.assertIs(type(restored.ascmc), HouseAngles)
                    self.assertEqual(restored, result)
