# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import subprocess
import sys
import unittest

from swisseph import capi
from ephemeris_data import find_ephemeris_path


class CapiDeltatTests(unittest.TestCase):

    def test_accepts_integer_input(self):
        self.assertIsInstance(capi.swe_deltat(2452275), float)

    def test_fresh_process_reference_value(self):
        script = (
            "import json; from swisseph import capi; "
            "print(json.dumps(capi.swe_deltat(2452275.5)))"
        )
        completed = subprocess.run(
            [sys.executable, "-c", script],
            check=True,
            capture_output=True,
            env=os.environ.copy(),
            text=True, timeout=60,
        )
        delta_t = json.loads(completed.stdout)

        self.assertIsInstance(delta_t, float)
        self.assertAlmostEqual(delta_t, 0.0007442138247935472, places=16)
        self.assertAlmostEqual(delta_t * 86400.0, 64.30007446216248, places=12)
        self.assertGreater(delta_t * 86400.0, 60.0)
        self.assertLess(delta_t * 86400.0, 70.0)

    def test_rejects_integer_too_large_for_double(self):
        with self.assertRaises(OverflowError):
            capi.swe_deltat(2**1024)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_deltat(tjd=2452275.5)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_deltat("2452275.5")

    def test_return_type_and_units(self):
        delta_t = capi.swe_deltat(2452275.5)

        self.assertIsInstance(delta_t, float)
        self.assertGreater(delta_t, 0.0)
        self.assertGreater(2452275.5 + delta_t, 2452275.5)

    def test_swiss_ephemeris_data_in_fresh_process(self):
        ephemeris_path = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if ephemeris_path is None:
            self.skipTest("Swiss Ephemeris data files are not installed")

        script = """
import json
from swisseph import capi

flags = capi.SEFLG_SWIEPH | capi.SEFLG_SPEED
return_code, coordinates, message = capi.swe_calc(
    2452275.5,
    capi.SE_MOON,
    flags,
)
print(json.dumps({
    "return_code": return_code,
    "message": message,
    "delta_t": capi.swe_deltat(2452275.5),
}))
"""
        environment = os.environ.copy()
        environment["SE_EPHE_PATH"] = str(ephemeris_path)
        completed = subprocess.run(
            [sys.executable, "-c", script],
            check=True,
            capture_output=True,
            env=environment,
            text=True, timeout=60,
        )
        result = json.loads(completed.stdout)

        self.assertEqual(
            result["return_code"],
            capi.SEFLG_SWIEPH | capi.SEFLG_SPEED,
        )
        self.assertEqual(result["message"], "")
        self.assertGreater(result["delta_t"] * 86400.0, 60.0)
        self.assertLess(result["delta_t"] * 86400.0, 70.0)


if __name__ == "__main__":
    unittest.main()
