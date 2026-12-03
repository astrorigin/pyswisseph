# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


class CalcPctrTests(unittest.TestCase):

    def test_defaults(self):
        return_flags, coordinates, message = swisseph.calc_pctr(
            2452275.5,
            swisseph.constants.SE_MOON,
            swisseph.constants.SE_MERCURY,
        )

        self.assertEqual(len(coordinates), 6)
        self.assertEqual(
            return_flags & swisseph.constants.SEFLG_SPEED,
            swisseph.constants.SEFLG_SPEED,
        )
        self.assertIsInstance(message, str)

    def test_explicit_moshier_raises_swiss_ephemeris_error(self):
        with self.assertRaises(swisseph.SwissEphemerisError) as context:
            swisseph.calc_pctr(
                2452275.5,
                swisseph.constants.SE_MOON,
                swisseph.constants.SE_MERCURY,
                swisseph.constants.SEFLG_MOSEPH,
            )

        error = context.exception
        self.assertEqual(error.function, "calc_pctr")
        self.assertEqual(error.return_code, -1)
        self.assertEqual(error.xx, (0.0, 0.0, 0.0, 0.0, 0.0, 0.0))
        self.assertEqual(
            error.serr,
            "barycentric Moshier positions are not supported.",
        )
        self.assertEqual(
            str(error),
            (
                "swisseph.calc_pctr: barycentric Moshier positions are not "
                "supported."
            ),
        )

    def test_identical_body_and_center_raise_swiss_ephemeris_error(self):
        with self.assertRaises(swisseph.SwissEphemerisError) as context:
            swisseph.calc_pctr(
                2452275.5,
                swisseph.constants.SE_MOON,
                swisseph.constants.SE_MOON,
            )

        error = context.exception
        self.assertEqual(error.function, "calc_pctr")
        self.assertEqual(error.return_code, -1)
        self.assertEqual(error.xx, (0.0, 0.0, 0.0, 0.0, 0.0, 0.0))
        self.assertEqual(
            error.serr,
            "ipl and iplctr (= 1) must not be identical\n",
        )
        self.assertEqual(
            str(error),
            "swisseph.calc_pctr: ipl and iplctr (= 1) must not be identical\n",
        )

    def test_keywords(self):
        return_flags, coordinates, message = swisseph.calc_pctr(
            tjd_et=2452275.5,
            body=swisseph.constants.SE_MOON,
            center=swisseph.constants.SE_MERCURY,
            flags=(
                swisseph.constants.SEFLG_SWIEPH
                | swisseph.constants.SEFLG_SPEED
            ),
        )

        self.assertIsInstance(coordinates, tuple)
        self.assertIsInstance(return_flags, int)
        self.assertIsInstance(message, str)
        self.assertEqual(len(coordinates), 6)

    def test_preserves_nonfatal_warning(self):
        return_flags, coordinates, message = swisseph.calc_pctr(
            2452275.5,
            swisseph.constants.SE_MOON,
            swisseph.constants.SE_MERCURY,
            swisseph.constants.SEFLG_JPLEPH,
        )

        self.assertEqual(len(coordinates), 6)
        self.assertGreaterEqual(return_flags, 0)
        self.assertNotEqual(message, "")

    def test_removes_implicit_center_flags(self):
        requested_flags = (
            swisseph.constants.SEFLG_SWIEPH
            | swisseph.constants.SEFLG_SPEED
            | swisseph.constants.SEFLG_HELCTR
            | swisseph.constants.SEFLG_BARYCTR
        )
        return_flags, coordinates, message = swisseph.calc_pctr(
            2452275.5,
            swisseph.constants.SE_MOON,
            swisseph.constants.SE_MERCURY,
            requested_flags,
        )

        self.assertEqual(return_flags & swisseph.constants.SEFLG_HELCTR, 0)
        self.assertEqual(return_flags & swisseph.constants.SEFLG_BARYCTR, 0)
        self.assertEqual(len(coordinates), 6)
        self.assertIsInstance(message, str)

    def test_without_speed_returns_zero_speed_values(self):
        return_flags, coordinates, message = swisseph.calc_pctr(
            2452275.5,
            swisseph.constants.SE_MOON,
            swisseph.constants.SE_MERCURY,
            swisseph.constants.SEFLG_SWIEPH,
        )

        self.assertEqual(
            return_flags & swisseph.constants.SEFLG_SPEED,
            0,
        )
        self.assertEqual(coordinates[3:], (0.0, 0.0, 0.0))
        self.assertIsInstance(message, str)


if __name__ == "__main__":
    unittest.main()
