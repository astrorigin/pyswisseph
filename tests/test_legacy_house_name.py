# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


class LegacyHouseNameTests(unittest.TestCase):
    def test_known_and_unknown_codes(self):
        for code, expected in (
            (b"P", "Placidus"), (b"p", "Placidus"), (b"?", ""),
            (b"I", "Sunshine"), (b"i", "Sunshine/alt."),
            (b"K", "Koch"), (b"k", "Koch"), (b"\0", ""),
        ):
            with self.subTest(code=code):
                self.assertEqual(legacy.house_name(hsys=code), expected)

    def test_invalid_arguments(self):
        for value in (b"", b"PP", "P", 80, None):
            with self.subTest(value=value), self.assertRaises(TypeError):
                legacy.house_name(value)
        with self.assertRaises(TypeError):
            legacy.house_name()
        with self.assertRaises(TypeError):
            legacy.house_name(b"P", b"K")
