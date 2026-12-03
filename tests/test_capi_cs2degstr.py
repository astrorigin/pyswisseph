# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiCs2DegstrTests(unittest.TestCase):

    def test_accepts_signed_32_bit_limits(self):
        self.assertIsInstance(capi.swe_cs2degstr(-(2**31)), str)
        self.assertIsInstance(capi.swe_cs2degstr(2**31 - 1), str)

    def test_applies_thirty_degree_cycle(self):
        self.assertEqual(
            capi.swe_cs2degstr(30 * 3600 * 100),
            " 0°00'00",
        )

    def test_negative_value_preserves_libswe_format(self):
        self.assertEqual(
            capi.swe_cs2degstr(-12345),
            " 0°-2'-3",
        )

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_cs2degstr(t=98923700)

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            capi.swe_cs2degstr(2**31)
        with self.assertRaises(OverflowError):
            capi.swe_cs2degstr(-(2**31) - 1)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_cs2degstr(98923700.0)

    def test_success(self):
        result = capi.swe_cs2degstr(98923700)

        self.assertIsInstance(result, str)
        self.assertEqual(result, " 4°47'17")

    def test_truncates_centiseconds(self):
        self.assertEqual(
            capi.swe_cs2degstr(98923799),
            " 4°47'17",
        )


if __name__ == "__main__":
    unittest.main()
