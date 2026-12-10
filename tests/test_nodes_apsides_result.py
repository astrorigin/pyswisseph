# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import unittest
from typing import get_type_hints
from unittest.mock import patch

import swisseph
from swisseph import capi, legacy, types
from swisseph.types import NodesApsidesResult


class NodesApsidesResultTests(unittest.TestCase):
    def test_named_results(self):
        methods = (capi.SE_NODBIT_MEAN, capi.SE_NODBIT_OSCU,
                   capi.SE_NODBIT_OSCU | capi.SE_NODBIT_FOPOINT)
        flags_list = (
            (0, types.SphericalCoordinates),
            (capi.SEFLG_SPEED3, types.SphericalCoordinates),
            (capi.SEFLG_SPEED, types.SphericalCoordinates),
            (capi.SEFLG_EQUATORIAL | capi.SEFLG_RADIANS,
             types.EquatorialCoordinates),
            (capi.SEFLG_XYZ | capi.SEFLG_SPEED, types.CartesianCoordinates),
        )
        for name in ("nod_aps", "nod_aps_ut"):
            fn = getattr(swisseph, name)
            raw_fn = getattr(capi, "swe_" + name)
            self.assertIs(get_type_hints(fn)["return"], NodesApsidesResult)
            for method in methods:
                for extra, coord_type in flags_list:
                    flags = capi.SEFLG_MOSEPH | extra
                    with self.subTest(function=name, method=method, flags=flags):
                        result = fn(2451545, capi.SE_MARS, method=method, flags=flags)
                        raw = raw_fn(2451545, capi.SE_MARS, flags, method)
                        self.assertIs(type(result), NodesApsidesResult)
                        self.assertEqual(result, raw)
                        code, asc, desc, peri, aphe, message = result
                        self.assertEqual((result.return_code, result.ascending_node,
                                          result.descending_node, result.periapsis,
                                          result.apoapsis_or_second_focus,
                                          result.message), raw)
                        self.assertEqual((code, asc, desc, peri, aphe, message), raw)
                        self.assertEqual(result[4], aphe)
                        historical = getattr(legacy, name)(
                            2451545, capi.SE_MARS, method=method, flags=flags,
                        )
                        self.assertEqual(historical, raw[1:5])
                        for vector, native, old in zip(result[1:5], raw[1:5], historical):
                            self.assertIs(type(vector), coord_type)
                            self.assertIs(type(native), tuple)
                            self.assertIs(type(old), tuple)
                            if not flags & capi.SEFLG_SPEED:
                                self.assertEqual(vector[3:], (0.0,) * 3)
                        self.assertEqual(hash(result), hash(raw))
                        restored = pickle.loads(pickle.dumps(result))
                        self.assertIs(type(restored), NodesApsidesResult)
                        self.assertEqual(restored, result)

    def test_missing_earth_nodes_and_integer_protocol(self):
        class Flags:
            calls = 0

            def __index__(self):
                self.calls += 1
                return capi.SEFLG_MOSEPH | capi.SEFLG_XYZ

        for fn in (swisseph.nod_aps, swisseph.nod_aps_ut):
            flags = Flags()
            result = fn(2451545, capi.SE_EARTH, flags=flags)
            self.assertEqual(flags.calls, 1)
            for node in (result.ascending_node, result.descending_node):
                self.assertIs(type(node), types.CartesianCoordinates)
                self.assertEqual(node, (0.0,) * 6)

    def test_warnings_and_errors(self):
        positions = tuple((float(n),) * 6 for n in range(1, 5))
        for name in ("nod_aps", "nod_aps_ut"):
            fn = getattr(swisseph, name)
            with self.subTest(function=name):
                with patch.object(capi, "swe_" + name,
                                  return_value=(0, *positions, "warning")):
                    result = fn(2451545, capi.SE_MARS)
                    self.assertEqual((result.return_code, result.message), (0, "warning"))
                    self.assertEqual(tuple(result[1:5]), positions)
                with patch.object(capi, "swe_" + name,
                                  return_value=(-1, *positions, "failure")):
                    with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                        fn(2451545, capi.SE_MARS)
                    self.assertEqual((caught.exception.return_code, caught.exception.xx,
                                      caught.exception.serr), (-1, positions, "failure"))
