# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import subprocess
import sys
import unittest

from swisseph import capi


class CapiGetAyanamsaTests(unittest.TestCase):
    def test_default_fagan_bradley_in_fresh_process(self):
        script = (
            "import json; from swisseph import capi; "
            "print(json.dumps(capi.swe_get_ayanamsa(2451545.0)))"
        )
        completed = subprocess.run(
            [sys.executable, "-c", script], check=True,
            capture_output=True, text=True, timeout=60,
        )
        value = json.loads(completed.stdout)
        self.assertIsInstance(value, float)
        self.assertGreater(value, 24.0)
        self.assertLess(value, 26.0)

    def test_accepts_integer(self):
        self.assertIsInstance(capi.swe_get_ayanamsa(2451545), float)

    def test_argument_errors(self):
        with self.assertRaises(TypeError):
            capi.swe_get_ayanamsa(tjd_et=2451545.0)
        with self.assertRaises(TypeError):
            capi.swe_get_ayanamsa("2451545")
        with self.assertRaises(TypeError):
            capi.swe_get_ayanamsa()
        with self.assertRaises(OverflowError):
            capi.swe_get_ayanamsa(2**1024)


if __name__ == "__main__":
    unittest.main()
