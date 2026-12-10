# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import importlib
import pickle
import unittest
from typing import get_type_hints

import swisseph
from swisseph import types


class PublicTypesTests(unittest.TestCase):
    def test_public_module_and_exports(self):
        self.assertIs(types, swisseph.types)
        self.assertIs(types, importlib.import_module("swisseph.types"))
        self.assertIn("types", swisseph.__all__)
        namespace = {}
        exec("from swisseph import *", namespace)
        self.assertIs(namespace["types"], types)

    def test_result_identity_and_annotation(self):
        result = swisseph.calc(2451545, swisseph.constants.SE_SUN,
                               swisseph.constants.SEFLG_MOSEPH)
        self.assertIs(type(result), types.CalculationResult)
        self.assertIs(get_type_hints(swisseph.calc)["return"],
                      types.CalculationResult)
        self.assertIsInstance(result, tuple)

    def test_renamed_result_fields_preserve_tuple_contract(self):
        contracts = (
            (types.RiseTransitResult,
             ("return_code", "julian_day", "star_name", "message")),
            (types.HeliacalSearchResult,
             ("return_code", "julian_days", "atmosphere", "observer", "message")),
            (types.UtcToJdResult, ("return_code", "julian_days", "message")),
            (types.DeltaTResult, ("duration_days", "message")),
            (types.EphemerisFileData,
             ("path", "start_julian_day", "end_julian_day", "jpl_de_number")),
            (types.HousesWithSpeedsResult,
             ("return_code", "cusps", "ascmc", "cusp_speeds", "ascmc_speeds",
              "message")),
            (types.GlobalOccultationResult,
             ("return_flags", "julian_days", "star_name", "message")),
            (types.LocalOccultationResult,
             ("return_flags", "julian_days", "attributes", "star_name", "message")),
            (types.LocalLunarEclipseResult,
             ("return_flags", "julian_days", "attributes", "message")),
            (types.LocalSolarEclipseResult,
             ("return_flags", "julian_days", "attributes", "message")),
            (types.LunarEclipseSearchResult,
             ("return_flags", "julian_days", "message")),
            (types.SolarEclipseSearchResult,
             ("return_flags", "julian_days", "message")),
        )
        for cls, fields in contracts:
            with self.subTest(result=cls.__name__):
                original = tuple(range(len(fields)))
                value = cls(*original)
                self.assertEqual(cls._fields, fields)
                self.assertEqual(tuple(value), original)
                restored = pickle.loads(pickle.dumps(value))
                self.assertIs(type(restored), cls)
                self.assertEqual(restored, value)
                self.assertEqual(tuple(restored._asdict().items()),
                                 tuple(zip(fields, original)))
                for field, expected in zip(fields, original):
                    self.assertEqual(getattr(restored, field), expected)
                    self.assertEqual(getattr(value._replace(**{field: 99}), field), 99)
