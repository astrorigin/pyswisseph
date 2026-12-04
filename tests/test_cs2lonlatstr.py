# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph
from swisseph import capi


class Cs2LonlatstrTests(unittest.TestCase):

    def test_custom_directional_markers(self):
        self.assertEqual(
            swisseph.cs2lonlatstr(
                98923700,
                positive_marker="E",
                negative_marker="W",
            ),
            "274E47'17",
        )
        self.assertEqual(
            swisseph.cs2lonlatstr(
                -98923700,
                positive_marker="E",
                negative_marker="W",
            ),
            "274W47'17",
        )

    def test_defaults(self):
        self.assertEqual(
            swisseph.cs2lonlatstr(98923700),
            "274+47'17",
        )
        self.assertEqual(
            swisseph.cs2lonlatstr(-98923700),
            "274-47'17",
        )

    def test_keywords(self):
        self.assertEqual(
            swisseph.cs2lonlatstr(
                centiseconds=-98923700,
                positive_marker="N",
                negative_marker="S",
            ),
            "274S47'17",
        )

    def test_latin1_marker(self):
        self.assertEqual(
            swisseph.cs2lonlatstr(
                98923700,
                positive_marker="ÿ",
                negative_marker="-",
            ),
            "274ÿ47'17",
        )

    def test_rejects_non_latin1_marker(self):
        with self.assertRaisesRegex(
            ValueError,
            "positive_marker must be a Latin-1 character",
        ):
            swisseph.cs2lonlatstr(0, "→", "-")

    def test_rejects_marker_with_invalid_length(self):
        with self.assertRaisesRegex(
            ValueError,
            "positive_marker must contain exactly one character",
        ):
            swisseph.cs2lonlatstr(0, "", "-")
        with self.assertRaisesRegex(
            ValueError,
            "negative_marker must contain exactly one character",
        ):
            swisseph.cs2lonlatstr(0, "+", "--")

    def test_rejects_marker_with_wrong_type(self):
        with self.assertRaisesRegex(
            TypeError,
            "positive_marker must be a string",
        ):
            swisseph.cs2lonlatstr(0, b"+", "-")

    def test_rejects_out_of_range_value(self):
        for value in (-2147483598, 2147483598):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "too large to round"):
                    swisseph.cs2lonlatstr(value)
        with self.assertRaises(OverflowError):
            swisseph.cs2lonlatstr(2**31)

    def test_accepts_safe_rounding_endpoints(self):
        for value in (-2147483597, 2147483597):
            with self.subTest(value=value):
                self.assertEqual(
                    swisseph.cs2lonlatstr(value, "E", "W"),
                    capi.swe_cs2lonlatstr(value, b"E", b"W"),
                )

    def test_rejects_wrong_centiseconds_type(self):
        with self.assertRaisesRegex(
            TypeError,
            "centiseconds must be an integer",
        ):
            swisseph.cs2lonlatstr(98923700.0)

    def test_rounds_and_suppresses_zero_seconds(self):
        self.assertEqual(swisseph.cs2lonlatstr(149), "0+00'01")
        self.assertEqual(swisseph.cs2lonlatstr(150), "0+00'02")
        self.assertEqual(
            swisseph.cs2lonlatstr(30 * 3600 * 100),
            "30+00",
        )


if __name__ == "__main__":
    unittest.main()
