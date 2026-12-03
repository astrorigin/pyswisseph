# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiCs2LonlatstrTests(unittest.TestCase):

    def test_applies_thousand_degree_cycle(self):
        self.assertEqual(
            capi.swe_cs2lonlatstr(1000 * 3600 * 100, b"+", b"-"),
            "0+00",
        )

    def test_negative_value_uses_negative_marker(self):
        self.assertEqual(
            capi.swe_cs2lonlatstr(-98923700, b" ", b"."),
            "274.47'17",
        )

    def test_preserves_arbitrary_marker_byte(self):
        self.assertEqual(
            capi.swe_cs2lonlatstr(98923700, b"\xff", b"."),
            "274ÿ47'17",
        )

    def test_positive_value_uses_positive_marker(self):
        result = capi.swe_cs2lonlatstr(98923700, b" ", b".")

        self.assertIsInstance(result, str)
        self.assertEqual(result, "274 47'17")

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_cs2lonlatstr(
                t=98923700,
                pchar=b" ",
                mchar=b".",
            )

    def test_rejects_marker_with_invalid_length(self):
        with self.assertRaises(TypeError):
            capi.swe_cs2lonlatstr(0, b"", b"-")
        with self.assertRaises(TypeError):
            capi.swe_cs2lonlatstr(0, b"+", b"--")

    def test_rejects_text_marker(self):
        with self.assertRaises(TypeError):
            capi.swe_cs2lonlatstr(0, "+", b"-")

    def test_rounds_centiseconds(self):
        self.assertEqual(
            capi.swe_cs2lonlatstr(149, b"+", b"-"),
            "0+00'01",
        )
        self.assertEqual(
            capi.swe_cs2lonlatstr(150, b"+", b"-"),
            "0+00'02",
        )

    def test_suppresses_zero_seconds(self):
        self.assertEqual(
            capi.swe_cs2lonlatstr(30 * 3600 * 100, b"+", b"-"),
            "30+00",
        )


if __name__ == "__main__":
    unittest.main()
