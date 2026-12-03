# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import unittest
from unittest.mock import patch

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy


class RiseTransTests(unittest.TestCase):
    def test_events_and_layers(self):
        site = (8.55, 47.37, 400)
        for event in (0, capi.SE_CALC_RISE, capi.SE_CALC_SET,
                      capi.SE_CALC_MTRANSIT, capi.SE_CALC_ITRANSIT,
                      capi.SE_CALC_RISE | capi.SE_BIT_NO_REFRACTION,
                      capi.SE_CALC_RISE | capi.SE_BIT_CIVIL_TWILIGHT):
            with self.subTest(event=event):
                code, name, time, message = capi.swe_rise_trans(
                    2460482.5, capi.SE_SUN, None, capi.SEFLG_MOSEPH, event, site, 0, 10
                )
                self.assertEqual(code, 0, message)
                self.assertIsNone(name)
                self.assertGreater(time, 2460482.5)
                self.assertLess(time, 2460484)
                self.assertEqual(swisseph.rise_trans(
                    tjd_ut=2460482.5, body=capi.SE_SUN, event=event, geopos=site,
                    pressure=0, temperature=10, flags=capi.SEFLG_MOSEPH
                ), (code, time, None, message))
                self.assertEqual(legacy.rise_trans(
                    tjdut=2460482.5, body=legacy.SUN, rsmi=event, geopos=site,
                    atpress=0, attemp=10, flags=legacy.FLG_MOSEPH
                ), (code, (time,) + (0.0,) * 9))
        sunrise = capi.swe_rise_trans(2460482.5, 0, None, 4, 1, site, 0, 10)[2]
        no_refr = capi.swe_rise_trans(2460482.5, 0, None, 4,
                                      1 | capi.SE_BIT_NO_REFRACTION, site, 0, 10)[2]
        self.assertLess(sunrise, no_refr)

    def test_circumpolar_and_errors(self):
        args = (2460482.5, capi.SE_SUN, None, capi.SEFLG_MOSEPH,
                capi.SE_CALC_RISE, (0, 80, 0), 0, 0)
        code, name, time, message = capi.swe_rise_trans(*args)
        self.assertEqual((code, name, time), (-2, None, 0.0))
        self.assertEqual(swisseph.rise_trans(args[0], args[1], args[4], args[5], flags=args[3]),
                         (code, time, None, message))
        self.assertEqual(legacy.rise_trans(args[0], args[1], args[4], args[5], flags=args[3]),
                         (-2, (time,) + (0.0,) * 9))
        raw = capi.swe_rise_trans(2451545, 999999, None, 4, 4, (0, 0, 0), 0, 0)
        self.assertEqual(raw[0], -1)
        self.assertTrue(raw[3])
        with self.assertRaises(swisseph.SwissEphemerisError) as caught:
            swisseph.rise_trans(2451545, 999999, 4, (0, 0, 0), flags=4)
        self.assertEqual((caught.exception.return_code, caught.exception.star,
                          caught.exception.xx, caught.exception.serr),
                         (raw[0], raw[1], (raw[2],), raw[3]))
        with self.assertRaises(legacy.Error) as caught:
            legacy.rise_trans(2451545, 999999, 4, (0, 0, 0), flags=4)
        self.assertEqual(str(caught.exception), "swisseph.rise_trans: " + raw[3])
        with patch.object(capi, "swe_rise_trans", return_value=(-1, "Star,abc", 123.0, "failed")):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.rise_trans(2451545, "Star", 1, (0, 0, 0))
        self.assertEqual((caught.exception.star, caught.exception.xx, caught.exception.serr),
                         ("Star,abc", (123.0,), "failed"))

    def test_defaults_and_validation(self):
        with patch.object(capi, "swe_rise_trans", return_value=(0, None, 2.0, "")) as call:
            self.assertEqual(swisseph.rise_trans(1, 0, 1, (0, 0, 0)), (0, 2.0, None, ""))
            self.assertEqual(call.call_args.args, (1.0, 0, None, capi.SEFLG_SWIEPH,
                                                  1, (0.0, 0.0, 0.0), 0.0, 0.0))
        for site in ((0, 91, 0), (0, 0, 25001), (0, 0, -501), (float("nan"), 0, 0)):
            with self.subTest(site=site), self.assertRaises(ValueError):
                swisseph.rise_trans(2451545, 0, 1, site)
        with self.assertRaises(ValueError):
            swisseph.rise_trans(2451545, "", 1, (0, 0, 0))
        with self.assertRaises(ValueError):
            capi.swe_rise_trans(2451545, 0, "x\0y", 4, 1, (0, 0, 0), 0, 0)
        with self.assertRaises(TypeError):
            legacy.rise_trans(2451545, True, 1, (0, 0, 0))
        with self.assertRaises(TypeError):
            capi.swe_rise_trans(tjd_ut=2451545, ipl=0, starname=None, epheflag=4,
                                rsmi=1, geopos=(0, 0, 0), atpress=0, attemp=0)

    def test_legacy_topo_before_slow_path_error(self):
        script = '''
from swisseph import capi, legacy
jd, site = 2451545.0, (8.55, 47.37, 25001)
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(-70, -30, 0)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
try:
    legacy.rise_trans(jd, legacy.SUN, legacy.CALC_MTRANSIT, site, flags=flags)
except legacy.Error:
    pass
else:
    raise AssertionError("expected altitude error")
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_set_topo(*site)
assert before != after and after == capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
'''
        subprocess.run([sys.executable, "-c", script], check=True)

    def test_star_in_fresh_process(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris star and planetary data unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
import swisseph
from swisseph import capi, legacy
status, _, warning = capi.swe_calc(2451545, capi.SE_SUN, capi.SEFLG_SWIEPH)
assert status & capi.SEFLG_SWIEPH and not warning
site = (8.55, 47.37, 400)
raw = capi.swe_rise_trans(2451545, 0, "Spica", capi.SEFLG_MOSEPH, capi.SE_CALC_RISE, site, 0, 0)
assert raw[0] == 0 and raw[1] == "Spica,alVir", raw
assert swisseph.rise_trans(2451545, "Spica", capi.SE_CALC_RISE, site, flags=capi.SEFLG_MOSEPH) == (raw[0], raw[2], raw[1], raw[3])
assert legacy.rise_trans(2451545, "Spica", legacy.CALC_RISE, site, flags=legacy.FLG_MOSEPH) == (raw[0], (raw[2],) + (0.0,) * 9)
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True)
