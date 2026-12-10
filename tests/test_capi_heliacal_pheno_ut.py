# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest

from swisseph import capi


class CapiHeliacalPhenoTests(unittest.TestCase):
    def setUp(self):
        self.args = (
            2451545.0, (8.55, 47.37, 400.0), (0.0,) * 4, (0.0,) * 6,
            "venus", capi.SE_HELIACAL_RISING,
            capi.SEFLG_MOSEPH | capi.SE_HELFLAG_NO_DETAILS,
        )

    def test_success_and_defaults(self):
        code, values, atmosphere, observer, message = capi.swe_heliacal_pheno_ut(
            *self.args
        )
        self.assertEqual(code, 0, message)
        self.assertEqual(message, "")
        self.assertEqual(len(values), 50)
        self.assertTrue(all(type(value) is float for value in values))
        self.assertAlmostEqual(values[0], 10.8182805234, places=6)
        self.assertEqual(values[28:], (0.0,) * 22)
        self.assertAlmostEqual(atmosphere[0], 966.0946902, places=6)
        self.assertEqual(atmosphere[1:], (12.4, 40.0, 0.0))
        self.assertEqual(observer, (36.0, 1.0, 1.0, 1.0, 0.0, 0.0))

    def test_altitude_error_preserves_inputs(self):
        args = list(self.args)
        args[1] = (0, 0, 25001)
        code, values, atmosphere, observer, message = capi.swe_heliacal_pheno_ut(*args)
        self.assertEqual(code, -1)
        self.assertIn("25000", message)
        self.assertEqual(values, (0.0,) * 50)
        self.assertEqual(atmosphere, (0.0,) * 4)
        self.assertEqual(observer, (0.0,) * 6)

    def test_missing_object_preserves_modified_inputs(self):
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

# libswe applies SE_EPHE_PATH only in swe_set_ephe_path(). Before that call,
# it reads the star catalogue from the built-in path, which may hold one.
capi.swe_set_ephe_path(None)
args = (2451545.0, (8.55, 47.37, 400), (0,) * 4, (0,) * 6,
        "zzunknown", capi.SE_HELIACAL_RISING, capi.SEFLG_MOSEPH)
code, values, atmosphere, observer, message = capi.swe_heliacal_pheno_ut(*args)
check(code == -1 and "sefstars.txt' not found" in message, (code, message))
check(values == (0.0,) * 50)
check(atmosphere[0] > 0 and atmosphere[2] == 40)
check(observer[:4] == (36.0, 1.0, 1.0, 1.0))
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)

    def test_conversions(self):
        function = capi.swe_heliacal_pheno_ut
        for index, bad in ((1, (1, 2)), (2, (0, 0, 0)), (3, (0,) * 5),
                           (1, (0, "x", 0)), (4, b"venus")):
            args = list(self.args)
            args[index] = bad
            with self.subTest(index=index, bad=bad), self.assertRaises(TypeError):
                function(*args)
        args = list(self.args)
        args[4] = "ven\0us"
        with self.assertRaises(ValueError):
            function(*args)
        args[4] = "Vénus"
        with self.assertRaises(UnicodeEncodeError):
            function(*args)
        with self.assertRaises(TypeError):
            function(tjd_ut=2451545.0)
        args = list(self.args)
        args[5] = 1 << 100
        with self.assertRaises(OverflowError):
            function(*args)

    def test_topocentric_state(self):
        script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd = 2451545.0
site = (8.55, 47.37, 400.0)
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(-70, -30, 0)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
result = capi.swe_heliacal_pheno_ut(
    jd, site, (0,) * 4, (0,) * 6, "venus", 1,
    capi.SEFLG_MOSEPH | capi.SE_HELFLAG_NO_DETAILS)
if not (result[0] == 0):
    raise AssertionError(result[4])
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_set_topo(*site)
expected = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
check(before != after and after == expected)
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)
