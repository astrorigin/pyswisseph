# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph
from swisseph import capi


class HousesTests(unittest.TestCase):
    def test_default_and_keywords(self):
        code, cusps, ascmc = swisseph.houses(tjd_ut=2451545, geolat=47.37, geolon=8.55)
        raw_code, raw_cusps, raw_ascmc = capi.swe_houses(2451545, 47.37, 8.55, ord("P"))
        self.assertEqual((cusps, ascmc, code), (raw_cusps[1:], raw_ascmc, raw_code))
        self.assertEqual((len(cusps), len(ascmc), code), (12, 10, 0))

    def test_gauquelin_and_fallback(self):
        code, cusps, ascmc = swisseph.houses(2451545, 47.37, 8.55, "g")
        self.assertEqual((len(cusps), len(ascmc), code), (36, 10, 0))
        code, cusps, ascmc = swisseph.houses(2451545, 80, 8.55, "g")
        self.assertEqual(code, -1)
        self.assertEqual(cusps[12:], (0.0,) * 24)
        self.assertTrue(any(cusps[:12]))
        self.assertEqual(len(ascmc), 10)

    def test_sunshine_and_validation(self):
        code, _, ascmc = swisseph.houses(2451545, 47.37, 8.55, "I")
        self.assertEqual(code, 0)
        self.assertGreater(abs(ascmc[9]), 1)
        for args in ((float("nan"), 0, 0), (2451545, 91, 0),
                     (2451545, 0, float("inf"))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                swisseph.houses(*args)
        with self.assertRaises(TypeError):
            swisseph.houses("2451545", 0, 0)
        with self.assertRaises(ValueError):
            swisseph.houses(2451545, 0, 0, "?")
