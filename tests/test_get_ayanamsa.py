# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import subprocess
import sys
import unittest

import swisseph


class GetAyanamsaTests(unittest.TestCase):
    def test_default_value_and_keyword_in_fresh_process(self):
        script = (
            "import json, swisseph; "
            "print(json.dumps(swisseph.get_ayanamsa(tjd_et=2451545.0)))"
        )
        completed = subprocess.run(
            [sys.executable, "-c", script], check=True,
            capture_output=True, text=True, timeout=60,
        )
        value = json.loads(completed.stdout)
        self.assertIsInstance(value, float)
        self.assertGreater(value, 24.0)
        self.assertLess(value, 26.0)

    def test_rejects_nonfinite_and_overflow(self):
        for value in (float("nan"), float("inf"), float("-inf"), 2**1024):
            error = OverflowError if value == 2**1024 else ValueError
            with self.subTest(value=value), self.assertRaises(error):
                swisseph.get_ayanamsa(value)

    def test_rejects_text_and_incompatible_objects(self):
        for value in ("2451545", b"2451545", None):
            with self.subTest(value=value), self.assertRaises(TypeError):
                swisseph.get_ayanamsa(value)

    def test_accepts_integer(self):
        self.assertIsInstance(swisseph.get_ayanamsa(2451545), float)


if __name__ == "__main__":
    unittest.main()
