# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiHousePosTests(unittest.TestCase):
    def test_placidus_and_gauquelin(self):
        position, message = capi.swe_house_pos(0, 0, 0, ord("P"), (0, 0))
        self.assertAlmostEqual(position, 10.0)
        self.assertEqual(message, "")
        position, message = capi.swe_house_pos(0, 47, 23.4, ord("G"), (45, 5))
        self.assertTrue(1 <= position < 37, (position, message))
        self.assertEqual(
            (position, message),
            capi.swe_house_pos(0, 47, 23.4, ord("g"), (45, 5, None)),
        )

    def test_koch_failure_and_simplified_warning(self):
        position, message = capi.swe_house_pos(0, 47, 23.4, ord("K"), (45, 70))
        self.assertEqual(position, 0.0)
        self.assertIn("Koch house position failed", message)
        position, message = capi.swe_house_pos(0, 47, 23.4, ord("L"), (45, 70))
        self.assertTrue(1 <= position < 13)
        self.assertIn("simplified algorithm", message)

    def test_conversions(self):
        function = capi.swe_house_pos
        for value in ((1,), (0, "x"), None):
            with self.subTest(value=value), self.assertRaises(TypeError):
                function(0, 0, 0, ord("P"), value)
        for code in (-2, 256):
            with self.subTest(code=code), self.assertRaises(ValueError):
                function(0, 0, 0, code, (0, 0))
        with self.assertRaises(OverflowError):
            function(0, 0, 0, 1 << 100, (0, 0))
        with self.assertRaises(TypeError):
            function(armc=0, geolat=0, eps=0, hsys=ord("P"), xpin=(0, 0))
