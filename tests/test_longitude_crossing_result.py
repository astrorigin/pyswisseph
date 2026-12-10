# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import unittest
from typing import get_type_hints
from unittest.mock import patch

import swisseph
from swisseph import capi
from swisseph.types import LongitudeCrossingResult


class LongitudeCrossingResultTests(unittest.TestCase):
    def test_named_result(self):
        for name in ("solcross", "solcross_ut", "mooncross", "mooncross_ut"):
            fn = getattr(swisseph, name)
            raw_fn = getattr(capi, "swe_" + name)
            self.assertIs(get_type_hints(fn)["return"], LongitudeCrossingResult)
            for extra in (0, capi.SEFLG_EQUATORIAL):
                with self.subTest(function=name, flags=extra):
                    flags = capi.SEFLG_MOSEPH | extra
                    result = fn(90, 2451545, flags=flags)
                    raw = raw_fn(90, 2451545, flags)
                    self.assertIs(type(result), LongitudeCrossingResult)
                    jd, message = result
                    self.assertEqual((result.julian_day, result.message), raw)
                    self.assertEqual((jd, message), raw)
                    self.assertEqual(result[0], jd)
                    self.assertEqual(hash(result), hash(raw))
                    restored = pickle.loads(pickle.dumps(result))
                    self.assertIs(type(restored), LongitudeCrossingResult)
                    self.assertEqual(restored, result)

    def test_warnings_and_errors(self):
        for name in ("solcross", "solcross_ut", "mooncross", "mooncross_ut"):
            fn = getattr(swisseph, name)
            with self.subTest(function=name):
                with patch.object(capi, "swe_" + name,
                                  return_value=(2451546.0, "warning")):
                    result = fn(90, 2451545)
                    self.assertEqual((result.julian_day, result.message),
                                     (2451546.0, "warning"))
                with patch.object(capi, "swe_" + name,
                                  return_value=(2451544.5, "failure")):
                    with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                        fn(90, 2451545)
                    self.assertEqual((caught.exception.return_code, caught.exception.xx,
                                      caught.exception.serr),
                                     (-1, (2451544.5,), "failure"))
