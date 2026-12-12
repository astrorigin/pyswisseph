# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import io
import os
import pickle
import re
import runpy
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from typing import get_type_hints

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy
from swisseph.types import RiseTransitResult


EVENTS = {"SE_CALC_RISE": capi.SE_CALC_RISE, "SE_CALC_SET": capi.SE_CALC_SET,
          "SE_CALC_MTRANSIT": capi.SE_CALC_MTRANSIT,
          "SE_CALC_ITRANSIT": capi.SE_CALC_ITRANSIT}
# Every SE_BIT_* option libswe documents for SE_CALC_RISE and SE_CALC_SET
# only (swephexp.h), in the order the error message names them.
RISE_SET_OPTIONS = (
    "SE_BIT_GEOCTR_NO_ECL_LAT", "SE_BIT_DISC_CENTER", "SE_BIT_NO_REFRACTION",
    "SE_BIT_CIVIL_TWILIGHT", "SE_BIT_NAUTIC_TWILIGHT", "SE_BIT_ASTRO_TWILIGHT",
    "SE_BIT_DISC_BOTTOM", "SE_BIT_FIXED_DISC_SIZE", "SE_BIT_FORCE_SLOW_METHOD",
)
SEVERAL_EVENTS = ("event must select at most one of SE_CALC_RISE, "
                  "SE_CALC_SET, SE_CALC_MTRANSIT and SE_CALC_ITRANSIT")
PYTHON_FUNCTIONS = ("rise_trans", "rise_trans_true_hor")


