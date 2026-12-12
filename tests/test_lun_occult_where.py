# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import unittest
from unittest.mock import patch
from typing import get_type_hints

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy
from swisseph.types import OccultationLocation


class LunOccultWhereTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(capi.swe_close)

    def test_named_location(self):
        fn = swisseph.lun_occult_where
        self.assertIs(get_type_hints(fn)["return"], OccultationLocation)
        for jd in (2460409.262, 2451545.0):
            with self.subTest(jd=jd):
                result = fn(jd, capi.SE_SUN, flags=capi.SEFLG_MOSEPH)
                flags, star, geopos, attributes, message = capi.swe_lun_occult_where(
                    jd, capi.SE_SUN, "", capi.SEFLG_MOSEPH)
                expected = (flags, geopos[:2], attributes[:11], None, message)
                self.assertIs(type(result), OccultationLocation)
                self.assertEqual((result.return_flags, result.geopos, result.attributes,
                                  result.star_name, result.message), expected)
                self.assertEqual(tuple(result), expected)
                self.assertEqual((len(geopos), len(attributes)), (10, 20))
                self.assertEqual(geopos[2:], (0.0,) * 8)
                self.assertEqual(result[1], geopos[:2])
                self.assertEqual(hash(result), hash(expected))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), OccultationLocation)
                self.assertEqual(restored, result)
        with patch.object(capi, "swe_lun_occult_where",
                          return_value=(0, "Star,abc", (1.0,) * 10,
                                        (2.0,) * 20, "warning")):
            result = fn(2451545, "Star")
            self.assertEqual((result.star_name, result.message), ("Star,abc", "warning"))

    def test_native_attributes_swe_016(self):
        central = capi.SE_ECL_CENTRAL
        total = central | capi.SE_ECL_TOTAL
        for jd, body, expected, diagnostic in (
            (2460409.262, capi.SE_SUN, total, ""),
            (2460027.938821, capi.SE_VENUS, total, ""),
            (2460232.250, capi.SE_SUN, central | capi.SE_ECL_ANNULAR, ""),
            (2451580.034, capi.SE_SUN,
             capi.SE_ECL_NONCENTRAL | capi.SE_ECL_PARTIAL, ""),
            (2451545.0, capi.SE_SUN, 0, "no solar eclipse at tjd = 2451545.000000"),
        ):
            with self.subTest(jd=jd, body=body):
                code, name, position, attr, message = capi.swe_lun_occult_where(
                    jd, body, "", capi.SEFLG_MOSEPH
                )
                self.assertEqual((code, name, message), (expected, "", diagnostic))
                self.assertEqual((len(position), len(attr)), (10, 20))
                self.assertEqual(position[2:], (0.0,) * 8)
                for value in position + attr:
                    self.assertIs(type(value), float)
                self.assertEqual(swisseph.lun_occult_where(
                    tjd_ut=jd, body=body, flags=capi.SEFLG_MOSEPH
                ), (code, position[:2], attr[:11], None, message))
                self.assertEqual(legacy.lun_occult_where(
                    tjdut=jd, body=body, flags=legacy.FLG_MOSEPH
                ), (code, position, attr))
                if expected == total:
                    self.assertGreater(attr[0], 1)
                    self.assertGreater(attr[2], 1)
                    if body == capi.SE_SUN:
                        # Approximate central position at the rounded UT.
                        self.assertAlmostEqual(position[0], -104.2, delta=0.1)
                        self.assertAlmostEqual(position[1], 25.26, delta=0.1)
                elif expected:
                    for value in (attr[0], attr[2]):
                        self.assertGreater(value, 0)
                        self.assertLess(value, 1)
                else:
                    self.assertLess(attr[0], 0)
                    self.assertEqual(attr[2], 1.)

    def test_failure_and_outputs(self):
        raw = capi.swe_lun_occult_where(2451545, 999999, "", capi.SEFLG_MOSEPH)
        self.assertLess(raw[0], 0)
        self.assertTrue(raw[4])
        with self.assertRaises(swisseph.SwissEphemerisError) as caught:
            swisseph.lun_occult_where(2451545, 999999, flags=capi.SEFLG_MOSEPH)
        error = caught.exception
        self.assertEqual((error.return_code, error.star, error.xx, error.attributes, error.serr),
                         (raw[0], None, raw[2], raw[3], raw[4]))
        with self.assertRaises(legacy.Error) as caught:
            legacy.lun_occult_where(2451545, 999999, legacy.FLG_MOSEPH)
        self.assertEqual(str(caught.exception), "swisseph.lun_occult_where: " + raw[4])
        with patch.object(capi, "swe_lun_occult_where",
                          return_value=(-1, "star,abc", (1.0,) * 10, (2.0,) * 20, "failure")):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.lun_occult_where(2451545, "star")
        self.assertEqual((caught.exception.star, caught.exception.xx,
                          caught.exception.attributes, caught.exception.serr),
                         ("star,abc", (1.0,) * 10, (2.0,) * 20, "failure"))

    def test_validation_and_defaults(self):
        with patch.object(capi, "swe_lun_occult_where",
                          return_value=(0, "", (0.0,) * 10, (0.0,) * 20, "")) as call:
            swisseph.lun_occult_where(2451545, capi.SE_SUN)
            self.assertEqual(call.call_args.args, (2451545.0, capi.SE_SUN, "", capi.SEFLG_SWIEPH))
            legacy.lun_occult_where(2451545, legacy.SUN)
            self.assertEqual(call.call_args.args, (2451545, legacy.SUN, "", legacy.FLG_SWIEPH))
            legacy.lun_occult_where(2451545, "Spica\0ignored")
            self.assertEqual(call.call_args.args[2], "Spica")
        for value in (float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                swisseph.lun_occult_where(value, capi.SE_SUN)
        for name in ("", "x\0y", "x" * (2 * capi.SE_MAX_STNAME + 1)):
            with self.subTest(name=name), self.assertRaises(ValueError):
                swisseph.lun_occult_where(2451545, name)
        with self.assertRaises(TypeError):
            legacy.lun_occult_where(2451545, True)
        with self.assertRaises(TypeError):
            capi.swe_lun_occult_where(2451545, 0, None, 4)
        with self.assertRaises(TypeError):
            capi.swe_lun_occult_where(tjd_ut=2451545, ipl=0, starname="", ifl=4)

    def test_star_in_fresh_process(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris star and planetary data unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

code, _, message = capi.swe_calc(2451545, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(code & capi.SEFLG_SWIEPH and not message)
raw = capi.swe_lun_occult_where(2451545, 0, "Spica", capi.SEFLG_MOSEPH)
# No occultation of Spica at this moment: status 0.
check(raw[0] == 0 and raw[1] == "Spica,alVir", raw)
result = swisseph.lun_occult_where(2451545, "Spica", flags=capi.SEFLG_MOSEPH)
check(result == (raw[0], raw[2][:2], raw[3][:11], raw[1], raw[4]))
check(result.star_name == raw[1] and result.return_flags == raw[0])
check(legacy.lun_occult_where(2451545, "Spica", legacy.FLG_MOSEPH) == (raw[0], raw[2], raw[3]))
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
