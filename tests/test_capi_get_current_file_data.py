# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import unittest

from swisseph import capi

from ephemeris_data import find_ephemeris_path


class CapiGetCurrentFileDataTests(unittest.TestCase):

    def run_in_fresh_process(self, script, env=None):
        completed = subprocess.run(
            [sys.executable, "-c", script],
            capture_output=True,
            env=env,
            text=True, timeout=60,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_requires_one_positional_integer(self):
        get_file_data = capi.swe_get_current_file_data
        with self.assertRaises(TypeError):
            get_file_data()
        with self.assertRaises(TypeError):
            get_file_data(0, 1)
        with self.assertRaises(TypeError):
            get_file_data(ifno=0)
        with self.assertRaises(TypeError):
            get_file_data(1.0)
        with self.assertRaises(OverflowError):
            get_file_data(1 << 100)

    def test_empty_slots_and_out_of_range_indices(self):
        self.run_in_fresh_process("""
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

for ifno in range(-1, 6):
    result = capi.swe_get_current_file_data(ifno)
    check(result == (None, 0.0, 0.0, 0), (ifno, result))
    check(tuple(map(type, result)) == (type(None), float, float, int), result)
""")

    def test_loaded_moon_file_and_close(self):
        ephemeris_path = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if ephemeris_path is None:
            self.skipTest("Swiss Ephemeris planetary and lunar files are unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(ephemeris_path.resolve())
        self.run_in_fresh_process("""
import os
from pathlib import Path

from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd = 2451545.0
retcode, _, serr = capi.swe_calc(jd, capi.SE_MOON, capi.SEFLG_SWIEPH)
check(retcode == capi.SEFLG_SWIEPH, (retcode, serr))
check(serr == "", serr)

result = capi.swe_get_current_file_data(1)
check(isinstance(result, tuple), result)
check(tuple(map(type, result)) == (str, float, float, int), result)
path, tfstart, tfend, denum = result
check(Path(path) == Path(os.environ["SE_EPHE_PATH"]) / "semo_18.se1", path)
check(tfstart < jd < tfend, (tfstart, jd, tfend))
check(denum > 0, denum)

check(capi.swe_get_current_file_data(-1) == (None, 0.0, 0.0, 0))
check(capi.swe_get_current_file_data(5) == (None, 0.0, 0.0, 0))
capi.swe_close()
check(capi.swe_get_current_file_data(1) == (None, 0.0, 0.0, 0))
""", env=env)


if __name__ == "__main__":
    unittest.main()
