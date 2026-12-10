# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import unittest
from typing import get_type_hints
from unittest.mock import patch

import swisseph
from swisseph import capi
from swisseph.types import LunarEclipseCircumstances


class LunEclipseHowTests(unittest.TestCase):
    def test_named_circumstances(self):
        fn = swisseph.lun_eclipse_how
        self.assertIs(get_type_hints(fn)["return"], LunarEclipseCircumstances)
        jd = capi.swe_julday(2022, 11, 8, 11, capi.SE_GREG_CAL)
        for site in (None, (-122, 37, 0), (8.55, 47.37, 400)):
            with self.subTest(site=site):
                result = fn(jd, site, flags=capi.SEFLG_MOSEPH)
                raw = capi.swe_lun_eclipse_how(jd, capi.SEFLG_MOSEPH, site)
                expected = (raw[0], raw[1][:11], raw[2])
                self.assertIs(type(result), LunarEclipseCircumstances)
                flags, attributes, message = result
                self.assertEqual((result.return_flags, result.attributes,
                                  result.message), expected)
                self.assertEqual((flags, attributes, message), expected)
                self.assertEqual(len(attributes), 11)
                self.assertEqual(result[1], attributes)
                self.assertEqual(hash(result), hash(expected))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), LunarEclipseCircumstances)
                self.assertEqual(restored, result)
        with patch.object(capi, "swe_lun_eclipse_how",
                          return_value=(0, (1.0,) * 20, "warning")):
            result = fn(2451545)
            self.assertEqual((result.return_flags, result.attributes, result.message),
                             (0, (1.0,) * 11, "warning"))

    def test_geocentric_and_local_results(self):
        jd = capi.swe_julday(2022, 11, 8, 11, capi.SE_GREG_CAL)
        for site in (None, (-122, 37, 0), (8.55, 47.37, 400)):
            with self.subTest(site=site):
                code, attr, message = capi.swe_lun_eclipse_how(jd, capi.SEFLG_MOSEPH, site)
                result = swisseph.lun_eclipse_how(
                    tjd_ut=jd, geopos=site, flags=capi.SEFLG_MOSEPH
                )
                self.assertEqual(result, (code, attr[:11], message))
        self.assertEqual(swisseph.lun_eclipse_how(jd, flags=capi.SEFLG_MOSEPH)[0],
                         capi.SE_ECL_TOTAL)
        self.assertEqual(swisseph.lun_eclipse_how(
            jd, (8.55, 47.37, 400), flags=capi.SEFLG_MOSEPH
        )[0], 0)

    def test_zero_and_error_preserve_information(self):
        code, attr, message = swisseph.lun_eclipse_how(2451545, flags=capi.SEFLG_MOSEPH)
        self.assertEqual(code, 0)
        self.assertIn("no lunar eclipse", message)
        self.assertEqual(len(attr), 11)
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
