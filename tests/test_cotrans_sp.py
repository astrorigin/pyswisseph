# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


class CotransSpTests(unittest.TestCase):

    def test_ecliptic_to_equatorial(self):
        result = swisseph.cotrans_sp(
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

    def test_equatorial_to_ecliptic(self):
        result = swisseph.cotrans_sp(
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

    def test_keywords(self):
        result = swisseph.cotrans_sp(
            coordinates=(121.34, 43.57, 1.0, 1.1, 5.5, 1.0),
            obliquity=23.4,
        )

        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 1.0)
        self.assertAlmostEqual(result[3], -0.4936723489509314)
        self.assertAlmostEqual(result[4], 5.538766604142424)
        self.assertEqual(result[5], 1.0)

    def test_preserves_zero_distance_and_radial_speed(self):
        result = swisseph.cotrans_sp(
            (121.34, 43.57, 0.0, 1.1, 5.5, -2.5),
            23.4,
        )

        self.assertEqual(result[2], 0.0)
        self.assertEqual(result[5], -2.5)

    def test_rejects_long_sequence(self):
        with self.assertRaisesRegex(
            ValueError,
            "coordinates must contain exactly 6 items",
        ):
            swisseph.cotrans_sp(
                (121.34, 43.57, 1.0, 1.1, 5.5, 1.0, 999.0),
                23.4,
            )

    def test_rejects_non_sequence(self):
        with self.assertRaisesRegex(
            TypeError,
            "coordinates must be a sequence",
        ):
            swisseph.cotrans_sp(121.34, 23.4)

    def test_rejects_short_sequence(self):
        with self.assertRaisesRegex(
            ValueError,
            "coordinates must contain exactly 6 items",
        ):
            swisseph.cotrans_sp(
                (121.34, 43.57, 1.0, 1.1, 5.5),
                23.4,
            )


if __name__ == "__main__":
    unittest.main()
