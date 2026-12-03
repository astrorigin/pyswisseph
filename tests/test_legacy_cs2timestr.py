# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


class LegacyCs2TimestrTests(unittest.TestCase):

    def test_default_does_not_suppress_zero_seconds(self):
        self.assertEqual(
            legacy.cs2timestr(8496000, b":"),
            "23:36:00",
        )

    def test_keywords(self):
        self.assertEqual(
            legacy.cs2timestr(
                cs=8496000,
                sep=b":",
                suppresszero=True,
            ),
            "23:36",
        )

    def test_negative_value_preserves_libswe_format(self):
        self.assertEqual(legacy.cs2timestr(-150, b":"), "00:00:0/")

    def test_nonzero_integer_suppresses_zero_seconds(self):
        self.assertEqual(
            legacy.cs2timestr(8496000, b":", 2),
            "23:36",
        )

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            legacy.cs2timestr(2**31, b":")

    def test_rejects_separator_with_invalid_length(self):
        with self.assertRaises(TypeError):
            legacy.cs2timestr(0, b"")
        with self.assertRaises(TypeError):
            legacy.cs2timestr(0, b"::")

    def test_rejects_text_separator(self):
        with self.assertRaises(TypeError):
            legacy.cs2timestr(0, ":")

    def test_rejects_wrong_suppression_type(self):
        with self.assertRaises(TypeError):
            legacy.cs2timestr(8496000, b":", 0.0)

    def test_success(self):
        result = legacy.cs2timestr(8496000, b":", False)

        self.assertIsInstance(result, str)
        self.assertEqual(result, "23:36:00")


if __name__ == "__main__":
    unittest.main()
