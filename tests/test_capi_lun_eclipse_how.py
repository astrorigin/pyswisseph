# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest

from swisseph import capi


class CapiLunEclipseHowTests(unittest.TestCase):
    def test_total_eclipse_geocentric_and_local(self):
        jd = capi.swe_julday(2022, 11, 8, 11, capi.SE_GREG_CAL)
        code, attr, message = capi.swe_lun_eclipse_how(jd, capi.SEFLG_MOSEPH, None)
        self.assertEqual(code, capi.SE_ECL_TOTAL, message)
        self.assertEqual(len(attr), 20)
        self.assertTrue(all(type(value) is float for value in attr))
        self.assertEqual(attr[4:7], (0.0, 0.0, 0.0))
        self.assertGreater(attr[0], 1)
        self.assertEqual(attr[8], attr[0])
        self.assertEqual(attr[9:11], (136.0, 20.0))
        code, local, message = capi.swe_lun_eclipse_how(
            jd, capi.SEFLG_MOSEPH, (-122, 37, 0)
        )
        self.assertEqual(code, capi.SE_ECL_TOTAL, message)
        self.assertGreater(local[6], 0)
        self.assertEqual(local[0], attr[0])
        code, hidden, message = capi.swe_lun_eclipse_how(
            jd, capi.SEFLG_MOSEPH, (8.55, 47.37, 400)
        )
        self.assertEqual(code, 0, message)
        self.assertLess(hidden[6], 0)
        self.assertEqual(hidden[0], attr[0])

    def test_no_eclipse_and_altitude_error(self):
        code, attr, message = capi.swe_lun_eclipse_how(2451545, capi.SEFLG_MOSEPH, None)
        self.assertEqual(code, 0)
        self.assertIn("no lunar eclipse", message)
        self.assertEqual(attr[9:11], (-99999999.0, -99999999.0))
        code, attr, message = capi.swe_lun_eclipse_how(
            2451545, capi.SEFLG_MOSEPH, (0, 0, 25001)
        )
        self.assertEqual(code, -1)
        self.assertEqual(attr, (0.0,) * 20)
        self.assertIn("25000", message)

    def test_conversions(self):
        function = capi.swe_lun_eclipse_how
        for position in ((0, 0), (0, "x", 0), 3):
            with self.subTest(position=position), self.assertRaises(TypeError):
                function(2451545, capi.SEFLG_MOSEPH, position)
        self.assertEqual(
            function(2451545, capi.SEFLG_MOSEPH, (0, 0, 0, None)),
            function(2451545, capi.SEFLG_MOSEPH, (0, 0, 0)),
        )
        with self.assertRaises(TypeError):
            function(tjd_ut=2451545, ifl=4, geopos=None)
        with self.assertRaises(OverflowError):
            function(2451545, 1 << 100, None)

    def test_topocentric_state_in_fresh_process(self):
        script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd = 2459891.9583333335
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
site = (-122, 37, 0)
capi.swe_set_topo(8.55, 47.37, 400)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_lun_eclipse_how(jd, capi.SEFLG_MOSEPH, None)
check(capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1] == before)
capi.swe_lun_eclipse_how(jd, capi.SEFLG_MOSEPH, site)
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_set_topo(*site)
check(after != before and capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1] == after)
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)
