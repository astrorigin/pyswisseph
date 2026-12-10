# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import pickle
import unittest
from typing import get_type_hints

import swisseph
from swisseph import capi
from swisseph.types import CoordinateTransformResult, CoordinateTransformWithSpeedsResult


class CoordinateTransformResultTests(unittest.TestCase):
    def test_named_results_and_numeric_inputs(self):
        for name, result_type, coordinates in (
            ("cotrans", CoordinateTransformResult, (120.0, 20.0, -2.5)),
            ("cotrans_sp", CoordinateTransformWithSpeedsResult,
             (120.0, 20.0, -2.5, 1.0, 2.0, -3.0)),
        ):
            fn = getattr(swisseph, name)
            raw_fn = getattr(capi, "swe_" + name)
            self.assertIs(get_type_hints(fn)["return"], result_type)
            for obliquity in (23.4, -23.4, 0.0, -0.0, float("nan"),
                              float("inf"), -float("inf")):
                with self.subTest(function=name, obliquity=obliquity):
                    result = fn(coordinates, obliquity)
                    raw = raw_fn(coordinates, obliquity)
                    self.assertIs(type(result), result_type)
                    for actual, expected in zip(result, raw):
                        if math.isnan(expected):
                            self.assertTrue(math.isnan(actual))
                        else:
                            self.assertEqual(actual, expected)
                    self.assertEqual(result.distance, coordinates[2])
                    if name == "cotrans_sp":
                        self.assertEqual(result.radial_speed, coordinates[5])
                    if math.isfinite(obliquity):
                        self.assertEqual(result, raw)
                        self.assertEqual(hash(result), hash(raw))
                        restored = pickle.loads(pickle.dumps(result))
                        self.assertIs(type(restored), result_type)
                        self.assertEqual(restored, result)

            class NumericObliquity:
                calls = 0

                def __float__(self):
                    self.calls += 1
                    return 23.4

            value = NumericObliquity()
            result = fn(coordinates, value)
            self.assertEqual(value.calls, 1)
            self.assertEqual(result, raw_fn(coordinates, 23.4))
            with self.assertRaises(TypeError):
                fn(coordinates, "23.4")

    def test_degree_rotation_round_trip(self):
        ecliptic = (90.0, 0.0, 3.75)
        equatorial = swisseph.cotrans(ecliptic, -23.4)
        self.assertAlmostEqual(equatorial.longitude, 90.0)
        self.assertAlmostEqual(equatorial.latitude, 23.4)
        self.assertEqual(equatorial.distance, ecliptic[2])
        coordinates = (*ecliptic, 2.0, 1.0, -0.125)
        rotated = swisseph.cotrans_sp(coordinates, -23.4)
        restored = swisseph.cotrans_sp(rotated, 23.4)
        for actual, expected in zip(restored, coordinates):
            self.assertAlmostEqual(actual, expected, places=12)
