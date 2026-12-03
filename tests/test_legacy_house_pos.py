# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest
from unittest.mock import patch

from swisseph import capi, legacy


class LegacyHousePosTests(unittest.TestCase):
    def test_default_and_keywords(self):
        result = legacy.house_pos(armc=0, geolat=0, eps=0, objcoord=(0, 0))
        self.assertAlmostEqual(result, 10.0)
        self.assertEqual(result, capi.swe_house_pos(0, 0, 0, ord("P"), (0, 0))[0])
        self.assertEqual(legacy.house_pos(0, 0, 0, (0, 0, None), b"p"), result)

    def test_koch_and_warning(self):
        self.assertEqual(legacy.house_pos(0, 47, 23.4, (45, 70), b"K"), 0.0)
        position, message = capi.swe_house_pos(0, 47, 23.4, ord("L"), (45, 70))
        self.assertIn("simplified algorithm", message)
        self.assertEqual(legacy.house_pos(0, 47, 23.4, (45, 70), b"L"), position)

    def test_negative_result(self):
        with patch.object(capi, "swe_house_pos", return_value=(-1.0, "failure")):
            with self.assertRaises(legacy.Error) as raised:
                legacy.house_pos(0, 0, 0, (0, 0))
        self.assertEqual(str(raised.exception), "swisseph.house_pos: failure")

    def test_invalid_arguments(self):
        for value in ((0,), (0, "1"), None):
            with self.subTest(value=value), self.assertRaises(TypeError):
                legacy.house_pos(0, 0, 0, value)
        for code in (b"", b"PP", "P", 80):
            with self.subTest(code=code), self.assertRaises(TypeError):
                legacy.house_pos(0, 0, 0, (0, 0), code)
