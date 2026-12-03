# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


class LegacyCalcPctrTests(unittest.TestCase):

    def test_defaults(self):
        xx, return_flags = legacy.calc_pctr(
            2452275.5,
            legacy.MOON,
            legacy.MERCURY,
        )

        self.assertEqual(len(xx), 6)
        self.assertEqual(
            return_flags & legacy.FLG_SPEED,
            legacy.FLG_SPEED,
        )

    def test_discards_nonfatal_warning(self):
        result = legacy.calc_pctr(
            2452275.5,
            legacy.MOON,
            legacy.MERCURY,
            legacy.FLG_JPLEPH,
        )

        self.assertEqual(len(result), 2)
        self.assertIsInstance(result[0], tuple)
        self.assertIsInstance(result[1], int)

    def test_error(self):
        with self.assertRaises(legacy.Error) as context:
            legacy.calc_pctr(
                2452275.5,
                legacy.MOON,
                legacy.MERCURY,
                legacy.FLG_MOSEPH,
            )

        self.assertEqual(
            str(context.exception),
            (
                "swisseph.calc_pctr: barycentric Moshier positions are not "
                "supported."
            ),
        )
        self.assertEqual(
            context.exception.args,
            (
                "swisseph.calc_pctr: barycentric Moshier positions are not "
                "supported.",
            ),
        )

    def test_identical_planet_and_center(self):
        with self.assertRaises(legacy.Error) as context:
            legacy.calc_pctr(
                2452275.5,
                legacy.MOON,
                legacy.MOON,
            )

        self.assertEqual(
            str(context.exception),
            "swisseph.calc_pctr: ipl and iplctr (= 1) must not be identical\n",
        )

    def test_keywords(self):
        xx, return_flags = legacy.calc_pctr(
            tjdet=2452275.5,
            planet=legacy.MOON,
            center=legacy.MERCURY,
            flags=legacy.FLG_SWIEPH | legacy.FLG_SPEED,
        )

        self.assertEqual(len(xx), 6)
        self.assertEqual(
            return_flags,
            legacy.FLG_SWIEPH | legacy.FLG_SPEED,
        )

    def test_removes_implicit_center_flags(self):
        requested_flags = (
            legacy.FLG_SWIEPH
            | legacy.FLG_SPEED
            | legacy.FLG_HELCTR
            | legacy.FLG_BARYCTR
        )
        xx, return_flags = legacy.calc_pctr(
            2452275.5,
            legacy.MOON,
            legacy.MERCURY,
            requested_flags,
        )

        self.assertEqual(return_flags & legacy.FLG_HELCTR, 0)
        self.assertEqual(return_flags & legacy.FLG_BARYCTR, 0)
        self.assertEqual(len(xx), 6)


if __name__ == "__main__":
    unittest.main()
