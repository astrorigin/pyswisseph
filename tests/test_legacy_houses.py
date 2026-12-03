# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi, legacy


class LegacyHousesTests(unittest.TestCase):
    def test_default_and_keywords(self):
        cusps, ascmc = legacy.houses(tjdut=2451545, lat=47.37, lon=8.55)
        code, raw_cusps, raw_ascmc = capi.swe_houses(2451545, 47.37, 8.55, ord("P"))
        self.assertEqual(code, 0)
        self.assertEqual((cusps, ascmc), (raw_cusps[1:13], raw_ascmc[:8]))

    def test_gauquelin_case_difference(self):
        upper, upper_ascmc = legacy.houses(2451545, 47.37, 8.55, b"G")
        lower, lower_ascmc = legacy.houses(2451545, 47.37, 8.55, b"g")
        self.assertEqual(len(upper), 36)
        self.assertEqual(lower, upper[:12])
        self.assertEqual(lower_ascmc, upper_ascmc)

    def test_polar_error_and_arguments(self):
        with self.assertRaises(legacy.Error) as raised:
            legacy.houses(2451545, 80, 8.55)
        self.assertEqual(str(raised.exception), "swisseph.houses: error")
        for hsys in (b"", b"PP", "P", 80):
            with self.subTest(hsys=hsys), self.assertRaises(TypeError):
                legacy.houses(2451545, 0, 0, hsys)
        with self.assertRaises(TypeError):
            legacy.houses(tjd_ut=2451545, lat=0, lon=0)
