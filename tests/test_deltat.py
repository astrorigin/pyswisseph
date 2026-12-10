# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import subprocess
import sys
import unittest

from ephemeris_data import find_ephemeris_path

import swisseph


class DeltatTests(unittest.TestCase):

    def test_keywords(self):
        self.assertAlmostEqual(
            swisseph.deltat(julian_day_ut=2452275.5),
            0.0007442138247935472,
            places=16,
        )

    def test_reference_value_in_days_and_seconds(self):
        delta_t = swisseph.deltat(2452275.5)

        self.assertAlmostEqual(delta_t, 0.0007442138247935472, places=16)
        self.assertAlmostEqual(delta_t * 86400.0, 64.30007446216248, places=12)

    def test_rejects_non_finite_value(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(
                    ValueError,
                    "julian_day_ut must be finite",
                ):
                    swisseph.deltat(value)

    def test_rejects_text(self):
        with self.assertRaisesRegex(
            TypeError,
            "julian_day_ut must be a real number",
        ):
            swisseph.deltat("2452275.5")

    def test_return_type_and_tt_relation(self):
        delta_t = swisseph.deltat(2452275.5)

        self.assertIsInstance(delta_t, float)
        self.assertGreater(2452275.5 + delta_t, 2452275.5)

    def test_swiss_ephemeris_data_in_fresh_process(self):
        ephemeris_path = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if ephemeris_path is None:
            self.skipTest("Swiss Ephemeris data files are not installed")

        script = """
import json
import swisseph

return_flags, coordinates, message = swisseph.calc(
    2452275.5,
    swisseph.constants.SE_MOON,
)
print(json.dumps({
    "return_flags": return_flags,
    "message": message,
    "delta_t": swisseph.deltat(2452275.5),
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
            swisseph.constants.SEFLG_SWIEPH
            | swisseph.constants.SEFLG_SPEED,
        )
        self.assertEqual(result["message"], "")
        self.assertAlmostEqual(
            result["delta_t"],
            0.0007442138247935472,
            places=16,
        )


if __name__ == "__main__":
    unittest.main()
