# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import unittest

from swisseph import capi


class CapiCloseTests(unittest.TestCase):

    def test_rejects_arguments(self):
        with self.assertRaises(TypeError):
            capi.swe_close(None)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_close(value=None)

    def test_returns_none_and_can_be_repeated(self):
        script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

capi.swe_calc(
    2452275.5,
    capi.SE_SUN,
    capi.SEFLG_MOSEPH | capi.SEFLG_SPEED,
)
check(capi.swe_close() is None)
check(capi.swe_close() is None)
"""
        completed = subprocess.run(
            [sys.executable, "-c", script],
            check=False,
            capture_output=True,
            env=os.environ.copy(),
            text=True, timeout=60,
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)


if __name__ == "__main__":
    unittest.main()
