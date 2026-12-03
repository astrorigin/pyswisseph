# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiAzaltRevTests(unittest.TestCase):

    def test_ecliptic_coordinates(self):
        result = capi.swe_azalt_rev(
            2454503.06,
            capi.SE_HOR2ECL,
            (12.1, 49.0, 330.0),
            (31.000507789830635, 19.979725380019925),
        )

        self.assertEqual(len(result), 2)
        self.assertAlmostEqual(result[0], 317.1314505588256)
        self.assertAlmostEqual(result[1], -8.170833565488458e-05)

    def test_equatorial_coordinates(self):
        tjd_ut = 2454503.06
        geopos = (12.1, 49.0, 330.0)
        equatorial = (120.0, -20.0, 1.0)
        horizontal = capi.swe_azalt(
            tjd_ut,
            capi.SE_EQU2HOR,
            geopos,
            0.0,
            15.0,
            equatorial,
        )

        result = capi.swe_azalt_rev(
            tjd_ut,
            capi.SE_HOR2EQU,
            geopos,
            horizontal,
        )

        self.assertAlmostEqual(result[0], equatorial[0])
        self.assertAlmostEqual(result[1], equatorial[1])

    def test_ignores_additional_sequence_items(self):
        result = capi.swe_azalt_rev(
            2454503.06,
            capi.SE_HOR2ECL,
            (12.1, 49.0, 330.0, 999.0),
            (31.000507789830635, 19.979725380019925, 999.0),
        )

        self.assertAlmostEqual(result[0], 317.1314505588256)

    def test_passes_flag_without_validation(self):
        args = (
            2454503.06,
            (12.1, 49.0, 330.0),
            (31.000507789830635, 19.979725380019925),
        )

        invalid_flag_result = capi.swe_azalt_rev(args[0], -1, args[1], args[2])
        equatorial_result = capi.swe_azalt_rev(
            args[0], capi.SE_HOR2EQU, args[1], args[2]
        )

        self.assertEqual(invalid_flag_result, equatorial_result)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_azalt_rev(
                tjd_ut=2454503.06,
                calc_flag=capi.SE_HOR2ECL,
                geopos=(12.1, 49.0, 330.0),
                xin=(31.0, 20.0),
            )

    def test_rejects_non_numeric_xin_item(self):
        with self.assertRaises(TypeError) as context:
            capi.swe_azalt_rev(
                2454503.06,
                capi.SE_HOR2ECL,
                (12.1, 49.0, 330.0),
                (31.0, "high"),
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.capi.swe_azalt_rev: xin[1] is not a number",
        )

    def test_rejects_short_geopos(self):
        with self.assertRaises(TypeError) as context:
            capi.swe_azalt_rev(
                2454503.06,
                capi.SE_HOR2ECL,
                (12.1, 49.0),
                (31.0, 20.0),
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.capi.swe_azalt_rev: geopos must contain at least 3 items",
        )

    def test_rejects_short_xin(self):
        with self.assertRaises(TypeError) as context:
            capi.swe_azalt_rev(
                2454503.06,
                capi.SE_HOR2ECL,
                (12.1, 49.0, 330.0),
                (31.0,),
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.capi.swe_azalt_rev: xin must contain at least 2 items",
        )


if __name__ == "__main__":
    unittest.main()
