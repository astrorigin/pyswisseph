# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
import unittest

import swisseph
from swisseph import capi, legacy


class GetLibraryPathTests(unittest.TestCase):
    def test_result(self):
        path = capi.swe_get_library_path()
        self.assertIsInstance(path, str)
        self.assertEqual(swisseph.get_library_path(), path)
        self.assertEqual(legacy.get_library_path(), path)
        if path and len(os.fsencode(path)) < 255:
            self.assertTrue(os.path.isfile(path), path)

    def test_rejects_arguments(self):
        for function in (
            capi.swe_get_library_path,
            swisseph.get_library_path,
            legacy.get_library_path,
        ):
            with self.subTest(function=function):
                with self.assertRaises(TypeError):
                    function(1)
                with self.assertRaises(TypeError):
                    function(path=1)
