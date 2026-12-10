# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest

from swisseph import capi


class CapiHeliacalUtTests(unittest.TestCase):
    def setUp(self):
        self.args = (
            2452275.5, (121.34, 43.57, 100), (0,) * 4, (0,) * 6,
            "Venus", capi.SE_HELIACAL_RISING,
            capi.SEFLG_MOSEPH | capi.SE_HELFLAG_OPTICAL_PARAMS,
        )

    def test_venus_reference(self):
        code, dates, atmosphere, observer, message = capi.swe_heliacal_ut(*self.args)
        self.assertEqual(code, 0, message)
        self.assertEqual(message, "")
        self.assertEqual(len(dates), 50)
        self.assertTrue(all(type(value) is float for value in dates))
        for value, expected in zip(
            dates[:3], (2452586.417484313, 2452586.424000514, 2452586.431350049)
        ):
            self.assertAlmostEqual(value, expected, places=6)
        self.assertEqual(dates[3:], (0.0,) * 47)
        self.assertAlmostEqual(atmosphere[0], 1001.290170899, places=6)
        self.assertEqual(atmosphere[1:], (14.35, 40.0, 0.0))
        self.assertEqual(observer, (36.0, 1.0, 1.0, 1.0, 0.0, 0.0))

    def test_early_and_later_errors(self):
        args = list(self.args)
        args[1] = (0, 0, 25001)
        code, values, atmosphere, observer, message = capi.swe_heliacal_ut(*args)
        self.assertEqual(code, -1)
        self.assertIn("25000", message)
        self.assertEqual(values, (0.0,) * 50)
        self.assertEqual(atmosphere, (0.0,) * 4)
        self.assertEqual(observer, (0.0,) * 6)
        args = list(self.args)
        args[4] = "moon"
        code, values, atmosphere, observer, message = capi.swe_heliacal_ut(*args)
        self.assertEqual(code, -1)
        self.assertIn("does not exist for the moon", message)
        self.assertEqual(values, (0.0,) * 50)
        self.assertGreater(atmosphere[0], 0)
        self.assertEqual(observer[:4], (36.0, 1.0, 1.0, 1.0))

    def test_conversions(self):
        function = capi.swe_heliacal_ut
        for index, value in ((1, (0, 0)), (2, (0,) * 3), (3, (0,) * 5),
                             (1, (0, "x", 0)), (4, b"Venus")):
            args = list(self.args)
            args[index] = value
            with self.subTest(index=index), self.assertRaises(TypeError):
                function(*args)
        for name, error in (("Vénus", UnicodeEncodeError), ("Ven\0us", ValueError)):
            args = list(self.args)
            args[4] = name
            with self.subTest(name=name), self.assertRaises(error):
                function(*args)
        with self.assertRaises(TypeError):
            function(tjd_start=2452275.5)
        args = list(self.args)
        args[5] = 1 << 100
        with self.assertRaises(OverflowError):
            function(*args)

    def test_topocentric_state_after_error(self):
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
result = capi.swe_heliacal_ut(jd, site, (0,) * 4, (0,) * 6,
                              "moon", 1, capi.SEFLG_MOSEPH)
check(result[0] == -1, result)
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_set_topo(*site)
expected = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
check(before != after and after == expected)
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)
