# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import ctypes
import unittest

from swisseph import capi


class CapiHouseNameTests(unittest.TestCase):
    def test_codes(self):
        for code, expected in (
            ("P", "Placidus"), ("p", "Placidus"), ("?", "Placidus"),
            ("I", "Sunshine"), ("i", "Sunshine/alt."),
            ("K", "Koch"), ("k", "Koch"), ("W", "equal/ whole sign"),
        ):
            with self.subTest(code=code):
                self.assertEqual(capi.swe_house_name(ord(code)), expected)

    def test_range_and_arguments(self):
        self.assertIsInstance(capi.swe_house_name(0), str)
        max_char = (1 << (ctypes.sizeof(ctypes.c_ubyte) * 8)) - 1
        self.assertIsInstance(capi.swe_house_name(max_char), str)
        self.assertIsInstance(capi.swe_house_name(-1), str)
        for code in (-2, max_char + 1):
            with self.subTest(code=code), self.assertRaises(ValueError):
                capi.swe_house_name(code)
        for code in (b"P", "P", 1.0):
            with self.subTest(code=code), self.assertRaises(TypeError):
                capi.swe_house_name(code)
        with self.assertRaises(OverflowError):
            capi.swe_house_name(1 << 100)
        with self.assertRaises(TypeError):
            capi.swe_house_name(hsys=ord("P"))
        with self.assertRaises(TypeError):
            capi.swe_house_name()
