# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


class VersionTests(unittest.TestCase):

    def test_version(self):
        result = swisseph.version()

        self.assertIsInstance(result, str)
        self.assertTrue(result)
        self.assertEqual(result, swisseph.capi.swe_version())
