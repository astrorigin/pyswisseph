# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import unittest
from typing import get_type_hints

import swisseph
from swisseph import capi
from swisseph.types import HorizontalCoordinates


class AzaltTests(unittest.TestCase):

    def test_named_coordinates(self):
        self.assertIs(get_type_hints(swisseph.azalt)["return"],
                      HorizontalCoordinates)
        jd, site, coordinates = 2454503.06, (12.1, 49.0, 330.0), (317.0, 10.0)
        for flag in (capi.SE_ECL2HOR, capi.SE_EQU2HOR):
            with self.subTest(flag=flag):
                result = swisseph.azalt(jd, flag, site, coordinates)
                raw = capi.swe_azalt(jd, flag, site, 0.0, 15.0,
                                     coordinates + (0.0,))
                self.assertIs(type(result), HorizontalCoordinates)
                azimuth, true_altitude, apparent_altitude = result
                self.assertEqual((result.azimuth, result.true_altitude,
                                  result.apparent_altitude), raw)
                self.assertEqual((azimuth, true_altitude, apparent_altitude), raw)
                self.assertEqual(result[1], true_altitude)
                self.assertEqual(hash(result), hash(raw))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), HorizontalCoordinates)
                self.assertEqual(restored, result)

    def test_nonfinite_horizon_inputs(self):
        with self.assertRaisesRegex(ValueError, "attemp must be finite"):
            swisseph.azalt(2451545.0, 0, (0, 0, 0), (30, 0), attemp=float("nan"))
        with self.assertRaisesRegex(ValueError, "azimuth must be finite"):
            swisseph.azalt_rev(2451545.0, 0, (0, 0, 0), float("inf"), 10)
        # xin[2] is an ignored trailing item; xin[1] is required.
        with self.assertRaisesRegex(ValueError, "^xin\\[1\\] must be finite$"):
            swisseph.azalt(2451545.0, 0, (0, 0, 0), (30, float("nan"), 1.0))

    def test_ecliptic_coordinates(self):
        result = swisseph.azalt(
            2454503.06,
            swisseph.constants.SE_ECL2HOR,
            (12.1, 49.0, 330.0),
            (317.1314505588256, -8.170833565488458e-05, 1.0),
            atpress=0.0,
            attemp=30.0,
        )

        self.assertEqual(len(result), 3)
        self.assertAlmostEqual(result[0], 31.000507789830635)
        self.assertAlmostEqual(result[1], 19.979725380019925)
        self.assertAlmostEqual(result[2], 20.01972200258643)

    def test_keywords(self):
        result = swisseph.azalt(
            tjd_ut=2454503.06,
            calc_flag=swisseph.constants.SE_ECL2HOR,
            geopos=(12.1, 49.0, 330.0),
            xin=(317.1314505588256, -8.170833565488458e-05),
            atpress=0.0,
            attemp=30.0,
        )

        self.assertAlmostEqual(result[0], 31.000507789830635)

    def test_rejects_invalid_calc_flag(self):
        with self.assertRaises(ValueError) as context:
            swisseph.azalt(2454503.06, -1, (12.1, 49.0, 330.0), (317.0, 0.0))

        self.assertEqual(
            str(context.exception),
            "calc_flag must be constants.SE_ECL2HOR or constants.SE_EQU2HOR",
        )

    def test_rejects_invalid_geographic_latitude(self):
        with self.assertRaises(ValueError) as context:
            swisseph.azalt(
                2454503.06,
                swisseph.constants.SE_ECL2HOR,
                (12.1, 91.0, 330.0),
                (317.0, 0.0),
            )

        self.assertEqual(
            str(context.exception),
            "geopos[1] must be between -90 and 90 degrees",
        )

    def test_rejects_short_xin(self):
        with self.assertRaises(TypeError) as context:
            swisseph.azalt(
                2454503.06,
                swisseph.constants.SE_ECL2HOR,
                (12.1, 49.0, 330.0),
                (317.0,),
            )

        self.assertEqual(str(context.exception),
                         "xin must be a sequence of at least 2 items")

    def test_rejects_negative_pressure(self):
        with self.assertRaises(ValueError) as context:
            swisseph.azalt(
                2454503.06,
                swisseph.constants.SE_ECL2HOR,
                (12.1, 49.0, 330.0),
                (317.0, 0.0),
                atpress=-1.0,
            )

        self.assertEqual(
            str(context.exception),
            "atpress must be greater than or equal to zero",
        )

    def test_two_or_three_input_coordinates(self):
        args = (
            2454503.06,
            swisseph.constants.SE_ECL2HOR,
            (12.1, 49.0, 330.0),
        )

        result_with_two = swisseph.azalt(
            *args,
            (317.1314505588256, -8.170833565488458e-05),
        )
        result_with_three = swisseph.azalt(
            *args,
            (317.1314505588256, -8.170833565488458e-05, 42.0),
        )

        self.assertEqual(result_with_two, result_with_three)


if __name__ == "__main__":
    unittest.main()
