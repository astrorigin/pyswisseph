# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from ephemeris_data import calc_without_ephemeris_files

from swisseph import capi


class CapiCalcPctrTests(unittest.TestCase):

    def test_fatal_error_is_returned(self):
        result = capi.swe_calc_pctr(
            2452275.5,
            capi.SE_MOON,
            capi.SE_MOON,
            capi.SEFLG_MOSEPH,
        )

        self.assertEqual(
            result,
            (
                -1,
                (0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
                "ipl and iplctr (= 1) must not be identical\n",
            ),
        )

    def test_no_speed(self):
        return_code, xx, serr = calc_without_ephemeris_files(
            capi.swe_calc_pctr,
            2452275.5,
            capi.SE_MOON,
            capi.SE_MERCURY,
            capi.SEFLG_SWIEPH,
        )

        self.assertEqual(return_code, capi.SEFLG_SWIEPH)
        self.assertEqual(xx[3:], (0.0, 0.0, 0.0))
        self.assertIn("using Moshier", serr)

    def test_explicit_moshier_is_not_supported(self):
        result = capi.swe_calc_pctr(
            2452275.5,
            capi.SE_MOON,
            capi.SE_MERCURY,
            capi.SEFLG_MOSEPH,
        )

        self.assertEqual(
            result,
            (
                -1,
                (0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
                "barycentric Moshier positions are not supported.",
            ),
        )

    def test_preserves_nonfatal_warning(self):
        return_code, xx, serr = calc_without_ephemeris_files(
            capi.swe_calc_pctr,
            2452275.5,
            capi.SE_MOON,
            capi.SE_MERCURY,
            capi.SEFLG_JPLEPH,
        )

        self.assertGreaterEqual(return_code, 0)
        self.assertEqual(len(xx), 6)
        self.assertEqual(return_code & capi.SEFLG_JPLEPH, capi.SEFLG_JPLEPH)
        self.assertIn("using Moshier", serr)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_calc_pctr(
                tjd_et=2452275.5,
                ipl=capi.SE_MOON,
                iplctr=capi.SE_MERCURY,
                iflag=capi.SEFLG_MOSEPH,
            )

    def test_rejects_missing_argument(self):
        with self.assertRaises(TypeError):
            capi.swe_calc_pctr(
                2452275.5,
                capi.SE_MOON,
                capi.SE_MERCURY,
            )

    def test_removes_implicit_center_flags(self):
        requested_flags = (
            capi.SEFLG_SWIEPH
            | capi.SEFLG_SPEED
            | capi.SEFLG_HELCTR
            | capi.SEFLG_BARYCTR
        )
        return_code, xx, serr = calc_without_ephemeris_files(
            capi.swe_calc_pctr,
            2452275.5,
            capi.SE_MOON,
            capi.SE_MERCURY,
            requested_flags,
        )

        self.assertEqual(return_code & capi.SEFLG_HELCTR, 0)
        self.assertEqual(return_code & capi.SEFLG_BARYCTR, 0)
        self.assertEqual(len(xx), 6)
        self.assertIn("using Moshier", serr)

    def test_success(self):
        flags = capi.SEFLG_SWIEPH | capi.SEFLG_SPEED
        return_code, xx, serr = calc_without_ephemeris_files(
            capi.swe_calc_pctr,
            2452275.5,
            capi.SE_MOON,
            capi.SE_MERCURY,
            flags,
        )

        self.assertIsInstance(return_code, int)
        self.assertIsInstance(xx, tuple)
        self.assertIsInstance(serr, str)
        self.assertEqual(return_code, flags)
        self.assertEqual(len(xx), 6)
        self.assertAlmostEqual(xx[0], 115.59455992298076)
        self.assertAlmostEqual(xx[1], 2.054135601025585)
        self.assertAlmostEqual(xx[2], 1.2326810813575737)
        self.assertAlmostEqual(xx[3], 1.5728600435624758)
        self.assertAlmostEqual(xx[4], -0.05039694944826812)
        self.assertAlmostEqual(xx[5], -0.01808356677994144)
        self.assertIn("using Moshier", serr)


if __name__ == "__main__":
    unittest.main()
