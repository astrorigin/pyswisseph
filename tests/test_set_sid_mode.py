# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, legacy


class SetSidModeTests(unittest.TestCase):
    def test_modes_and_close_in_fresh_processes(self):
        script = '''
import sys
import swisseph
from swisseph import capi, legacy
setters = {
    "capi": lambda mode, t0=0.0, ayan=0.0: capi.swe_set_sid_mode(mode, t0, ayan),
    "pythonic": lambda mode, t0=0.0, ayan=0.0: swisseph.set_sid_mode(mode=mode, t0=t0, ayan_t0=ayan),
    "legacy": lambda mode, t0=0.0, ayan=0.0: legacy.set_sid_mode(mode=mode, t0=t0, ayan_t0=ayan),
}
setter = setters[sys.argv[1]]
jd, flags = 2451545.0, capi.SEFLG_MOSEPH | capi.SEFLG_SIDEREAL
assert setter(capi.SE_SIDM_FAGAN_BRADLEY) is None
fagan = capi.swe_get_ayanamsa(jd)
fagan_pos = capi.swe_calc(jd, capi.SE_MARS, flags)[1]
assert setter(capi.SE_SIDM_LAHIRI, 123, 456) is None
lahiri = capi.swe_get_ayanamsa(jd)
lahiri_pos = capi.swe_calc(jd, capi.SE_MARS, flags)[1]
assert lahiri != fagan and lahiri_pos != fagan_pos
setter(capi.SE_SIDM_LAHIRI)
assert capi.swe_get_ayanamsa(jd) == lahiri
setter(capi.SE_SIDM_USER, jd, 20)
assert abs(capi.swe_get_ayanamsa(jd) - 20) < 1e-10
delta = capi.swe_deltat_ex(jd, capi.SEFLG_MOSEPH)[0]
setter(capi.SE_SIDM_USER | capi.SE_SIDBIT_USER_UT, jd, 20)
user_ut = capi.swe_get_ayanamsa(jd + delta)
setter(capi.SE_SIDM_USER, jd + delta, 20)
assert abs(capi.swe_get_ayanamsa(jd + delta) - user_ut) < 1e-9
setter(254)
assert capi.swe_get_ayanamsa(jd) == fagan
setter(-1)
assert capi.swe_get_ayanamsa(jd) == fagan
setter(capi.SE_SIDM_LAHIRI)
capi.swe_close()
assert capi.swe_get_ayanamsa(jd) == fagan
'''
        for layer in ("capi", "pythonic", "legacy"):
            with self.subTest(layer=layer):
                subprocess.run([sys.executable, "-c", script, layer], check=True)

    def test_defaults_keywords_and_validation(self):
        with patch.object(capi, "swe_set_sid_mode", return_value=None) as call:
            self.assertIsNone(swisseph.set_sid_mode(mode=capi.SE_SIDM_LAHIRI))
            call.assert_called_with(capi.SE_SIDM_LAHIRI, 0.0, 0.0)
            self.assertIsNone(legacy.set_sid_mode(mode=legacy.SIDM_LAHIRI, t0=2, ayan_t0=3))
            call.assert_called_with(legacy.SIDM_LAHIRI, 2, 3)
        for field in ("t0", "ayan_t0"):
            for value in (float("nan"), float("inf"), -float("inf"), 10**1000):
                error = OverflowError if value == 10**1000 else ValueError
                with self.subTest(field=field), self.assertRaises(error):
                    swisseph.set_sid_mode(0, **{field: value})
        with self.assertRaises(TypeError):
            swisseph.set_sid_mode(0, t0="1")
        with self.assertRaises(TypeError):
            swisseph.set_sid_mode(1.0)
        with self.assertRaises(TypeError):
            capi.swe_set_sid_mode(sid_mode=0, t0=0, ayan_t0=0)
        with self.assertRaises(TypeError):
            capi.swe_set_sid_mode(0)
        with self.assertRaises(OverflowError):
            capi.swe_set_sid_mode(1 << 100, 0, 0)
