# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest

from swisseph import capi


class CapiNativeBoundariesTests(unittest.TestCase):
    def test_arithmetic_boundaries(self):
        int_max = 2**31 - 1
        self.assertEqual(capi.swe_d2l(int_max), int_max)
        self.assertEqual(capi.swe_csroundsec(int_max - 50), 2147483600)
        self.assertEqual(capi.swe_split_deg(int_max, 0), (int_max, 0, 0, 0.0, 1))
        for function, args in (
            (capi.swe_d2l, (-2147483647.5,)),
            (capi.swe_day_of_week, (float("inf"),)),
            (capi.swe_split_deg, (2**31, 0)),
            (capi.swe_difcsn, (int_max, -1)),
            (capi.swe_difcs2n, (-2**31, 1)),
            (capi.swe_csroundsec, (int_max - 49,)),
            (capi.swe_cs2timestr, (int_max, ord(":"), 0)),
            (capi.swe_cs2lonlatstr, (-2**31, b"E", b"W")),
        ):
            with self.subTest(function=function.__name__), self.assertRaises(ValueError):
                function(*args)

    def test_calendar_checks_preserve_native_validation(self):
        for function, args in (
            (capi.swe_date_conversion, (2000, 1, 1, float("nan"), b"g")),
            (capi.swe_revjul, (1e100, capi.SE_GREG_CAL)),
            (capi.swe_jdet_to_utc, (1e100, capi.SE_GREG_CAL)),
            (capi.swe_jdut1_to_utc, (1e100, capi.SE_GREG_CAL)),
            (capi.swe_utc_time_zone, (2000, 1, 1, 0, 0, 0, float("inf"))),
            (capi.swe_utc_to_jd, (220000, 1, 1, 0, 0, 0, capi.SE_GREG_CAL)),
            (capi.swe_utc_to_jd, (2000, 1, 1, 0, 0, float("nan"), capi.SE_GREG_CAL)),
        ):
            with self.subTest(function=function.__name__), self.assertRaises(ValueError):
                function(*args)
        code, dates, message = capi.swe_utc_to_jd(2023, 2, 29, 0, 0, 0, capi.SE_GREG_CAL)
        self.assertEqual((code, dates), (-1, (0.0, 0.0)))
        self.assertIn("invalid date", message)

    def test_crossing_validation(self):
        jd = 2451545.0
        for function in (capi.swe_solcross, capi.swe_solcross_ut,
                         capi.swe_mooncross, capi.swe_mooncross_ut):
            with self.subTest(function=function.__name__):
                with self.assertRaises(ValueError):
                    function(float("nan"), jd, capi.SEFLG_MOSEPH)
                with self.assertRaises(ValueError):
                    function(90, jd, capi.SEFLG_MOSEPH | capi.SEFLG_RADIANS)
        with self.assertRaises(ValueError):
            capi.swe_sol_eclipse_when_glob(float("inf"), capi.SEFLG_MOSEPH, 0, 0)

    def test_heliacal_numeric_names_fit_asteroid_ids(self):
        for function in (capi.swe_heliacal_ut, capi.swe_heliacal_pheno_ut):
            with self.subTest(function=function.__name__), self.assertRaisesRegex(
                ValueError, "unsafe numeric prefix"
            ):
                function(2451545.0, (0, 0, 0), (0,) * 4, (0,) * 6,
                         str(2**31 - capi.SE_AST_OFFSET),
                         capi.SE_HELIACAL_RISING, capi.SEFLG_MOSEPH)

    def test_nul_and_nutation_follow_libswe(self):
        self.assertEqual(capi.swe_cs2lonlatstr(123456, b"\0", b"W"), "0")
        self.assertEqual(capi.swe_cs2timestr(123456, 0, 0), "00")
        for bit in (capi.SEFLG_XYZ, capi.SEFLG_EQUATORIAL):
            flags = capi.SEFLG_MOSEPH | bit
            self.assertEqual(capi.swe_calc(2451545, capi.SE_ECL_NUT, flags),
                             (flags, (0.0,) * 6, ""))

    @unittest.skipUnless(os.name == "posix", "requires a POSIX byte path")
    def test_non_utf8_fallback_diagnostic(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.fsencode(directory) + b"/ephe_\xff"
            os.mkdir(path)
            env = dict(os.environ, SE_EPHE_PATH=os.fsdecode(path))
            subprocess.run([sys.executable, "-c", """
from swisseph import capi

for calc in (capi.swe_calc, capi.swe_calc_ut):
    code, position, message = calc(2451545, capi.SE_MARS, capi.SEFLG_SWIEPH)
    assert code & capi.SEFLG_MOSEPH and not code & capi.SEFLG_SWIEPH
    assert len(position) == 6
    assert b'ephe_\\xff' in message.encode('utf-8', 'surrogateescape'), repr(message)
"""], env=env, check=True)
