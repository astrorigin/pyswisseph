# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


class CotransTests(unittest.TestCase):

    def test_ecliptic_to_equatorial(self):
        result = swisseph.cotrans(
            (114.11984833491826, 22.754921351892474, 1.0),
            -23.4,
        )

        self.assertAlmostEqual(result[0], 121.34)
        self.assertAlmostEqual(result[1], 43.57)
        self.assertEqual(result[2], 1.0)

    def test_equatorial_to_ecliptic(self):
        result = swisseph.cotrans(
            (121.34, 43.57, 1.0),
            23.4,
        )

        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 3)
        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 1.0)

    def test_keywords(self):
        result = swisseph.cotrans(
            coordinates=(121.34, 43.57, 1.0),
            obliquity=23.4,
        )

        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 1.0)

    def test_preserves_distance_exactly(self):
        result = swisseph.cotrans(
            (121.34, 43.57, -2.5),
            23.4,
        )

        self.assertEqual(result[2], -2.5)

    def test_rejects_long_sequence(self):
        with self.assertRaisesRegex(
            ValueError,
            "coordinates must contain exactly 3 items",
        ):
            swisseph.cotrans((121.34, 43.57, 1.0, 999.0), 23.4)

    def test_rejects_non_sequence(self):
        with self.assertRaisesRegex(
            TypeError,
            "coordinates must be a sequence",
        ):
            swisseph.cotrans(121.34, 23.4)

    def test_rejects_short_sequence(self):
        with self.assertRaisesRegex(
            ValueError,
            "coordinates must contain exactly 3 items",
        ):
            swisseph.cotrans((121.34, 43.57), 23.4)


if __name__ == "__main__":
    unittest.main()
