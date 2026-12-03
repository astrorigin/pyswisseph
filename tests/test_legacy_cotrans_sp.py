# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


class LegacyCotransSpTests(unittest.TestCase):

    def test_ignores_additional_sequence_items(self):
        result = legacy.cotrans_sp(
            (121.34, 43.57, 1.0, 1.1, 5.5, 1.0, 999.0),
            23.4,
        )

        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 1.0)
        self.assertAlmostEqual(result[3], -0.4936723489509314)
        self.assertAlmostEqual(result[4], 5.538766604142424)
        self.assertEqual(result[5], 1.0)

    def test_keywords(self):
        result = legacy.cotrans_sp(
            coord=(121.34, 43.57, 1.0, 1.1, 5.5, 1.0),
            eps=23.4,
        )

        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 1.0)
        self.assertAlmostEqual(result[3], -0.4936723489509314)
        self.assertAlmostEqual(result[4], 5.538766604142424)
        self.assertEqual(result[5], 1.0)

    def test_rejects_non_numeric_item(self):
        with self.assertRaisesRegex(
            TypeError,
            "swisseph.cotrans_sp: coord: item 4 is not a number",
        ):
            legacy.cotrans_sp(
                (121.34, 43.57, 1.0, 1.1, "5.5", 1.0),
                23.4,
            )

    def test_rejects_non_sequence(self):
        with self.assertRaisesRegex(
            TypeError,
            "swisseph.cotrans_sp: coord: is not a sequence object",
        ):
            legacy.cotrans_sp(121.34, 23.4)

    def test_rejects_short_sequence(self):
        with self.assertRaisesRegex(
            TypeError,
            "swisseph.cotrans_sp: coord: is not a sequence of length >= 6",
        ):
            legacy.cotrans_sp(
                (121.34, 43.57, 1.0, 1.1, 5.5),
                23.4,
            )

    def test_success(self):
        result = legacy.cotrans_sp(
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


if __name__ == "__main__":
    unittest.main()
