# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import unittest
from typing import get_type_hints
from unittest.mock import patch

import swisseph
from swisseph import capi
from swisseph.types import HousePositionResult


class HousePosTests(unittest.TestCase):
    def test_named_result(self):
        fn = swisseph.house_pos
        self.assertIs(get_type_hints(fn)["return"], HousePositionResult)
        for system in ("P", "G", "K", "L"):
            with self.subTest(system=system):
                result = fn(0, 47, 23.4, (45, 70), hsys=system)
                raw = capi.swe_house_pos(0, 47, 23.4, ord(system), (45, 70))
                self.assertIs(type(result), HousePositionResult)
                position, message = result
                self.assertEqual((result.position, result.message), raw)
                self.assertEqual((position, message), raw)
                self.assertEqual(result[0], position)
                self.assertEqual(hash(result), hash(raw))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), HousePositionResult)
                self.assertEqual(restored, result)
                if system == "K":
                    self.assertEqual(result.position, 0.0)
                    self.assertTrue(result.message)
        with patch.object(capi, "swe_house_pos", return_value=(0.0, "warning")):
            result = fn(0, 47, 23.4, (45, 70))
            self.assertEqual((result.position, result.message), (0.0, "warning"))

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
