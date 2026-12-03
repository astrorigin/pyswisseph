# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest
from unittest import mock

from swisseph import capi, legacy


class LegacyGetAyanamsaExTests(unittest.TestCase):
    def test_keywords_and_return_types(self):
        flags, ayanamsa = legacy.get_ayanamsa_ex(
            tjdet=2451545.0, flags=legacy.FLG_MOSEPH | legacy.FLG_NONUT,
        )
        self.assertIsInstance(flags, int)
        self.assertGreaterEqual(flags, 0)
        self.assertIsInstance(ayanamsa, float)
        self.assertGreater(ayanamsa, 24)
        self.assertLess(ayanamsa, 26)

    def test_discards_warning(self):
        with mock.patch.object(capi, "swe_get_ayanamsa_ex", return_value=(4, 25.0, "warning")):
            self.assertEqual(legacy.get_ayanamsa_ex(2451545.0, 4), (4, 25.0))

    def test_fatal_error(self):
        with mock.patch.object(capi, "swe_get_ayanamsa_ex", return_value=(-65, 1.25, "error")):
            with self.assertRaisesRegex(legacy.Error, "swisseph.get_ayanamsa_ex: error"):
                legacy.get_ayanamsa_ex(2451545.0, 4)

    def test_argument_conversion(self):
        with self.assertRaises(TypeError):
            legacy.get_ayanamsa_ex(tjd_et=2451545.0, flags=4)
        with self.assertRaises(TypeError):
            legacy.get_ayanamsa_ex(2451545.0)
        with self.assertRaises(TypeError):
            legacy.get_ayanamsa_ex("2451545", 4)
        with self.assertRaises(OverflowError):
            legacy.get_ayanamsa_ex(2451545.0, 2**31)


if __name__ == "__main__":
    unittest.main()
