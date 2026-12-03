# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from ephemeris_data import calc_without_ephemeris_files

from swisseph import capi


class CapiCalcTests(unittest.TestCase):

    def test_ecliptic_obliquity_and_nutation(self):
        return_code, xx, serr = capi.swe_calc(
            2452275.5,
            capi.SE_ECL_NUT,
            0,
        )

        self.assertGreaterEqual(return_code, 0)
        self.assertEqual(len(xx), 6)
        self.assertGreater(xx[0], 23.0)
        self.assertLess(xx[0], 24.0)
        self.assertEqual(xx[4:], (0.0, 0.0))
        self.assertIsInstance(serr, str)

    def test_fatal_error_is_returned(self):
        result = capi.swe_calc(
            2452275.5,
            -2,
            capi.SEFLG_MOSEPH,
        )

        self.assertEqual(
            result,
            (
                -1,
                (0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
                "illegal planet number -2.",
            ),
        )

    def test_no_speed(self):
        return_code, xx, serr = capi.swe_calc(
            2452275.5,
            capi.SE_SUN,
            capi.SEFLG_MOSEPH,
        )

        self.assertEqual(return_code, capi.SEFLG_MOSEPH)
        self.assertEqual(xx[3:], (0.0, 0.0, 0.0))
        self.assertEqual(serr, "")

    def test_preserves_nonfatal_warning(self):
        return_code, xx, serr = calc_without_ephemeris_files(
            capi.swe_calc,
            2452275.5,
            capi.SE_SUN,
            capi.SEFLG_JPLEPH,
        )

        self.assertGreaterEqual(return_code, 0)
        self.assertEqual(len(xx), 6)
        self.assertNotEqual(serr, "")
        self.assertNotEqual(return_code & capi.SEFLG_JPLEPH, capi.SEFLG_JPLEPH)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_calc(
                tjd_et=2452275.5,
                ipl=capi.SE_SUN,
                iflag=capi.SEFLG_MOSEPH,
            )

    def test_rejects_missing_argument(self):
        with self.assertRaises(TypeError):
            capi.swe_calc(2452275.5, capi.SE_SUN)

    def test_success(self):
        flags = capi.SEFLG_MOSEPH | capi.SEFLG_SPEED
        return_code, xx, serr = capi.swe_calc(
            2452275.5,
            capi.SE_SUN,
            flags,
        )

        self.assertIsInstance(return_code, int)
        self.assertIsInstance(xx, tuple)
        self.assertIsInstance(serr, str)
        self.assertEqual(return_code, flags)
        self.assertEqual(len(xx), 6)
        self.assertAlmostEqual(xx[0], 280.38297419443285)
        self.assertAlmostEqual(xx[1], 0.0001423784113229515)
        self.assertAlmostEqual(xx[2], 0.9832977400834059)
        self.assertAlmostEqual(xx[3], 1.0188763524817992)
        self.assertAlmostEqual(xx[4], 1.7077220257029015e-05)
        self.assertAlmostEqual(xx[5], -1.0217079910816932e-05)
        self.assertEqual(serr, "")


if __name__ == "__main__":
    unittest.main()
