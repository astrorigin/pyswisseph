# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiHousesTests(unittest.TestCase):
    def test_placidus_indexing_and_lowercase(self):
        result = capi.swe_houses(2451545.0, 47.37, 8.55, ord("P"))
        code, cusps, ascmc = result
        self.assertEqual(code, 0)
        self.assertEqual(len(cusps), 13)
        self.assertEqual(len(ascmc), 10)
        self.assertEqual(cusps[0], 0.0)
        self.assertTrue(all(type(value) is float for value in cusps + ascmc))
        self.assertEqual(result, capi.swe_houses(2451545.0, 47.37, 8.55, ord("p")))
        self.assertAlmostEqual(cusps[1], ascmc[capi.SE_ASC])
        self.assertAlmostEqual(cusps[10], ascmc[capi.SE_MC])

    def test_gauquelin_and_polar_fallback(self):
        for code in ("G", "g"):
            with self.subTest(code=code):
                status, cusps, ascmc = capi.swe_houses(2451545.0, 47.37, 8.55, ord(code))
                self.assertEqual(status, 0)
                self.assertEqual((len(cusps), len(ascmc)), (37, 10))
                self.assertEqual(cusps[0], 0.0)
                self.assertTrue(all(0 <= value < 360 for value in cusps[1:]))
                status, cusps, ascmc = capi.swe_houses(2451545.0, 80, 8.55, ord(code))
                self.assertEqual(status, -1)
                self.assertEqual(len(cusps), 37)
                self.assertEqual(cusps[13:], (0.0,) * 24)
                self.assertTrue(any(cusps[1:13]))

    def test_polar_placidus_preserves_porphyry(self):
        status, cusps, ascmc = capi.swe_houses(2451545.0, 80, 8.55, ord("P"))
        porphyry_status, porphyry, _ = capi.swe_houses(2451545.0, 80, 8.55, ord("O"))
        self.assertEqual((status, porphyry_status), (-1, 0))
        self.assertEqual(cusps, porphyry)
        self.assertEqual(len(ascmc), 10)

    def test_sunshine_declination(self):
        status, _, ascmc = capi.swe_houses(2451545.0, 47.37, 8.55, ord("I"))
        self.assertEqual(status, 0)
        self.assertGreater(abs(ascmc[9]), 1)
        self.assertEqual(ascmc[8], 0.0)

    def test_arguments(self):
        for code in (-2, 256):
            with self.subTest(code=code), self.assertRaises(ValueError):
                capi.swe_houses(2451545, 0, 0, code)
        with self.assertRaises(OverflowError):
            capi.swe_houses(2451545, 0, 0, 1 << 100)
        with self.assertRaises(TypeError):
            capi.swe_houses(2451545, 0, 0, b"P")
        with self.assertRaises(TypeError):
            capi.swe_houses(tjd_ut=2451545, geolat=0, geolon=0, hsys=80)
