# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiCs2TimestrTests(unittest.TestCase):

    def test_applies_twenty_four_hour_cycle(self):
        self.assertEqual(
            capi.swe_cs2timestr(24 * 3600 * 100, ord(":"), 0),
            "00:00:00",
        )

    def test_negative_value_preserves_libswe_format(self):
        self.assertEqual(
            capi.swe_cs2timestr(-150, ord(":"), 0),
            "00:00:0/",
        )

    def test_nonzero_suppression_value_is_true(self):
        self.assertEqual(
            capi.swe_cs2timestr(8496000, ord(":"), 2),
            "23:36",
        )

    def test_rejects_bytes_separator(self):
        with self.assertRaises(TypeError):
            capi.swe_cs2timestr(8496000, b":", 0)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_cs2timestr(
                t=8496000,
                sep=ord(":"),
                suppressZero=0,
            )

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            capi.swe_cs2timestr(2**31, ord(":"), 0)

    def test_rejects_wrong_suppression_type(self):
        with self.assertRaises(TypeError):
            capi.swe_cs2timestr(8496000, ord(":"), 0.0)

    def test_rounds_centiseconds(self):
        self.assertEqual(
            capi.swe_cs2timestr(149, ord(":"), 0),
            "00:00:01",
        )
        self.assertEqual(
            capi.swe_cs2timestr(150, ord(":"), 0),
            "00:00:02",
        )

    def test_suppresses_zero_seconds(self):
        self.assertEqual(
            capi.swe_cs2timestr(8496000, ord(":"), 1),
            "23:36",
        )

    def test_success(self):
        result = capi.swe_cs2timestr(8496000, ord(":"), 0)

        self.assertIsInstance(result, str)
        self.assertEqual(result, "23:36:00")


if __name__ == "__main__":
    unittest.main()
