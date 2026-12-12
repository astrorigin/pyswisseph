# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import unittest
from unittest.mock import patch

import swisseph
from ephemeris_data import find_ephemeris_path
from swisseph import capi, legacy, types


class CalcPctrTests(unittest.TestCase):

    def test_cartesian_radians_rejected_before_capi(self):
        pair = capi.SEFLG_XYZ | capi.SEFLG_RADIANS
        args = (2451545.0, capi.SE_MARS, capi.SE_JUPITER)
        with patch.object(capi, "swe_calc_pctr") as native:
            for extra in (0, capi.SEFLG_SPEED, capi.SEFLG_EQUATORIAL,
                          capi.SEFLG_SWIEPH | capi.SEFLG_SPEED | capi.SEFLG_EQUATORIAL):
                with self.subTest(extra=extra), self.assertRaisesRegex(
                    ValueError, r"^SEFLG_XYZ and SEFLG_RADIANS cannot be combined in calc_pctr\(\)$"
                ):
                    swisseph.calc_pctr(*args, pair | extra)
            for flags in (2**31 | pair, -(2**31) - 1):
                with self.subTest(flags=flags), self.assertRaisesRegex(
                    OverflowError, "flags must be between"
                ):
                    swisseph.calc_pctr(*args, flags)
            with self.assertRaisesRegex(TypeError, "integer"):
                swisseph.calc_pctr(*args, float(pair))
            native.assert_not_called()

    def test_flags_converted_once(self):
        class Flags:
            calls = 0

            def __index__(self):
                self.calls += 1
                return capi.SEFLG_XYZ

        flags = Flags()
        args = (2451545.0, capi.SE_MARS, capi.SE_JUPITER)
        raw = (capi.SEFLG_XYZ, (1., 2., 3., 0., 0., 0.), "warning")
        with patch.object(capi, "swe_calc_pctr", return_value=raw) as native:
            self.assertEqual(swisseph.calc_pctr(*args, flags), raw)
            native.assert_called_once_with(*args, capi.SEFLG_XYZ)
        self.assertEqual(flags.calls, 1)

    def test_legacy_preserves_native_cartesian_result(self):
        args = (2451545.0, capi.SE_MARS, capi.SE_JUPITER)
        base = capi.SEFLG_SWIEPH | capi.SEFLG_XYZ | capi.SEFLG_SPEED
        for flags in (base, base | capi.SEFLG_RADIANS):
            with self.subTest(flags=flags):
                code, values, message = capi.swe_calc_pctr(*args, flags)
                self.assertGreaterEqual(code, 0, message)
                self.assertEqual(legacy.calc_pctr(*args, flags), (values, code))

    def test_polar_radians_match_cartesian_coordinates(self):
        path = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if path is None:
            self.skipTest("Swiss planetary and lunar data unavailable")
        capi.swe_close()
        self.addCleanup(capi.swe_close)
        capi.swe_set_ephe_path(str(path))
        args = (2451545.0, capi.SE_MARS, capi.SE_JUPITER)
        base = (capi.SEFLG_SWIEPH | capi.SEFLG_TRUEPOS
                | capi.SEFLG_J2000 | capi.SEFLG_ICRS)
        for frame, kind in ((0, types.SphericalCoordinates),
                            (capi.SEFLG_EQUATORIAL, types.EquatorialCoordinates)):
            for speed in (0, capi.SEFLG_SPEED):
                with self.subTest(frame=frame, speed=speed):
                    flags = base | frame | speed
                    cart = swisseph.calc_pctr(*args, flags | capi.SEFLG_XYZ)
                    polar = swisseph.calc_pctr(*args, flags | capi.SEFLG_RADIANS)
                    expected = (flags | capi.SEFLG_NONUT | capi.SEFLG_NOABERR
                                | capi.SEFLG_NOGDEFL)
                    self.assertEqual(cart.return_flags, expected | capi.SEFLG_XYZ)
                    self.assertEqual(polar.return_flags, expected | capi.SEFLG_RADIANS)
                    self.assertEqual((cart.message, polar.message), ("", ""))
                    self.assertIs(type(cart.coordinates), types.CartesianCoordinates)
                    self.assertIs(type(polar.coordinates), kind)
                    x, y, z, vx, vy, vz = cart.coordinates
                    rho = math.hypot(x, y)
                    r = math.hypot(rho, z)
                    drho = (x * vx + y * vy) / rho
                    reference = (math.atan2(y, x) % math.tau, math.atan2(z, rho), r,
                                 (x * vy - y * vx) / rho**2,
                                 (rho * vz - z * drho) / r**2,
                                 (rho * drho + z * vz) / r)
                    for actual, value in zip(polar.coordinates, reference):
                        self.assertAlmostEqual(actual, value, delta=1e-12)
                    if speed:
                        self.assertNotEqual(cart.coordinates[3:], (0., 0., 0.))
                    else:
                        self.assertEqual(cart.coordinates[3:], (0., 0., 0.))
                        self.assertEqual(polar.coordinates[3:], (0., 0., 0.))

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
