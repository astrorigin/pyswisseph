# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import legacy


DEGREE = 360000
THIRTY_DEGREES = 30 * DEGREE


class LegacyCsroundsecTests(unittest.TestCase):

    def test_historical_whole_arcsecond(self):
        self.assertEqual(legacy.csroundsec(595900), 595900)

    def test_keywords(self):
        self.assertEqual(legacy.csroundsec(cs=150), 200)

    def test_negative_value_preserves_libswe_behavior(self):
        self.assertEqual(legacy.csroundsec(-145), -100)

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            legacy.csroundsec(2**31)
        with self.assertRaises(OverflowError):
            legacy.csroundsec(-(2**31) - 1)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            legacy.csroundsec(150.0)

    def test_rounds_below_half_arcsecond_down(self):
        self.assertEqual(legacy.csroundsec(145), 100)

    def test_rounds_half_arcsecond_up(self):
        self.assertEqual(legacy.csroundsec(150), 200)

    def test_rounds_last_half_arcsecond_of_sign_down(self):
        self.assertEqual(
            legacy.csroundsec(THIRTY_DEGREES - 50),
            THIRTY_DEGREES - 100,
        )

    def test_returns_integer(self):
        self.assertIsInstance(legacy.csroundsec(0), int)


if __name__ == "__main__":
    unittest.main()
