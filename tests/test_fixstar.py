# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest
from unittest import mock

import swisseph
from swisseph import capi


class FixstarTests(unittest.TestCase):
    def test_keywords_and_defaults(self):
        code, coordinates, name, message = swisseph.fixstar(
            star="Spica", tjd_et=2451545.0
        )
        self.assertEqual(name, "Spica,alVir")
        self.assertEqual(code, capi.SEFLG_SWIEPH | capi.SEFLG_SPEED)
        self.assertEqual(len(coordinates), 6)
        self.assertTrue(all(isinstance(value, float) for value in coordinates))
        self.assertIsInstance(message, str)

    def test_preserves_success_message(self):
        coordinates = (1.0, 2.0, 3.0, 4.0, 5.0, 6.0)
        with mock.patch.object(capi, "swe_fixstar", return_value=(
            4, "Spica,alVir", coordinates, "warning"
        )):
            self.assertEqual(
                swisseph.fixstar("Spica", 2451545.0, capi.SEFLG_MOSEPH),
                (4, coordinates, "Spica,alVir", "warning"),
            )

    def test_fatal_error_preserves_all_outputs(self):
        with self.assertRaises(swisseph.SwissEphemerisError) as raised:
            swisseph.fixstar("", 2451545.0, capi.SEFLG_MOSEPH)
        error = raised.exception
        self.assertEqual(error.function, "fixstar")
        self.assertEqual(error.return_code, -1)
        self.assertEqual(error.xx, (0.0,) * 6)
        self.assertEqual(error.star, "")
        self.assertIn("star name empty", error.serr)

    def test_name_validation(self):
        with self.assertRaises(ValueError):
            swisseph.fixstar("a\0b", 2451545.0)


if __name__ == "__main__":
    unittest.main()
