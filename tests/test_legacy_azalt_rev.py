# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


class LegacyAzaltRevTests(unittest.TestCase):

    def test_ecliptic_coordinates(self):
        result = legacy.azalt_rev(
            2454503.06,
            legacy.HOR2ECL,
            (12.1, 49.0, 330.0),
            31.000507789830635,
            19.979725380019925,
        )

        self.assertEqual(len(result), 2)
        self.assertAlmostEqual(result[0], 317.1314505588256)
        self.assertAlmostEqual(result[1], -8.170833565488458e-05)

    def test_ignores_additional_geopos_items(self):
        result = legacy.azalt_rev(
            2454503.06,
            legacy.HOR2ECL,
            (12.1, 49.0, 330.0, 999.0),
            31.000507789830635,
            19.979725380019925,
        )

        self.assertAlmostEqual(result[0], 317.1314505588256)

    def test_keywords(self):
        result = legacy.azalt_rev(
            tjdut=2454503.06,
            flag=legacy.HOR2ECL,
            geopos=(12.1, 49.0, 330.0),
            azimuth=31.000507789830635,
            true_altitude=19.979725380019925,
        )

        self.assertAlmostEqual(result[0], 317.1314505588256)

    def test_passes_flag_without_pythonic_validation(self):
        args = (
            2454503.06,
            (12.1, 49.0, 330.0),
            31.000507789830635,
            19.979725380019925,
        )

        invalid_flag_result = legacy.azalt_rev(
            args[0], -1, args[1], args[2], args[3]
        )
        equatorial_result = legacy.azalt_rev(
            args[0], legacy.HOR2EQU, args[1], args[2], args[3]
        )

        self.assertEqual(invalid_flag_result, equatorial_result)

    def test_rejects_non_numeric_geopos_item(self):
        with self.assertRaises(TypeError) as context:
            legacy.azalt_rev(
                2454503.06,
                legacy.HOR2ECL,
                (12.1, "north", 330.0),
                31.0,
                20.0,
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.azalt_rev: geopos: item 1 is not a number",
        )

    def test_rejects_non_sequence_geopos(self):
        with self.assertRaises(TypeError) as context:
            legacy.azalt_rev(
                2454503.06,
                legacy.HOR2ECL,
                None,
                31.0,
                20.0,
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.azalt_rev: geopos: is not a sequence object",
        )

    def test_rejects_short_geopos(self):
        with self.assertRaises(TypeError) as context:
            legacy.azalt_rev(
                2454503.06,
                legacy.HOR2ECL,
                (12.1, 49.0),
                31.0,
                20.0,
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.azalt_rev: geopos: is not a sequence of length >= 3",
        )

    def test_requires_all_arguments(self):
        with self.assertRaises(TypeError):
            legacy.azalt_rev(
                2454503.06,
                legacy.HOR2ECL,
                (12.1, 49.0, 330.0),
                31.0,
            )


if __name__ == "__main__":
    unittest.main()
