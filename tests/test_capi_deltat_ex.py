# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import subprocess
import sys
import unittest

from ephemeris_data import find_ephemeris_path

from swisseph import capi


def run_fresh(script, ephemeris_path=None):
    environment = os.environ.copy()
    if ephemeris_path is None:
        environment.pop("SE_EPHE_PATH", None)
    else:
        environment["SE_EPHE_PATH"] = str(ephemeris_path)
    completed = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        env=environment,
        text=True, timeout=60,
    )
    return json.loads(completed.stdout)


class CapiDeltatExTests(unittest.TestCase):

    def test_default_tidal_acceleration_mode(self):
        result = run_fresh(
            "import json; from swisseph import capi; "
            "print(json.dumps(capi.swe_deltat_ex(2452275.5, -1)))"
        )

        self.assertEqual(result[1], "")
        self.assertAlmostEqual(result[0], 0.0007442138247935472, places=16)

    def test_moshier_mode(self):
        result = run_fresh(
            "import json; from swisseph import capi; "
            "print(json.dumps(capi.swe_deltat_ex("
            "2452275.5, capi.SEFLG_MOSEPH)))"
        )

        self.assertEqual(result[1], "")
        self.assertAlmostEqual(result[0], 0.0007442138247935472, places=16)

    def test_rejects_integer_too_large_for_double(self):
        with self.assertRaises(OverflowError):
            capi.swe_deltat_ex(2**1024, capi.SEFLG_SWIEPH)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_deltat_ex(tjd=2452275.5, iflag=capi.SEFLG_SWIEPH)

    def test_rejects_out_of_range_flag(self):
        with self.assertRaises(OverflowError):
            capi.swe_deltat_ex(2452275.5, 2**31)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_deltat_ex("2452275.5", capi.SEFLG_SWIEPH)

    def test_return_types(self):
        delta_t, message = capi.swe_deltat_ex(2452275.5, -1)

        self.assertIsInstance(delta_t, float)
        self.assertIsInstance(message, str)

    def test_swieph_without_initialization_preserves_message(self):
        result = run_fresh(
            "import json; from swisseph import capi; "
            "print(json.dumps(capi.swe_deltat_ex("
            "2452275.5, capi.SEFLG_SWIEPH)))"
        )

        self.assertAlmostEqual(result[0], 0.0007442138247935472, places=16)
        self.assertEqual(
            result[1],
            "Please call swe_set_ephe_path() or swe_set_jplfile() "
            "before calling swe_deltat_ex()",
        )

    def test_swieph_with_data_has_no_message(self):
        ephemeris_path = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if ephemeris_path is None:
            self.skipTest("Swiss Ephemeris data files are not installed")

        script = """
import json
from swisseph import capi

flags = capi.SEFLG_SWIEPH | capi.SEFLG_SPEED
return_code, coordinates, calc_message = capi.swe_calc(
    2452275.5,
    capi.SE_MOON,
    flags,
)
delta_t, deltat_message = capi.swe_deltat_ex(
    2452275.5,
    capi.SEFLG_SWIEPH,
)
print(json.dumps({
    "return_code": return_code,
    "calc_message": calc_message,
    "delta_t": delta_t,
    "deltat_message": deltat_message,
}))
"""
        result = run_fresh(script, ephemeris_path)

        self.assertEqual(
            result["return_code"],
            capi.SEFLG_SWIEPH | capi.SEFLG_SPEED,
        )
        self.assertEqual(result["calc_message"], "")
        self.assertEqual(result["deltat_message"], "")
        self.assertAlmostEqual(
            result["delta_t"],
            0.0007442138247935472,
            places=16,
        )


if __name__ == "__main__":
    unittest.main()
