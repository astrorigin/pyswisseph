# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


class LegacyCs2DegstrTests(unittest.TestCase):

    def test_keywords(self):
        self.assertEqual(
            legacy.cs2degstr(cs=98923700),
            " 4°47'17",
        )

    def test_negative_value_preserves_libswe_format(self):
        self.assertEqual(
            legacy.cs2degstr(-12345),
            " 0°-2'-3",
        )

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            legacy.cs2degstr(2**31)
        with self.assertRaises(OverflowError):
            legacy.cs2degstr(-(2**31) - 1)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            legacy.cs2degstr(98923700.0)

    def test_success(self):
        result = legacy.cs2degstr(98923700)

        self.assertIsInstance(result, str)
        self.assertEqual(result, " 4°47'17")


if __name__ == "__main__":
    unittest.main()
