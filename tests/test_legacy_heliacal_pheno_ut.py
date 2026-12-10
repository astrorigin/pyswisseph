# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest

from swisseph import capi, legacy


class LegacyHeliacalPhenoTests(unittest.TestCase):
    def setUp(self):
        self.args = (
            2451545.0, (8.55, 47.37, 400.0), (0.0,) * 4, (0.0,) * 6,
            "venus", legacy.HELIACAL_RISING,
            legacy.FLG_MOSEPH | legacy.HELFLAG_NO_DETAILS,
        )

    def test_success_and_historical_keywords(self):
        code, details, _, _, _ = capi.swe_heliacal_pheno_ut(*self.args)
        self.assertEqual(code, 0)
        self.assertEqual(
            legacy.heliacal_pheno_ut(
                tjdut=self.args[0], geopos=self.args[1], atmo=self.args[2],
                observer=self.args[3], objname=self.args[4],
                eventtype=self.args[5], flags=self.args[6],
            ),
            details,
        )
        self.assertEqual(len(details), 50)

    def test_error_and_conversions(self):
        args = list(self.args)
        args[1] = (0, 0, 25001)
        code, _, _, _, message = capi.swe_heliacal_pheno_ut(*args)
        self.assertEqual(code, -1)
        with self.assertRaises(legacy.Error) as raised:
            legacy.heliacal_pheno_ut(*args)
        self.assertEqual(str(raised.exception), "swisseph.heliacal_pheno_ut: " + message)
        for index, bad in ((1, (0, 0)), (2, (0,) * 3), (3, (0,) * 5),
                           (4, b"venus"), (5, 1.0)):
            args = list(self.args)
            args[index] = bad
            with self.subTest(index=index), self.assertRaises(TypeError):
                legacy.heliacal_pheno_ut(*args)
        with self.assertRaises(UnicodeEncodeError):
            legacy.heliacal_pheno_ut(*self.args[:4], "Vénus", *self.args[5:])

    def test_topo_is_set_before_altitude_error(self):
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
    legacy.heliacal_pheno_ut(jd, site, (0,) * 4, (0,) * 6, "venus", 1, flags)
except legacy.Error:
    pass
else:
    raise AssertionError("expected altitude error")
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_set_topo(*site)
expected = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
check(before != after and after == expected)
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)
