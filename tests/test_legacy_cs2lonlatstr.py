# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


class LegacyCs2LonlatstrTests(unittest.TestCase):

    def test_keywords(self):
        self.assertEqual(
            legacy.cs2lonlatstr(
                cs=-98923700,
                plus=b" ",
                minus=b".",
            ),
            "274.47'17",
        )

    def test_negative_value(self):
        self.assertEqual(
            legacy.cs2lonlatstr(-98923700, b" ", b"."),
            "274.47'17",
        )

    def test_preserves_non_ascii_marker(self):
        self.assertEqual(
            legacy.cs2lonlatstr(98923700, b"\xff", b"."),
            "274ÿ47'17",
        )

    def test_rejects_marker_with_invalid_length(self):
        with self.assertRaises(TypeError):
            legacy.cs2lonlatstr(0, b"", b"-")
        with self.assertRaises(TypeError):
            legacy.cs2lonlatstr(0, b"+", b"--")

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            legacy.cs2lonlatstr(2**31, b"+", b"-")

    def test_rejects_text_marker(self):
        with self.assertRaises(TypeError):
            legacy.cs2lonlatstr(0, "+", b"-")

    def test_success(self):
        result = legacy.cs2lonlatstr(98923700, b" ", b".")

        self.assertIsInstance(result, str)
        self.assertEqual(result, "274 47'17")


if __name__ == "__main__":
    unittest.main()
