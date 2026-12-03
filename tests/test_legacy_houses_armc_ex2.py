# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi, legacy


class LegacyHousesArmcEx2Tests(unittest.TestCase):
    def test_default_and_keywords(self):
        result = legacy.houses_armc_ex2(armc=120, lat=47, eps=23.4)
        code, cusps, ascmc, speeds, ascmc_speeds, message = capi.swe_houses_armc_ex2(
            120, 47, 23.4, ord("P"), (0,) * 10
        )
        self.assertEqual(code, 0, message)
        self.assertEqual(result, (cusps[1:13], ascmc[:8], speeds[1:13], ascmc_speeds[:8]))

    def test_sunshine(self):
        code, cusps, ascmc, speeds, ascmc_speeds, message = capi.swe_houses_armc_ex2(
            120, 47, 23.4, ord("I"), (0,) * 9 + (10,)
        )
        self.assertEqual(code, 0, message)
        self.assertEqual(
            legacy.houses_armc_ex2(120, 47, 23.4, hsys=b"I", ascmc9=10),
            (cusps[1:13], ascmc[:8], speeds[1:13], ascmc_speeds[:8]),
        )

    def test_gauquelin_case_difference(self):
        upper = legacy.houses_armc_ex2(120, 47, 23.4, b"G")
        lower = legacy.houses_armc_ex2(120, 47, 23.4, b"g")
        self.assertEqual((len(upper[0]), len(upper[2])), (36, 36))
        self.assertEqual(lower, (upper[0][:12], upper[1], upper[2][:12], upper[3]))

    def test_errors_and_arguments(self):
        for lat, hsys, declination in ((80, b"P", 0), (47, b"I", 25)):
            result = capi.swe_houses_armc_ex2(
                120, lat, 23.4, hsys[0], (0,) * 9 + (declination,)
            )
            self.assertLess(result[0], 0)
            with self.subTest(hsys=hsys), self.assertRaises(legacy.Error) as raised:
                legacy.houses_armc_ex2(120, lat, 23.4, hsys, declination)
            self.assertEqual(str(raised.exception), "swisseph.houses_armc_ex2: " + result[-1])
        for hsys in (b"", b"PP", "P", 80):
            with self.subTest(hsys=hsys), self.assertRaises(TypeError):
                legacy.houses_armc_ex2(120, 47, 23.4, hsys)
