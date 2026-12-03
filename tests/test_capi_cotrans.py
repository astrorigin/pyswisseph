# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiCotransTests(unittest.TestCase):

    def test_equatorial_to_ecliptic(self):
        result = capi.swe_cotrans(
            (121.34, 43.57, 1.0),
            23.4,
        )

        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 3)
        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 1.0)

    def test_ecliptic_to_equatorial(self):
        result = capi.swe_cotrans(
            (114.11984833491826, 22.754921351892474, 1.0),
            -23.4,
        )

        self.assertAlmostEqual(result[0], 121.34)
        self.assertAlmostEqual(result[1], 43.57)
        self.assertEqual(result[2], 1.0)

    def test_ignores_additional_sequence_items(self):
        result = capi.swe_cotrans(
            (121.34, 43.57, 1.0, 999.0),
            23.4,
        )

        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 1.0)

    def test_preserves_distance_exactly(self):
        result = capi.swe_cotrans(
            (121.34, 43.57, -2.5),
            23.4,
        )

        self.assertEqual(result[2], -2.5)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_cotrans(
                xpo=(121.34, 43.57, 1.0),
                eps=23.4,
            )

    def test_rejects_non_numeric_sequence_item(self):
        with self.assertRaisesRegex(
            TypeError,
            r"swisseph\.capi\.swe_cotrans: xpo\[1\] is not a number",
        ):
            capi.swe_cotrans((121.34, "43.57", 1.0), 23.4)

    def test_rejects_non_sequence(self):
        with self.assertRaisesRegex(
            TypeError,
            "swisseph.capi.swe_cotrans: xpo is not a sequence",
        ):
            capi.swe_cotrans(121.34, 23.4)

    def test_rejects_short_sequence(self):
        with self.assertRaisesRegex(
            TypeError,
            "swisseph.capi.swe_cotrans: xpo must contain at least 3 items",
        ):
            capi.swe_cotrans((121.34, 43.57), 23.4)


if __name__ == "__main__":
    unittest.main()
