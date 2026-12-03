# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest
from unittest import mock

from swisseph import capi, legacy


class LegacyFixstar2UtTests(unittest.TestCase):
    def test_keywords_and_default(self):
        xx, name, flags = legacy.fixstar2_ut(star="Spica", tjdut=2451545.0)
        self.assertEqual(name, "Spica,alVir")
        self.assertEqual(flags, legacy.FLG_SWIEPH)
        self.assertEqual(len(xx), 6)

    def test_warning_discarded(self):
        xx = (0.0,) * 6
        with mock.patch.object(capi, "swe_fixstar2_ut", return_value=(4, "name", xx, "warning")):
            self.assertEqual(legacy.fixstar2_ut("name", 2451545.0, 4), (xx, "name", 4))

    def test_fatal_error(self):
        with self.assertRaisesRegex(legacy.Error, "swisseph.fixstar2_ut: .*star name empty"):
            legacy.fixstar2_ut("", 2451545.0)

    def test_rejects_long_utf8_name(self):
        name = "Spica" + "x" * (2 * legacy.MAX_STNAME - 6) + "é"
        with self.assertRaises(ValueError):
            legacy.fixstar2_ut(name, 2451545.0)

    def test_ut_matches_tt_with_delta_t(self):
        jd = 2451545.0
        flags = legacy.FLG_MOSEPH | legacy.FLG_SPEED
        delta, message = capi.swe_deltat_ex(jd, capi.SEFLG_MOSEPH)
        ut = legacy.fixstar2_ut("Spica", jd, flags)
        tt = legacy.fixstar2("Spica", jd + delta, flags)
        self.assertEqual(message, "")
        self.assertEqual(ut[1], tt[1])
        for actual, expected in zip(ut[0], tt[0]):
            self.assertAlmostEqual(actual, expected, places=10)

    def test_invalid_arguments(self):
        with self.assertRaises(TypeError):
            legacy.fixstar2_ut(b"Spica", 2451545.0)
        with self.assertRaises(ValueError):
            legacy.fixstar2_ut("Spica\0x", 2451545.0)
        with self.assertRaises(TypeError):
            legacy.fixstar2_ut("Spica", "2451545")


if __name__ == "__main__":
    unittest.main()
