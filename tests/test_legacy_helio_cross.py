# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest

from swisseph import capi, legacy


class LegacyHelioCrossTests(unittest.TestCase):
    def test_keywords_and_directions(self):
        for backwards in (0, 1, -2):
            with self.subTest(backwards=backwards):
                code, crossing, message = capi.swe_helio_cross(
                    legacy.MARS, 90, 2451545, legacy.FLG_MOSEPH,
                    -1 if backwards else 1,
                )
                self.assertEqual(code, 0, message)
                self.assertEqual(
                    legacy.helio_cross(
                        planet=legacy.MARS, x2cross=90, tjdet=2451545,
                        flags=legacy.FLG_MOSEPH, backwards=backwards,
                    ),
                    crossing,
                )

    def test_error(self):
        code, _, message = capi.swe_helio_cross(
            legacy.SUN, 90, 2451545, legacy.FLG_MOSEPH, 1
        )
        self.assertEqual(code, -1)
        with self.assertRaises(legacy.Error) as raised:
            legacy.helio_cross(legacy.SUN, 90, 2451545, legacy.FLG_MOSEPH)
        self.assertEqual(str(raised.exception), "swisseph.helio_cross: " + message)

    def test_argument_conversion(self):
        for args in ((), (legacy.MARS, 90), (legacy.MARS, 90, 2451545, 4, 1.0)):
            with self.subTest(args=args), self.assertRaises(TypeError):
                legacy.helio_cross(*args)
        with self.assertRaises(OverflowError):
            legacy.helio_cross(legacy.MARS, 90, 2451545, backwards=1 << 100)

    def test_defaults_and_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

code, crossing, message = capi.swe_helio_cross(
    legacy.MARS, 90, 2451545, legacy.FLG_SWIEPH, 1)
check(code == 0 and "Moshier" in message, (code, message))
check(legacy.helio_cross(legacy.MARS, 90, 2451545) == crossing)
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)
