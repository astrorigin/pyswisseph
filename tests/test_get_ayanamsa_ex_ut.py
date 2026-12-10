# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import subprocess
import sys
import unittest
from unittest import mock

import swisseph
from swisseph import capi, legacy


class GetAyanamsaExUtTests(unittest.TestCase):
    def test_ut_tt_and_nutation_in_fresh_process(self):
        script = '''
import json
from swisseph import capi
jd = 2451545.0
delta, message = capi.swe_deltat_ex(jd, capi.SEFLG_MOSEPH)
values = []
for flags in (capi.SEFLG_MOSEPH, capi.SEFLG_MOSEPH | capi.SEFLG_NONUT):
    values.append([capi.swe_get_ayanamsa_ex_ut(jd, flags),
                   capi.swe_get_ayanamsa_ex(jd + delta, flags)])
print(json.dumps([message, values]))
'''
        completed = subprocess.run([sys.executable, "-c", script], check=True,
                                   capture_output=True, text=True, timeout=60)
        message, values = json.loads(completed.stdout)
        self.assertEqual(message, "")
        for ut, tt in values:
            self.assertGreaterEqual(ut[0], 0)
            self.assertEqual(ut[0], tt[0])
            self.assertAlmostEqual(ut[1], tt[1], places=10)
            self.assertEqual(ut[2], "")
        self.assertNotAlmostEqual(values[0][0][1], values[1][0][1], places=6)

    def test_public_keyword_interfaces(self):
        flags = capi.SEFLG_MOSEPH | capi.SEFLG_NONUT
        code, angle, message = swisseph.get_ayanamsa_ex_ut(tjd_ut=2451545.0, flags=flags)
        legacy_code, legacy_angle = legacy.get_ayanamsa_ex_ut(tjdut=2451545.0, flags=flags)
        self.assertEqual((code, angle), (legacy_code, legacy_angle))
        self.assertEqual(message, "")

    def test_warning_and_fatal_outputs(self):
        with mock.patch.object(capi, "swe_get_ayanamsa_ex_ut", return_value=(4, 25.0, "warning")):
            self.assertEqual(swisseph.get_ayanamsa_ex_ut(2451545, 4), (4, 25.0, "warning"))
            self.assertEqual(legacy.get_ayanamsa_ex_ut(2451545, 4), (4, 25.0))
        with mock.patch.object(capi, "swe_get_ayanamsa_ex_ut", return_value=(-65, 1.25, "error")):
            with self.assertRaises(swisseph.SwissEphemerisError) as raised:
                swisseph.get_ayanamsa_ex_ut(2451545, 4)
            error = raised.exception
            self.assertEqual((error.function, error.return_code, error.xx, error.serr),
                             ("get_ayanamsa_ex_ut", -65, (1.25,), "error"))
            with self.assertRaisesRegex(legacy.Error, "swisseph.get_ayanamsa_ex_ut: error"):
                legacy.get_ayanamsa_ex_ut(2451545, 4)

    def test_argument_validation(self):
        for value in (float("nan"), float("inf"), float("-inf"), 2**1024):
            error = OverflowError if value == 2**1024 else ValueError
            with self.subTest(value=value), self.assertRaises(error):
                swisseph.get_ayanamsa_ex_ut(value, 0)
        for function in (capi.swe_get_ayanamsa_ex_ut, swisseph.get_ayanamsa_ex_ut,
                         legacy.get_ayanamsa_ex_ut):
            with self.subTest(function=function), self.assertRaises(TypeError):
                function("2451545", 0)
            with self.subTest(function=function), self.assertRaises(OverflowError):
                function(2451545, 2**31)
        with self.assertRaises(TypeError):
            capi.swe_get_ayanamsa_ex_ut(tjd_ut=2451545, iflag=0)
        with self.assertRaises(TypeError):
            legacy.get_ayanamsa_ex_ut(tjd_ut=2451545, flags=0)


if __name__ == "__main__":
    unittest.main()
