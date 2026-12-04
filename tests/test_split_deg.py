# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest

import swisseph
from swisseph import capi, legacy


class SplitDegTests(unittest.TestCase):
    def test_rounding_and_layers(self):
        cases = (
            (0, (123, 7, 22, 0.8, 1)),
            (capi.SE_SPLIT_DEG_ROUND_SEC, (123, 7, 23, 0.0, 1)),
            (capi.SE_SPLIT_DEG_ROUND_MIN, (123, 7, 0, 0.0, 1)),
            (capi.SE_SPLIT_DEG_ROUND_DEG, (123, 0, 0, 0.0, 1)),
            (capi.SE_SPLIT_DEG_ZODIACAL, (3, 7, 22, 0.8, 4)),
            (capi.SE_SPLIT_DEG_NAKSHATRA, (3, 7, 22, 0.8, 9)),
        )
        for flags, expected in cases:
            with self.subTest(flags=flags):
                raw = capi.swe_split_deg(123.123, flags)
                self.assertEqual(raw[:3], expected[:3])
                self.assertAlmostEqual(raw[3], expected[3])
                self.assertEqual(raw[4], expected[4])
                self.assertEqual(swisseph.split_deg(degree=123.123, flags=flags), raw)
                self.assertEqual(legacy.split_deg(degree=123.123, roundflag=flags), raw)
                self.assertTrue(all(isinstance(raw[i], int) for i in (0, 1, 2, 4)))
                self.assertIsInstance(raw[3], float)
        self.assertEqual(swisseph.split_deg(123.123), capi.swe_split_deg(123.123, 0))

    def test_boundaries_and_priorities(self):
        sec = capi.SE_SPLIT_DEG_ROUND_SEC
        zodiac = capi.SE_SPLIT_DEG_ZODIACAL
        nak = capi.SE_SPLIT_DEG_NAKSHATRA
        keep_sign = capi.SE_SPLIT_DEG_KEEP_SIGN
        keep_degree = capi.SE_SPLIT_DEG_KEEP_DEG
        self.assertEqual(swisseph.split_deg(29.999999, flags=zodiac | sec), (0, 0, 0, 0.0, 1))
        self.assertEqual(swisseph.split_deg(29.999999, flags=zodiac | sec | keep_sign),
                         (29, 59, 59, 0.0, 0))
        self.assertEqual(swisseph.split_deg(10.999999, flags=sec | keep_degree),
                         (10, 59, 59, 0.0, 1))
        self.assertEqual(swisseph.split_deg(359.999999, flags=zodiac | sec), (0, 0, 0, 0.0, 0))
        self.assertEqual(swisseph.split_deg(359.999999, flags=nak | sec)[4], 0)
        self.assertEqual(swisseph.split_deg(123.123, flags=nak | zodiac),
                         swisseph.split_deg(123.123, flags=nak))
        self.assertEqual(swisseph.split_deg(123.123, flags=sec | capi.SE_SPLIT_DEG_ROUND_MIN |
                                             capi.SE_SPLIT_DEG_ROUND_DEG), (123, 0, 0, 0.0, 1))
        self.assertEqual(swisseph.split_deg(29.999999, flags=zodiac | sec | keep_degree | keep_sign),
                         swisseph.split_deg(29.999999, flags=zodiac | sec | keep_degree))

    def test_negative_angles(self):
        normal = swisseph.split_deg(-123.123)
        self.assertEqual((normal[0], normal[1], normal[2], normal[4]), (123, 7, 22, -1))
        self.assertEqual(swisseph.split_deg(-123.123, flags=capi.SE_SPLIT_DEG_NAKSHATRA), normal)
        zodiac = swisseph.split_deg(-123.123, flags=capi.SE_SPLIT_DEG_ZODIACAL)
        self.assertEqual((zodiac[0], zodiac[1], zodiac[2], zodiac[4]), (3, 7, 22, 4))

    def test_validation(self):
        for value in (float('nan'), float('inf'), -float('inf'), 2**31, -(2**31)):
            with self.assertRaises(ValueError):
                swisseph.split_deg(value)
        for value in (2**31 - 1, -(2**31 - 1)):
            self.assertEqual(swisseph.split_deg(value), capi.swe_split_deg(value, 0))
        with self.assertRaises(OverflowError):
            swisseph.split_deg(10**1000)
        for value in ('123', b'123'):
            with self.assertRaises(TypeError):
                swisseph.split_deg(value)
        with self.assertRaises(OverflowError):
            swisseph.split_deg(0, flags=2**31)
        with self.assertRaises(TypeError):
            swisseph.split_deg(0, flags=1.5)
        with self.assertRaises(TypeError):
            swisseph.split_deg(0, 0)
        with self.assertRaises(TypeError):
            capi.swe_split_deg(ddeg=0, roundflag=0)
        with self.assertRaises(TypeError):
            legacy.split_deg(0)
        with self.assertRaises(TypeError):
            legacy.split_deg(degree=0, flags=0)

    def test_sheoran_in_fresh_process(self):
        script = '''
from swisseph import capi, split_deg, legacy
flag = capi.SE_SPLIT_DEG_NAKSHATRA
capi.swe_set_sid_mode(capi.SE_SIDM_FAGAN_BRADLEY, 0, 0)
before = split_deg(0, flags=flag)
capi.swe_set_sid_mode(capi.SE_SIDM_TRUE_SHEORAN, 0, 0)
after = split_deg(0, flags=flag)
assert before[:3] == (0, 0, 0), before
assert after[:2] == (3, 19) or after[:2] == (3, 20), after
assert after != before and after == capi.swe_split_deg(0, flag)
assert after == legacy.split_deg(0, flag)
'''
        subprocess.run([sys.executable, '-c', script], check=True)
