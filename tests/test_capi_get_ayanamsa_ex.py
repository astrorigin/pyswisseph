# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import subprocess
import sys
import unittest

from swisseph import capi


class CapiGetAyanamsaExTests(unittest.TestCase):
    def test_nutation_and_return_types_in_fresh_process(self):
        script = """
import json
from swisseph import capi
jd = 2451545.0
flags = capi.SEFLG_MOSEPH
print(json.dumps([
    capi.swe_get_ayanamsa(jd),
    capi.swe_get_ayanamsa_ex(jd, flags),
    capi.swe_get_ayanamsa_ex(jd, flags | capi.SEFLG_NONUT),
]))
"""
        completed = subprocess.run(
            [sys.executable, "-c", script], check=True,
            capture_output=True, text=True, timeout=60,
        )
        old, with_nutation, without = json.loads(completed.stdout)
        self.assertIsInstance(with_nutation[0], int)
        self.assertIsInstance(with_nutation[1], float)
        self.assertIsInstance(with_nutation[2], str)
        self.assertGreaterEqual(with_nutation[0], 0)
        self.assertGreaterEqual(without[0], 0)
        self.assertEqual(with_nutation[2], "")
        self.assertEqual(without[2], "")
        self.assertAlmostEqual(old, without[1], places=9)
        self.assertNotAlmostEqual(with_nutation[1], without[1], places=6)

    def test_argument_errors(self):
        with self.assertRaises(TypeError):
            capi.swe_get_ayanamsa_ex(tjd_et=2451545, iflag=0)
        with self.assertRaises(TypeError):
            capi.swe_get_ayanamsa_ex(2451545)
        with self.assertRaises(TypeError):
            capi.swe_get_ayanamsa_ex("2451545", 0)
        with self.assertRaises(TypeError):
            capi.swe_get_ayanamsa_ex(2451545, 1.0)
        with self.assertRaises(OverflowError):
            capi.swe_get_ayanamsa_ex(2451545, 2**31)


if __name__ == "__main__":
    unittest.main()
