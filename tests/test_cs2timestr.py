# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


class Cs2TimestrTests(unittest.TestCase):

    def test_applies_twenty_four_hour_cycle(self):
        self.assertEqual(
            swisseph.cs2timestr(24 * 3600 * 100),
            "00:00:00",
        )

    def test_custom_separator(self):
        self.assertEqual(
            swisseph.cs2timestr(8496000, separator="."),
            "23.36.00",
        )

    def test_defaults(self):
        self.assertEqual(swisseph.cs2timestr(8496000), "23:36:00")

    def test_keywords(self):
        self.assertEqual(
            swisseph.cs2timestr(
                centiseconds=8496000,
                separator=":",
                suppress_zero=True,
            ),
            "23:36",
        )

    def test_latin1_separator(self):
        self.assertEqual(swisseph.cs2timestr(8496000, "ÿ"), "23ÿ36ÿ00")

    def test_rejects_negative_value(self):
        with self.assertRaisesRegex(
            ValueError,
            "centiseconds must be between 0 and 2147483597",
        ):
            swisseph.cs2timestr(-1)

    def test_rejects_non_latin1_separator(self):
        with self.assertRaisesRegex(
            ValueError,
            "separator must be a Latin-1 character",
        ):
            swisseph.cs2timestr(0, "→")

    def test_rejects_out_of_range_value(self):
        with self.assertRaisesRegex(
            ValueError,
            "centiseconds must be between 0 and 2147483597",
        ):
            swisseph.cs2timestr(2**31 - 50)

    def test_rejects_separator_with_invalid_length(self):
        with self.assertRaisesRegex(
            ValueError,
            "separator must contain exactly one character",
        ):
            swisseph.cs2timestr(0, "")
        with self.assertRaisesRegex(
            ValueError,
            "separator must contain exactly one character",
        ):
            swisseph.cs2timestr(0, "::")

    def test_rejects_separator_with_wrong_type(self):
        with self.assertRaisesRegex(TypeError, "separator must be a string"):
            swisseph.cs2timestr(0, b":")

    def test_rejects_suppress_zero_with_wrong_type(self):
        with self.assertRaisesRegex(TypeError, "suppress_zero must be a bool"):
            swisseph.cs2timestr(0, suppress_zero=1)

    def test_rejects_wrong_centiseconds_type(self):
        with self.assertRaisesRegex(
            TypeError,
            "centiseconds must be an integer",
        ):
            swisseph.cs2timestr(8496000.0)

    def test_rounds_centiseconds(self):
        self.assertEqual(swisseph.cs2timestr(149), "00:00:01")
        self.assertEqual(swisseph.cs2timestr(150), "00:00:02")

    def test_suppresses_only_zero_seconds(self):
        self.assertEqual(
            swisseph.cs2timestr(8496000, suppress_zero=True),
            "23:36",
        )
        self.assertEqual(
            swisseph.cs2timestr(8496100, suppress_zero=True),
            "23:36:01",
        )


if __name__ == "__main__":
    unittest.main()