class RiseTransTests(unittest.TestCase):
    def test_named_results_for_both_functions(self):
        site = (8.55, 47.37, 400)
        for name in ("rise_trans", "rise_trans_true_hor"):
            fn = getattr(swisseph, name)
            with self.subTest(function=name):
                self.assertIs(get_type_hints(fn)["return"], RiseTransitResult)
                result = fn(2460482.5, capi.SE_SUN, capi.SE_CALC_RISE,
                            site, flags=capi.SEFLG_MOSEPH)
                self.assertIs(type(result), RiseTransitResult)
                code, time, star, message = result
                self.assertEqual((result.return_code, result.julian_day,
                                  result.star_name, result.message),
                                 (code, time, star, message))
                self.assertEqual(result[1], time)
                self.assertIsNone(star)
                self.assertEqual(hash(result), hash(tuple(result)))
                restored = pickle.loads(pickle.dumps(result))
                self.assertIs(type(restored), RiseTransitResult)
                self.assertEqual(restored, result)

                with patch.object(capi, "swe_" + name,
                                  return_value=(0, "Spica,alVir", 42.0, "warning")):
                    result = fn(2451545, "Spica", 1, site)
                    self.assertEqual(result, (0, 42.0, "Spica,alVir", "warning"))
                    self.assertEqual((result.star_name, result.message),
                                     ("Spica,alVir", "warning"))
                with patch.object(capi, "swe_" + name,
                                  return_value=(-2, None, 0.0, "no event")):
                    result = fn(2451545, capi.SE_SUN, 1, site)
                    self.assertEqual((result.return_code, result.julian_day, result.message),
                                     (-2, 0.0, "no event"))
                with patch.object(capi, "swe_" + name,
                                  return_value=(-1, "Star,abc", 123.0, "failed")):
                    with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                        fn(2451545, "Star", 1, site)
                    self.assertEqual((caught.exception.return_code, caught.exception.xx,
                                      caught.exception.star, caught.exception.serr),
                                     (-1, (123.0,), "Star,abc", "failed"))

    def test_rise_set_calculation_flags_match_capi(self):
        """SWE-026: preserve the native method and its event time."""
        self.addCleanup(capi.swe_close)
        capi.swe_set_ephe_path(None)
        site = (10.0, 50.0, 0.0)
        for jd, event in ((2460735.5, capi.SE_CALC_SET),
                          (2460919.5, capi.SE_CALC_RISE)):
            for extra in (0, capi.SEFLG_TRUEPOS, capi.SEFLG_NONUT):
                flags = capi.SEFLG_MOSEPH | extra
                for name, rsmi, horizon in (
                    ("rise_trans", event, ()),
                    ("rise_trans", event | capi.SE_BIT_FORCE_SLOW_METHOD, ()),
                    ("rise_trans_true_hor", event, (0.0,)),
                ):
                    with self.subTest(jd=jd, function=name, rsmi=rsmi, flags=flags):
                        raw = getattr(capi, "swe_" + name)(
                            jd, capi.SE_SUN, None, flags, rsmi, site, 0, 0, *horizon)
                        code, star, time, message = raw
                        self.assertEqual((code, star, message), (0, None, ""))
                        self.assertGreater(time, jd)
                        self.assertLess(time, jd + 1)
                        self.assertEqual(getattr(swisseph, name)(
                            jd, capi.SE_SUN, rsmi, site, flags=flags),
                            (0, time, None, ""))
                        self.assertEqual(getattr(legacy, name)(
                            jd, legacy.SUN, rsmi, site, flags=flags),
                            (0, (time,) + (0.0,) * 9))

    def test_events_and_layers(self):
        site = (8.55, 47.37, 400)
        for event in (0, capi.SE_CALC_RISE, capi.SE_CALC_SET,
                      capi.SE_CALC_MTRANSIT, capi.SE_CALC_ITRANSIT,
                      capi.SE_CALC_RISE | capi.SE_BIT_NO_REFRACTION,
                      capi.SE_CALC_RISE | capi.SE_BIT_CIVIL_TWILIGHT):
            with self.subTest(event=event):
                code, name, time, message = capi.swe_rise_trans(
                    2460482.5, capi.SE_SUN, None, capi.SEFLG_MOSEPH, event, site, 0, 10
                )
                self.assertEqual(code, 0, message)
                self.assertIsNone(name)
                self.assertGreater(time, 2460482.5)
                self.assertLess(time, 2460484)
                self.assertEqual(swisseph.rise_trans(
                    tjd_ut=2460482.5, body=capi.SE_SUN, event=event, geopos=site,
                    pressure=0, temperature=10, flags=capi.SEFLG_MOSEPH
                ), (code, time, None, message))
                self.assertEqual(legacy.rise_trans(
                    tjdut=2460482.5, body=legacy.SUN, rsmi=event, geopos=site,
                    atpress=0, attemp=10, flags=legacy.FLG_MOSEPH
                ), (code, (time,) + (0.0,) * 9))
        sunrise = capi.swe_rise_trans(2460482.5, 0, None, 4, 1, site, 0, 10)[2]
        no_refr = capi.swe_rise_trans(2460482.5, 0, None, 4,
                                      1 | capi.SE_BIT_NO_REFRACTION, site, 0, 10)[2]
        self.assertLess(sunrise, no_refr)

    def test_circumpolar_and_errors(self):
        args = (2460482.5, capi.SE_SUN, None, capi.SEFLG_MOSEPH,
                capi.SE_CALC_RISE, (0, 80, 0), 0, 0)
        code, name, time, message = capi.swe_rise_trans(*args)
        self.assertEqual((code, name, time), (-2, None, 0.0))
        self.assertEqual(swisseph.rise_trans(args[0], args[1], args[4], args[5], flags=args[3]),
                         (code, time, None, message))
        self.assertEqual(legacy.rise_trans(args[0], args[1], args[4], args[5], flags=args[3]),
                         (-2, (time,) + (0.0,) * 9))
        raw = capi.swe_rise_trans(2451545, 999999, None, 4, 4, (0, 0, 0), 0, 0)
        self.assertEqual(raw[0], -1)
        self.assertTrue(raw[3])
        with self.assertRaises(swisseph.SwissEphemerisError) as caught:
            swisseph.rise_trans(2451545, 999999, 4, (0, 0, 0), flags=4)
        self.assertEqual((caught.exception.return_code, caught.exception.star,
                          caught.exception.xx, caught.exception.serr),
                         (raw[0], raw[1], (raw[2],), raw[3]))
        with self.assertRaises(legacy.Error) as caught:
            legacy.rise_trans(2451545, 999999, 4, (0, 0, 0), flags=4)
        self.assertEqual(str(caught.exception), "swisseph.rise_trans: " + raw[3])
        with patch.object(capi, "swe_rise_trans", return_value=(-1, "Star,abc", 123.0, "failed")):
            with self.assertRaises(swisseph.SwissEphemerisError) as caught:
                swisseph.rise_trans(2451545, "Star", 1, (0, 0, 0))
        self.assertEqual((caught.exception.star, caught.exception.xx, caught.exception.serr),
                         ("Star,abc", (123.0,), "failed"))

    def test_swe_025_no_event_without_circumpolar_body(self):
        self.addCleanup(capi.swe_close)
        # SWE-025: -2 means no event found in the search window (about one
        # day), not only a circumpolar body. Each case checks the geometry
        # with the Sun's declination at noon (Moshier, changes by less than
        # 0.3 degrees a day in these cases): culmination altitudes are
        # 90 - lat + dec (upper) and lat + dec - 90 (lower), latitude north.
        message = "rise or set not found for planet 0"
        cases = (
            # 2025-06-21, 62N: the Sun rises and sets but its lower
            # culmination (about -4.6 deg) stays above civil dusk (-6 deg).
            (2460847.5, 62.0, capi.SE_CALC_SET | capi.SE_BIT_CIVIL_TWILIGHT,
             lambda lat, dec: lat + dec - 90 > -6 + 1
             and 90 - lat + dec > 0 > lat + dec - 90),
            # 2025-12-01, 75N, polar night: the upper culmination (about
            # -6.9 deg) stays below the horizon, refraction and disc
            # included (under 1 deg).
            (2461010.5, 75.0, capi.SE_CALC_RISE,
             lambda lat, dec: 90 - lat + dec < -1 - 1),
        )
        for jd, lat, event, geometry in cases:
            site = (10.0, lat, 0.0)
            with self.subTest(jd=jd, lat=lat, event=event):
                flags = capi.SEFLG_MOSEPH | capi.SEFLG_EQUATORIAL
                status, sun, diagnostic = capi.swe_calc_ut(jd + 0.5, capi.SE_SUN, flags)
                self.assertEqual((status, diagnostic), (flags, ""))
                dec = sun[1]
                self.assertTrue(geometry(lat, dec), dec)
                raw = capi.swe_rise_trans(jd, capi.SE_SUN, None,
                                          capi.SEFLG_MOSEPH, event, site, 0, 0)
                self.assertEqual(raw, (-2, None, 0.0, message))
                self.assertEqual(
                    swisseph.rise_trans(jd, capi.SE_SUN, event, site,
                                        flags=capi.SEFLG_MOSEPH),
                    RiseTransitResult(-2, 0.0, None, message))
                self.assertEqual(
                    legacy.rise_trans(jd, legacy.SUN, event, site,
                                      flags=legacy.FLG_MOSEPH),
                    (-2, (0.0,) * 10))
        # Control: on the twilight date the Sun rises and sets at 62N.
        for event in (capi.SE_CALC_RISE, capi.SE_CALC_SET):
            with self.subTest(control=event):
                code, name, time, text = capi.swe_rise_trans(
                    2460847.5, capi.SE_SUN, None, capi.SEFLG_MOSEPH, event,
                    (10.0, 62.0, 0.0), 0, 0)
                self.assertEqual((code, name, text), (0, None, ""))
                self.assertGreater(time, 2460847.5)
                self.assertLess(time, 2460848.5)

    def test_defaults_and_validation(self):
        with patch.object(capi, "swe_rise_trans", return_value=(0, None, 2.0, "")) as call:
            self.assertEqual(swisseph.rise_trans(1, 0, 1, (0, 0, 0)), (0, 2.0, None, ""))
            self.assertEqual(call.call_args.args, (1.0, 0, None, capi.SEFLG_SWIEPH,
                                                  1, (0.0, 0.0, 0.0), 0.0, 0.0))
        for site in ((0, 91, 0), (0, 0, 25001), (0, 0, -501), (float("nan"), 0, 0)):
            with self.subTest(site=site), self.assertRaises(ValueError):
                swisseph.rise_trans(2451545, 0, 1, site)
        with self.assertRaises(ValueError):
            swisseph.rise_trans(2451545, "", 1, (0, 0, 0))
        with self.assertRaises(ValueError):
            capi.swe_rise_trans(2451545, 0, "x\0y", 4, 1, (0, 0, 0), 0, 0)
        with self.assertRaises(TypeError):
            legacy.rise_trans(2451545, True, 1, (0, 0, 0))
        with self.assertRaises(TypeError):
            capi.swe_rise_trans(tjd_ut=2451545, ipl=0, starname=None, epheflag=4,
                                rsmi=1, geopos=(0, 0, 0), atpress=0, attemp=0)

    def assert_rejected(self, name, event, message):
        fn = getattr(swisseph, name)
        with patch.object(capi, "swe_" + name) as call:
            with self.assertRaises(ValueError) as caught:
                fn(2460482.5, capi.SE_MOON, event, (8.55, 47.37, 400))
            self.assertEqual(str(caught.exception), message)
            call.assert_not_called()

    def assert_passed(self, name, event):
        fn = getattr(swisseph, name)
        with patch.object(capi, "swe_" + name,
                          return_value=(0, None, 2.0, "")) as call:
            self.assertEqual(fn(2460482.5, capi.SE_MOON, event,
                                (8.55, 47.37, 400)), (0, 2.0, None, ""))
            passed = call.call_args.args[4]
            self.assertEqual(passed, int(event))
            self.assertIs(type(passed), int)

    def test_swe_024_several_event_bits_rejected(self):
        # SWE-024: libswe picks the event by search method for these masks.
        bits = tuple(EVENTS.values())
        masks = [sum(bit for i, bit in enumerate(bits) if chosen >> i & 1)
                 for chosen in range(16) if bin(chosen).count("1") >= 2]
        self.assertEqual(len(set(masks)), 11)
        masks.append(capi.SE_CALC_RISE | capi.SE_CALC_SET
                     | capi.SE_BIT_HINDU_RISING)
        masks.append(-1)
        for name in PYTHON_FUNCTIONS:
            for event in masks:
                with self.subTest(function=name, event=event):
                    self.assert_rejected(name, event, SEVERAL_EVENTS)

    def test_swe_023_transit_rejects_rise_set_options(self):
        # SWE-023: libswe ignores these options for a transit, except that
        # SE_BIT_GEOCTR_NO_ECL_LAT mixes geopos with a stale observer.
        transits = (capi.SE_CALC_MTRANSIT, capi.SE_CALC_ITRANSIT)
        cases = [(getattr(capi, option), option) for option in RISE_SET_OPTIONS]
        cases.append((capi.SE_BIT_HINDU_RISING,
                      "SE_BIT_GEOCTR_NO_ECL_LAT, SE_BIT_DISC_CENTER, "
                      "SE_BIT_NO_REFRACTION"))
        cases.append((capi.SE_BIT_DISC_BOTTOM | capi.SE_BIT_ASTRO_TWILIGHT,
                      "SE_BIT_ASTRO_TWILIGHT, SE_BIT_DISC_BOTTOM"))
        for name in PYTHON_FUNCTIONS:
            for transit in transits:
                for option, names in cases:
                    with self.subTest(function=name, transit=transit,
                                      option=names):
                        self.assert_rejected(
                            name, transit | option,
                            "a meridian transit does not accept " + names)

    def test_single_events_and_options_pass_unchanged(self):
        options = [getattr(capi, option) for option in RISE_SET_OPTIONS]
        options.append(capi.SE_BIT_HINDU_RISING)
        events = [0, True, *EVENTS.values()]
        # Options with a rise, a set or no event bit (implicit rise).
        events += [event | option for option in options
                   for event in (0, capi.SE_CALC_RISE, capi.SE_CALC_SET)]
        for name in PYTHON_FUNCTIONS:
            for event in events:
                with self.subTest(function=name, event=event):
                    self.assert_passed(name, event)
            for event in ("1", 1.0, None):
                with self.subTest(function=name, event=event):
                    with self.assertRaises(TypeError) as caught:
                        getattr(swisseph, name)(2460482.5, 0, event, (0, 0, 0))
                    self.assertEqual(str(caught.exception),
                                     "event must be an integer")

    def test_event_range_checked_before_bits(self):
        # CAPI parses rsmi as a C int. Out of range is an OverflowError even
        # when the low bits would select several events (2**40 + 3).
        message = "event must be between -2147483648 and 2147483647"
        for name in PYTHON_FUNCTIONS:
            fn = getattr(swisseph, name)
            for event in (2**31, 2**40, 2**40 + 3, 2**40 | capi.SE_CALC_MTRANSIT
                          | capi.SE_BIT_HINDU_RISING, -(2**31) - 1, -(2**40) + 3):
                with self.subTest(function=name, event=event):
                    with patch.object(capi, "swe_" + name) as call:
                        with self.assertRaises(OverflowError) as caught:
                            fn(2460482.5, capi.SE_MOON, event, (8.55, 47.37, 400))
                        self.assertEqual(str(caught.exception), message)
                        call.assert_not_called()
            with self.subTest(function=name, event="limits"):
                # Both limits are in range: the bits are then checked.
                self.assert_rejected(name, 2**31 - 1, SEVERAL_EVENTS)
                self.assert_passed(name, -(2**31))

    def test_undefined_bits_passed_through(self):
        # Documented policy: bits libswe does not define, including the
        # sign bit, are passed unchanged with any event (forward
        # compatibility); only known invalid combinations are rejected.
        for name in PYTHON_FUNCTIONS:
            for undefined in (16, 32, 64, 1 << 16, 1 << 30, -(2**31)):
                for event in (0, *EVENTS.values()):
                    with self.subTest(function=name, event=event | undefined):
                        self.assert_passed(name, event | undefined)

    def test_no_event_bit_computes_the_rise(self):
        # Documented: without an event bit libswe computes the rise with its
        # general search method; rise_trans() may use a faster method for an
        # explicit SE_CALC_RISE.
        site, flags = (8.55, 47.37, 400), capi.SEFLG_MOSEPH
        slow = capi.SE_CALC_RISE | capi.SE_BIT_FORCE_SLOW_METHOD
        for body in (capi.SE_SUN, capi.SE_MOON):
            for options in (0, capi.SE_BIT_HINDU_RISING):
                with self.subTest(body=body, options=options):
                    implicit = swisseph.rise_trans(2460482.5, body, options,
                                                   site, flags=flags)
                    general = swisseph.rise_trans(2460482.5, body,
                                                  slow | options, site,
                                                  flags=flags)
                    fast = swisseph.rise_trans(2460482.5, body,
                                               capi.SE_CALC_RISE | options,
                                               site, flags=flags)
                    self.assertEqual(implicit.return_code, 0)
                    self.assertEqual(implicit, general)
                    # Two search methods for the same rise; they agree to
                    # milliseconds here, one second bounds the difference.
                    self.assertAlmostEqual(implicit.julian_day,
                                           fast.julian_day, delta=1 / 86400)
                    self.assertEqual(
                        swisseph.rise_trans_true_hor(2460482.5, body, options,
                                                     site, flags=flags),
                        swisseph.rise_trans_true_hor(2460482.5, body,
                                                     capi.SE_CALC_RISE | options,
                                                     site, flags=flags))

    def test_sunrise_example(self):
        # docs/programmers_manual/planetary_phenomena/sunrise.py.
        example = (Path(__file__).resolve().parents[1] / "docs" /
                   "programmers_manual" / "planetary_phenomena" / "sunrise.py")
        output = io.StringIO()
        with redirect_stdout(output):
            runpy.run_path(str(example), run_name="__main__")
        lines = output.getvalue().splitlines()
        # Regression pins: libswe 2.10.04, Moshier (built in), hours UT.
        # One second covers search convergence (milliseconds) and a revised
        # delta T for 2017 (known to a fraction of a second); the printed
        # resolution is 1e-6 h (3.6 ms).
        expected = (("Sunrise", 0.576990), ("Sunset", 13.256518))
        self.assertEqual(len(lines), len(expected), lines)
        for line, (label, hour) in zip(lines, expected):
            with self.subTest(line=line):
                match = re.fullmatch(
                    r"(\w+): (\d{4})-(\d{2})-(\d{2}) at (\d+\.\d{6}) UT",
                    line)
                self.assertIsNotNone(match)
                self.assertEqual(match.group(1, 2, 3, 4),
                                 (label, "2017", "04", "12"))
                self.assertAlmostEqual(float(match.group(5)), hour,
                                       delta=1 / 3600)
        no_event = RiseTransitResult(-2, 0.0, None, "not found")
        output = io.StringIO()
        with patch.object(swisseph, "rise_trans",
                          return_value=no_event), redirect_stdout(output):
            runpy.run_path(str(example), run_name="__main__")
        self.assertEqual(output.getvalue(),
                         "not found\nSunrise: no event found\n"
                         "not found\nSunset: no event found\n")

    def test_swe_029_legacy_preserves_observer_on_altitude_error(self):
        script = '''
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd, site = 2451545.0, (8.55, 47.37, 25001)
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_ephe_path(None)
capi.swe_set_topo(-70, -30, 0)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)
try:
    legacy.rise_trans(jd, legacy.SUN, legacy.CALC_MTRANSIT, site, flags=flags)
except legacy.Error as exc:
    check(str(exc) == "swisseph.rise_trans: location for swe_rise_trans() "
          "must be between -500 and 25000 m above sea", exc)
else:
    raise AssertionError("expected altitude error")
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)
check((before[0], before[2]) == (flags, ""), before)
check(after == before, before, after)
'''
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_swe_022_star_ignores_twilight_bits(self):
        # SWE-022. libswe applies solar twilight to a star when ipl is
        # SE_SUN. The Python layers pass -1 for a star name; CAPI
        # keeps the native behavior. Built-in Spica in an empty directory;
        # SE_EPHE_PATH is removed because libswe prefers it to the argument.
        script = '''
import sys
import tempfile
import swisseph
from swisseph import capi as c
from swisseph import legacy

def check(condition, *info):
    if not condition:
        raise AssertionError(info)

c.swe_set_ephe_path(sys.argv[1])
jd, flags, site = 2451545.0, c.SEFLG_MOSEPH, (8.0, 47.0, 0.0)
star, name = "Spica", "Spica,alVir"
NOREF, DISC = c.SE_BIT_NO_REFRACTION, c.SE_BIT_DISC_CENTER
twilights = ((c.SE_BIT_CIVIL_TWILIGHT, 6.0), (c.SE_BIT_NAUTIC_TWILIGHT, 12.0),
             (c.SE_BIT_ASTRO_TWILIGHT, 18.0))
for event in (c.SE_CALC_RISE, c.SE_CALC_SET):
    plain = c.swe_rise_trans(jd, c.SE_ECL_NUT, star, flags, event, site, 0, 0)
    check(plain[0] == 0 and plain[1] == name and plain[3] == "", plain)
    for bit, depression in twilights:
        # CAPI keeps the native result: with ipl SE_SUN the star is
        # computed for the solar twilight horizon (center, no refraction).
        native = c.swe_rise_trans(jd, c.SE_SUN, star, flags, event | bit,
                                  site, 0, 0)
        horizon = c.swe_rise_trans_true_hor(jd, c.SE_ECL_NUT, star, flags,
                                            event | NOREF | DISC, site, 0, 0,
                                            -depression)
        check(native == horizon and native[2] != plain[2], event, bit,
              native, horizon, plain)
        check(c.swe_rise_trans_true_hor(jd, c.SE_SUN, star, flags, event | bit,
                                        site, 0, 0, 0.0) == native, event, bit)
        # Any other ipl gives the star's own event.
        check(c.swe_rise_trans(jd, c.SE_MARS, star, flags, event | bit, site,
                               0, 0) == plain, event, bit)
        for fn in (swisseph.rise_trans, swisseph.rise_trans_true_hor):
            result = fn(jd, star, event | bit, site, flags=flags)
            check(tuple(result) == (0, plain[2], name, ""), fn, event, bit,
                  result)
        for fn in (legacy.rise_trans, legacy.rise_trans_true_hor):
            result = fn(jd, star, event | bit, site, flags=flags)
            check(result == (0, (plain[2],) + (0.0,) * 9), fn, event, bit,
                  result)
        # The Sun keeps its twilight, including legacy's empty name.
        sun = c.swe_rise_trans(jd, c.SE_SUN, None, flags, event | bit, site,
                               0, 0)
        check(sun[0] == 0 and sun[2] != plain[2], sun)
        check(tuple(swisseph.rise_trans(jd, c.SE_SUN, event | bit, site,
                                        flags=flags))
              == (0, sun[2], None, ""), event, bit)
        for body in (c.SE_SUN, "", "\\0Spica"):
            check(legacy.rise_trans(jd, body, event | bit, site, flags=flags)
                  == (0, (sun[2],) + (0.0,) * 9), body, event, bit)
# Visible change: the native no-event message names the ipl passed.
result = swisseph.rise_trans(jd, star, c.SE_CALC_RISE, (8.0, 89.0, 0.0),
                             flags=flags)
check(tuple(result) == (-2, 0.0, name, "rise or set not found for planet -1"),
      result)
'''
        env = os.environ.copy()
        env.pop("SE_EPHE_PATH", None)
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run([sys.executable, "-c", script, directory], env=env,
                           check=True, timeout=30)

    def test_star_in_fresh_process(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1")
        if path is None:
            self.skipTest("Swiss Ephemeris star and planetary data unavailable")
        env = os.environ.copy()
        env["SE_EPHE_PATH"] = str(path)
        script = '''
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

status, _, warning = capi.swe_calc(2451545, capi.SE_SUN, capi.SEFLG_SWIEPH)
check(status & capi.SEFLG_SWIEPH and not warning)
site = (8.55, 47.37, 400)
raw = capi.swe_rise_trans(2451545, 0, "Spica", capi.SEFLG_MOSEPH, capi.SE_CALC_RISE, site, 0, 0)
check(raw[0] == 0 and raw[1] == "Spica,alVir", raw)
check(swisseph.rise_trans(2451545, "Spica", capi.SE_CALC_RISE, site, flags=capi.SEFLG_MOSEPH) == (raw[0], raw[2], raw[1], raw[3]))
check(legacy.rise_trans(2451545, "Spica", legacy.CALC_RISE, site, flags=legacy.FLG_MOSEPH) == (raw[0], (raw[2],) + (0.0,) * 9))
'''
        subprocess.run([sys.executable, "-c", script], env=env, check=True, timeout=60)
