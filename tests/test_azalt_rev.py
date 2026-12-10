# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import unittest
from typing import get_args, get_type_hints

import swisseph
from swisseph import capi
from swisseph.types import EclipticAngles, EquatorialAngles


class AzaltRevTests(unittest.TestCase):

    def test_frame_specific_named_angles(self):
        annotation = get_type_hints(swisseph.azalt_rev)["return"]
        self.assertEqual(set(get_args(annotation)), {EclipticAngles, EquatorialAngles})
        site = (12.1, 49.0, 330.0)
        for flag, result_type in ((capi.SE_HOR2ECL, EclipticAngles),
                                  (capi.SE_HOR2EQU, EquatorialAngles)):
            with self.subTest(flag=flag):
                result = swisseph.azalt_rev(2454503.06, flag, site, 31.0, 20.0)
                raw = capi.swe_azalt_rev(2454503.06, flag, site, (31.0, 20.0))
                self.assertIs(type(result), result_type)
                first, second = result
                if flag == capi.SE_HOR2ECL:
                    self.assertEqual((result.longitude, result.latitude), raw)
                else:
                    self.assertEqual((result.right_ascension, result.declination), raw)
                self.assertEqual((first, second), raw)
                self.assertEqual(result[0], first)
                self.assertEqual(hash(result), hash(raw))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), result_type)
                self.assertEqual(restored, result)

    def test_ecliptic_coordinates(self):
        result = swisseph.azalt_rev(
            2454503.06,
            swisseph.constants.SE_HOR2ECL,
            (12.1, 49.0, 330.0),
            31.000507789830635,
            19.979725380019925,
        )

        self.assertEqual(len(result), 2)
        self.assertAlmostEqual(result[0], 317.1314505588256)
        self.assertAlmostEqual(result[1], -8.170833565488458e-05)

    def test_equatorial_coordinates(self):
        tjd_ut = 2454503.06
        geopos = (12.1, 49.0, 330.0)
        equatorial = (120.0, -20.0)
        horizontal = swisseph.azalt(
            tjd_ut,
            swisseph.constants.SE_EQU2HOR,
            geopos,
            equatorial,
        )

        result = swisseph.azalt_rev(
            tjd_ut,
            swisseph.constants.SE_HOR2EQU,
            geopos,
            horizontal[0],
            horizontal[1],
        )

        self.assertAlmostEqual(result[0], equatorial[0])
        self.assertAlmostEqual(result[1], equatorial[1])

    def test_keywords(self):
        result = swisseph.azalt_rev(
            tjd_ut=2454503.06,
            calc_flag=swisseph.constants.SE_HOR2ECL,
            geopos=(12.1, 49.0, 330.0),
            azimuth=31.000507789830635,
            true_altitude=19.979725380019925,
        )

        self.assertAlmostEqual(result[0], 317.1314505588256)

    def test_periodic_azimuth(self):
        args = (
            2454503.06,
            swisseph.constants.SE_HOR2ECL,
            (12.1, 49.0, 330.0),
        )

        normalized = swisseph.azalt_rev(
            *args,
            31.000507789830635,
            19.979725380019925,
        )
        outside_range = swisseph.azalt_rev(
            *args,
            391.000507789830635,
            19.979725380019925,
        )

        self.assertAlmostEqual(normalized[0], outside_range[0])
        self.assertAlmostEqual(normalized[1], outside_range[1])

    def test_rejects_invalid_calc_flag(self):
        with self.assertRaises(ValueError) as context:
            swisseph.azalt_rev(
                2454503.06,
                -1,
                (12.1, 49.0, 330.0),
                31.0,
                20.0,
            )

        self.assertEqual(
            str(context.exception),
            "calc_flag must be constants.SE_HOR2ECL or constants.SE_HOR2EQU",
        )

    def test_rejects_invalid_geographic_latitude(self):
        with self.assertRaises(ValueError) as context:
            swisseph.azalt_rev(
                2454503.06,
                swisseph.constants.SE_HOR2ECL,
                (12.1, 91.0, 330.0),
                31.0,
                20.0,
            )

        self.assertEqual(
            str(context.exception),
            "geopos[1] must be between -90 and 90 degrees",
        )

    def test_rejects_short_geopos(self):
        with self.assertRaises(TypeError) as context:
            swisseph.azalt_rev(
                2454503.06,
                swisseph.constants.SE_HOR2ECL,
                (12.1, 49.0),
                31.0,
                20.0,
            )

        self.assertEqual(
            str(context.exception),
            "geopos must be a sequence of at least 3 items",
        )

    def test_rejects_invalid_true_altitude(self):
        with self.assertRaises(ValueError) as context:
            swisseph.azalt_rev(
                2454503.06,
                swisseph.constants.SE_HOR2ECL,
                (12.1, 49.0, 330.0),
                31.0,
                91.0,
            )

        self.assertEqual(
            str(context.exception),
            "true_altitude must be between -90 and 90 degrees",
        )


if __name__ == "__main__":
    unittest.main()
