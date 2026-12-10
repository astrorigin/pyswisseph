# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest

from swisseph import capi, legacy


class LegacyLunEclipseHowTests(unittest.TestCase):
    def test_visible_and_hidden_eclipse(self):
        jd = capi.swe_julday(2022, 11, 8, 11, capi.SE_GREG_CAL)
        for site in ((-122, 37, 0), (8.55, 47.37, 400)):
            with self.subTest(site=site):
                code, attr, _ = capi.swe_lun_eclipse_how(jd, capi.SEFLG_MOSEPH, site)
                self.assertEqual(
                    legacy.lun_eclipse_how(tjdut=jd, geopos=site, flags=legacy.FLG_MOSEPH),
                    (code, attr),
                )
                self.assertEqual(len(attr), 20)
        self.assertEqual(legacy.lun_eclipse_how(jd, (-122, 37, 0), legacy.FLG_MOSEPH)[0],
                         legacy.ECL_TOTAL)
        self.assertEqual(legacy.lun_eclipse_how(jd, (8.55, 47.37, 400), legacy.FLG_MOSEPH)[0],
                         0)

    def test_error_and_arguments(self):
        args = (2451545, (0, 0, 25001), legacy.FLG_MOSEPH)
        _, _, message = capi.swe_lun_eclipse_how(args[0], args[2], args[1])
        with self.assertRaises(legacy.Error) as raised:
            legacy.lun_eclipse_how(*args)
        self.assertEqual(str(raised.exception), "swisseph.lun_eclipse_how: " + message)
        for position in (None, (0, 0), (0, "x", 0)):
            with self.subTest(position=position), self.assertRaises(TypeError):
                legacy.lun_eclipse_how(2451545, position)
        with self.assertRaises(TypeError):
            legacy.lun_eclipse_how(tjd_ut=2451545, geopos=(0, 0, 0))
        with self.assertRaises(OverflowError):
            legacy.lun_eclipse_how(2451545, (0, 0, 0), 1 << 100)

    def test_topocentric_state_before_altitude_error(self):
        script = """
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd = 2451545.0
site = (8.55, 47.37, 25001.0)
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(-70, -30, 0)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
try:
    legacy.lun_eclipse_how(jd, site, flags)
except legacy.Error:
    pass
else:
    raise AssertionError("expected altitude error")
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_set_topo(*site)
check(after != before and after == capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1])
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)
