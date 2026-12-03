# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph
from swisseph import capi


class HousePosTests(unittest.TestCase):
    def test_keywords_default_and_extra_coordinates(self):
        result = swisseph.house_pos(armc=0, geolat=0, eps=0, objcoord=(0, 0, None))
        self.assertEqual(result, capi.swe_house_pos(0, 0, 0, ord("P"), (0, 0)))
        self.assertAlmostEqual(result[0], 10.0)
        self.assertEqual(result[1], "")

    def test_koch_and_simplified_warning(self):
        result = swisseph.house_pos(0, 47, 23.4, (45, 70), hsys="K")
        self.assertEqual(result[0], 0.0)
        self.assertIn("Koch", result[1])
        result = swisseph.house_pos(0, 47, 23.4, (45, 70), hsys="L")
        self.assertIn("simplified algorithm", result[1])

    def test_gauquelin_and_sunshine_case(self):
        result = swisseph.house_pos(0, 47, 23.4, (45, 5), hsys="g")
        self.assertTrue(1 <= result[0] < 37)
        self.assertEqual(
            swisseph.house_pos(0, 47, 23.4, (45, 5), hsys="i"),
            swisseph.house_pos(0, 47, 23.4, (45, 5), hsys="I"),
        )

    def test_validation(self):
        for args in ((float("nan"), 0, 0, (0, 0)),
                     (0, 91, 0, (0, 0)),
                     (0, 0, float("inf"), (0, 0)),
                     (0, 0, 0, (0, float("nan")))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                swisseph.house_pos(*args)
        for coordinates in ((0,), (0, "1"), None):
            with self.subTest(coordinates=coordinates), self.assertRaises(TypeError):
                swisseph.house_pos(0, 0, 0, coordinates)
        with self.assertRaises(ValueError):
            swisseph.house_pos(0, 0, 0, (0, 0), "?")
