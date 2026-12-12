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


class RiseTransTrueHorTests(unittest.TestCase):
    def test_events_horizons_and_layers(self):
        site = (8.55, 47.37, 400)
        for event in (capi.SE_CALC_RISE, capi.SE_CALC_SET,
                      capi.SE_CALC_MTRANSIT, capi.SE_CALC_ITRANSIT):
            for horizon in (0.0, 2.0, -100.0):
                with self.subTest(event=event, horizon=horizon):
                    raw = capi.swe_rise_trans_true_hor(
                        2460482.5, capi.SE_SUN, None, capi.SEFLG_MOSEPH,
                        event, site, 1010, 10, horizon
                    )
                    code, name, time, message = raw
                    self.assertEqual(code, 0, message)
                    self.assertGreater(time, 2460482.5)
                    self.assertEqual(swisseph.rise_trans_true_hor(
                        tjd_ut=2460482.5, body=capi.SE_SUN, event=event, geopos=site,
                        pressure=1010, temperature=10, horizon=horizon, flags=capi.SEFLG_MOSEPH
                    ), (code, time, name, message))
                    self.assertEqual(legacy.rise_trans_true_hor(
                        tjdut=2460482.5, body=legacy.SUN, rsmi=event, geopos=site,
                        atpress=1010, attemp=10, horhgt=horizon, flags=legacy.FLG_MOSEPH
                    ), (code, (time,) + (0.0,) * 9))
                    if horizon == 0:
                        slow = capi.swe_rise_trans(
                            2460482.5, capi.SE_SUN, None, capi.SEFLG_MOSEPH,
                            event | capi.SE_BIT_FORCE_SLOW_METHOD, site, 1010, 10
                        )
                        self.assertEqual(raw, slow)

    def test_dip_and_twilight(self):
        site = (8.55, 47.37, 400)
        fn = capi.swe_rise_trans_true_hor
        base = (2460482.5, 0, None, 4, capi.SE_CALC_RISE, site, 1010, 10)
        flat, raised, dip = (fn(*base, h)[2] for h in (0, 2, -100))
        self.assertLess(dip, flat)
        self.assertLess(flat, raised)
        twilight = list(base)
        twilight[4] |= capi.SE_BIT_CIVIL_TWILIGHT
        self.assertEqual(fn(*twilight, 0), fn(*twilight, 2))

    def test_circumpolar_errors_and_defaults(self):
        raw = capi.swe_rise_trans_true_hor(2460482.5, 0, None, 4, 1, (0, 80, 0), 0, 0, 0)
        self.assertEqual(raw[:3], (-2, None, 0.0))
        self.assertEqual(swisseph.rise_trans_true_hor(2460482.5, 0, 1, (0, 80, 0), flags=4),
                         (raw[0], raw[2], raw[1], raw[3]))
        self.assertEqual(legacy.rise_trans_true_hor(2460482.5, 0, 1, (0, 80, 0), flags=4),
                         (-2, (0.0,) * 10))
        raw = capi.swe_rise_trans_true_hor(2451545, 999999, None, 4, 4, (0, 0, 0), 0, 0, 0)
        self.assertEqual(raw[0], -1)
        with self.assertRaises(swisseph.SwissEphemerisError) as caught:
            swisseph.rise_trans_true_hor(2451545, 999999, 4, (0, 0, 0), flags=4)
        self.assertEqual((caught.exception.return_code, caught.exception.xx, caught.exception.serr),
                         (raw[0], (raw[2],), raw[3]))
        with self.assertRaises(legacy.Error) as caught:
            legacy.rise_trans_true_hor(2451545, 999999, 4, (0, 0, 0), flags=4)
        self.assertEqual(str(caught.exception), "swisseph.rise_trans_true_hor: " + raw[3])
        with patch.object(capi, "swe_rise_trans_true_hor", return_value=(0, None, 2.0, "")) as call:
            swisseph.rise_trans_true_hor(1, 0, 1, (0, 0, 0))
            self.assertEqual(call.call_args.args, (1.0, 0, None, capi.SEFLG_SWIEPH,
                                                  1, (0.0, 0.0, 0.0), 0.0, 0.0, 0.0))
            legacy.rise_trans_true_hor(1, 0, 1, (0, 0, 0))
            self.assertEqual(call.call_args.args[-3:], (0.0, 0.0, 0.0))
        for horizon in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                swisseph.rise_trans_true_hor(1, 0, 1, (0, 0, 0), horizon=horizon)

    def test_swe_025_horizon_above_the_path(self):
        self.addCleanup(capi.swe_close)
        # SWE-025: -2 also covers a horizon height that the body does not
        # reach. 2025-12-21, 60N: the Sun's upper culmination, 90 - lat +
        # dec, is about 6.6 deg (declination at noon, Moshier); refraction
        # adds under 0.2 deg at that height. A 10-degree horizon is out of
        # reach, a 0-degree horizon is crossed.
        jd, site = 2461030.5, (10.0, 60.0, 0.0)
        flags = capi.SEFLG_MOSEPH | capi.SEFLG_EQUATORIAL
        status, sun, diagnostic = capi.swe_calc_ut(jd + 0.5, capi.SE_SUN, flags)
        self.assertEqual((status, diagnostic), (flags, ""))
        dec = sun[1]
        self.assertLess(90 - site[1] + dec, 10 - 1, dec)
        self.assertGreater(90 - site[1] + dec, 0 + 1, dec)
        message = "rise or set not found for planet 0"
        raw = capi.swe_rise_trans_true_hor(jd, capi.SE_SUN, None,
                                           capi.SEFLG_MOSEPH,
                                           capi.SE_CALC_RISE, site, 0, 0, 10.0)
        self.assertEqual(raw, (-2, None, 0.0, message))
        self.assertEqual(swisseph.rise_trans_true_hor(
            jd, capi.SE_SUN, capi.SE_CALC_RISE, site, horizon=10.0,
            flags=capi.SEFLG_MOSEPH), (-2, 0.0, None, message))
        self.assertEqual(legacy.rise_trans_true_hor(
            jd, legacy.SUN, legacy.CALC_RISE, site, horhgt=10.0,
            flags=legacy.FLG_MOSEPH), (-2, (0.0,) * 10))
        code, name, time, text = capi.swe_rise_trans_true_hor(
            jd, capi.SE_SUN, None, capi.SEFLG_MOSEPH, capi.SE_CALC_RISE,
            site, 0, 0, 0.0)
        self.assertEqual((code, name, text), (0, None, ""))
        self.assertGreater(time, jd)
        self.assertLess(time, jd + 1)

    def test_swe_029_legacy_preserves_observer_on_altitude_error(self):
        script = '''
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd, site = 2451545.0, (8.55, 47.37, 25001)
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_ephe_path(None)
capi.swe_set_topo(-70, -30, 0)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)
try:
    legacy.rise_trans_true_hor(jd, legacy.SUN, legacy.CALC_RISE, site, flags=flags)
except legacy.Error as exc:
    check(str(exc) == "swisseph.rise_trans_true_hor: location for swe_rise_trans() "
          "must be between -500 and 25000 m above sea", exc)
else:
    raise AssertionError("expected altitude error")
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)
check((before[0], before[2]) == (flags, ""), before)
check(after == before, before, after)
'''
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_star_in_fresh_process(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris star and planetary data unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

status, _, message = capi.swe_calc(2451545, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(status & capi.SEFLG_SWIEPH and not message)
site = (8.55, 47.37, 400)
raw = capi.swe_rise_trans_true_hor(2451545, 0, "Spica", 4, 1, site, 0, 0, 2)
check(raw[0] == 0 and raw[1] == "Spica,alVir", raw)
check(swisseph.rise_trans_true_hor(2451545, "Spica", 1, site, horizon=2, flags=4) == (raw[0], raw[2], raw[1], raw[3]))
check(legacy.rise_trans_true_hor(2451545, "Spica", 1, site, horhgt=2, flags=4) == (raw[0], (raw[2],) + (0.0,) * 9))
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
