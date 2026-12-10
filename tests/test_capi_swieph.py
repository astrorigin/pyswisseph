# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

from ephemeris_data import find_ephemeris_path

from swisseph import capi


class CapiSwiephIntegrationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.ephemeris_path = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if cls.ephemeris_path is None:
            raise unittest.SkipTest("Swiss Ephemeris data files are not installed")

    def test_calc_functions_use_swiss_ephemeris_files(self):
        script = """
import json
import sys
import swisseph
from swisseph import capi
from swisseph import legacy

capi.swe_set_ephe_path(sys.argv[1])
flags = capi.SEFLG_SWIEPH | capi.SEFLG_SPEED
results = {
    "calc": capi.swe_calc(2452275.5, capi.SE_SUN, flags),
    "calc_pctr": capi.swe_calc_pctr(
        2452275.5,
        capi.SE_MOON,
        capi.SE_MERCURY,
        flags,
    ),
    "python_calc_pctr": swisseph.calc_pctr(
        2452275.5,
        capi.SE_MOON,
        capi.SE_MERCURY,
        flags,
    ),
    "legacy_calc_pctr": legacy.calc_pctr(
        2452275.5,
        legacy.MOON,
        legacy.MERCURY,
        legacy.FLG_SWIEPH | legacy.FLG_SPEED,
    ),
    "calc_ut": capi.swe_calc_ut(
        2452275.499255786,
        capi.SE_SUN,
        flags,
    ),
    "planetary_file": capi.swe_get_current_file_data(0),
}
print(json.dumps(results))
"""
        environment = os.environ.copy()
        environment.pop("SE_EPHE_PATH", None)
        completed = subprocess.run(
            [sys.executable, "-c", script, str(self.ephemeris_path)],
            check=True,
            capture_output=True,
            env=environment,
            text=True, timeout=60,
        )
        results = json.loads(completed.stdout)
        filename, _, _, _ = results["planetary_file"]
        self.assertIsNotNone(filename)
        self.assertEqual(Path(filename).resolve(), self.ephemeris_path / "sepl_18.se1")
        expected_flags = capi.SEFLG_SWIEPH | capi.SEFLG_SPEED

        for name in ("calc", "calc_pctr", "calc_ut"):
            return_code, xx, serr = results[name]
            self.assertEqual(return_code, expected_flags)
            self.assertEqual(len(xx), 6)
            self.assertEqual(serr, "")

        # DE431 and DE441 differ slightly at the same epoch. Keep a
        # numerical check in each unit without pinning to one file release.
        tolerances = (1e-5, 1e-5, 1e-7, 1e-5, 1e-5, 1e-7)
        expected_sun = (
            280.38296810621137,
            0.0001496807056552454,
            0.9832978391484491,
            1.0188772348975301,
            1.7232637573749195e-05,
            -1.0220875853441474e-05,
        )
        for name in ("calc", "calc_ut"):
            for actual, expected, delta in zip(
                results[name][1], expected_sun, tolerances
            ):
                self.assertAlmostEqual(actual, expected, delta=delta)

        expected_pctr = (
            115.5945576959893,
            2.0541309173647004,
            1.2326810399357166,
            1.5728585729521045,
            -0.05039719564878364,
            -0.01808367783365082,
        )
        native_coordinates = results["calc_pctr"][1]
        for actual, expected, delta in zip(
            native_coordinates, expected_pctr, tolerances
        ):
            self.assertAlmostEqual(actual, expected, delta=delta)

        return_flags, coordinates, message = results["python_calc_pctr"]
        self.assertEqual(return_flags, expected_flags)
        self.assertEqual(message, "")
        self.assertEqual(coordinates, native_coordinates)

        coordinates, return_flags = results["legacy_calc_pctr"]
        self.assertEqual(return_flags, expected_flags)
        self.assertEqual(coordinates, native_coordinates)

    def test_de441_planetary_lunar_and_asteroid_files(self):
        filenames = ("sepl_18.se1", "semo_18.se1", "seas_18.se1")
        path = find_ephemeris_path(*filenames)
        if path is None:
            self.skipTest("Swiss Ephemeris planetary, lunar or asteroid files unavailable")

        script = """
import json
from swisseph import capi

capi.swe_set_ephe_path(None)
results = []
for slot, body in enumerate((capi.SE_SUN, capi.SE_MOON, capi.SE_CERES)):
    flags, _, message = capi.swe_calc_ut(2451545.0, body, capi.SEFLG_SWIEPH)
    filename, _, _, de_number = capi.swe_get_current_file_data(slot)
    results.append((flags, message, filename, de_number))
    if slot == 0 and de_number != 441:
        break
print(json.dumps(results))
"""
        env = dict(os.environ, SE_EPHE_PATH=str(path))
        results = json.loads(subprocess.check_output(
            [sys.executable, "-c", script], env=env, text=True
        ))
        if len(results) == 1:
            flags, message, filename, de_number = results[0]
            self.assertEqual((flags, message), (capi.SEFLG_SWIEPH, ""))
            self.assertEqual(Path(filename).resolve(), (path / filenames[0]).resolve())
            self.skipTest(f"configured planetary file uses DE{de_number}, not DE441")
        for (flags, message, filename, de_number), expected in zip(results, filenames):
            with self.subTest(file=expected):
                self.assertEqual(flags, capi.SEFLG_SWIEPH)
                self.assertEqual(message, "")
                self.assertEqual(Path(filename).resolve(), (path / expected).resolve())
                self.assertEqual(de_number, 441)


if __name__ == "__main__":
    unittest.main()
