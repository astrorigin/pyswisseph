# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

from enum import IntEnum
import math
import unittest

import swisseph
from swisseph import capi, constants, legacy


class IndexedOne:
    def __index__(self):
        return 1


class One(IntEnum):
    VALUE = 1


class InputValidationTests(unittest.TestCase):
    def test_float_and_index_protocols(self):
        class FloatFirst(IndexedOne):
            def __float__(self):
                return 42.0

        for value, expected in (
            (True, 1.0), (One.VALUE, 1.0), (IndexedOne(), 1.0),
            (FloatFirst(), 42.0),
        ):
            with self.subTest(value=value):
                self.assertEqual(swisseph.degnorm(value), expected)
        for value in (True, One.VALUE, IndexedOne()):
            with self.subTest(value=value):
                self.assertEqual(swisseph.csnorm(value), 1)
        with self.assertRaisesRegex(TypeError, "^centiseconds must be an integer$"):
            swisseph.csnorm(1.0)
        self.assertEqual(swisseph.julday(2000, 1, 1, cal=IndexedOne()), 2451545.0)
        with self.assertRaisesRegex(ValueError, "^hour must be finite$"):
            swisseph.julday(2000, 1, 1, hour=math.inf)

        class IndexErrorFromUser:
            def __index__(self):
                raise TypeError("user index conversion failed")

        with self.assertRaisesRegex(TypeError, "^centiseconds must be an integer$"):
            swisseph.csnorm(IndexErrorFromUser())
        with self.assertRaisesRegex(TypeError, "^user index conversion failed$"):
            swisseph.get_current_file_data(IndexErrorFromUser())

    def test_float_error_contracts(self):
        class ConversionError:
            def __float__(self):
                raise ValueError("user conversion failed")

        for value in ("12", b"12", bytearray(b"12"), memoryview(b"12")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(TypeError, "^angle must be a real number$"):
                    swisseph.degnorm(value)
        for value in (math.nan, math.inf, -math.inf):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "^angle must be finite$"):
                    swisseph.degnorm(value)
        with self.assertRaisesRegex(ValueError, "^time and geographic coordinates must be finite$"):
            swisseph.houses(math.inf, 0, 0)
        with self.assertRaises(OverflowError):
            swisseph.houses(10**1000, 0, 0)
        with self.assertRaises(OverflowError):
            swisseph.degnorm(10**1000)
        for function in (swisseph.degnorm, swisseph.d2l):
            with self.assertRaisesRegex(ValueError, "^user conversion failed$"):
                function(ConversionError())

    def test_unsafe_ephemeris_dates_are_rejected_at_capi_boundary(self):
        flags = constants.SEFLG_MOSEPH
        for date in (math.nan, -math.inf, math.inf, 1e100):
            for function, args in (
                (capi.swe_calc, (date, constants.SE_SUN, flags)),
                (capi.swe_calc_ut, (date, constants.SE_SUN, flags)),
                (capi.swe_calc_pctr,
                 (date, constants.SE_SUN, constants.SE_EARTH, flags)),
                (capi.swe_fixstar, ("Spica", date, flags)),
                (capi.swe_fixstar_ut, ("Spica", date, flags)),
                (capi.swe_fixstar2, ("Spica", date, flags)),
                (capi.swe_fixstar2_ut, ("Spica", date, flags)),
                (capi.swe_get_ayanamsa_ex_ut, (date, flags)),
                (capi.swe_pheno_ut, (date, constants.SE_SUN, flags)),
                (capi.swe_rise_trans,
                 (date, constants.SE_SUN, None, flags, constants.SE_CALC_RISE,
                  (0, 0, 0), 0, 0)),
                (swisseph.calc_ut, (date, constants.SE_SUN, flags)),
                (legacy.calc_ut, (date, constants.SE_SUN, flags)),
            ):
                with self.subTest(date=date, function=function.__name__):
                    with self.assertRaisesRegex(ValueError, "safe ephemeris range"):
                        function(*args)

    def test_overflowing_catalogue_number_is_rejected_at_capi_boundary(self):
        jd, flags = 2451545.0, constants.SEFLG_MOSEPH
        name = " 999 999 999 999"
        for function, args in (
            (capi.swe_fixstar2_mag, (name,)),
            (capi.swe_fixstar, (name, jd, flags)),
            (capi.swe_lun_occult_where, (jd, 0, name, flags)),
            (capi.swe_rise_trans,
             (jd, 0, name, flags, constants.SE_CALC_RISE, (0, 0, 0), 0, 0)),
        ):
            with self.subTest(function=function.__name__):
                with self.assertRaisesRegex(ValueError, "star number exceeds"):
                    function(*args)

    def test_unsafe_heliacal_search_is_rejected_at_capi_boundary(self):
        jd, site = 2451545.0, (0, 0, 0)
        atm, obs, flags = (0,) * 4, (0,) * 6, constants.SEFLG_MOSEPH
        for name, event, message in (
            ("Mercury", 100, "event_type must be between 1 and 6"),
            (" 001", constants.SE_HELIACAL_RISING, "numbered asteroids"),
        ):
            with self.subTest(name=name, event=event):
                with self.assertRaisesRegex(ValueError, message):
                    capi.swe_heliacal_ut(jd, site, atm, obs, name, event, flags)
                with self.assertRaisesRegex(ValueError, message):
                    swisseph.heliacal_ut(jd, site, name, event, flags=flags)
        with self.assertRaisesRegex(ValueError, "safe heliacal range"):
            capi.swe_heliacal_ut(math.nan, site, atm, obs, "Mercury", 1, flags)
        with self.assertRaisesRegex(ValueError, r"dgeo\[0\] must be finite"):
            capi.swe_heliacal_ut(jd, (math.nan, 0, 0), atm, obs, "Mercury", 1, flags)
        with self.assertRaisesRegex(ValueError, r"^geopos\[1\] must be between -90 and 90 degrees$"):
            swisseph.heliacal_ut(jd, (0, 91, 0), "Mercury", 1)
        with self.assertRaisesRegex(ValueError, "event_type must be between 1 and 4"):
            swisseph.heliacal_pheno_ut(jd, site, "Mercury", 100)

    def test_geopos_iterables_and_validation_order(self):
        jd, site, position = 2451545.0, (0, 0, 0), (30, 0)
        self.assertEqual(
            swisseph.azalt(jd, 0, iter(site), iter(position)),
            swisseph.azalt(jd, 0, site, position),
        )
        with self.assertRaisesRegex(ValueError, "^calc_flag must be constants"):
            swisseph.azalt(None, -1, None, None)
        # An iterator is a valid geopos; the date is checked next.
        with self.assertRaisesRegex(TypeError, "^tjd_ut must be a real number$"):
            swisseph.sol_eclipse_how(None, iter(site))
        with self.assertRaisesRegex(TypeError, "^tjd_start must be a real number$"):
            swisseph.lun_eclipse_when_loc(None, iter(site))
        mapping = dict(enumerate(site))
        with self.assertRaisesRegex(TypeError, "^geopos must be a sequence$"):
            swisseph.azalt(jd, 0, mapping, position)
        with self.assertRaisesRegex(TypeError, "^geopos must be a sequence$"):
            swisseph.lun_eclipse_how(jd, mapping)

    def test_lunation_bounds_come_from_capi(self):
        for function, args in (
            (swisseph.sol_eclipse_when_glob, ()),
            (swisseph.sol_eclipse_when_loc, ((0, 0, 0),)),
            (swisseph.lun_eclipse_when, ()),
            (swisseph.lun_eclipse_when_loc, ((0, 0, 0),)),
        ):
            with self.subTest(function=function.__name__):
                with self.assertRaisesRegex(ValueError, "safe lunation range"):
                    function(1e100, *args)

    def test_angular_crossing_rejects_incompatible_centers(self):
        jd = 2451545.0
        for function, args in (
            (swisseph.mooncross, (0, jd)),
            (swisseph.mooncross_ut, (0, jd)),
            (swisseph.mooncross_node, (jd,)),
            (swisseph.mooncross_node_ut, (jd,)),
            (swisseph.solcross, (0, jd)),
            (swisseph.solcross_ut, (0, jd)),
        ):
            for flag in (constants.SEFLG_HELCTR, constants.SEFLG_BARYCTR):
                with self.subTest(function=function.__name__, flag=flag):
                    with self.assertRaisesRegex(ValueError, "compatible angular flags"):
                        function(*args, flags=flag)

    def test_geopos_reads_prefix_before_conversion(self):
        # Items are taken in iteration order; here through the __getitem__
        # iteration protocol, which ends with IndexError.
        log = []

        class Coordinate:
            def __float__(self):
                log.append("float")
                return 0.0

        class Site:
            def __init__(self, size=4, error=IndexError):
                self.size, self.error = size, error

            def __len__(self):
                log.append("len")
                return self.size

            def __getitem__(self, index):
                log.append(index)
                if index >= self.size:
                    raise self.error(index)
                return Coordinate()

        with self.assertRaisesRegex(TypeError, "^geopos must be a sequence of at least 3 items$"):
            swisseph.lun_eclipse_how(2451545.0, Site(size=2))
        self.assertEqual(log, [0, 1, 2])
        log.clear()
        # Another exception from the object is not a short sequence.
        with self.assertRaises(KeyError):
            swisseph.lun_eclipse_how(2451545.0, Site(size=2, error=KeyError))
        self.assertEqual(log, [0, 1, 2])
        log.clear()
        swisseph.lun_eclipse_how(
            2451545.0, Site(), flags=swisseph.constants.SEFLG_MOSEPH
        )
        # The fourth item is never requested.
        self.assertEqual(log, [0, 1, 2, "float", "float", "float"])
        with self.assertRaisesRegex(ValueError, r"^geopos\[1\] must be between -90 and 90 degrees$"):
            swisseph.lun_eclipse_how(2451545.0, (0, 91, 0, object()))

    def test_latin1_markers_and_ascii_house_system(self):
        self.assertIn("é", swisseph.cs2lonlatstr(0, "é", "O"))
        with self.assertRaisesRegex(ValueError, "^positive_marker must be a Latin-1 character$"):
            swisseph.cs2lonlatstr(0, "€", None)
        with self.assertRaisesRegex(ValueError, "^hsys must be one ASCII house-system letter$"):
            swisseph.house_name("é")

        class CustomBytes(bytes):
            def __getitem__(self, index):
                raise UnicodeEncodeError("latin-1", "€", 0, 1, "custom error")

        class Separator(str):
            def encode(self, encoding):
                return CustomBytes(b":")

        with self.assertRaisesRegex(ValueError, "^separator must be a Latin-1 character$"):
            swisseph.cs2timestr(0, Separator(":"))
