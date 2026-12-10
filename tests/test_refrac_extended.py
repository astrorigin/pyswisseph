# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import pickle
import unittest
from typing import get_type_hints
from unittest.mock import patch

import swisseph
from swisseph import capi, legacy
from swisseph.types import RefractionDetails, RefractionResult


class RefracExtendedTests(unittest.TestCase):
    def test_named_result(self):
        self.assertIs(get_type_hints(swisseph.refrac_extended)["return"],
                      RefractionResult)
        for direction in (capi.SE_TRUE_TO_APP, capi.SE_APP_TO_TRUE):
            for altitude in (-10, 10):
                with self.subTest(direction=direction, altitude=altitude):
                    args = (altitude, 1000, 1010, 10, 0.0065, direction)
                    result = swisseph.refrac_extended(*args)
                    raw = capi.swe_refrac_extended(*args)
                    self.assertIs(type(result), RefractionResult)
                    converted, details = result
                    expected = (raw[0], raw[1][:4])
                    self.assertIs(type(details), RefractionDetails)
                    self.assertEqual(len(details), 4)
                    self.assertEqual((details.true_altitude, details.apparent_altitude,
                                      details.refraction, details.horizon_dip), raw[1][:4])
                    self.assertEqual((result.converted_altitude, result.details), expected)
                    self.assertEqual((converted, details), expected)
                    self.assertEqual(result[1], details)
                    self.assertEqual(hash(result), hash(expected))
                    restored = pickle.loads(pickle.dumps(result))
                    self.assertIs(type(restored), RefractionResult)
                    self.assertIs(type(restored.details), RefractionDetails)
                    self.assertEqual(restored, result)

    def test_layers_directions_and_horizon(self):
        for flag in (capi.SE_TRUE_TO_APP, capi.SE_APP_TO_TRUE):
            for altitude in (-10, -1, 0, 10, 45):
                with self.subTest(flag=flag, altitude=altitude):
                    result, details = capi.swe_refrac_extended(altitude, 1000, 1010, 10, 0.0065, flag)
                    self.assertEqual(len(details), 20)
                    self.assertTrue(all(isinstance(x, float) for x in details))
                    self.assertEqual(details[4:], (0.0,) * 16)
                    self.assertLess(details[3], 0)
                    self.assertEqual(swisseph.refrac_extended(
                        altitude=altitude, observer_altitude=1000, pressure=1010,
                        temperature=10, lapse_rate=0.0065, direction=flag
                    ), (result, details[:4]))
                    self.assertEqual(legacy.refrac_extended(
                        alt=altitude, geoalt=1000, atpress=1010, attemp=10,
                        lapserate=0.0065, flag=flag
                    ), (result, details[:4]))
        result, details = capi.swe_refrac_extended(-1, 1000, 1010, 10, 0.0065, capi.SE_TRUE_TO_APP)
        self.assertGreater(result, -1)
        self.assertEqual(details[0], -1)
        result, details = capi.swe_refrac_extended(-10, 1000, 1010, 10, 0.0065, capi.SE_TRUE_TO_APP)
        self.assertEqual((result, details[:3]), (-10.0, (-10.0, -10.0, 0.0)))

    def test_exact_dip_and_zero_pressure(self):
        _, details = capi.swe_refrac_extended(10, 1000, 1010, 10, 0.0065, capi.SE_APP_TO_TRUE)
        dip = details[3]
        result, details = capi.swe_refrac_extended(dip, 1000, 1010, 10, 0.0065, capi.SE_APP_TO_TRUE)
        named = swisseph.refrac_extended(dip, 1000, 1010, 10, 0.0065,
                                        capi.SE_APP_TO_TRUE)
        self.assertEqual((named.converted_altitude, named.details), (result, details[:4]))
        extended = capi.swe_refrac_extended(10, 0, 0, 10, 0.0065, capi.SE_TRUE_TO_APP)[0]
        self.assertNotEqual(extended, 10)
        self.assertEqual(capi.swe_refrac(10, 0, 10, capi.SE_TRUE_TO_APP), 10)

    def test_preserves_native_result_with_unavailable_dip(self):
        for direction in (capi.SE_TRUE_TO_APP, capi.SE_APP_TO_TRUE):
            with self.subTest(direction=direction):
                args = (5., 100., 1013., 15., 10., direction)
                converted, details = capi.swe_refrac_extended(*args)
                result = swisseph.refrac_extended(*args)
                for actual, native in zip(
                    (result.converted_altitude, *result.details),
                    (converted, *details[:4]),
                ):
                    if math.isnan(native):
                        self.assertTrue(math.isnan(actual))
                    else:
                        self.assertEqual(actual, native)

    def test_nan_dip_is_preserved_in_named_field(self):
        details = (5., 5.2, 0.2, float("nan"), *(0.,) * 16)
        with patch.object(capi, "swe_refrac_extended", return_value=(5.2, details)):
            result = swisseph.refrac_extended(
                5., 100., 1013., 15., 10., capi.SE_TRUE_TO_APP,
            )
        self.assertEqual(result.converted_altitude, 5.2)
        self.assertEqual(result.details[:3], details[:3])
        self.assertTrue(math.isnan(result.details.horizon_dip))

    def test_invalid_flag(self):
        args = (10, 1000, 1010, 10, 0.0065)
        expected = capi.swe_refrac_extended(*args, capi.SE_APP_TO_TRUE)
        self.assertEqual(capi.swe_refrac_extended(*args, 99), expected)
        self.assertEqual(legacy.refrac_extended(*args, 99), (expected[0], expected[1][:4]))
        with self.assertRaises(ValueError):
            swisseph.refrac_extended(*args, 99)

    def test_validation(self):
        for index, value in ((0, -91), (0, 91), (1, -1), (2, -1), (3, -273),
                             (4, float("nan")), (1, float("inf")), (0, 10**1000)):
            error = OverflowError if value == 10**1000 else ValueError
            args = [10, 1000, 1010, 10, 0.0065, capi.SE_TRUE_TO_APP]
            args[index] = value
            with self.subTest(index=index, value=str(value)[:15]), self.assertRaises(error):
                swisseph.refrac_extended(*args)
        with self.assertRaises(TypeError):
            swisseph.refrac_extended("10", 1000, 1010, 10, 0.0065, 0)
        with self.assertRaises(TypeError):
            swisseph.refrac_extended(10, 1000, 1010, 10, 0.0065, 0.0)
        with self.assertRaises(TypeError):
            capi.swe_refrac_extended(inalt=10, geoalt=0, atpress=1010,
                                     attemp=10, lapse_rate=0.0065, calc_flag=0)
        with self.assertRaises(OverflowError):
            capi.swe_refrac_extended(10, 0, 1010, 10, 0.0065, 1 << 100)
