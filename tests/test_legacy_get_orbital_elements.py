# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest

from swisseph import capi, legacy


class LegacyGetOrbitalElementsTests(unittest.TestCase):
    def test_success_and_keywords(self):
        code, elements, message = capi.swe_get_orbital_elements(
            2451545.0, legacy.MARS, legacy.FLG_MOSEPH
        )
        self.assertEqual(code, 0)
        self.assertEqual(message, "")
        self.assertEqual(
            legacy.get_orbital_elements(
                tjdet=2451545.0, planet=legacy.MARS, flags=legacy.FLG_MOSEPH
            ),
            elements,
        )
        self.assertEqual(len(elements), 50)

    def test_error(self):
        code, _, message = capi.swe_get_orbital_elements(
            2451545.0, legacy.SUN, legacy.FLG_MOSEPH
        )
        self.assertEqual(code, -1)
        with self.assertRaises(legacy.Error) as raised:
            legacy.get_orbital_elements(2451545.0, legacy.SUN, legacy.FLG_MOSEPH)
        self.assertEqual(
            str(raised.exception), "swisseph.get_orbital_elements: " + message
        )

    def test_arguments(self):
        for args in ((), (2451545.0, legacy.MARS),
                     (2451545.0, legacy.MARS, 0, 0), ("x", legacy.MARS, 0),
                     (2451545.0, 1.0, 0)):
            with self.subTest(args=args), self.assertRaises(TypeError):
                legacy.get_orbital_elements(*args)
        with self.assertRaises(TypeError):
            legacy.get_orbital_elements(tjd_et=2451545.0, planet=legacy.MARS, flags=0)
        with self.assertRaises(OverflowError):
            legacy.get_orbital_elements(2451545.0, 1 << 100, 0)

    def test_fallback_warning_is_discarded(self):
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

code, elements, message = capi.swe_get_orbital_elements(
    2451545.0, legacy.MARS, legacy.FLG_SWIEPH
)
check(code == 0 and "Moshier" in message, (code, message))
check(legacy.get_orbital_elements(2451545.0, legacy.MARS, legacy.FLG_SWIEPH) == elements)
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True,
                           timeout=60)
