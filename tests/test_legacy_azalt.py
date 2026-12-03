# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


class LegacyAzaltTests(unittest.TestCase):

    def test_ecliptic_coordinates(self):
        result = legacy.azalt(
            2454503.06,
            legacy.ECL2HOR,
            (12.1, 49.0, 330.0),
            0.0,
            30.0,
            (317.1314505588256, -8.170833565488458e-05, 1.0),
        )

        self.assertEqual(len(result), 3)
        self.assertAlmostEqual(result[0], 31.000507789830635)
        self.assertAlmostEqual(result[1], 19.979725380019925)
        self.assertAlmostEqual(result[2], 20.01972200258643)

    def test_ignores_additional_sequence_items(self):
        result = legacy.azalt(
            2454503.06,
            legacy.ECL2HOR,
            (12.1, 49.0, 330.0, 999.0),
            0.0,
            30.0,
            (317.1314505588256, -8.170833565488458e-05, 1.0, 999.0),
        )

        self.assertAlmostEqual(result[0], 31.000507789830635)

    def test_keywords(self):
        result = legacy.azalt(
            tjdut=2454503.06,
            flag=legacy.ECL2HOR,
            geopos=(12.1, 49.0, 330.0),
            atpress=0.0,
            attemp=30.0,
            xin=(317.1314505588256, -8.170833565488458e-05, 1.0),
        )

        self.assertAlmostEqual(result[0], 31.000507789830635)

    def test_passes_flag_without_pythonic_validation(self):
        result = legacy.azalt(
            2454503.06,
            -1,
            (12.1, 49.0, 330.0),
            0.0,
            30.0,
            (317.1314505588256, -8.170833565488458e-05, 1.0),
        )

        self.assertEqual(len(result), 3)

    def test_rejects_non_numeric_item(self):
        with self.assertRaises(TypeError) as context:
            legacy.azalt(
                2454503.06,
                legacy.ECL2HOR,
                (12.1, "north", 330.0),
                0.0,
                30.0,
                (317.0, 0.0, 1.0),
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.azalt: geopos: item 1 is not a number",
        )

    def test_rejects_non_sequence(self):
        with self.assertRaises(TypeError) as context:
            legacy.azalt(
                2454503.06,
                legacy.ECL2HOR,
                None,
                0.0,
                30.0,
                (317.0, 0.0, 1.0),
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.azalt: geopos: is not a sequence object",
        )

    def test_rejects_short_sequence(self):
        with self.assertRaises(TypeError) as context:
            legacy.azalt(
                2454503.06,
                legacy.ECL2HOR,
                (12.1, 49.0, 330.0),
                0.0,
                30.0,
                (317.0, 0.0),
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.azalt: xin: is not a sequence of length >= 3",
        )

    def test_requires_all_arguments(self):
        with self.assertRaises(TypeError):
            legacy.azalt(
                2454503.06,
                legacy.ECL2HOR,
                (12.1, 49.0, 330.0),
                0.0,
                30.0,
            )


if __name__ == "__main__":
    unittest.main()
