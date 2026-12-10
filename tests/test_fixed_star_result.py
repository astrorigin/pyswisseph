# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import unittest
from typing import get_type_hints
from unittest.mock import patch

import swisseph
from swisseph import capi, legacy, types
from swisseph.types import FixedStarResult


class FixedStarResultTests(unittest.TestCase):
    def test_builtin_star_and_coordinate_flags(self):
        for name in ("fixstar", "fixstar_ut", "fixstar2", "fixstar2_ut"):
            fn = getattr(swisseph, name)
            raw_fn = getattr(capi, "swe_" + name)
            self.assertIs(get_type_hints(fn)["return"], FixedStarResult)
            capi.swe_close()
            self.addCleanup(capi.swe_close)
            for extra, coord_type in (
                (0, types.SphericalCoordinates),
                (capi.SEFLG_SPEED3, types.SphericalCoordinates),
                (capi.SEFLG_SPEED, types.SphericalCoordinates),
                (capi.SEFLG_EQUATORIAL | capi.SEFLG_RADIANS,
                 types.EquatorialCoordinates),
                (capi.SEFLG_SIDEREAL | capi.SEFLG_EQUATORIAL,
                 types.SphericalCoordinates),
                (capi.SEFLG_XYZ | capi.SEFLG_SPEED | capi.SEFLG_RADIANS,
                 types.CartesianCoordinates),
            ):
                with self.subTest(function=name, flags=extra):
                    flags = capi.SEFLG_MOSEPH | extra
                    code, star, coordinates, message = raw_fn("Spica", 2451545, flags)
                    self.assertGreaterEqual(code, 0, message)
                    result = fn("Spica", 2451545, flags)
                    expected = (code, coordinates, star, message)
                    self.assertIs(type(result), FixedStarResult)
                    self.assertEqual(result, expected)
                    self.assertEqual((result.return_flags, result.coordinates,
                                      result.star_name, result.message), expected)
                    self.assertEqual(result.star_name, "Spica,alVir")
                    self.assertIs(type(result.coordinates), coord_type)
                    self.assertEqual(len(result.coordinates), 6)
                    self.assertIs(type(coordinates), tuple)
                    historical = getattr(legacy, name)("Spica", 2451545, flags)
                    self.assertIs(type(historical[0]), tuple)
                    self.assertEqual(historical, (coordinates, star, code))
                    if not extra & capi.SEFLG_SPEED:
                        self.assertEqual(result.coordinates[3:], (0.0,) * 3)
                    else:
                        self.assertNotEqual(result.coordinates[3:], (0.0,) * 3)
                    self.assertEqual(hash(result), hash(expected))
                    restored = pickle.loads(pickle.dumps(result))
                    self.assertIs(type(restored), FixedStarResult)
                    self.assertEqual(restored, result)

    def test_warning_and_error_outputs(self):
        coordinates = (1.0, 2.0, 3.0, 4.0, 5.0, 6.0)
        for name in ("fixstar", "fixstar_ut", "fixstar2", "fixstar2_ut"):
            fn = getattr(swisseph, name)
            with self.subTest(function=name):
                with patch.object(capi, "swe_" + name,
                                  return_value=(4, "Star,abc", coordinates, "warning")):
                    result = fn("Star", 2451545)
                    self.assertEqual((result.return_flags, result.coordinates,
                                      result.star_name, result.message),
                                     (4, coordinates, "Star,abc", "warning"))
                with patch.object(capi, "swe_" + name,
                                  return_value=(-1, "Star,abc", coordinates, "failure")):
                    with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                        fn("Star", 2451545)
                    self.assertEqual((caught.exception.return_code, caught.exception.xx,
                                      caught.exception.star, caught.exception.serr),
                                     (-1, coordinates, "Star,abc", "failure"))
