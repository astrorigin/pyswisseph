# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest
from unittest import mock

import swisseph
from swisseph import capi


class Fixstar2UtTests(unittest.TestCase):
    def test_keywords_and_defaults(self):
        flags, xx, name, message = swisseph.fixstar2_ut(star="Spica", tjd_ut=2451545.0)
        self.assertEqual(name, "Spica,alVir")
        self.assertEqual(flags, capi.SEFLG_SWIEPH | capi.SEFLG_SPEED)
        self.assertEqual(len(xx), 6)
        self.assertTrue(all(isinstance(value, float) for value in xx))
        self.assertIsInstance(message, str)

    def test_preserves_warning(self):
        xx = (1.0, 2.0, 3.0, 4.0, 5.0, 6.0)
        with mock.patch.object(capi, "swe_fixstar2_ut", return_value=(4, "name", xx, "warning")):
            self.assertEqual(swisseph.fixstar2_ut("name", 2451545.0, 4),
                             (4, xx, "name", "warning"))

    def test_fatal_error(self):
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.fixstar2_ut("", 2451545.0, capi.SEFLG_MOSEPH)
        error = raised.exception
        self.assertEqual(error.function, "fixstar2_ut")
        self.assertEqual(error.return_code, -1)
        self.assertEqual(error.xx, (0.0,) * 6)
        self.assertEqual(error.star, "")
        self.assertIn("star name empty", error.serr)

    def test_ut_matches_tt_with_delta_t(self):
        flags = capi.SEFLG_MOSEPH | capi.SEFLG_SPEED
        jd = 2451545.0
        delta, message = capi.swe_deltat_ex(jd, capi.SEFLG_MOSEPH)
        ut = swisseph.fixstar2_ut("Spica", jd, flags)
        tt = swisseph.fixstar2("Spica", jd + delta, flags)
        self.assertEqual(message, "")
        self.assertEqual(ut[2], tt[2])
        for actual, expected in zip(ut[1], tt[1]):
            self.assertAlmostEqual(actual, expected, places=10)

    def test_invalid_name(self):
        with self.assertRaises(ValueError):
            swisseph.fixstar2_ut("a\0b", 2451545.0)


if __name__ == "__main__":
    unittest.main()
