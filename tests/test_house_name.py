# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph
from swisseph import capi


class HouseNameTests(unittest.TestCase):
    def test_recognized_codes(self):
        for code in "ABCDEFGHIiJKLMNOPQRSTUVWXY":
            with self.subTest(code=code):
                self.assertEqual(swisseph.house_name(hsys=code),
                                 capi.swe_house_name(ord(code)))
        self.assertEqual(swisseph.house_name("p"), "Placidus")
        self.assertEqual(swisseph.house_name("k"), "Koch")
        self.assertEqual(swisseph.house_name("I"), "Sunshine")
        self.assertEqual(swisseph.house_name("i"), "Sunshine/alt.")

    def test_bad_inputs(self):
        for value in ("", "PP", "é", "?", "Z", "\0"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                swisseph.house_name(value)
        for value in (b"P", 80, None):
            with self.subTest(value=value), self.assertRaises(TypeError):
                swisseph.house_name(value)
