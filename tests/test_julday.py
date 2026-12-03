# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import unittest

import swisseph


class JuldayTests(unittest.TestCase):

    def test_defaults(self):
        self.assertEqual(swisseph.julday(2000, 1, 1), 2451545.0)

    def test_gregorian_date(self):
        result = swisseph.julday(
            2002,
            1,
            1,
            0.0,
            swisseph.constants.SE_GREG_CAL,
        )

        self.assertEqual(result, 2452275.5)

    def test_invalid_calendar(self):
        message = "cal must be constants.SE_JUL_CAL or constants.SE_GREG_CAL"

        with self.assertRaises(ValueError) as context:
            swisseph.julday(2000, 1, 1, cal=2)

        self.assertEqual(str(context.exception), message)

    def test_julian_date(self):
        result = swisseph.julday(
            2000,
            1,
            1,
            12.0,
            swisseph.constants.SE_JUL_CAL,
        )

        self.assertEqual(result, 2451558.0)

    def test_keywords(self):
        result = swisseph.julday(
            year=2000,
            month=1,
            day=1,
            hour=12.0,
            cal=swisseph.constants.SE_GREG_CAL,
        )

        self.assertEqual(result, 2451545.0)
