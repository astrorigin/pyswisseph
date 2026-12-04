# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph
from swisseph import capi, constants, legacy


class RefracTests(unittest.TestCase):
    def test_both_directions_and_layers(self):
        for direction in (capi.SE_TRUE_TO_APP, capi.SE_APP_TO_TRUE):
            for altitude in (-10, -1, 0, 1, 10, 45, 90):
                with self.subTest(direction=direction, altitude=altitude):
                    raw = capi.swe_refrac(altitude, 1010, 10, direction)
                    self.assertIsInstance(raw, float)
                    self.assertEqual(swisseph.refrac(altitude=altitude, pressure=1010,
                                                     temperature=10, direction=direction), raw)
                    self.assertEqual(legacy.refrac(alt=altitude, atpress=1010,
                                                   attemp=10, flag=direction), raw)
        apparent = swisseph.refrac(10, 1010, 10, constants.SE_TRUE_TO_APP)
        self.assertGreater(apparent, 10)
        self.assertAlmostEqual(swisseph.refrac(apparent, 1010, 10, constants.SE_APP_TO_TRUE),
                               10, delta=0.002)
        self.assertEqual(capi.swe_refrac(-10, 1010, 10, capi.SE_TRUE_TO_APP), -10.0)
        self.assertEqual(capi.swe_refrac(-1, 1010, 10, capi.SE_APP_TO_TRUE), -1.0)
        self.assertGreater(capi.swe_refrac(0, 1010, 10, capi.SE_TRUE_TO_APP), 0)

    def test_zero_pressure_and_unrecognized_flag(self):
        for direction in (capi.SE_TRUE_TO_APP, capi.SE_APP_TO_TRUE):
            self.assertEqual(swisseph.refrac(10, 0, 10, direction), 10.0)
        expected = capi.swe_refrac(10, 1010, 10, capi.SE_APP_TO_TRUE)
        self.assertEqual(capi.swe_refrac(10, 1010, 10, 99), expected)
        self.assertEqual(legacy.refrac(10, 1010, 10, 99), expected)
        with self.assertRaises(ValueError):
            swisseph.refrac(10, 1010, 10, 99)

    def test_validation(self):
        for index, invalid in ((0, -91), (0, 91), (1, -1), (2, -273),
                               (2, -300), (0, float("nan")), (1, float("inf")),
                               (2, 10**1000)):
            error = OverflowError if invalid == 10**1000 else ValueError
            args = [10, 1010, 10, capi.SE_TRUE_TO_APP]
            args[index] = invalid
            with self.subTest(index=index, value=str(invalid)[:15]), self.assertRaises(error):
                swisseph.refrac(*args)
        with self.assertRaises(TypeError):
            swisseph.refrac("10", 1010, 10, capi.SE_TRUE_TO_APP)
        with self.assertRaises(TypeError):
            swisseph.refrac(10, 1010, 10, 0.0)
        with self.assertRaises(TypeError):
            capi.swe_refrac(inalt=10, atpress=1010, attemp=10, calc_flag=0)
        with self.assertRaises(OverflowError):
            capi.swe_refrac(10, 1010, 10, 1 << 100)
