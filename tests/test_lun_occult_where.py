# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import unittest
from unittest.mock import patch

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy


class LunOccultWhereTests(unittest.TestCase):
    def test_solar_eclipse_and_no_event(self):
        for jd, expected_event in ((2460409.262, True), (2451545.0, False)):
            with self.subTest(jd=jd):
                code, name, position, attr, message = capi.swe_lun_occult_where(
                    jd, capi.SE_SUN, "", capi.SEFLG_MOSEPH
                )
                self.assertEqual(code > 0, expected_event)
                self.assertEqual(name, "")
                self.assertEqual((len(position), len(attr)), (10, 20))
                self.assertEqual(position[2:], (0.0,) * 8)
                self.assertTrue(all(isinstance(x, float) for x in position + attr))
                self.assertEqual(swisseph.lun_occult_where(
                    tjd_ut=jd, body=capi.SE_SUN, flags=capi.SEFLG_MOSEPH
                ), (code, position, attr, None, message))
                self.assertEqual(legacy.lun_occult_where(
                    tjdut=jd, body=legacy.SUN, flags=legacy.FLG_MOSEPH
                ), (code, position, attr))
                if expected_event:
                    self.assertTrue(code & capi.SE_ECL_TOTAL)
                    self.assertAlmostEqual(position[0], -104.2, delta=0.1)
                    self.assertAlmostEqual(position[1], 25.26, delta=0.1)
                    self.assertGreater(attr[2], 1)  # Legacy must not clamp it.
                else:
                    self.assertTrue(message)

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
code, _, message = capi.swe_calc(2451545, capi.SE_SUN, capi.SEFLG_SWIEPH)
assert code & capi.SEFLG_SWIEPH and not message
raw = capi.swe_lun_occult_where(2451545, 0, "Spica", capi.SEFLG_MOSEPH)
assert raw[0] >= 0 and raw[1] == "Spica,alVir", raw
assert swisseph.lun_occult_where(2451545, "Spica", flags=capi.SEFLG_MOSEPH) == (raw[0], raw[2], raw[3], raw[1], raw[4])
assert legacy.lun_occult_where(2451545, "Spica", legacy.FLG_MOSEPH) == (raw[0], raw[2], raw[3])
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True)
