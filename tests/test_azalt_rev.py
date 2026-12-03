# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


class AzaltRevTests(unittest.TestCase):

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

    def test_rejects_invalid_geopos_length(self):
        with self.assertRaises(ValueError) as context:
            swisseph.azalt_rev(
                2454503.06,
                swisseph.constants.SE_HOR2ECL,
                (12.1, 49.0),
                31.0,
                20.0,
            )

        self.assertEqual(
            str(context.exception),
            "geopos must contain exactly 3 items",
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
