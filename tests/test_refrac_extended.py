# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest

import swisseph
from swisseph import capi, legacy


class RefracExtendedTests(unittest.TestCase):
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
                    ), (result, details))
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
        self.assertLess(result, dip)
        self.assertEqual(details[:3], (dip, dip, 0.0))
        extended = capi.swe_refrac_extended(10, 0, 0, 10, 0.0065, capi.SE_TRUE_TO_APP)[0]
        self.assertNotEqual(extended, 10)
        self.assertEqual(capi.swe_refrac(10, 0, 10, capi.SE_TRUE_TO_APP), 10)

    def test_invalid_flag_and_undefined_dip(self):
        args = (10, 1000, 1010, 10, 0.0065)
        expected = capi.swe_refrac_extended(*args, capi.SE_APP_TO_TRUE)
        self.assertEqual(capi.swe_refrac_extended(*args, 99), expected)
        self.assertEqual(legacy.refrac_extended(*args, 99), (expected[0], expected[1][:4]))
        with self.assertRaises(ValueError):
            swisseph.refrac_extended(*args, 99)
        result, details = swisseph.refrac_extended(10, 1000, 1010, -272, 1, capi.SE_TRUE_TO_APP)
        self.assertTrue(math.isnan(details[3]))
        self.assertIsInstance(result, float)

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
