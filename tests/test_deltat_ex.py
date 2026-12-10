# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import pickle
import subprocess
import sys
from typing import get_type_hints
import unittest

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph.types import DeltaTResult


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


class DeltatExTests(unittest.TestCase):

    def test_keywords_and_moshier(self):
        delta_t, message = swisseph.deltat_ex(
            julian_day_ut=2452275.5,
            ephemeris_flag=swisseph.constants.SEFLG_MOSEPH,
        )

        self.assertEqual(message, "")
        self.assertAlmostEqual(delta_t, 0.0007442138247935472, places=16)

    def test_rejects_internal_default_mode(self):
        with self.assertRaisesRegex(ValueError, "ephemeris_flag must be"):
            swisseph.deltat_ex(2452275.5, -1)

    def test_rejects_invalid_ephemeris_flag(self):
        with self.assertRaisesRegex(ValueError, "ephemeris_flag must be"):
            swisseph.deltat_ex(2452275.5, 0)

    def test_rejects_non_finite_value(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(
                    ValueError,
                    "julian_day_ut must be finite",
                ):
                    swisseph.deltat_ex(
                        value,
                        swisseph.constants.SEFLG_MOSEPH,
                    )

    def test_rejects_text(self):
        with self.assertRaisesRegex(
            TypeError,
            "julian_day_ut must be a real number",
        ):
            swisseph.deltat_ex(
                "2452275.5",
                swisseph.constants.SEFLG_MOSEPH,
            )

    def test_named_result_preserves_tuple_behavior(self):
        flags = swisseph.constants.SEFLG_MOSEPH
        result = swisseph.deltat_ex(
            2452275.5,
            flags,
        )
        raw = swisseph.capi.swe_deltat_ex(2452275.5, flags)

        self.assertIs(type(result), DeltaTResult)
        self.assertIsInstance(result, tuple)
        days, message = result
        self.assertIsInstance(result.duration_days, float)
        self.assertIsInstance(result.message, str)
        self.assertEqual(result.duration_days, days)
        self.assertEqual(result.message, message)
        self.assertEqual((result[0], result[1]), raw)
        self.assertEqual(result, raw)
        self.assertEqual(hash(result), hash(raw))
        self.assertIs(get_type_hints(swisseph.deltat_ex)["return"], DeltaTResult)

    def test_pickle_round_trip(self):
        result = DeltaTResult(0.0007442138247935472, "Example diagnostic")
        restored = pickle.loads(pickle.dumps(result))
        self.assertIs(type(restored), DeltaTResult)
        self.assertEqual(restored, result)

    def test_swieph_without_initialization_preserves_message(self):
        result = run_fresh(
            "import json, swisseph; "
            "result = swisseph.deltat_ex("
            "2452275.5, swisseph.constants.SEFLG_SWIEPH); "
            "print(json.dumps({'days': result.duration_days, 'message': result.message}))"
        )

        self.assertAlmostEqual(result["days"], 0.0007442138247935472, places=16)
        self.assertEqual(
            result["message"],
            "Please call swe_set_ephe_path() or swe_set_jplfile() "
            "before calling swe_deltat_ex()",
        )

    def test_swieph_with_data_has_no_message(self):
        ephemeris_path = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if ephemeris_path is None:
            self.skipTest("Swiss Ephemeris data files are not installed")

        script = """
import json
import swisseph

return_flags, coordinates, calc_message = swisseph.calc(
    2452275.5,
    swisseph.constants.SE_MOON,
)
delta_t, deltat_message = swisseph.deltat_ex(
    2452275.5,
    swisseph.constants.SEFLG_SWIEPH,
)
print(json.dumps({
    "return_flags": return_flags,
    "calc_message": calc_message,
    "delta_t": delta_t,
    "deltat_message": deltat_message,
}))
"""
        result = run_fresh(script, ephemeris_path)

        self.assertEqual(
            result["return_flags"],
            swisseph.constants.SEFLG_SWIEPH
            | swisseph.constants.SEFLG_SPEED,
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
