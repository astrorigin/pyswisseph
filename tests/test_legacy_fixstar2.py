# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest
from unittest import mock

from swisseph import capi, legacy


class LegacyFixstar2Tests(unittest.TestCase):
    def test_keywords_and_default(self):
        xx, name, flags = legacy.fixstar2(star="Spica", tjdet=2451545.0)
        self.assertEqual(name, "Spica,alVir")
        self.assertEqual(flags, legacy.FLG_SWIEPH)
        self.assertEqual(len(xx), 6)

    def test_fatal_error(self):
        with self.assertRaisesRegex(legacy.Error, "swisseph.fixstar2: .*star name empty"):
            legacy.fixstar2("", 2451545.0)

    def test_warning_is_discarded(self):
        xx = (0.0,) * 6
        with mock.patch.object(capi, "swe_fixstar2", return_value=(4, "name", xx, "warning")):
            self.assertEqual(legacy.fixstar2("name", 2451545.0, 4), (xx, "name", 4))

    def test_rejects_long_utf8_name(self):
        name = "Spica" + "x" * (2 * legacy.MAX_STNAME - 6) + "é"
        with self.assertRaises(ValueError):
            legacy.fixstar2(name, 2451545.0)

    def test_invalid_arguments(self):
        with self.assertRaises(TypeError):
            legacy.fixstar2(b"Spica", 2451545.0)
        with self.assertRaises(ValueError):
            legacy.fixstar2("Spica\0x", 2451545.0)
        with self.assertRaises(TypeError):
            legacy.fixstar2("Spica", "2451545")


if __name__ == "__main__":
    unittest.main()
