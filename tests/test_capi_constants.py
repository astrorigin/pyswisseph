# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi, constants


class ConstantTests(unittest.TestCase):
    def test_documentation_matches_exports(self):
        exports = sorted(name for name in vars(capi) if name.isupper())
        self.assertEqual(list(capi._constant_docs), exports)
        self.assertEqual(
            [name for name in constants.__all__ if name.isupper()], exports
        )
        for name in exports:
            with self.subTest(name=name):
                doc = capi._constant_docs[name]
                self.assertIsInstance(doc, str)
                self.assertTrue(doc.strip())
                self.assertIs(getattr(constants, name), getattr(capi, name))
        self.assertNotIn("_constant_docs", vars(constants))

    def test_describe(self):
        self.assertIn("describe", constants.__all__)
        self.assertEqual(constants.describe("SE_MARS"), "Body identifier for Mars.")
        self.assertEqual(
            constants.describe(name="SEFLG_SPEED"), capi._constant_docs["SEFLG_SPEED"]
        )
        with self.assertRaises(KeyError):
            constants.describe("se_mars")

    def test_representative_values_and_types(self):
        examples = {
            "SE_MARS": 4,
            "SE_AUNIT_TO_KM": 149597870.700,
            "SE_FNAME_DE441": "de441.eph",
        }
        for name, expected in examples.items():
            with self.subTest(name=name):
                actual = getattr(capi, name)
                self.assertIs(type(actual), type(expected))
                self.assertEqual(actual, expected)
