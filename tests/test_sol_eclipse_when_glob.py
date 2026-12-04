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


class SolEclipseWhenGlobTests(unittest.TestCase):
    def test_known_eclipse_and_layers(self):
        code, times, message = capi.swe_sol_eclipse_when_glob(2460400, capi.SEFLG_MOSEPH, 0, 0)
        self.assertTrue(code & capi.SE_ECL_TOTAL, message)
        self.assertTrue(code & capi.SE_ECL_CENTRAL)
        self.assertEqual(len(times), 10)
        self.assertTrue(all(isinstance(x, float) for x in times))
        self.assertAlmostEqual(times[0], 2460409.262, delta=0.01)
        self.assertLess(times[2], times[4])
        self.assertLess(times[4], times[0])
        self.assertLess(times[0], times[5])
        self.assertLess(times[5], times[3])
        self.assertEqual(times[8:], (0.0, 0.0))
        self.assertEqual(swisseph.sol_eclipse_when_glob(tjd_start=2460400, flags=capi.SEFLG_MOSEPH),
                         (code, times, message))
        self.assertEqual(legacy.sol_eclipse_when_glob(tjdut=2460400, flags=legacy.FLG_MOSEPH),
                         (code, times))

    def test_direction_and_types(self):
        start = 2460409.5
        for backwards in (False, True):
            for kind in (capi.SE_ECL_TOTAL, capi.SE_ECL_ANNULAR, capi.SE_ECL_PARTIAL):
                with self.subTest(backwards=backwards, kind=kind):
                    code, times, message = swisseph.sol_eclipse_when_glob(
                        start, flags=capi.SEFLG_MOSEPH, eclipse_type=kind, backwards=backwards
                    )
                    self.assertTrue(code & kind, (code, message))
                    self.assertEqual(times[0] < start, backwards)
                    self.assertEqual(legacy.sol_eclipse_when_glob(start, legacy.FLG_MOSEPH,
                                                                  kind, int(backwards)),
                                     (code, times))

    def test_combined_eclipse_types_without_centrality(self):
        mask = capi.SE_ECL_TOTAL | capi.SE_ECL_PARTIAL
        flags = capi.SEFLG_MOSEPH
        start = 2460400
        expected = capi.swe_sol_eclipse_when_glob(
            start, flags, mask | capi.SE_ECL_CENTRAL | capi.SE_ECL_NONCENTRAL, 0
        )
        self.assertGreater(expected[0], 0, expected[2])
        self.assertEqual(swisseph.sol_eclipse_when_glob(start, flags=flags, eclipse_type=mask),
                         expected)

    def test_errors_and_validation(self):
        for mask in (capi.SE_ECL_CENTRAL | capi.SE_ECL_PARTIAL,
                     capi.SE_ECL_NONCENTRAL | capi.SE_ECL_ANNULAR_TOTAL):
            code, times, message = capi.swe_sol_eclipse_when_glob(2451545, 4, mask, 0)
            self.assertEqual((code, times), (-1, (0.0,) * 10))
            self.assertTrue(message)
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.sol_eclipse_when_glob(2451545, flags=4, eclipse_type=mask)
            self.assertEqual((caught.exception.return_code, caught.exception.xx, caught.exception.serr),
                             (code, times, message))
            with self.assertRaises(legacy.Error) as caught:
                legacy.sol_eclipse_when_glob(2451545, 4, mask)
            self.assertEqual(str(caught.exception), "swisseph.sol_eclipse_when_glob: " + message)
        with patch.object(capi, "swe_sol_eclipse_when_glob", return_value=(-1, (42.0,) * 10, "failure")):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.sol_eclipse_when_glob(2451545)
        self.assertEqual((caught.exception.xx, caught.exception.serr), ((42.0,) * 10, "failure"))
        for value in (float("nan"), float("inf"), 1e200, 10**1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.assertRaises(error):
                swisseph.sol_eclipse_when_glob(value)
        for mask in (-1, capi.SE_ECL_CENTRAL, 1 << 20):
            with self.assertRaises(ValueError):
                swisseph.sol_eclipse_when_glob(2451545, eclipse_type=mask)
        with self.assertRaises(TypeError):
            swisseph.sol_eclipse_when_glob(2451545, backwards=1)
        with self.assertRaises(TypeError):
            legacy.sol_eclipse_when_glob(2451545, backwards=1.0)
        with self.assertRaises(TypeError):
            capi.swe_sol_eclipse_when_glob(tjd_start=2451545, ifl=4, ifltype=0, backward=0)

    def test_topocentric_state_in_fresh_process(self):
        script = '''
from swisseph import capi
jd, flags = 2451545.0, capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(-70, -30, 0)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
code, _, message = capi.swe_sol_eclipse_when_glob(2460400, capi.SEFLG_MOSEPH, 0, 0)
assert code > 0, message
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
assert before != after
'''
        subprocess.run([sys.executable, "-c", script], check=True)

    def test_swiss_ephemeris_optional(self):
        data = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if data is None:
            self.skipTest("Swiss Ephemeris planetary and Moon data unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(data)
        script = '''
from swisseph import capi
status, _, message = capi.swe_calc(2460400, capi.SE_MOON, capi.SEFLG_SWIEPH)
assert status & capi.SEFLG_SWIEPH and not message
code, times, message = capi.swe_sol_eclipse_when_glob(2460400, capi.SEFLG_SWIEPH, 0, 0)
assert code & capi.SE_ECL_TOTAL and abs(times[0] - 2460409.262) < 0.01 and not message
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True)
