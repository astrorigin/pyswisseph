# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiCotransSpTests(unittest.TestCase):

    def test_equatorial_to_ecliptic(self):
        result = capi.swe_cotrans_sp(
            (121.34, 43.57, 1.0, 1.1, 5.5, 1.0),
            23.4,
        )

        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 6)
        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 1.0)
        self.assertAlmostEqual(result[3], -0.4936723489509314)
        self.assertAlmostEqual(result[4], 5.538766604142424)
        self.assertEqual(result[5], 1.0)

    def test_ecliptic_to_equatorial(self):
        result = capi.swe_cotrans_sp(
            (
                114.11984833491826,
                22.754921351892474,
                1.0,
                -0.4936723489509314,
                5.538766604142424,
                1.0,
            ),
            -23.4,
        )

        self.assertAlmostEqual(result[0], 121.34)
        self.assertAlmostEqual(result[1], 43.57)
        self.assertEqual(result[2], 1.0)
        self.assertAlmostEqual(result[3], 1.1)
        self.assertAlmostEqual(result[4], 5.5)
        self.assertEqual(result[5], 1.0)

    def test_ignores_additional_sequence_items(self):
        result = capi.swe_cotrans_sp(
            (121.34, 43.57, 1.0, 1.1, 5.5, 1.0, 999.0),
            23.4,
        )

        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 1.0)
        self.assertAlmostEqual(result[3], -0.4936723489509314)
        self.assertAlmostEqual(result[4], 5.538766604142424)
        self.assertEqual(result[5], 1.0)

    def test_preserves_zero_distance_and_radial_speed(self):
        result = capi.swe_cotrans_sp(
            (121.34, 43.57, 0.0, 1.1, 5.5, -2.5),
            23.4,
        )

        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 0.0)
        self.assertAlmostEqual(result[3], -0.4936723489509314)
        self.assertAlmostEqual(result[4], 5.538766604142424)
        self.assertEqual(result[5], -2.5)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_cotrans_sp(
                xpo=(121.34, 43.57, 1.0, 1.1, 5.5, 1.0),
                eps=23.4,
            )

    def test_rejects_non_numeric_sequence_item(self):
        with self.assertRaisesRegex(
            TypeError,
            r"swisseph\.capi\.swe_cotrans_sp: xpo\[4\] is not a number",
        ):
            capi.swe_cotrans_sp(
                (121.34, 43.57, 1.0, 1.1, "5.5", 1.0),
                23.4,
            )

    def test_rejects_non_sequence(self):
        with self.assertRaisesRegex(
            TypeError,
            "swisseph.capi.swe_cotrans_sp: xpo is not a sequence",
        ):
            capi.swe_cotrans_sp(121.34, 23.4)

    def test_rejects_short_sequence(self):
        with self.assertRaisesRegex(
            TypeError,
            "swisseph.capi.swe_cotrans_sp: xpo must contain at least 6 items",
        ):
            capi.swe_cotrans_sp(
                (121.34, 43.57, 1.0, 1.1, 5.5),
                23.4,
            )


if __name__ == "__main__":
    unittest.main()
