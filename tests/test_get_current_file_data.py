# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import unittest
from typing import get_type_hints

import swisseph
from swisseph.types import EphemerisFileData

from ephemeris_data import find_ephemeris_path


class GetCurrentFileDataTests(unittest.TestCase):
    def test_named_result(self):
        self.assertIs(get_type_hints(swisseph.get_current_file_data)["return"],
                      EphemerisFileData)
        result = swisseph.get_current_file_data(4)
        self.assertIs(type(result), EphemerisFileData)
        path, start, end, denum = result
        self.assertEqual((result.path, result.start_julian_day, result.end_julian_day, result.jpl_de_number),
                         (path, start, end, denum))
        self.assertEqual(result[1], start)
        self.assertEqual(hash(result), hash(tuple(result)))
        restored = pickle.loads(pickle.dumps(result))
        self.assertIs(type(restored), EphemerisFileData)
        self.assertEqual(restored, result)

    def test_argument_validation(self):
        for value in (-1, 5, 1 << 100):
            with self.subTest(value=value), self.assertRaises(ValueError):
                swisseph.get_current_file_data(value)
        with self.assertRaises(TypeError):
            swisseph.get_current_file_data(1.0)
        with self.assertRaises(TypeError):
            swisseph.get_current_file_data()

    def test_empty_slot_in_fresh_process(self):
        script = """
import swisseph
from swisseph.types import EphemerisFileData

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

result = swisseph.get_current_file_data(ifno=1)
check(isinstance(result, EphemerisFileData))
check((result.path, result.start_julian_day, result.end_julian_day, result.jpl_de_number) == (None, 0.0, 0.0, 0))
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_loaded_file_matches_capi(self):
        path = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris planetary and lunar files are unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path.resolve())
        script = """
import swisseph
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

retcode, _, serr = capi.swe_calc(2451545.0, capi.SE_MOON, capi.SEFLG_SWIEPH)
check(retcode == capi.SEFLG_SWIEPH and serr == "", (retcode, serr))
result = swisseph.get_current_file_data(ifno=1)
check(result == capi.swe_get_current_file_data(1))
check(result[0].endswith("semo_18.se1"))
check(result[1] < 2451545.0 < result[2] and result[3] > 0)
check(result.path.endswith("semo_18.se1"))
check(result.start_julian_day < 2451545.0 < result.end_julian_day and result.jpl_de_number > 0)
swisseph.close()
cleared = swisseph.get_current_file_data(1)
check(cleared == (None, 0.0, 0.0, 0) and cleared.path is None)
"""
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
