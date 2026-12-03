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


class LunOccultWhenLocTests(unittest.TestCase):
    def test_solar_eclipse_and_legacy_clamping(self):
        site = (-96.8, 32.8, 130)
        for backwards in (False, True):
            with self.subTest(backwards=backwards):
                code, name, times, attr, message = capi.swe_lun_occult_when_loc(
                    2460400, capi.SE_SUN, "", capi.SEFLG_MOSEPH, site, int(backwards)
                )
                self.assertGreater(code, 0, message)
                self.assertEqual(name, "")
                self.assertEqual((len(times), len(attr)), (10, 20))
                self.assertEqual(times[0] < 2460400, backwards)
                self.assertEqual(
                    swisseph.lun_occult_when_loc(
                        tjd_start=2460400, body=capi.SE_SUN, geopos=site,
                        flags=capi.SEFLG_MOSEPH, backwards=backwards,
                    ),
                    (code, times, attr, None, message),
                )
                old_code, old_times, old_attr = legacy.lun_occult_when_loc(
                    tjdut=2460400, body=legacy.SUN, geopos=site,
                    flags=legacy.FLG_MOSEPH, backwards=int(backwards),
                )
                self.assertEqual((old_code, old_times), (code, times))
                self.assertEqual(old_attr[0], min(attr[0], 1.0))
                self.assertEqual(old_attr[2], min(attr[2], 1.0))
                self.assertEqual(old_attr[3:], attr[3:])
        self.assertAlmostEqual(
            swisseph.lun_occult_when_loc(2460400, capi.SE_SUN, site,
                                         flags=capi.SEFLG_MOSEPH)[1][0],
            2460409.28, delta=0.01,
        )

    def test_one_try_without_occultation(self):
        args = (2460400, capi.SE_MARS, "", capi.SEFLG_MOSEPH, (8, 47, 400))
        code, name, times, attr, message = capi.swe_lun_occult_when_loc(
            *args, capi.SE_ECL_ONE_TRY
        )
        self.assertEqual((code, name), (0, ""))
        self.assertGreater(times[0], args[0])
        self.assertEqual(swisseph.lun_occult_when_loc(
            args[0], args[1], args[4], flags=args[3], one_try=True
        ), (code, times, attr, None, message))
        self.assertEqual(legacy.lun_occult_when_loc(
            args[0], args[1], args[4], args[3], capi.SE_ECL_ONE_TRY
        ), (code, times, attr))

    def test_error_validation_and_preservation(self):
        code, name, times, attr, message = capi.swe_lun_occult_when_loc(
            2451545, capi.SE_SUN, "", capi.SEFLG_MOSEPH, (0, 0, 25001), 0
        )
        self.assertEqual((code, name, times, attr), (-1, "", (0.0,) * 10, (0.0,) * 20))
        self.assertIn("25000", message)
        with self.assertRaises(legacy.Error) as raised:
            legacy.lun_occult_when_loc(2451545, legacy.SUN, (0, 0, 25001),
                                       legacy.FLG_MOSEPH)
        self.assertEqual(str(raised.exception), "swisseph.lun_occult_when_loc: " + message)
        with patch.object(capi, "swe_lun_occult_when_loc",
                          return_value=(-1, "star,abc", (1.0,) * 10, (2.0,) * 20, "failure")):
            with self.assertRaises(swisseph.SwissEphemerisError) as raised:
                swisseph.lun_occult_when_loc(2451545, "star", (0, 0, 0))
        error = raised.exception
        self.assertEqual((error.return_code, error.star, error.xx, error.attributes, error.serr),
                         (-1, "star,abc", (1.0,) * 10, (2.0,) * 20, "failure"))
        for position in (None, (0, 0), (0, "x", 0)):
            with self.subTest(position=position), self.assertRaises(TypeError):
                capi.swe_lun_occult_when_loc(2451545, 0, "", 4, position, 0)
        for position in ((0, 91, 0), (0, 0, 25001), (float("nan"), 0, 0)):
            with self.subTest(position=position), self.assertRaises(ValueError):
                swisseph.lun_occult_when_loc(2451545, 0, position)
        with self.assertRaises(TypeError):
            swisseph.lun_occult_when_loc(2451545, 0, (0, 0, 0), one_try=1)
        with self.assertRaises(ValueError):
            capi.swe_lun_occult_when_loc(2451545, 0, "x\0y", 4, (0, 0, 0), 0)

    def test_legacy_clamps_simulated_values(self):
        attr = (1.5, 1.7, 1.2) + (0.0,) * 17
        with patch.object(capi, "swe_lun_occult_when_loc",
                          return_value=(1, "", (0.0,) * 10, attr, "")):
            _, _, result = legacy.lun_occult_when_loc(2451545, 0, (0, 0, 0))
        self.assertEqual(result[:3], (1.0, 1.7, 1.0))

    def test_star_in_fresh_process(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris star and planetary data unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = """
import swisseph
from swisseph import capi
code, _, message = capi.swe_calc(2451545, capi.SE_SUN, capi.SEFLG_SWIEPH)
assert code & capi.SEFLG_SWIEPH and not message
raw = capi.swe_lun_occult_when_loc(2451545, 0, "Spica", capi.SEFLG_MOSEPH, (8, 47, 400), capi.SE_ECL_ONE_TRY)
assert raw[0] >= 0 and raw[1] == "Spica,alVir", raw
result = swisseph.lun_occult_when_loc(2451545, "Spica", (8, 47, 400), flags=capi.SEFLG_MOSEPH, one_try=True)
assert result == (raw[0], raw[2], raw[3], raw[1], raw[4]), (raw, result)
"""
        subprocess.run([sys.executable, "-c", script], env=env, check=True)

    def test_legacy_topo_before_altitude_error(self):
        script = """
from swisseph import capi, legacy
jd, site = 2451545.0, (8.55, 47.37, 25001)
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(-70, -30, 0)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
try:
    legacy.lun_occult_when_loc(jd, legacy.SUN, site, flags)
except legacy.Error:
    pass
else:
    raise AssertionError("expected altitude error")
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_set_topo(*site)
assert before != after and after == capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
"""
        subprocess.run([sys.executable, "-c", script], check=True)
