# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import subprocess
import sys
import unittest

from ephemeris_data import find_ephemeris_path

from swisseph import legacy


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


class LegacyDeltatExTests(unittest.TestCase):

    def test_keywords_and_moshier(self):
        delta_t = legacy.deltat_ex(
            tjdut=2452275.5,
            flag=legacy.FLG_MOSEPH,
        )

        self.assertIsInstance(delta_t, float)
        self.assertAlmostEqual(delta_t, 0.0007442138247935472, places=16)

    def test_accepts_historical_default_mode(self):
        self.assertAlmostEqual(
            legacy.deltat_ex(2452275.5, -1),
            0.0007442138247935472,
            places=16,
        )

    def test_passes_combined_flags_without_pythonic_validation(self):
        self.assertAlmostEqual(
            legacy.deltat_ex(
                2452275.5,
                legacy.FLG_MOSEPH | legacy.FLG_SPEED,
            ),
            0.0007442138247935472,
            places=16,
        )

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            legacy.deltat_ex("2452275.5", legacy.FLG_MOSEPH)
        with self.assertRaises(TypeError):
            legacy.deltat_ex(2452275.5, 4.0)

    def test_swieph_without_initialization_raises_historical_error(self):
        result = run_fresh(
            "import json; from swisseph import legacy; "
            "result = {}; "
            "\ntry:\n legacy.deltat_ex(2452275.5, legacy.FLG_SWIEPH)"
            "\nexcept Exception as exc:\n result = {"
            "'type': type(exc).__name__, 'message': str(exc)}"
            "\nprint(json.dumps(result))"
        )

        self.assertEqual(result["type"], "Error")
        self.assertEqual(
            result["message"],
            "swisseph.deltat_ex: Please call swe_set_ephe_path() or "
            "swe_set_jplfile() before calling swe_deltat_ex()",
        )

    def test_swieph_with_data_returns_float(self):
        ephemeris_path = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if ephemeris_path is None:
            self.skipTest("Swiss Ephemeris data files are not installed")

        script = """
import json
from swisseph import legacy

coordinates, return_flags = legacy.calc(
    2452275.5,
    legacy.MOON,
)
delta_t = legacy.deltat_ex(2452275.5, legacy.FLG_SWIEPH)
print(json.dumps({
    "return_flags": return_flags,
    "delta_t": delta_t,
}))
"""
        result = run_fresh(script, ephemeris_path)

        self.assertEqual(
            result["return_flags"],
            legacy.FLG_SWIEPH | legacy.FLG_SPEED,
        )
        self.assertAlmostEqual(
            result["delta_t"],
            0.0007442138247935472,
            places=16,
        )


if __name__ == "__main__":
    unittest.main()
