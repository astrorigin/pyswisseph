# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


class Cs2DegstrTests(unittest.TestCase):

    def test_applies_thirty_degree_cycle(self):
        self.assertEqual(
            swisseph.cs2degstr(30 * 3600 * 100),
            " 0°00'00",
        )

    def test_keywords(self):
        self.assertEqual(
            swisseph.cs2degstr(centiseconds=98923700),
            " 4°47'17",
        )

    def test_rejects_negative_value(self):
        with self.assertRaisesRegex(
            ValueError,
            "centiseconds must be between 0 and 2147483647",
        ):
            swisseph.cs2degstr(-1)

    def test_rejects_out_of_range_value(self):
        with self.assertRaisesRegex(
            ValueError,
            "centiseconds must be between 0 and 2147483647",
        ):
            swisseph.cs2degstr(2**31)

    def test_rejects_wrong_type(self):
        with self.assertRaisesRegex(
            TypeError,
            "centiseconds must be an integer",
        ):
            swisseph.cs2degstr(98923700.0)

    def test_success(self):
        result = swisseph.cs2degstr(98923700)

        self.assertIsInstance(result, str)
        self.assertEqual(result, " 4°47'17")

    def test_truncates_centiseconds(self):
        self.assertEqual(
            swisseph.cs2degstr(98923799),
            " 4°47'17",
        )


if __name__ == "__main__":
    unittest.main()
