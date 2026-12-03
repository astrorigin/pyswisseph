# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


DEGREE = 360000
THIRTY_DEGREES = 30 * DEGREE


class CapiCsroundsecTests(unittest.TestCase):

    def test_keeps_whole_arcsecond(self):
        self.assertEqual(capi.swe_csroundsec(595900), 595900)

    def test_keeps_exact_sign_boundary(self):
        self.assertEqual(
            capi.swe_csroundsec(THIRTY_DEGREES),
            THIRTY_DEGREES,
        )

    def test_negative_values_preserve_c_rounding(self):
        self.assertEqual(capi.swe_csroundsec(-145), -100)
        self.assertEqual(capi.swe_csroundsec(-150), -100)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_csroundsec(x=150)

    def test_rejects_out_of_range_integer(self):
        with self.assertRaises(OverflowError):
            capi.swe_csroundsec(2**31)
        with self.assertRaises(OverflowError):
            capi.swe_csroundsec(-(2**31) - 1)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_csroundsec(150.0)

    def test_rounds_below_half_arcsecond_down(self):
        self.assertEqual(capi.swe_csroundsec(145), 100)
        self.assertEqual(capi.swe_csroundsec(149), 100)

    def test_rounds_half_arcsecond_up(self):
        self.assertEqual(capi.swe_csroundsec(150), 200)

    def test_rounds_last_half_arcsecond_of_sign_down(self):
        self.assertEqual(
            capi.swe_csroundsec(THIRTY_DEGREES - 50),
            THIRTY_DEGREES - 100,
        )
        self.assertEqual(
            capi.swe_csroundsec(THIRTY_DEGREES - 1),
            THIRTY_DEGREES - 100,
        )

    def test_returns_integer(self):
        self.assertIsInstance(capi.swe_csroundsec(0), int)


if __name__ == "__main__":
    unittest.main()
