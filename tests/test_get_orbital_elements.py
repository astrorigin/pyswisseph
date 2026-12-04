# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest

import swisseph
from swisseph import capi, constants


class GetOrbitalElementsTests(unittest.TestCase):
    def test_keywords_and_capi_result(self):
        result = swisseph.get_orbital_elements(
            tjd_et=2451545.0, body=constants.SE_MARS, flags=constants.SEFLG_MOSEPH
        )
        code, elements, message = capi.swe_get_orbital_elements(
            2451545.0, constants.SE_MARS, constants.SEFLG_MOSEPH
        )
        self.assertEqual(result, (code, elements, message))
        self.assertEqual(len(elements), 50)

    def test_error_preserves_capi_outputs(self):
        code, elements, message = capi.swe_get_orbital_elements(
            2451545.0, constants.SE_SUN, constants.SEFLG_MOSEPH
        )
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.get_orbital_elements(2451545.0, constants.SE_SUN,
                                         constants.SEFLG_MOSEPH)
        self.assertEqual(raised.exception.function, "get_orbital_elements")
        self.assertEqual(raised.exception.return_code, code)
        self.assertEqual(raised.exception.xx, elements)
        self.assertEqual(raised.exception.serr, message)

    def test_bad_arguments(self):
        for value in (float("nan"), float("inf"), -float("inf"), 10 ** 1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.subTest(value=str(value)[:20]), self.assertRaises(error):
                swisseph.get_orbital_elements(value, constants.SE_MARS)
        for value in ("2451545.0", None):
            with self.subTest(value=value), self.assertRaises(TypeError):
                swisseph.get_orbital_elements(value, constants.SE_MARS)
        with self.assertRaises(TypeError):
            swisseph.get_orbital_elements(2451545.0, 1.0)
        with self.assertRaises(OverflowError):
            swisseph.get_orbital_elements(2451545.0, constants.SE_MARS, 1 << 100)

    def test_default_and_fallback_warning(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
import swisseph
from swisseph import capi
code, elements, message = swisseph.get_orbital_elements(2451545.0, capi.SE_MARS)
assert code == 0 and len(elements) == 50
assert "Moshier" in message, message
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True)
