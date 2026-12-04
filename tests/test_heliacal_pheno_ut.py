# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import subprocess
import sys
import tempfile
import unittest

import swisseph
from swisseph import capi, constants


class HeliacalPhenoTests(unittest.TestCase):
    def test_keywords_and_capi_outputs(self):
        site = (8.55, 47.37, 400.0)
        flags = constants.SEFLG_MOSEPH | constants.SE_HELFLAG_NO_DETAILS
        result = swisseph.heliacal_pheno_ut(
            tjd_ut=2451545.0, geopos=site, objectname="venus",
            event_type=constants.SE_HELIACAL_RISING, flags=flags,
        )
        code, details, atmosphere, observer, message = capi.swe_heliacal_pheno_ut(
            2451545.0, site, (0,) * 4, (0,) * 6, "venus",
            constants.SE_HELIACAL_RISING, flags,
        )
        self.assertEqual(result, (code, details, atmosphere, observer, message))

    def test_error_preserves_modified_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            env = os.environ.copy()
            env["SE_EPHE_PATH"] = directory
            script = """
import swisseph
from swisseph import capi
site = (8.55, 47.37, 400.0)
args = (2451545.0, site, (0,) * 4, (0,) * 6, "zzunknown", 1, capi.SEFLG_MOSEPH)
code, details, atmosphere, observer, message = capi.swe_heliacal_pheno_ut(*args)
try:
    swisseph.heliacal_pheno_ut(2451545.0, site, "zzunknown", 1, flags=capi.SEFLG_MOSEPH)
except swisseph.SwissEphemerisError as error:
    assert (error.return_code, error.xx, error.atmosphere, error.observer, error.serr) == (
        code, details, atmosphere, observer, message)
    assert atmosphere[0] > 0 and observer[0] == 36
else:
    raise AssertionError("expected SwissEphemerisError")
"""
            subprocess.run([sys.executable, "-c", script], env=env, check=True)

    def test_bad_arguments(self):
        for value in (float("nan"), float("inf"), 10 ** 1000):
            error = OverflowError if value == 10**1000 else ValueError
            with self.subTest(value=str(value)[:20]), self.assertRaises(error):
                swisseph.heliacal_pheno_ut(value, (0, 0, 0), "venus", 1)
        with self.assertRaises(TypeError):
            swisseph.heliacal_pheno_ut("2451545", (0, 0, 0), "venus", 1)
        with self.assertRaises(TypeError):
            swisseph.heliacal_pheno_ut(2451545, (0, 0), "venus", 1)
        with self.assertRaises(UnicodeEncodeError):
            swisseph.heliacal_pheno_ut(2451545, (0, 0, 0), "Vénus", 1)
