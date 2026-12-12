# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import math
import os
import pickle
import subprocess
import sys
import unittest
from unittest.mock import patch
from typing import get_type_hints

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy
from swisseph.types import LocalOccultationResult


DAYLIGHT_CONTACTS = (capi.SE_ECL_VISIBLE | capi.SE_ECL_MAX_VISIBLE |
                     capi.SE_ECL_1ST_VISIBLE | capi.SE_ECL_4TH_VISIBLE |
                     capi.SE_ECL_OCC_BEG_DAYLIGHT | capi.SE_ECL_OCC_END_DAYLIGHT)
DAYLIGHT_TOTAL = (DAYLIGHT_CONTACTS | capi.SE_ECL_TOTAL |
                  capi.SE_ECL_2ND_VISIBLE | capi.SE_ECL_3RD_VISIBLE)


class LunOccultWhenLocTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(capi.swe_close)

    def test_solar_magnitude_and_saros(self):
        result = swisseph.lun_occult_when_loc(
            2460400, capi.SE_SUN, (-96.8, 32.8, 130),
            flags=capi.SEFLG_MOSEPH,
        )
        self.assertTrue(result.return_flags & capi.SE_ECL_TOTAL)
        self.assertAlmostEqual(result.attributes[8], result.attributes[1])
        self.assertAlmostEqual(result.attributes[8], 1.05672765, places=6)
        self.assertEqual(result.attributes[9:11], (139.0, 30.0))

    def test_occulted_object_rise_during_occultation(self):
        site = (0, -20, 0)
        result = swisseph.lun_occult_when_loc(
            2460027, capi.SE_VENUS, site,
            flags=capi.SEFLG_MOSEPH, one_try=True,
        )
        self.assertGreater(result.return_flags, 0)
        first, last, rising = result.julian_days[1], result.julian_days[4], result.julian_days[5]
        self.assertLess(first, rising)
        self.assertLess(rising, last)
        code, _, expected_rise, message = capi.swe_rise_trans(
            first - 0.1, capi.SE_VENUS, "",
            capi.SEFLG_MOSEPH | capi.SEFLG_EQUATORIAL | capi.SEFLG_TOPOCTR,
            capi.SE_CALC_RISE | capi.SE_BIT_DISC_BOTTOM, site, 0, 0,
        )
        self.assertEqual(code, 0, message)
        self.assertAlmostEqual(rising, expected_rise, places=7)
        self.assertEqual(result.attributes[8:11], (0.0, 0.0, 0.0))

    def test_named_result(self):
        fn = swisseph.lun_occult_when_loc
        self.assertIs(get_type_hints(fn)["return"], LocalOccultationResult)
        site = (-96.8, 32.8, 130)
        for backwards in (False, True):
            with self.subTest(backwards=backwards):
                result = fn(2460400, capi.SE_SUN, site,
                            flags=capi.SEFLG_MOSEPH, backwards=backwards)
                code, star, times, attributes, message = capi.swe_lun_occult_when_loc(
                    2460400, capi.SE_SUN, "", capi.SEFLG_MOSEPH, site, int(backwards))
                expected = (code, times[:7], attributes[:11], None, message)
                self.assertIs(type(result), LocalOccultationResult)
                self.assertEqual((result.return_flags, result.julian_days, result.attributes,
                                  result.star_name, result.message), expected)
                self.assertEqual(tuple(result), expected)
                self.assertEqual((len(times), len(attributes)), (10, 20))
                self.assertEqual(hash(result), hash(expected))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), LocalOccultationResult)
                self.assertEqual(restored, result)
        result = fn(2460400, capi.SE_MARS, (8, 47, 400),
                    flags=capi.SEFLG_MOSEPH, one_try=True)
        self.assertEqual(result.return_flags, 0)
        self.assertGreater(result.julian_days[0], 2460400)
        with patch.object(capi, "swe_lun_occult_when_loc",
                          return_value=(0, "Star,abc", (1.0,) * 10,
                                        (2.0,) * 20, "warning")):
            result = fn(2451545, "Star", (0, 0, 0), one_try=True)
            self.assertEqual((result.star_name, result.message), ("Star,abc", "warning"))

    def test_solar_eclipse_in_both_directions(self):
        site = (-96.8, 32.8, 130)
        for backwards, expected in (
            (False, DAYLIGHT_TOTAL),
            (True, DAYLIGHT_CONTACTS | capi.SE_ECL_PARTIAL),
        ):
            with self.subTest(backwards=backwards):
                code, name, times, attr, message = capi.swe_lun_occult_when_loc(
                    2460400, capi.SE_SUN, "", capi.SEFLG_MOSEPH, site, int(backwards)
                )
                self.assertEqual((code, name, message), (expected, "", ""))
                self.assertEqual((len(times), len(attr)), (10, 20))
                self.assertEqual(times[0] < 2460400, backwards)
                self.assertEqual(
                    swisseph.lun_occult_when_loc(
                        tjd_start=2460400, body=capi.SE_SUN, geopos=site,
                        flags=capi.SEFLG_MOSEPH, backwards=backwards,
                    ),
                    (code, times[:7], attr[:11], None, message),
                )
                self.assertEqual(legacy.lun_occult_when_loc(
                    tjdut=2460400, body=legacy.SUN, geopos=site,
                    flags=legacy.FLG_MOSEPH, backwards=int(backwards),
                ), (code, times, attr))
        # Dallas maximum rounded to a hundredth of a day (Moshier,
        # libswe 2.10.04). Allow one unit of the rounded reference.
        self.assertAlmostEqual(
            swisseph.lun_occult_when_loc(2460400, capi.SE_SUN, site,
                                         flags=capi.SEFLG_MOSEPH)[1][0],
            2460409.28, delta=0.01,
        )

    def test_one_try_without_occultation(self):
        args = (2460400, capi.SE_MARS, "", capi.SEFLG_MOSEPH, (8, 47, 400))
        code, name, times, attr, message = capi.swe_lun_occult_when_loc(
            *args, capi.SE_ECL_ONE_TRY
        )
        self.assertEqual((code, name), (0, ""))
        self.assertGreater(times[0], args[0])
        self.assertEqual(swisseph.lun_occult_when_loc(
            args[0], args[1], args[4], flags=args[3], one_try=True
        ), (code, times[:7], attr[:11], None, message))
        self.assertEqual(legacy.lun_occult_when_loc(
            args[0], args[1], args[4], args[3], capi.SE_ECL_ONE_TRY
        ), (code, times, attr))

    def test_error_validation_and_preservation(self):
        code, name, times, attr, message = capi.swe_lun_occult_when_loc(
            2451545, capi.SE_SUN, "", capi.SEFLG_MOSEPH, (0, 0, 25001), 0
        )
        self.assertEqual((code, name, times, attr), (-1, "", (0.0,) * 10, (0.0,) * 20))
        self.assertIn("25000", message)
        with self.assertRaises(legacy.Error) as raised:
            legacy.lun_occult_when_loc(2451545, legacy.SUN, (0, 0, 25001),
                                       legacy.FLG_MOSEPH)
        self.assertEqual(str(raised.exception), "swisseph.lun_occult_when_loc: " + message)
        with patch.object(capi, "swe_lun_occult_when_loc",
                          return_value=(-1, "star,abc", (1.0,) * 10, (2.0,) * 20, "failure")):
            with self.assertRaises(swisseph.SwissEphemerisError) as raised:
                swisseph.lun_occult_when_loc(2451545, "star", (0, 0, 0))
        error = raised.exception
        self.assertEqual((error.return_code, error.star, error.xx, error.attributes, error.serr),
                         (-1, "star,abc", (1.0,) * 10, (2.0,) * 20, "failure"))
        for position in (None, (0, 0), (0, "x", 0)):
            with self.subTest(position=position), self.assertRaises(TypeError):
                capi.swe_lun_occult_when_loc(2451545, 0, "", 4, position, 0)
        for position in ((0, 91, 0), (0, 0, 25001), (float("nan"), 0, 0)):
            with self.subTest(position=position), self.assertRaises(ValueError):
                swisseph.lun_occult_when_loc(2451545, 0, position)
        with self.assertRaises(TypeError):
            swisseph.lun_occult_when_loc(2451545, 0, (0, 0, 0), one_try=1)
        with self.assertRaises(ValueError):
            capi.swe_lun_occult_when_loc(2451545, 0, "x\0y", 4, (0, 0, 0), 0)

    def test_legacy_preserves_native_attributes_around_one(self):
        # SWE-016: exercise the two historical limits independently.
        below = math.nextafter(1., 0.)
        above = math.nextafter(1., math.inf)
        times = (2451545.,) + (0.,) * 9
        code = capi.SE_ECL_TOTAL | capi.SE_ECL_VISIBLE
        for magnitude in (below, 1., above):
            for obscuration in (below, 1., above):
                attr = (magnitude, 1.7, obscuration) + (0.25,) * 17
                with self.subTest(attr=attr[:3]), patch.object(
                        capi, "swe_lun_occult_when_loc",
                        return_value=(code, "", times, attr, "")):
                    result = legacy.lun_occult_when_loc(2451545, 0, (0, 0, 0))
                    self.assertIs(type(result[2]), tuple)
                    self.assertEqual(result, (code, times, attr))

    def test_total_events_swe_016(self):
        # All contacts and maximum visible in daylight. Compare the full
        # legacy buffers and all retained Python fields with the C API.
        for body, site, start, day in (
            # Dallas, 2024-04-08 and Zurich, 2025-09-19 (UT midnight).
            (capi.SE_SUN, (-96.8, 32.8, 130), 2460400, 2460408.5),
            (capi.SE_VENUS, (8.55, 47.37, 400), 2460676.5, 2460937.5),
        ):
            with self.subTest(body=body):
                code, name, times, attr, message = capi.swe_lun_occult_when_loc(
                    start, body, "", capi.SEFLG_MOSEPH, site, 0)
                self.assertEqual((code, name, message), (DAYLIGHT_TOTAL, "", ""))
                self.assertEqual((len(times), len(attr)), (10, 20))
                self.assertLessEqual(day, times[0])
                self.assertLess(times[0], day + 1)
                self.assertGreater(attr[0], 1)
                self.assertGreater(attr[2], 1)
                self.assertEqual(
                    swisseph.lun_occult_when_loc(start, body, site,
                                                 flags=capi.SEFLG_MOSEPH),
                    (code, times[:7], attr[:11], None, message))
                self.assertEqual(
                    legacy.lun_occult_when_loc(start, body, site,
                                               legacy.FLG_MOSEPH),
                    (code, times, attr))

    def test_star_in_fresh_process(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris star and planetary data unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = """
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

code, _, message = capi.swe_calc(2451545, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(code & capi.SEFLG_SWIEPH and not message)
raw = capi.swe_lun_occult_when_loc(2451545, 0, "Spica", capi.SEFLG_MOSEPH, (8, 47, 400), capi.SE_ECL_ONE_TRY)
# SE_ECL_ONE_TRY: no occultation at the next conjunction, so status 0.
check(raw[0] == 0 and raw[1] == "Spica,alVir", raw)
result = swisseph.lun_occult_when_loc(2451545, "Spica", (8, 47, 400), flags=capi.SEFLG_MOSEPH, one_try=True)
check(result == (raw[0], raw[2][:7], raw[3][:11], raw[1], raw[4]), (raw, result))
check(result.star_name == raw[1] and result.return_flags == raw[0])

# Spica, New York, 2024-07-14 UT. A point source has no disc area.
site = (-74, 40, 0)
code, name, times, attr, message = capi.swe_lun_occult_when_loc(
    2460400, 0, "Spica", capi.SEFLG_MOSEPH, site, 0)
expected = (capi.SE_ECL_TOTAL | capi.SE_ECL_VISIBLE | capi.SE_ECL_MAX_VISIBLE |
            capi.SE_ECL_1ST_VISIBLE | capi.SE_ECL_2ND_VISIBLE)
check((code, name, message) == (expected, "Spica,alVir", ""), code, name, message)
check(attr[:3] == (1., 0., 1.), attr)
check(swisseph.lun_occult_when_loc(2460400, "Spica", site, flags=capi.SEFLG_MOSEPH)
      == (code, times[:7], attr[:11], name, message))
check(legacy.lun_occult_when_loc(2460400, "Spica", site, legacy.FLG_MOSEPH)
      == (code, times, attr))
"""
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)

    def test_legacy_topo_before_altitude_error(self):
        script = """
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd, site = 2451545.0, (8.55, 47.37, 25001)
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(-70, -30, 0)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
try:
    legacy.lun_occult_when_loc(jd, legacy.SUN, site, flags)
except legacy.Error:
    pass
else:
    raise AssertionError("expected altitude error")
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
capi.swe_set_topo(*site)
check(before != after and after == capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1])
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)
