# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import unittest

from swisseph import legacy


class LegacyCloseTests(unittest.TestCase):

    def test_rejects_arguments(self):
        with self.assertRaises(TypeError):
            legacy.close(None)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            legacy.close(value=None)

    def test_returns_none_and_can_be_repeated(self):
        script = """
from swisseph import legacy

legacy.calc(
    2452275.5,
    legacy.SUN,
    legacy.FLG_MOSEPH | legacy.FLG_SPEED,
)
assert legacy.close() is None
assert legacy.close() is None
"""
        completed = subprocess.run(
            [sys.executable, "-c", script],
            check=False,
            capture_output=True,
            env=os.environ.copy(),
            text=True,
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)


if __name__ == "__main__":
    unittest.main()
