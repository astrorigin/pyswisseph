# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiVersionTests(unittest.TestCase):

    def test_returns_version(self):
        result = capi.swe_version()

        self.assertIsInstance(result, str)
        self.assertTrue(result)

    def test_rejects_arguments(self):
        with self.assertRaises(TypeError):
            capi.swe_version(None)
