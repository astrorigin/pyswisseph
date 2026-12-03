# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


class LegacyCotransTests(unittest.TestCase):

    def test_ignores_additional_sequence_items(self):
        result = legacy.cotrans(
            (121.34, 43.57, 1.0, 999.0),
            23.4,
        )

        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 1.0)

    def test_keywords(self):
        result = legacy.cotrans(
            coord=(121.34, 43.57, 1.0),
            eps=23.4,
        )

        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 1.0)

    def test_rejects_non_numeric_item(self):
        with self.assertRaisesRegex(
            TypeError,
            "swisseph.cotrans: coord: item 1 is not a number",
        ):
            legacy.cotrans((121.34, "43.57", 1.0), 23.4)

    def test_rejects_non_sequence(self):
        with self.assertRaisesRegex(
            TypeError,
            "swisseph.cotrans: coord: is not a sequence object",
        ):
            legacy.cotrans(121.34, 23.4)

    def test_rejects_short_sequence(self):
        with self.assertRaisesRegex(
            TypeError,
            "swisseph.cotrans: coord: is not a sequence of length >= 3",
        ):
            legacy.cotrans((121.34, 43.57), 23.4)

    def test_success(self):
        result = legacy.cotrans(
            (121.34, 43.57, 1.0),
            23.4,
        )

        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 3)
        self.assertAlmostEqual(result[0], 114.11984833491826)
        self.assertAlmostEqual(result[1], 22.754921351892474)
        self.assertEqual(result[2], 1.0)


if __name__ == "__main__":
    unittest.main()
