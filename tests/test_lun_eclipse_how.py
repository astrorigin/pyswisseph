# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi


class LunEclipseHowTests(unittest.TestCase):
    def test_geocentric_and_local_results(self):
        jd = capi.swe_julday(2022, 11, 8, 11, capi.SE_GREG_CAL)
        for site in (None, (-122, 37, 0), (8.55, 47.37, 400)):
            with self.subTest(site=site):
                code, attr, message = capi.swe_lun_eclipse_how(jd, capi.SEFLG_MOSEPH, site)
                result = swisseph.lun_eclipse_how(
                    tjd_ut=jd, geopos=site, flags=capi.SEFLG_MOSEPH
                )
                self.assertEqual(result, (code, attr, message))
        self.assertEqual(swisseph.lun_eclipse_how(jd, flags=capi.SEFLG_MOSEPH)[0],
                         capi.SE_ECL_TOTAL)
        self.assertEqual(swisseph.lun_eclipse_how(
            jd, (8.55, 47.37, 400), flags=capi.SEFLG_MOSEPH
        )[0], 0)

    def test_zero_and_error_preserve_information(self):
        code, attr, message = swisseph.lun_eclipse_how(2451545, flags=capi.SEFLG_MOSEPH)
        self.assertEqual(code, 0)
        self.assertIn("no lunar eclipse", message)
        self.assertEqual(len(attr), 20)
        with patch.object(capi, "swe_lun_eclipse_how",
                          return_value=(-1, (1.0,) * 20, "failure")):
            with self.assertRaises(swisseph.SwissEphemerisError) as raised:
                swisseph.lun_eclipse_how(2451545)
        error = raised.exception
        self.assertEqual((error.return_code, error.xx, error.serr),
                         (-1, (1.0,) * 20, "failure"))

    def test_validation(self):
        for value in (float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                swisseph.lun_eclipse_how(value)
        for position in ((0, 91, 0), (0, 0, 25001), (0, 0, -501),
                         (float("nan"), 0, 0)):
            with self.subTest(position=position), self.assertRaises(ValueError):
                swisseph.lun_eclipse_how(2451545, position)
        for position in ((0, 0), (0, "1", 0), 3):
            with self.subTest(position=position), self.assertRaises(TypeError):
                swisseph.lun_eclipse_how(2451545, position)
