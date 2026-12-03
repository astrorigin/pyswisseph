# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


DEGREE = 360000
THIRTY_DEGREES = 30 * DEGREE


class CsroundsecTests(unittest.TestCase):

    def test_accepts_largest_safe_value(self):
        self.assertEqual(swisseph.csroundsec(2147483549), 2147483500)

    def test_keeps_whole_arcsecond(self):
        self.assertEqual(swisseph.csroundsec(595900), 595900)

    def test_keywords(self):
        self.assertEqual(swisseph.csroundsec(centiseconds=150), 200)

    def test_rejects_negative_value(self):
        with self.assertRaisesRegex(
            ValueError,
            "centiseconds must be between 0 and 2147483549",
        ):
            swisseph.csroundsec(-1)

    def test_rejects_unsafe_value(self):
        with self.assertRaisesRegex(
            ValueError,
            "centiseconds must be between 0 and 2147483549",
        ):
            swisseph.csroundsec(2147483550)

    def test_rejects_wrong_type(self):
        with self.assertRaisesRegex(
            TypeError,
            "centiseconds must be an integer",
        ):
            swisseph.csroundsec(150.0)

    def test_rounds_below_half_arcsecond_down(self):
        self.assertEqual(swisseph.csroundsec(149), 100)

    def test_rounds_half_arcsecond_up(self):
        self.assertEqual(swisseph.csroundsec(150), 200)

    def test_rounds_last_half_arcsecond_of_sign_down(self):
        self.assertEqual(
            swisseph.csroundsec(THIRTY_DEGREES - 50),
            THIRTY_DEGREES - 100,
        )
        self.assertEqual(
            swisseph.csroundsec(THIRTY_DEGREES - 1),
            THIRTY_DEGREES - 100,
        )

    def test_returns_integer(self):
        self.assertIsInstance(swisseph.csroundsec(0), int)


if __name__ == "__main__":
    unittest.main()
