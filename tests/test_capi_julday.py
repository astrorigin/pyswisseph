# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

from swisseph import capi


class CapiJuldayTests(unittest.TestCase):

    def test_gregorian_date(self):
        result = capi.swe_julday(2002, 1, 1, 0.0, capi.SE_GREG_CAL)

        self.assertEqual(result, 2452275.5)

    def test_julian_date(self):
        result = capi.swe_julday(2000, 1, 1, 12.0, capi.SE_JUL_CAL)

        self.assertEqual(result, 2451558.0)

    def test_rejects_keywords(self):
        with self.assertRaises(TypeError):
            capi.swe_julday(
                year=2000,
                month=1,
                day=1,
                hour=12.0,
                gregflag=capi.SE_GREG_CAL,
            )

    def test_rejects_missing_argument(self):
        with self.assertRaises(TypeError):
            capi.swe_julday(2000, 1, 1, 12.0)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            capi.swe_julday("2000", 1, 1, 12.0, capi.SE_GREG_CAL)
