# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import pickle
import subprocess
import sys
import unittest
from typing import get_type_hints
from unittest.mock import patch

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi
from swisseph.types import FixedStarMagnitudeResult


class FixedStarMagnitudeResultTests(unittest.TestCase):
    def test_named_results_and_errors(self):
        for name in ("fixstar_mag", "fixstar2_mag"):
            fn = getattr(swisseph, name)
            with self.subTest(function=name):
                self.assertIs(get_type_hints(fn)["return"], FixedStarMagnitudeResult)
                with patch.object(capi, "swe_" + name,
                                  return_value=(0, "Aldebaran,alTau", 0.85, "warning")):
                    result = fn("aldeb")
                    expected = (0, 0.85, "Aldebaran,alTau", "warning")
                    self.assertIs(type(result), FixedStarMagnitudeResult)
                    self.assertEqual(result, expected)
                    code, magnitude, star, message = result
                    self.assertEqual((result.return_code, result.magnitude,
                                      result.star_name, result.message), expected)
                    self.assertEqual((code, magnitude, star, message), expected)
                    self.assertEqual(result[1], magnitude)
                    self.assertEqual(hash(result), hash(expected))
                    restored = pickle.loads(pickle.dumps(result))
                    self.assertIs(type(restored), FixedStarMagnitudeResult)
                    self.assertEqual(restored, result)
                with patch.object(capi, "swe_" + name,
                                  return_value=(-1, "Star,abc", 1.25, "failure")):
                    with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                        fn("Star")
                    self.assertEqual((caught.exception.return_code, caught.exception.xx,
                                      caught.exception.magnitude, caught.exception.star,
                                      caught.exception.serr),
                                     (-1, (1.25,), 1.25, "Star,abc", "failure"))

    def test_catalogue_results_match_capi(self):
        path = find_ephemeris_path("sefstars.txt")
        if path is None:
            self.skipTest("Swiss Ephemeris star catalogue unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
import swisseph
from swisseph import capi
from swisseph.types import FixedStarMagnitudeResult

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

capi.swe_set_ephe_path(None)
for name, query in (("fixstar_mag", "aldeb"), ("fixstar2_mag", "aldeb%")):
    code, star, magnitude, message = getattr(capi, "swe_" + name)(query)
    check(code == 0, message)
    result = getattr(swisseph, name)(query)
    check(isinstance(result, FixedStarMagnitudeResult))
    check(result == (code, magnitude, star, message))
    check(result.star_name == "Aldebaran,alTau")
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
