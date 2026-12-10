# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import subprocess
import sys
import unittest

from ephemeris_data import find_ephemeris_path

from swisseph import legacy


class LegacyDeltatTests(unittest.TestCase):

    def test_historical_reference_value(self):
        delta_t = legacy.deltat(2452275.5)

        self.assertAlmostEqual(delta_t, 0.0007442138247935472, places=16)
        self.assertAlmostEqual(delta_t * 86400.0, 64.30007446216248, places=12)

    def test_keywords(self):
        self.assertAlmostEqual(
            legacy.deltat(tjdut=2452275.5),
            0.0007442138247935472,
            places=16,
        )

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            legacy.deltat("2452275.5")

    def test_return_type(self):
        self.assertIsInstance(legacy.deltat(2452275.5), float)

    def test_swiss_ephemeris_data_in_fresh_process(self):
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
print(json.dumps({
    "return_flags": return_flags,
    "delta_t": legacy.deltat(2452275.5),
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
