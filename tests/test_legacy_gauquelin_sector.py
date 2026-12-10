# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest

from swisseph import legacy


class LegacyGauquelinSectorTests(unittest.TestCase):
    def test_default_topocentric_and_keywords(self):
        result = legacy.gauquelin_sector(
            tjdut=2451545.0, body=legacy.MOON, method=0,
            geopos=(8.55, 47.37, 400.0),
        )
        self.assertIsInstance(result, float)
        self.assertTrue(1 <= result < 37)

    def test_star_and_extra_geopos_items(self):
        result = legacy.gauquelin_sector(
            2451545.0, "Spica", 0, (8.55, 47.37, 400.0, 99),
            flags=legacy.FLG_MOSEPH,
        )
        self.assertTrue(1 <= result < 37)

    def test_invalid_method(self):
        with self.assertRaisesRegex(legacy.Error, "swisseph.gauquelin_sector: invalid method: 6"):
            legacy.gauquelin_sector(2451545.0, legacy.MOON, 6, (0, 0, 0))

    def test_historical_body_types(self):
        class Integer(int):
            pass
        class String(str):
            pass
        for body in (True, Integer(1), String("Spica"), b"Spica"):
            with self.subTest(body=body), self.assertRaisesRegex(
                TypeError, "swisseph.gauquelin_sector: invalid body type"
            ):
                legacy.gauquelin_sector(2451545.0, body, 0, (0, 0, 0))

    def test_rejects_long_utf8_name(self):
        name = "Spica" + "x" * (2 * legacy.MAX_STNAME - 6) + "é"
        with self.assertRaises(ValueError):
            legacy.gauquelin_sector(2451545.0, name, 0, (0, 0, 0))

    def test_embedded_nul_ends_star_name(self):
        args = (0, (8.55, 47.37, 400))
        self.assertEqual(
            legacy.gauquelin_sector(2451545.0, "Spica\0tail", *args,
                                    flags=legacy.FLG_MOSEPH),
            legacy.gauquelin_sector(2451545.0, "Spica", *args,
                                    flags=legacy.FLG_MOSEPH),
        )

    def test_default_initializes_topocentric_position(self):
        script = '''
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd = 2451545.0
site = (8.55, 47.37, 400.0)
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
before = capi.swe_gauquelin_sector(jd, capi.SE_MOON, None, flags, 0, site, 0, 0)
check(before[0] == -1, before)                  # ERR
try:
    legacy.gauquelin_sector("invalid date", legacy.MOON, 0, site, flags=flags)
except TypeError:
    pass
else:
    raise AssertionError("invalid date was accepted")
still_unset = capi.swe_gauquelin_sector(jd, capi.SE_MOON, None, flags, 0, site, 0, 0)
check(still_unset[0] == -1, still_unset)
result = legacy.gauquelin_sector(jd, legacy.MOON, 0, site, flags=flags)
after = capi.swe_gauquelin_sector(jd, capi.SE_MOON, None, flags, 0, site, 0, 0)
check(after[0] == 0 and result == after[2], (result, after))
'''
        completed = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True,
                                   timeout=60)
        self.assertEqual(completed.returncode, 0, completed.stderr)


if __name__ == "__main__":
    unittest.main()
