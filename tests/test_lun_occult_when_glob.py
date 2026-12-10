# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import tempfile
import unittest
from typing import get_type_hints
from unittest.mock import patch

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy
from swisseph.types import GlobalOccultationResult


class LunOccultWhenGlobTests(unittest.TestCase):
    def test_named_result(self):
        fn = swisseph.lun_occult_when_glob
        self.assertIs(get_type_hints(fn)["return"], GlobalOccultationResult)
        for backwards in (False, True):
            with self.subTest(backwards=backwards):
                result = fn(2460400, capi.SE_SUN, flags=capi.SEFLG_MOSEPH,
                            backwards=backwards)
                code, star, times, message = capi.swe_lun_occult_when_glob(
                    2460400, capi.SE_SUN, "", capi.SEFLG_MOSEPH, 0, int(backwards))
                expected = (code, times[:8], None, message)
                self.assertIs(type(result), GlobalOccultationResult)
                self.assertEqual((result.return_flags, result.julian_days, result.star_name,
                                  result.message), expected)
                self.assertEqual(tuple(result), expected)
                self.assertEqual(len(result.julian_days), 8)
                self.assertEqual(times[8:], (0.0, 0.0))
                self.assertEqual(hash(result), hash(expected))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), GlobalOccultationResult)
                self.assertEqual(restored, result)
        result = fn(2451545, capi.SE_MARS, flags=capi.SEFLG_MOSEPH, one_try=True)
        self.assertEqual(result.return_flags, 0)
        self.assertGreater(result.julian_days[0], 2451545)
        with patch.object(capi, "swe_lun_occult_when_glob",
                          return_value=(0, "Star,abc", (1.0,) * 10, "warning")):
            result = fn(2451545, "Star", one_try=True)
            self.assertEqual((result.star_name, result.message), ("Star,abc", "warning"))
        with patch.object(capi, "swe_lun_occult_when_glob",
                          return_value=(-1, "Star,abc", (2.0,) * 10, "failure")):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                fn(2451545, "Star", one_try=True)
            self.assertEqual((caught.exception.return_code, caught.exception.xx,
                              caught.exception.star, caught.exception.serr),
                             (-1, (2.0,) * 10, "Star,abc", "failure"))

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
                    (code, times[:8], None, message),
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
            (code, times[:8], None, message),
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

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

code, _, message = capi.swe_calc(2451545, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(code & capi.SEFLG_SWIEPH and not message)
raw = capi.swe_lun_occult_when_glob(2451545, 0, "Spica", capi.SEFLG_MOSEPH, 0, capi.SE_ECL_ONE_TRY)
# SE_ECL_ONE_TRY: no occultation at the next conjunction, so status 0.
check(raw[0] == 0 and raw[1] == "Spica,alVir", raw)
result = swisseph.lun_occult_when_glob(2451545, "Spica", flags=capi.SEFLG_MOSEPH, one_try=True)
check(result == (raw[0], raw[2][:8], raw[1], raw[3]), (raw, result))
check(result.star_name == raw[1] and result.return_flags == raw[0])
check(legacy.lun_occult_when_glob(2451545, "Spica", legacy.FLG_MOSEPH, 0, capi.SE_ECL_ONE_TRY) == (raw[0], raw[2]))
"""
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)

    def test_fallback_in_fresh_process(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

code, name, times, message = capi.swe_lun_occult_when_glob(2460400, capi.SE_SUN, "", capi.SEFLG_SWIEPH, 0, 0)
# The Sun occulted: total solar eclipse of 2024-04-08, libswe 2.10.04.
check(code == capi.SE_ECL_CENTRAL | capi.SE_ECL_TOTAL and len(times) == 10, (code, message))
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)
