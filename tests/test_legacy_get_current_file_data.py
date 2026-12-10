# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import unittest

from swisseph import legacy

from ephemeris_data import find_ephemeris_path


class LegacyGetCurrentFileDataTests(unittest.TestCase):
    def test_arguments(self):
        for args in ((), (1, 2), (1.0,)):
            with self.subTest(args=args), self.assertRaises(TypeError):
                legacy.get_current_file_data(*args)
        with self.assertRaises(TypeError):
            legacy.get_current_file_data(ifno=1)
        with self.assertRaises(OverflowError):
            legacy.get_current_file_data(1 << 100)

    def test_empty_and_out_of_range(self):
        script = """
from swisseph import legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

for fno in range(-1, 6):
    result = legacy.get_current_file_data(fno=fno)
    check(result == ("", 0.0, 0.0, 0), result)
    check(tuple(map(type, result)) == (str, float, float, int), result)
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_loaded_file(self):
        path = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris planetary and lunar files are unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path.resolve())
        script = """
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

retcode, _, serr = capi.swe_calc(2451545.0, capi.SE_MOON, capi.SEFLG_SWIEPH)
check(retcode == capi.SEFLG_SWIEPH and serr == "", (retcode, serr))
result = legacy.get_current_file_data(fno=1)
check(result == capi.swe_get_current_file_data(1), result)
check(result[0].endswith("semo_18.se1"), result)
check(result[1] < 2451545.0 < result[2] and result[3] > 0, result)
legacy.close()
check(legacy.get_current_file_data(1) == ("", 0.0, 0.0, 0))
"""
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
