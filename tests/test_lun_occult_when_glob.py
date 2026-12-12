# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import tempfile
import unittest
import warnings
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

    def test_opposite_centrality_warns_once_without_retry(self):
        central, noncentral = capi.SE_ECL_CENTRAL, capi.SE_ECL_NONCENTRAL
        times = tuple(float(i) for i in range(10))
        for body, ipl, star, resolved, requested, found, wanted, actual, backwards in (
            (capi.SE_VENUS, capi.SE_VENUS, "", None, noncentral, central,
             "noncentral", "central", False),
            ("Spica", -1, "Spica", "Spica,alVir", central, noncentral,
             "central", "noncentral", True),
        ):
            for one_try in (False, True):
                with self.subTest(body=body, one_try=one_try):
                    mask = capi.SE_ECL_TOTAL | requested
                    code = capi.SE_ECL_TOTAL | found
                    direction = int(backwards) | (capi.SE_ECL_ONE_TRY if one_try else 0)
                    raw = (code, resolved or "", times, "native diagnostic")
                    with patch.object(capi, "swe_lun_occult_when_glob", return_value=raw) as call:
                        with warnings.catch_warnings(record=True) as caught:
                            warnings.simplefilter("always")
                            result = swisseph.lun_occult_when_glob(
                                2451545, body, eclipse_type=mask,
                                backwards=backwards, one_try=one_try)
                    call.assert_called_once_with(
                        2451545, ipl, star, capi.SEFLG_SWIEPH, mask, direction)
                    self.assertEqual(len(caught), 1)
                    self.assertIs(caught[0].category, RuntimeWarning)
                    self.assertEqual(caught[0].filename, __file__)
                    self.assertEqual(str(caught[0].message),
                                     f"lun_occult_when_glob() requested a {wanted} event but "
                                     f"libswe returned a {actual} event (SWE-005)")
                    self.assertIs(type(result), GlobalOccultationResult)
                    self.assertEqual(result, (code, times[:8], resolved, "native diagnostic"))

    def test_no_warning_without_centrality_contradiction(self):
        central, noncentral = capi.SE_ECL_CENTRAL, capi.SE_ECL_NONCENTRAL
        total = capi.SE_ECL_TOTAL
        times = (2451607.5,) + (0.0,) * 9
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            for mask, code in (
                (0, total | central),
                (total, total | noncentral),
                (total | central | noncentral, total | central),
                (total | central, total | central),
                (total | noncentral, total | noncentral),
                (total | central, total),
                (total | noncentral, total | central | noncentral),
                (total | central, 0),
            ):
                with self.subTest(mask=mask, code=code):
                    raw = (code, "", times, "diagnostic")
                    with patch.object(capi, "swe_lun_occult_when_glob", return_value=raw):
                        result = swisseph.lun_occult_when_glob(
                            2451545, capi.SE_SUN, eclipse_type=mask, one_try=True)
                    self.assertEqual(result, (code, times[:8], None, "diagnostic"))
            with patch.object(capi, "swe_lun_occult_when_glob",
                              return_value=(-1, "", times, "failed")):
                with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                    swisseph.lun_occult_when_glob(
                        2451545, capi.SE_SUN, eclipse_type=total | central)
                error = caught.exception
                self.assertEqual((error.return_code, error.xx, error.serr), (-1, times, "failed"))

    def test_native_and_legacy_centrality_filter_are_silent(self):
        self.addCleanup(capi.swe_close)
        capi.swe_set_ephe_path(None)
        mask = capi.SE_ECL_TOTAL | capi.SE_ECL_NONCENTRAL
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            code, star, times, message = capi.swe_lun_occult_when_glob(
                2451545, capi.SE_VENUS, "", capi.SEFLG_MOSEPH, mask, 0)
            self.assertEqual((star, message), ("", ""))
            self.assertEqual(code & capi.SE_ECL_TOTAL, capi.SE_ECL_TOTAL)
            self.assertGreater(times[0], 2451545)
            self.assertEqual(legacy.lun_occult_when_glob(
                2451545, legacy.VENUS, legacy.FLG_MOSEPH, mask, 0), (code, times))

    def test_all_occultation_masks_by_target(self):
        """SWE-020: exercise all 64 masks without starting long searches."""
        central, noncentral = capi.SE_ECL_CENTRAL, capi.SE_ECL_NONCENTRAL
        total, partial = capi.SE_ECL_TOTAL, capi.SE_ECL_PARTIAL
        annular, hybrid = capi.SE_ECL_ANNULAR, capi.SE_ECL_ANNULAR_TOTAL
        solar = {central: total | annular | hybrid,
                 noncentral: total | partial | annular,
                 central | noncentral: total | partial | annular | hybrid}
        other = {central: total, noncentral: total | partial,
                 central | noncentral: total | partial}
        times = (2451756.0,) + (0.0,) * 9
        for body, ipl, star, defaults, reject_annular in (
            (capi.SE_SUN, capi.SE_SUN, "", solar, False),
            (-1, -1, "", solar, False),
            (capi.SE_MARS, capi.SE_MARS, "", other, True),
            ("Spica", -1, "Spica", other, True),
        ):
            for centrality in (0, central, noncentral, central | noncentral):
                for types in (0, total, partial, total | partial):
                    for rings in (0, annular, hybrid, annular | hybrid):
                        mask = centrality | types | rings
                        with self.subTest(body=body, mask=mask), patch.object(
                            capi, "swe_lun_occult_when_glob",
                            return_value=(0, star, times, "retry"),
                        ) as native:
                            if reject_annular and rings and not types:
                                with self.assertRaisesRegex(ValueError, "require the Sun"):
                                    swisseph.lun_occult_when_glob(
                                        2451755, body, eclipse_type=mask, one_try=True)
                                native.assert_not_called()
                                continue
                            expected = mask | defaults.get(mask, 0)
                            result = swisseph.lun_occult_when_glob(
                                2451755, body, eclipse_type=mask, one_try=True)
                            native.assert_called_once_with(
                                2451755, ipl, star, capi.SEFLG_SWIEPH, expected,
                                capi.SE_ECL_ONE_TRY)
                            self.assertEqual(result, (0, times[:8], star or None, "retry"))

    def test_centrality_only_keeps_direction_and_warning(self):
        mask = capi.SE_ECL_CENTRAL
        code = capi.SE_ECL_TOTAL | capi.SE_ECL_NONCENTRAL
        times = (2451757.586,) + (0.0,) * 9
        with patch.object(capi, "swe_lun_occult_when_glob",
                          return_value=(code, "", times, "")) as native:
            with self.assertWarnsRegex(RuntimeWarning, "SWE-005"):
                result = swisseph.lun_occult_when_glob(
                    2452100, capi.SE_VENUS, eclipse_type=mask, backwards=True)
            native.assert_called_once_with(2452100, capi.SE_VENUS, "", capi.SEFLG_SWIEPH,
                                           mask | capi.SE_ECL_TOTAL, 1)
            self.assertEqual(result, (code, times[:8], None, ""))

    def test_legacy_keeps_impossible_mask(self):
        mask = legacy.ECL_ANNULAR | legacy.ECL_ANNULAR_TOTAL
        code = legacy.ECL_TOTAL | legacy.ECL_CENTRAL
        times = (2451755.995,) + (0.0,) * 9
        with patch.object(capi, "swe_lun_occult_when_glob",
                          return_value=(code, "", times, "")) as native:
            result = legacy.lun_occult_when_glob(2451755, legacy.MARS, ecltype=mask)
            native.assert_called_once_with(2451755, legacy.MARS, "", legacy.FLG_SWIEPH, mask, 0)
            self.assertEqual(result, (code, times))

    def test_filter_errors_and_validation(self):
        code, name, times, message = capi.swe_lun_occult_when_glob(
            2451545, capi.SE_MARS, "", capi.SEFLG_MOSEPH, capi.SE_ECL_ANNULAR, 0
        )
        self.assertEqual(code, -1)
        self.assertEqual((name, times), ("", (0.0,) * 10))
        self.assertIn("annular", message)
        # SWE-020: Python rejects this mask before libswe. An unrelated
        # native filter error still carries the original output buffers.
        with self.assertRaisesRegex(ValueError, "annular and hybrid"):
            swisseph.lun_occult_when_glob(2451545, capi.SE_MARS,
                flags=capi.SEFLG_MOSEPH, eclipse_type=capi.SE_ECL_ANNULAR)
        mask = capi.SE_ECL_PARTIAL | capi.SE_ECL_CENTRAL
        code, name, times, message = capi.swe_lun_occult_when_glob(
            2451545, capi.SE_MARS, "", capi.SEFLG_MOSEPH, mask, 0)
        self.assertEqual((code, name, times), (-1, "", (0.0,) * 10))
        self.assertIn("central partial", message)
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.lun_occult_when_glob(2451545, capi.SE_MARS,
                flags=capi.SEFLG_MOSEPH, eclipse_type=mask)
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
