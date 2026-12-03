# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiAzaltTests(unittest.TestCase):

    def test_ecliptic_coordinates(self):
        result = capi.swe_azalt(
            2454503.06,
            capi.SE_ECL2HOR,
            (12.1, 49.0, 330.0),
            0.0,
            30.0,
            (317.1314505588256, -8.170833565488458e-05, 1.0),
        )

        self.assertEqual(len(result), 3)
        self.assertAlmostEqual(result[0], 31.000507789830635)
        self.assertAlmostEqual(result[1], 19.979725380019925)
        self.assertAlmostEqual(result[2], 20.01972200258643)

    def test_rejects_non_numeric_geopos_item(self):
        with self.assertRaises(TypeError) as context:
            capi.swe_azalt(
                2454503.06,
                capi.SE_ECL2HOR,
                (12.1, "north", 330.0),
                0.0,
                30.0,
                (317.0, 0.0, 1.0),
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.capi.swe_azalt: geopos[1] is not a number",
        )

    def test_rejects_non_sequence_geopos(self):
        with self.assertRaises(TypeError) as context:
            capi.swe_azalt(
                2454503.06,
                capi.SE_ECL2HOR,
                None,
                0.0,
                30.0,
                (317.0, 0.0, 1.0),
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.capi.swe_azalt: geopos is not a sequence",
        )

    def test_rejects_short_xin(self):
        with self.assertRaises(TypeError) as context:
            capi.swe_azalt(
                2454503.06,
                capi.SE_ECL2HOR,
                (12.1, 49.0, 330.0),
                0.0,
                30.0,
                (317.0, 0.0),
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.capi.swe_azalt: xin must contain at least 3 items",
        )

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_azalt(
                tjd_ut=2454503.06,
                calc_flag=capi.SE_ECL2HOR,
                geopos=(12.1, 49.0, 330.0),
                atpress=0.0,
                attemp=30.0,
                xin=(317.0, 0.0, 1.0),
            )
