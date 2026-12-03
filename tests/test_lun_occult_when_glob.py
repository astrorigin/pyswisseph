# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy


class LunOccultWhenGlobTests(unittest.TestCase):
    def test_solar_eclipse_directions_and_legacy(self):
        for backwards in (False, True):
            with self.subTest(backwards=backwards):
                code, name, times, message = capi.swe_lun_occult_when_glob(
                    2460400, capi.SE_SUN, "", capi.SEFLG_MOSEPH, 0, int(backwards)
                )
                self.assertGreater(code, 0, message)
                self.assertEqual(name, "")
                self.assertEqual(len(times), 10)
                self.assertEqual(times[0] < 2460400, backwards)
                self.assertEqual(
                    swisseph.lun_occult_when_glob(
                        tjd_start=2460400, body=capi.SE_SUN,
                        flags=capi.SEFLG_MOSEPH, backwards=backwards,
                    ),
                    (code, times, None, message),
                )
                self.assertEqual(
                    legacy.lun_occult_when_glob(
                        tjdut=2460400, body=legacy.SUN,
                        flags=legacy.FLG_MOSEPH, backwards=int(backwards),
                    ),
                    (code, times),
                )
        self.assertAlmostEqual(
            swisseph.lun_occult_when_glob(2460400, capi.SE_SUN,
                                          flags=capi.SEFLG_MOSEPH)[1][0],
            2460409.262, delta=0.01,
        )

    def test_planet_one_try(self):
        code, name, times, message = capi.swe_lun_occult_when_glob(
            2451545, capi.SE_MARS, "", capi.SEFLG_MOSEPH, 0, capi.SE_ECL_ONE_TRY
        )
        self.assertEqual((code, name), (0, ""))
        self.assertGreater(times[0], 2451545)
        self.assertEqual(
            swisseph.lun_occult_when_glob(2451545, capi.SE_MARS,
                                          flags=capi.SEFLG_MOSEPH, one_try=True),
            (code, times, None, message),
        )
        self.assertEqual(
            legacy.lun_occult_when_glob(2451545, legacy.MARS, legacy.FLG_MOSEPH,
                                        0, capi.SE_ECL_ONE_TRY),
            (code, times),
        )

    def test_filter_errors_and_validation(self):
        code, name, times, message = capi.swe_lun_occult_when_glob(
            2451545, capi.SE_MARS, "", capi.SEFLG_MOSEPH, capi.SE_ECL_ANNULAR, 0
        )
        self.assertEqual(code, -1)
        self.assertEqual((name, times), ("", (0.0,) * 10))
        self.assertIn("annular", message)
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.lun_occult_when_glob(2451545, capi.SE_MARS,
                flags=capi.SEFLG_MOSEPH, eclipse_type=capi.SE_ECL_ANNULAR)
        self.assertEqual((raised.exception.return_code, raised.exception.xx,
                          raised.exception.star, raised.exception.serr),
                         (code, times, None, message))
        with self.assertRaises(legacy.Error):
            legacy.lun_occult_when_glob(2451545, legacy.MARS,
                                         legacy.FLG_MOSEPH, legacy.ECL_ANNULAR)
        with self.assertRaises(ValueError):
            swisseph.lun_occult_when_glob(2451545, "", one_try=True)
        with self.assertRaises(ValueError):
            swisseph.lun_occult_when_glob(2451545, capi.SE_MARS, eclipse_type=1 << 29)
        with self.assertRaises(TypeError):
            swisseph.lun_occult_when_glob(2451545, capi.SE_MARS, one_try=1)
        with self.assertRaises(TypeError):
            legacy.lun_occult_when_glob(2451545, True)
        with self.assertRaises(ValueError):
            capi.swe_lun_occult_when_glob(2451545, 0, "a\0b", 4, 0, 0)
        with self.assertRaises(TypeError):
            capi.swe_lun_occult_when_glob(2451545, 0, None, 4, 0, 0)

    def test_star_name_in_fresh_process(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris star and planetary data unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = """
import swisseph
from swisseph import capi, legacy
code, _, message = capi.swe_calc(2451545, capi.SE_SUN, capi.SEFLG_SWIEPH)
assert code & capi.SEFLG_SWIEPH and not message
raw = capi.swe_lun_occult_when_glob(2451545, 0, "Spica", capi.SEFLG_MOSEPH, 0, capi.SE_ECL_ONE_TRY)
assert raw[0] >= 0 and raw[1] == "Spica,alVir", raw
result = swisseph.lun_occult_when_glob(2451545, "Spica", flags=capi.SEFLG_MOSEPH, one_try=True)
assert result == (raw[0], raw[2], raw[1], raw[3]), (raw, result)
assert legacy.lun_occult_when_glob(2451545, "Spica", legacy.FLG_MOSEPH, 0, capi.SE_ECL_ONE_TRY) == (raw[0], raw[2])
"""
        subprocess.run([sys.executable, "-c", script], env=env, check=True)

    def test_fallback_in_fresh_process(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
from swisseph import capi
code, name, times, message = capi.swe_lun_occult_when_glob(2460400, capi.SE_SUN, "", capi.SEFLG_SWIEPH, 0, 0)
assert code > 0 and len(times) == 10, (code, message)
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True)
