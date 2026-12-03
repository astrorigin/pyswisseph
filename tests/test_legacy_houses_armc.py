# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi, legacy


class LegacyHousesArmcTests(unittest.TestCase):
    def test_default_and_keywords(self):
        result = legacy.houses_armc(armc=120, lat=47, eps=23.4)
        code, cusps, ascmc = capi.swe_houses_armc(120, 47, 23.4, ord("P"), (0,) * 10)
        self.assertEqual(code, 0)
        self.assertEqual(result, (cusps[1:13], ascmc[:8]))

    def test_sunshine_and_invalid_declination(self):
        code, cusps, ascmc = capi.swe_houses_armc(
            120, 47, 23.4, ord("I"), (0,) * 9 + (10,)
        )
        self.assertEqual(code, 0)
        self.assertEqual(
            legacy.houses_armc(120, 47, 23.4, hsys=b"I", ascmc9=10),
            (cusps[1:], ascmc[:8]),
        )
        with self.assertRaises(legacy.Error) as raised:
            legacy.houses_armc(120, 47, 23.4, b"I", 25)
        self.assertEqual(str(raised.exception), "swisseph.houses_armc: error")

    def test_gauquelin_case_difference(self):
        upper, upper_ascmc = legacy.houses_armc(120, 47, 23.4, b"G")
        lower, lower_ascmc = legacy.houses_armc(120, 47, 23.4, b"g")
        self.assertEqual(len(upper), 36)
        self.assertEqual(lower, upper[:12])
        self.assertEqual(lower_ascmc, upper_ascmc)

    def test_polar_error_and_arguments(self):
        with self.assertRaises(legacy.Error):
            legacy.houses_armc(120, 80, 23.4)
        for hsys in (b"", b"PP", "P", 80):
            with self.subTest(hsys=hsys), self.assertRaises(TypeError):
                legacy.houses_armc(120, 47, 23.4, hsys)
        with self.assertRaises(TypeError):
            legacy.houses_armc(120, 47, 23.4, ascmc9="10")
