# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph
from swisseph import legacy


class LegacyCalcTests(unittest.TestCase):

    def test_defaults(self):
        xx, return_flags = legacy.calc(
            2452275.5,
            legacy.SUN,
        )

        self.assertEqual(len(xx), 6)
        self.assertEqual(
            return_flags & legacy.FLG_SPEED,
            legacy.FLG_SPEED,
        )

    def test_discards_nonfatal_warning(self):
        result = legacy.calc(
            2452275.5,
            legacy.SUN,
            legacy.FLG_JPLEPH,
        )

        self.assertEqual(len(result), 2)
        self.assertIsInstance(result[0], tuple)
        self.assertIsInstance(result[1], int)

    def test_error(self):
        with self.assertRaises(legacy.Error) as context:
            legacy.calc(
                2452275.5,
                -2,
                legacy.FLG_MOSEPH,
            )

        self.assertIsInstance(context.exception, Exception)
        self.assertEqual(
            str(context.exception),
            "swisseph.calc: illegal planet number -2.",
        )
        self.assertEqual(
            context.exception.args,
            ("swisseph.calc: illegal planet number -2.",),
        )

    def test_error_type_is_legacy_specific(self):
        self.assertIsNot(legacy.Error, swisseph.SwissEphemerisError)
        self.assertTrue(issubclass(legacy.Error, Exception))
        self.assertFalse(issubclass(legacy.Error, RuntimeError))

    def test_keywords(self):
        xx, return_flags = legacy.calc(
            tjdet=2452275.5,
            planet=legacy.SUN,
            flags=legacy.FLG_MOSEPH | legacy.FLG_SPEED,
        )

        self.assertEqual(len(xx), 6)
        self.assertEqual(
            return_flags,
            legacy.FLG_MOSEPH | legacy.FLG_SPEED,
        )

    def test_success(self):
        flags = legacy.FLG_MOSEPH | legacy.FLG_SPEED
        xx, return_flags = legacy.calc(
            2452275.5,
            legacy.SUN,
            flags,
        )

        self.assertIsInstance(xx, tuple)
        self.assertIsInstance(return_flags, int)
        self.assertEqual(return_flags, flags)
        self.assertAlmostEqual(xx[0], 280.38297419443285)
        self.assertAlmostEqual(xx[1], 0.0001423784113229515)
        self.assertAlmostEqual(xx[2], 0.9832977400834059)
        self.assertAlmostEqual(xx[3], 1.0188763524817992)
        self.assertAlmostEqual(xx[4], 1.7077220257029015e-05)
        self.assertAlmostEqual(xx[5], -1.0217079910816932e-05)


if __name__ == "__main__":
    unittest.main()
