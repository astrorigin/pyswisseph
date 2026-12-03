# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import unittest

import swisseph

from ephemeris_data import find_ephemeris_path


class GetCurrentFileDataTests(unittest.TestCase):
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
assert swisseph.get_current_file_data(ifno=1) == (None, 0.0, 0.0, 0)
"""
        subprocess.run([sys.executable, "-c", script], check=True)

    def test_loaded_file_matches_capi(self):
        path = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris planetary and lunar files are unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path.resolve())
        script = """
import swisseph
from swisseph import capi

retcode, _, serr = capi.swe_calc(2451545.0, capi.SE_MOON, capi.SEFLG_SWIEPH)
assert retcode == capi.SEFLG_SWIEPH and serr == "", (retcode, serr)
result = swisseph.get_current_file_data(ifno=1)
assert result == capi.swe_get_current_file_data(1)
assert result[0].endswith("semo_18.se1")
assert result[1] < 2451545.0 < result[2] and result[3] > 0
swisseph.close()
assert swisseph.get_current_file_data(1) == (None, 0.0, 0.0, 0)
"""
        subprocess.run([sys.executable, "-c", script], env=env, check=True)
