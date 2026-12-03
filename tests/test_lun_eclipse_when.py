# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, legacy


class LunEclipseWhenTests(unittest.TestCase):
    def test_known_eclipse_and_phases(self):
        start = capi.swe_julday(2022, 11, 1, 0, capi.SE_GREG_CAL)
        code, times, message = capi.swe_lun_eclipse_when(start, capi.SEFLG_MOSEPH, 0, 0)
        self.assertEqual(code, capi.SE_ECL_TOTAL, message)
        self.assertEqual(len(times), 10)
        self.assertTrue(all(type(value) is float for value in times))
        self.assertAlmostEqual(times[0], 2459891.959, delta=0.01)
        self.assertTrue(times[6] < times[2] < times[4] < times[0]
                        < times[5] < times[3] < times[7])
        self.assertEqual((times[1], times[8], times[9]), (0.0, 0.0, 0.0))
        self.assertEqual(
            swisseph.lun_eclipse_when(tjd_start=start, flags=capi.SEFLG_MOSEPH),
            (code, times, message),
        )
        self.assertEqual(
            legacy.lun_eclipse_when(tjdut=start, flags=legacy.FLG_MOSEPH),
            (code, times),
        )

    def test_direction_and_filters(self):
        start = 2459892.5
        for backwards in (False, True):
            for eclipse_type in (capi.SE_ECL_TOTAL, capi.SE_ECL_PARTIAL,
                                 capi.SE_ECL_PENUMBRAL):
                with self.subTest(backwards=backwards, eclipse_type=eclipse_type):
                    code, times, message = swisseph.lun_eclipse_when(
                        start, flags=capi.SEFLG_MOSEPH,
                        eclipse_type=eclipse_type, backwards=backwards,
                    )
                    self.assertTrue(code & eclipse_type, (code, message))
                    self.assertEqual(times[0] < start, backwards)
                    self.assertEqual(
                        legacy.lun_eclipse_when(start, legacy.FLG_MOSEPH,
                                                eclipse_type, int(backwards)),
                        (code, times),
                    )

    def test_annular_error(self):
        code, times, message = capi.swe_lun_eclipse_when(
            2451545, capi.SEFLG_MOSEPH, capi.SE_ECL_ANNULAR, 0
        )
        self.assertEqual(code, -1)
        self.assertEqual(times, (0.0,) * 10)
        self.assertIn("annular lunar eclipses", message)
        with self.assertRaises(legacy.Error) as raised:
            legacy.lun_eclipse_when(2451545, legacy.FLG_MOSEPH, legacy.ECL_ANNULAR)
        self.assertEqual(str(raised.exception), "swisseph.lun_eclipse_when: " + message)
        with self.assertRaises(ValueError):
            swisseph.lun_eclipse_when(2451545, eclipse_type=capi.SE_ECL_ANNULAR)
        with patch.object(capi, "swe_lun_eclipse_when",
                          return_value=(-1, (42.0,) * 10, "failure")):
            with self.assertRaises(swisseph.SwissEphemerisError) as raised:
                swisseph.lun_eclipse_when(2451545)
        error = raised.exception
        self.assertEqual((error.return_code, error.xx, error.serr),
                         (-1, (42.0,) * 10, "failure"))

    def test_input_validation(self):
        with self.assertRaises(TypeError):
            capi.swe_lun_eclipse_when(tjd_start=2451545, ifl=4, ifltype=0, backward=0)
        with self.assertRaises(OverflowError):
            capi.swe_lun_eclipse_when(2451545, 4, 1 << 100, 0)
        for value in (float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                swisseph.lun_eclipse_when(value)
        for mask in (-1, capi.SE_ECL_CENTRAL):
            with self.subTest(mask=mask), self.assertRaises(ValueError):
                swisseph.lun_eclipse_when(2451545, eclipse_type=mask)
        with self.assertRaises(TypeError):
            swisseph.lun_eclipse_when(2451545, backwards=1)
        with self.assertRaises(TypeError):
            legacy.lun_eclipse_when(2451545, backwards=1.0)

    def test_fallback_warning(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
from swisseph import capi
code, times, message = capi.swe_lun_eclipse_when(2459800, capi.SEFLG_SWIEPH, 0, 0)
assert code > 0 and len(times) == 10, (code, message)
assert "Moshier" in message, message
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True)
