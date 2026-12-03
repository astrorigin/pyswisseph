# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from ephemeris_data import calc_without_ephemeris_files

import swisseph


class CalcUtTests(unittest.TestCase):

    def test_defaults(self):
        return_flags, coordinates, message = swisseph.calc_ut(
            2452275.499255786,
            swisseph.constants.SE_SUN,
        )

        self.assertEqual(len(coordinates), 6)
        self.assertEqual(
            return_flags & swisseph.constants.SEFLG_SPEED,
            swisseph.constants.SEFLG_SPEED,
        )
        self.assertIsInstance(message, str)

    def test_fatal_error_raises_swiss_ephemeris_error(self):
        with self.assertRaises(swisseph.SwissEphemerisError) as context:
            swisseph.calc_ut(
                2452275.499255786,
                -2,
                swisseph.constants.SEFLG_MOSEPH,
            )

        error = context.exception
        self.assertEqual(error.function, "calc_ut")
        self.assertEqual(error.return_code, -1)
        self.assertEqual(error.xx, (0.0, 0.0, 0.0, 0.0, 0.0, 0.0))
        self.assertEqual(error.serr, "illegal planet number -2.")
        self.assertEqual(
            str(error),
            "swisseph.calc_ut: illegal planet number -2.",
        )

    def test_keywords(self):
        return_flags, coordinates, message = swisseph.calc_ut(
            tjd_ut=2452275.499255786,
            body=swisseph.constants.SE_SUN,
            flags=(
                swisseph.constants.SEFLG_MOSEPH
                | swisseph.constants.SEFLG_SPEED
            ),
        )

        self.assertEqual(len(coordinates), 6)
        self.assertEqual(
            return_flags,
            swisseph.constants.SEFLG_MOSEPH
            | swisseph.constants.SEFLG_SPEED,
        )
        self.assertEqual(message, "")

    def test_preserves_nonfatal_warning(self):
        return_flags, coordinates, message = calc_without_ephemeris_files(
            swisseph.calc_ut,
            2452275.499255786,
            swisseph.constants.SE_SUN,
            swisseph.constants.SEFLG_JPLEPH,
        )

        self.assertEqual(len(coordinates), 6)
        self.assertGreaterEqual(return_flags, 0)
        self.assertNotEqual(message, "")

    def test_success(self):
        flags = (
            swisseph.constants.SEFLG_MOSEPH
            | swisseph.constants.SEFLG_SPEED
        )
        return_flags, coordinates, message = swisseph.calc_ut(
            2452275.499255786,
            swisseph.constants.SE_SUN,
            flags,
        )

        self.assertIsInstance(coordinates, tuple)
        self.assertIsInstance(return_flags, int)
        self.assertIsInstance(message, str)
        self.assertEqual(return_flags, flags)
        self.assertAlmostEqual(coordinates[0], 280.38297419443285)
        self.assertAlmostEqual(coordinates[1], 0.0001423784113229515)
        self.assertAlmostEqual(coordinates[2], 0.9832977400834059)
        self.assertAlmostEqual(coordinates[3], 1.0188763524817992)
        self.assertAlmostEqual(coordinates[4], 1.7077220257029015e-05)
        self.assertAlmostEqual(coordinates[5], -1.0217079910816932e-05)
        self.assertEqual(message, "")


if __name__ == "__main__":
    unittest.main()
