# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Sequence arguments: the required prefix is read, trailing items ignored.

Callers may pass a longer sequence, such as a result from another function,
without slicing it. Only the documented number of leading items is converted;
trailing items are neither converted nor validated. None of the layers
reads trailing items: Pythonic and CAPI stop iterating after the prefix
(CAPI is checked in test_capi_native_boundaries), legacy indexes it.
"""

import math
import types
import unittest
from collections import OrderedDict, UserDict

import swisseph
from swisseph import capi, legacy


JD = 2451545.0
MOSEPH = capi.SEFLG_MOSEPH
GEOPOS = (8.0, 47.0, 400.0)
ATMOSPHERE = (1013.25, 15.0, 40.0, 0.0)
OBSERVER = (25.0, 1.0, 0.0, 0.0, 0.0, 0.0)
# Trailing items that would fail numeric conversion if they were read.
TRAILING = ("not a number", None)


def _capi(name, argument, length):
    return (TypeError,
            f"swisseph.capi.{name}: {argument} must contain at least {length} items")


def _legacy(name, argument, length):
    return (TypeError,
            f"swisseph.{name}: {argument}: is not a sequence of length >= {length}")


_PY_GEOPOS = (TypeError, "geopos must be a sequence of at least 3 items")


def _PY_AT_LEAST(argument, length):
    return (TypeError, f"{argument} must be a sequence of at least {length} items")

# label, required items, call taking the sequence, error for one item fewer.
# Index 9 of ascmc is the Sun declination for Sunshine houses ("I").
CASES = (
    # CAPI
    ("capi swe_azalt geopos", GEOPOS,
     lambda s: capi.swe_azalt(JD, capi.SE_ECL2HOR, s, 0, 15, (10, 0, 1)),
     _capi("swe_azalt", "geopos", 3)),
    ("capi swe_azalt xin", (10.0, 0.0, 1.0),
     lambda s: capi.swe_azalt(JD, capi.SE_ECL2HOR, GEOPOS, 0, 15, s),
     _capi("swe_azalt", "xin", 3)),
    ("capi swe_azalt_rev geopos", GEOPOS,
     lambda s: capi.swe_azalt_rev(JD, capi.SE_HOR2ECL, s, (10, 10)),
     _capi("swe_azalt_rev", "geopos", 3)),
    ("capi swe_azalt_rev xin", (10.0, 10.0),
     lambda s: capi.swe_azalt_rev(JD, capi.SE_HOR2ECL, GEOPOS, s),
     _capi("swe_azalt_rev", "xin", 2)),
    ("capi swe_cotrans xpo", (10.0, 5.0, 1.0),
     lambda s: capi.swe_cotrans(s, 23.4),
     _capi("swe_cotrans", "xpo", 3)),
    ("capi swe_cotrans_sp xpo", (10.0, 5.0, 1.0, 1.0, 0.1, 0.0),
     lambda s: capi.swe_cotrans_sp(s, 23.4),
     _capi("swe_cotrans_sp", "xpo", 6)),
    ("capi swe_gauquelin_sector geopos", GEOPOS,
     lambda s: capi.swe_gauquelin_sector(JD, capi.SE_SUN, None, MOSEPH, 0, s, 0, 0),
     _capi("swe_gauquelin_sector", "geopos", 3)),
    ("capi swe_house_pos xpin", (10.0, 1.0),
     lambda s: capi.swe_house_pos(10, 47, 23.4, ord("P"), s),
     _capi("swe_house_pos", "xpin", 2)),
    ("capi swe_houses_armc ascmc", (0.0,) * 9 + (10.0,),
     lambda s: capi.swe_houses_armc(120, 47, 23.4, ord("I"), s),
     _capi("swe_houses_armc", "ascmc", 10)),
    ("capi swe_houses_armc_ex2 ascmc", (0.0,) * 9 + (10.0,),
     lambda s: capi.swe_houses_armc_ex2(120, 47, 23.4, ord("I"), s),
     _capi("swe_houses_armc_ex2", "ascmc", 10)),
    ("capi swe_lun_eclipse_how geopos", GEOPOS,
     lambda s: capi.swe_lun_eclipse_how(JD, MOSEPH, s),
     _capi("swe_lun_eclipse_how", "geopos", 3)),
    ("capi swe_lun_eclipse_when_loc geopos", GEOPOS,
     lambda s: capi.swe_lun_eclipse_when_loc(JD, MOSEPH, s, 0),
     _capi("swe_lun_eclipse_when_loc", "geopos", 3)),
    ("capi swe_lun_occult_when_loc geopos", GEOPOS,
     lambda s: capi.swe_lun_occult_when_loc(JD, capi.SE_MARS, "", MOSEPH, s, 0),
     _capi("swe_lun_occult_when_loc", "geopos", 3)),
    ("capi swe_rise_trans geopos", GEOPOS,
     lambda s: capi.swe_rise_trans(JD, capi.SE_SUN, None, MOSEPH, 1, s, 0, 0),
     _capi("swe_rise_trans", "geopos", 3)),
    ("capi swe_rise_trans_true_hor geopos", GEOPOS,
     lambda s: capi.swe_rise_trans_true_hor(JD, capi.SE_SUN, None, MOSEPH, 1, s, 0, 0, 0),
     _capi("swe_rise_trans_true_hor", "geopos", 3)),
    ("capi swe_sol_eclipse_how geopos", GEOPOS,
     lambda s: capi.swe_sol_eclipse_how(JD, MOSEPH, s),
     _capi("swe_sol_eclipse_how", "geopos", 3)),
    ("capi swe_sol_eclipse_when_loc geopos", GEOPOS,
     lambda s: capi.swe_sol_eclipse_when_loc(JD, MOSEPH, s, 0),
     _capi("swe_sol_eclipse_when_loc", "geopos", 3)),
    # Pythonic
    ("swisseph.azalt geopos", GEOPOS,
     lambda s: swisseph.azalt(JD, capi.SE_ECL2HOR, s, (10, 0)),
     _PY_AT_LEAST("geopos", 3)),
    ("swisseph.azalt xin", (10.0, 0.0),
     lambda s: swisseph.azalt(JD, capi.SE_ECL2HOR, GEOPOS, s),
     _PY_AT_LEAST("xin", 2)),
    ("swisseph.azalt_rev geopos", GEOPOS,
     lambda s: swisseph.azalt_rev(JD, capi.SE_HOR2ECL, s, 10, 10),
     _PY_AT_LEAST("geopos", 3)),
    ("swisseph.cotrans coordinates", (10.0, 5.0, 1.0),
     lambda s: swisseph.cotrans(s, 23.4), _PY_AT_LEAST("coordinates", 3)),
    ("swisseph.cotrans_sp coordinates", (10.0, 5.0, 1.0, 1.0, 0.1, 0.0),
     lambda s: swisseph.cotrans_sp(s, 23.4), _PY_AT_LEAST("coordinates", 6)),
    ("swisseph.gauquelin_sector geopos", GEOPOS,
     lambda s: swisseph.gauquelin_sector(JD, capi.SE_SUN, 0, s, flags=MOSEPH),
     _PY_GEOPOS),
    ("swisseph.house_pos objcoord", (10.0, 1.0),
     lambda s: swisseph.house_pos(10, 47, 23.4, s),
     _PY_AT_LEAST("objcoord", 2)),
    ("swisseph.lun_eclipse_how geopos", GEOPOS,
     lambda s: swisseph.lun_eclipse_how(JD, s, flags=MOSEPH), _PY_GEOPOS),
    ("swisseph.lun_eclipse_when_loc geopos", GEOPOS,
     lambda s: swisseph.lun_eclipse_when_loc(JD, s, flags=MOSEPH), _PY_GEOPOS),
    ("swisseph.lun_occult_when_loc geopos", GEOPOS,
     lambda s: swisseph.lun_occult_when_loc(JD, capi.SE_MARS, s, flags=MOSEPH),
     _PY_GEOPOS),
    ("swisseph.rise_trans geopos", GEOPOS,
     lambda s: swisseph.rise_trans(JD, capi.SE_SUN, 1, s, flags=MOSEPH), _PY_GEOPOS),
    ("swisseph.rise_trans_true_hor geopos", GEOPOS,
     lambda s: swisseph.rise_trans_true_hor(JD, capi.SE_SUN, 1, s, flags=MOSEPH),
     _PY_GEOPOS),
    ("swisseph.sol_eclipse_how geopos", GEOPOS,
     lambda s: swisseph.sol_eclipse_how(JD, s, flags=MOSEPH), _PY_GEOPOS),
    ("swisseph.sol_eclipse_when_loc geopos", GEOPOS,
     lambda s: swisseph.sol_eclipse_when_loc(JD, s, flags=MOSEPH), _PY_GEOPOS),
    # Legacy
    ("legacy.azalt geopos", GEOPOS,
     lambda s: legacy.azalt(JD, capi.SE_ECL2HOR, s, 0, 15, (10, 0, 1)),
     _legacy("azalt", "geopos", 3)),
    ("legacy.azalt xin", (10.0, 0.0, 1.0),
     lambda s: legacy.azalt(JD, capi.SE_ECL2HOR, GEOPOS, 0, 15, s),
     _legacy("azalt", "xin", 3)),
    ("legacy.azalt_rev geopos", GEOPOS,
     lambda s: legacy.azalt_rev(JD, capi.SE_HOR2ECL, s, 10, 10),
     _legacy("azalt_rev", "geopos", 3)),
    ("legacy.cotrans coord", (10.0, 5.0, 1.0),
     lambda s: legacy.cotrans(s, 23.4), _legacy("cotrans", "coord", 3)),
    ("legacy.cotrans_sp coord", (10.0, 5.0, 1.0, 1.0, 0.1, 0.0),
     lambda s: legacy.cotrans_sp(s, 23.4), _legacy("cotrans_sp", "coord", 6)),
    ("legacy.gauquelin_sector geopos", GEOPOS,
     lambda s: legacy.gauquelin_sector(JD, capi.SE_SUN, 0, s, flags=MOSEPH),
     _legacy("gauquelin_sector", "geopos", 3)),
    ("legacy.house_pos objcoord", (10.0, 1.0),
     lambda s: legacy.house_pos(10, 47, 23.4, s),
     _legacy("house_pos", "objcoord", 2)),
    ("legacy.lun_eclipse_how geopos", GEOPOS,
     lambda s: legacy.lun_eclipse_how(JD, s, MOSEPH),
     _legacy("lun_eclipse_how", "geopos", 3)),
    ("legacy.lun_eclipse_when_loc geopos", GEOPOS,
     lambda s: legacy.lun_eclipse_when_loc(JD, s, MOSEPH),
     _legacy("lun_eclipse_when_loc", "geopos", 3)),
    ("legacy.lun_occult_when_loc geopos", GEOPOS,
     lambda s: legacy.lun_occult_when_loc(JD, capi.SE_MARS, s, MOSEPH),
     _legacy("lun_occult_when_loc", "geopos", 3)),
    ("legacy.rise_trans geopos", GEOPOS,
     lambda s: legacy.rise_trans(JD, capi.SE_SUN, 1, s, flags=MOSEPH),
     _legacy("rise_trans", "geopos", 3)),
    ("legacy.rise_trans_true_hor geopos", GEOPOS,
     lambda s: legacy.rise_trans_true_hor(JD, capi.SE_SUN, 1, s, flags=MOSEPH),
     _legacy("rise_trans_true_hor", "geopos", 3)),
    ("legacy.sol_eclipse_how geopos", GEOPOS,
     lambda s: legacy.sol_eclipse_how(JD, s, MOSEPH),
     _legacy("sol_eclipse_how", "geopos", 3)),
    ("legacy.sol_eclipse_when_loc geopos", GEOPOS,
     lambda s: legacy.sol_eclipse_when_loc(JD, s, MOSEPH),
     _legacy("sol_eclipse_when_loc", "geopos", 3)),
)



def _heliacal_cases():
    # Each heliacal function passes geopos, atmosphere and observer through
    # the shared helpers separately, so every argument of every function is
    # listed. Legacy has no heliacal_angle or topo_arcus_visionis.
    angle = (-4.0, 10.0, 0.0, 0.0, -10.0)          # magnitude, azimuths, moon altitude
    arcus = (-4.0, 10.0, 5.0, 0.0, 0.0, -10.0)     # with object altitude
    capi_calls = {
        "heliacal_ut": lambda g, a, o: capi.swe_heliacal_ut(JD, g, a, o, "Venus", 1, MOSEPH),
        "heliacal_pheno_ut": lambda g, a, o: capi.swe_heliacal_pheno_ut(
            JD, g, a, o, "Venus", 1, MOSEPH),
        "vis_limit_mag": lambda g, a, o: capi.swe_vis_limit_mag(JD, g, a, o, "Venus", MOSEPH),
        "heliacal_angle": lambda g, a, o: capi.swe_heliacal_angle(JD, g, a, o, MOSEPH, *angle),
        "topo_arcus_visionis": lambda g, a, o: capi.swe_topo_arcus_visionis(
            JD, g, a, o, MOSEPH, *arcus),
    }
    python_calls = {
        "heliacal_ut": lambda g, a, o: swisseph.heliacal_ut(
            JD, g, "Venus", 1, atmosphere=a, observer=o, flags=MOSEPH),
        "heliacal_pheno_ut": lambda g, a, o: swisseph.heliacal_pheno_ut(
            JD, g, "Venus", 1, atmosphere=a, observer=o, flags=MOSEPH),
        "vis_limit_mag": lambda g, a, o: swisseph.vis_limit_mag(
            JD, g, "Venus", atmosphere=a, observer=o, flags=MOSEPH),
        "heliacal_angle": lambda g, a, o: swisseph.heliacal_angle(
            JD, g, *angle, atmosphere=a, observer=o, flags=MOSEPH),
        "topo_arcus_visionis": lambda g, a, o: swisseph.topo_arcus_visionis(
            JD, g, *arcus, atmosphere=a, observer=o, flags=MOSEPH),
    }
    legacy_calls = {
        "heliacal_ut": lambda g, a, o: legacy.heliacal_ut(JD, g, a, o, "Venus", 1, MOSEPH),
        "heliacal_pheno_ut": lambda g, a, o: legacy.heliacal_pheno_ut(
            JD, g, a, o, "Venus", 1, MOSEPH),
        "vis_limit_mag": lambda g, a, o: legacy.vis_limit_mag(JD, g, a, o, "Venus", MOSEPH),
    }
    defaults = (GEOPOS, ATMOSPHERE, OBSERVER)
    cases = []

    def bind(call, position):
        def run(sequence):
            arguments = list(defaults)
            arguments[position] = sequence
            return call(*arguments)
        return run

    for layer, calls, names, error in (
        ("capi swe_", capi_calls, ("dgeo", "datm", "dobs"),
         lambda fn, arg, n: _capi("swe_" + fn, arg, n)),
        ("swisseph.", python_calls, ("geopos", "atmosphere", "observer"),
         lambda fn, arg, n: _PY_AT_LEAST(arg, n)),
        ("legacy.", legacy_calls, ("geopos", "atmo", "observer"),
         lambda fn, arg, n: _legacy(fn, arg, n)),
    ):
        for function, call in calls.items():
            for position, argument in enumerate(names):
                items = defaults[position]
                cases.append((f"{layer}{function} {argument}", items,
                              bind(call, position),
                              error(function, argument, len(items))))
    return tuple(cases)


CASES += _heliacal_cases()

# Event flags of the local searches from JD at GEOPOS with Moshier:
# regression pins, libswe 2.10.04. The events are the total lunar eclipse
# of 2000-01-21 (penumbral end after moonset), an occultation of Mars on
# 2006-07-27 and the eclipse of 2003-05-31, partial here and seen at sunrise
# (maximum and first contact not visible).
_LUNAR_ECLIPSE = (
    capi.SE_ECL_TOTAL | capi.SE_ECL_VISIBLE | capi.SE_ECL_MAX_VISIBLE
    | capi.SE_ECL_PENUMBBEG_VISIBLE | capi.SE_ECL_PARTBEG_VISIBLE
    | capi.SE_ECL_TOTBEG_VISIBLE | capi.SE_ECL_TOTEND_VISIBLE
    | capi.SE_ECL_PARTEND_VISIBLE)
_OCCULTATION = (
    capi.SE_ECL_TOTAL | capi.SE_ECL_NONCENTRAL | capi.SE_ECL_VISIBLE
    | capi.SE_ECL_MAX_VISIBLE | capi.SE_ECL_PENUMBBEG_VISIBLE
    | capi.SE_ECL_PARTBEG_VISIBLE | capi.SE_ECL_TOTBEG_VISIBLE
    | capi.SE_ECL_TOTEND_VISIBLE | capi.SE_ECL_PARTEND_VISIBLE
    | capi.SE_ECL_PENUMBEND_VISIBLE)
_SOLAR_ECLIPSE = (
    capi.SE_ECL_PARTIAL | capi.SE_ECL_NONCENTRAL | capi.SE_ECL_VISIBLE
    | capi.SE_ECL_PARTEND_VISIBLE)

# Expected (status, message) of every call in CASES, keyed by the label
# without the argument name. The status is the first item, the message the
# last; legacy.vis_limit_mag returns its status as a float. None: the
# result has no such item (legacy raises on error). Every key is required.
_NO_STATUS = (None, None)
STATUS = {
    "capi swe_azalt": _NO_STATUS,
    "capi swe_azalt_rev": _NO_STATUS,
    "capi swe_cotrans": _NO_STATUS,
    "capi swe_cotrans_sp": _NO_STATUS,
    "capi swe_gauquelin_sector": (0, ""),
    "capi swe_house_pos": (None, ""),
    "capi swe_houses_armc": (0, None),
    "capi swe_houses_armc_ex2": (0, ""),
    "capi swe_lun_eclipse_how": (0, ""),
    "capi swe_lun_eclipse_when_loc": (_LUNAR_ECLIPSE, ""),
    "capi swe_lun_occult_when_loc": (_OCCULTATION, ""),
    "capi swe_rise_trans": (0, ""),
    "capi swe_rise_trans_true_hor": (0, ""),
    "capi swe_sol_eclipse_how": (0, ""),
    "capi swe_sol_eclipse_when_loc": (_SOLAR_ECLIPSE, ""),
    "capi swe_heliacal_ut": (0, ""),
    "capi swe_heliacal_pheno_ut": (0, ""),
    "capi swe_vis_limit_mag": (0, ""),
    "capi swe_heliacal_angle": (0, ""),
    "capi swe_topo_arcus_visionis": (0, ""),
    "swisseph.azalt": _NO_STATUS,
    "swisseph.azalt_rev": _NO_STATUS,
    "swisseph.cotrans": _NO_STATUS,
    "swisseph.cotrans_sp": _NO_STATUS,
    "swisseph.gauquelin_sector": (0, ""),
    "swisseph.house_pos": (None, ""),
    "swisseph.lun_eclipse_how": (0, ""),
    "swisseph.lun_eclipse_when_loc": (_LUNAR_ECLIPSE, ""),
    "swisseph.lun_occult_when_loc": (_OCCULTATION, ""),
    "swisseph.rise_trans": (0, ""),
    "swisseph.rise_trans_true_hor": (0, ""),
    "swisseph.sol_eclipse_how": (0, ""),
    "swisseph.sol_eclipse_when_loc": (_SOLAR_ECLIPSE, ""),
    "swisseph.heliacal_ut": (0, ""),
    "swisseph.heliacal_pheno_ut": (0, ""),
    "swisseph.vis_limit_mag": (0, ""),
    "swisseph.heliacal_angle": (0, ""),
    "swisseph.topo_arcus_visionis": (0, ""),
    "legacy.azalt": _NO_STATUS,
    "legacy.azalt_rev": _NO_STATUS,
    "legacy.cotrans": _NO_STATUS,
    "legacy.cotrans_sp": _NO_STATUS,
    "legacy.gauquelin_sector": _NO_STATUS,
    "legacy.house_pos": _NO_STATUS,
    "legacy.lun_eclipse_how": (0, None),
    "legacy.lun_eclipse_when_loc": (_LUNAR_ECLIPSE, None),
    "legacy.lun_occult_when_loc": (_OCCULTATION, None),
    "legacy.rise_trans": (0, None),
    "legacy.rise_trans_true_hor": (0, None),
    "legacy.sol_eclipse_how": (0, None),
    "legacy.sol_eclipse_when_loc": (_SOLAR_ECLIPSE, None),
    "legacy.heliacal_ut": _NO_STATUS,
    "legacy.heliacal_pheno_ut": _NO_STATUS,
    "legacy.vis_limit_mag": (0.0, None),
}


def _call_key(label):
    # "capi swe_rise_trans geopos" gives "capi swe_rise_trans".
    return label.rpartition(" ")[0]


class _IterTypeError:
    """Object whose __iter__ raises TypeError: reported as not a sequence."""

    def __iter__(self):
        raise TypeError("from __iter__")


class _Labeled:
    """Ordered iterable whose __getitem__ takes labels, not positions."""

    def __init__(self, values):
        self._items = {f"item{i}": value for i, value in enumerate(values)}

    def __len__(self):
        return len(self._items)

    def __getitem__(self, label):
        return self._items[label]

    def __iter__(self):
        return iter(self._items.values())


class SequenceLengthTests(unittest.TestCase):
    def assertSameResult(self, actual, expected, path="result"):
        # Structural comparison: exact types, lengths and values. Both calls
        # use identical native inputs, so values must be identical; NaN
        # placeholders in native buffers must match NaN.
        self.assertIs(type(actual), type(expected), path)
        if isinstance(expected, tuple):
            self.assertEqual(len(actual), len(expected), path)
            for index, (left, right) in enumerate(zip(actual, expected)):
                self.assertSameResult(left, right, f"{path}[{index}]")
        elif isinstance(expected, float) and math.isnan(expected):
            self.assertTrue(math.isnan(actual), f"{path}: {actual!r} is not NaN")
        else:
            self.assertEqual(actual, expected, path)

    def assertSucceeded(self, label, result):
        # A failed call on both sides would make a comparison meaningless.
        status, message = STATUS[_call_key(label)]
        if status is not None:
            self.assertEqual(result[0], status, result)
            self.assertIs(type(result[0]), type(status), result)
        if message is not None:
            self.assertEqual(result[-1], message, result)

    def test_status_table_matches_cases(self):
        # A new case must declare its status; a stale entry is an error.
        self.assertEqual(set(STATUS), {_call_key(label) for label, *_ in CASES})

    def setUp(self):
        capi.swe_close()
        self.addCleanup(capi.swe_close)

    def test_trailing_items_are_ignored(self):
        for label, items, call, _ in CASES:
            for container in (tuple, list):
                with self.subTest(label, container=container.__name__):
                    exact = call(container(items))
                    self.assertSucceeded(label, exact)
                    longer = call(container(items + TRAILING))
                    self.assertSameResult(longer, exact)

    def test_insufficient_length_is_rejected(self):
        for label, items, call, (error, message) in CASES:
            with self.subTest(label):
                with self.assertRaises(error) as context:
                    call(items[:-1])
                self.assertIs(type(context.exception), error)
                self.assertEqual(str(context.exception), message)

    def test_pythonic_iterators_stop_at_the_required_items(self):
        # Every Pythonic sequence argument accepts an iterator, which is not
        # advanced past the items it needs.
        def items(values):
            yield from values
            raise AssertionError("iterator advanced past the required items")

        for label, values, call, _ in CASES:
            if not label.startswith("swisseph."):
                continue
            expected = call(list(values))
            with self.subTest(label):
                self.assertSucceeded(label, expected)
                self.assertSameResult(call(items(values)), expected)
                # Items are taken in iteration order, never by position.
                self.assertSameResult(call(_Labeled(values + TRAILING)), expected)

    def test_pythonic_unordered_and_text_arguments_are_rejected(self):
        for label, values, call, (_, message) in CASES:
            if not label.startswith("swisseph."):
                continue
            argument = message.split(" must ")[0]
            rejected = (set(values), dict(enumerate(values)),
                        dict(enumerate(values)).keys(), "1,2,3,4,5,6",
                        b"123456", bytearray(b"123456"), 5.0, _IterTypeError())
            for value in rejected:
                with self.subTest(label, value=type(value).__name__):
                    with self.assertRaises(TypeError) as context:
                        call(value)
                    self.assertIs(type(context.exception), TypeError)
                    self.assertEqual(str(context.exception),
                                     f"{argument} must be a sequence")

    def test_pythonic_errors_while_iterating_propagate(self):
        # Only a TypeError from iter() is replaced; one raised by __next__
        # is the caller's error and keeps its message.
        class Failing:
            def __iter__(self):
                return self

            def __next__(self):
                raise TypeError("from __next__")

        for label, _, call, _ in CASES:
            if not label.startswith("swisseph."):
                continue
            with self.subTest(label):
                with self.assertRaises(TypeError) as context:
                    call(Failing())
                self.assertEqual(str(context.exception), "from __next__")

    def test_pythonic_item_errors_name_argument_and_index(self):
        # Every required item is converted by the Python layer, and its
        # error names the Python argument and the index. gauquelin_sector,
        # cotrans and cotrans_sp pass values to libswe without a
        # finiteness check, so only their type is checked.
        no_finite_check = {"swisseph.gauquelin_sector geopos",
                           "swisseph.cotrans coordinates",
                           "swisseph.cotrans_sp coordinates"}
        for label, values, call, (_, message) in CASES:
            if not label.startswith("swisseph."):
                continue
            argument = message.split(" must ")[0]
            for index in range(len(values)):
                for bad, error, text in (
                    ("x", TypeError, "must be a real number"),
                    (float("nan"), ValueError, "must be finite"),
                ):
                    if error is ValueError and label in no_finite_check:
                        continue
                    items = list(values)
                    items[index] = bad
                    with self.subTest(label, index=index, bad=bad):
                        with self.assertRaises(error) as context:
                            call(items)
                        self.assertIs(type(context.exception), error)
                        self.assertEqual(str(context.exception),
                                         f"{argument}[{index}] {text}")

    def test_pythonic_geopos_range_errors_name_the_item(self):
        latitude = "geopos[1] must be between -90 and 90 degrees"
        altitude = "geopos[2] must be between -500 and 25000 meters"
        site_calls = {
            "azalt": lambda g: swisseph.azalt(JD, capi.SE_ECL2HOR, g, (10, 0)),
            "azalt_rev": lambda g: swisseph.azalt_rev(JD, capi.SE_HOR2ECL, g, 10, 10),
            "lun_eclipse_how": lambda g: swisseph.lun_eclipse_how(JD, g, flags=MOSEPH),
            "lun_eclipse_when_loc": lambda g: swisseph.lun_eclipse_when_loc(JD, g, flags=MOSEPH),
            "lun_occult_when_loc": lambda g: swisseph.lun_occult_when_loc(
                JD, capi.SE_MARS, g, flags=MOSEPH),
            "rise_trans": lambda g: swisseph.rise_trans(JD, capi.SE_SUN, 1, g, flags=MOSEPH),
            "rise_trans_true_hor": lambda g: swisseph.rise_trans_true_hor(
                JD, capi.SE_SUN, 1, g, flags=MOSEPH),
            "sol_eclipse_how": lambda g: swisseph.sol_eclipse_how(JD, g, flags=MOSEPH),
            "sol_eclipse_when_loc": lambda g: swisseph.sol_eclipse_when_loc(JD, g, flags=MOSEPH),
            "vis_limit_mag": lambda g: swisseph.vis_limit_mag(JD, g, "Venus", flags=MOSEPH),
            "heliacal_angle": lambda g: swisseph.heliacal_angle(
                JD, g, -4.0, 10.0, 0.0, 0.0, -10.0, flags=MOSEPH),
            "topo_arcus_visionis": lambda g: swisseph.topo_arcus_visionis(
                JD, g, -4.0, 10.0, 5.0, 0.0, 0.0, -10.0, flags=MOSEPH),
        }
        # Functions that check the altitude range in the Python layer.
        with_altitude = {"lun_eclipse_how", "lun_eclipse_when_loc",
                         "lun_occult_when_loc", "rise_trans",
                         "rise_trans_true_hor", "sol_eclipse_how",
                         "sol_eclipse_when_loc", "heliacal_angle",
                         "topo_arcus_visionis"}
        for name, call in site_calls.items():
            for geopos, message in (((8.0, 91.0, 0.0), latitude),
                                    ((8.0, -90.5, 0.0), latitude),
                                    ((8.0, 47.0, 25001.0), altitude),
                                    ((8.0, 47.0, -501.0), altitude)):
                if message is altitude and name not in with_altitude:
                    continue
                with self.subTest(name, geopos=geopos):
                    with self.assertRaises(ValueError) as context:
                        call(geopos)
                    self.assertEqual(str(context.exception), message)

    def test_iterables_read_only_the_required_prefix(self):
        # Pythonic azalt, azalt_rev, cotrans and cotrans_sp accept any
        # iterable. The iterator is not advanced past the required items,
        # so trailing items are neither converted nor produced.
        def items(values):
            yield from values
            raise AssertionError("iterator advanced past the required items")

        for label, call, values, raw in (
            ("azalt geopos",
             lambda s: swisseph.azalt(JD, capi.SE_ECL2HOR, s, (10, 0)),
             GEOPOS,
             lambda: capi.swe_azalt(JD, capi.SE_ECL2HOR, GEOPOS, 0, 15, (10, 0, 1))),
            ("azalt xin",
             lambda s: swisseph.azalt(JD, capi.SE_ECL2HOR, GEOPOS, s),
             (10.0, 0.0),
             lambda: capi.swe_azalt(JD, capi.SE_ECL2HOR, GEOPOS, 0, 15, (10, 0, 1))),
            ("azalt_rev geopos",
             lambda s: swisseph.azalt_rev(JD, capi.SE_HOR2ECL, s, 10, 10),
             GEOPOS,
             lambda: capi.swe_azalt_rev(JD, capi.SE_HOR2ECL, GEOPOS, (10, 10))),
            ("cotrans coordinates", lambda s: swisseph.cotrans(s, 23.4),
             (10.0, 5.0, 1.0),
             lambda: capi.swe_cotrans((10.0, 5.0, 1.0), 23.4)),
            ("cotrans_sp coordinates", lambda s: swisseph.cotrans_sp(s, 23.4),
             (10.0, 5.0, 1.0, 1.0, 0.1, 0.0),
             lambda: capi.swe_cotrans_sp((10.0, 5.0, 1.0, 1.0, 0.1, 0.0), 23.4)),
        ):
            with self.subTest(label):
                self.assertEqual(tuple(call(items(values))), tuple(raw()))
                self.assertEqual(tuple(call(list(values))), tuple(raw()))

    def test_azalt_ignores_distance_and_speeds(self):
        # Libswe replaces the distance with 1: a calculation result can be
        # passed as xin, and its distance and speeds do not matter.
        expected = swisseph.azalt(JD, capi.SE_ECL2HOR, GEOPOS, (10.0, 1.0))
        for xin in ((10.0, 1.0, 5.0), (10.0, 1.0, 0.0, 1.0, 0.1, 0.0),
                    (10.0, 1.0, float("nan"))):
            with self.subTest(xin=xin):
                self.assertEqual(
                    swisseph.azalt(JD, capi.SE_ECL2HOR, GEOPOS, xin), expected)
        self.assertEqual(
            tuple(expected),
            capi.swe_azalt(JD, capi.SE_ECL2HOR, GEOPOS, 0, 15, (10.0, 1.0, 1.0)))

    def test_required_items_are_still_validated(self):
        for call, message in (
            (lambda: swisseph.azalt(JD, capi.SE_ECL2HOR, GEOPOS, (10.0, "x")),
             "xin[1] must be a real number"),
            (lambda: swisseph.azalt(JD, capi.SE_ECL2HOR, (8.0, None, 0.0), (10, 0)),
             "geopos[1] must be a real number"),
            (lambda: swisseph.azalt_rev(JD, capi.SE_HOR2ECL, (8.0, 47.0, "x"), 10, 10),
             "geopos[2] must be a real number"),
            (lambda: swisseph.cotrans((10.0, "x", 1.0, 99.0), 23.4),
             "coordinates[1] must be a real number"),
            (lambda: swisseph.cotrans_sp((10.0, 5.0, 1.0, 1.0, 0.1, None), 23.4),
             "coordinates[5] must be a real number"),
        ):
            with self.subTest(message):
                with self.assertRaises(TypeError) as context:
                    call()
                self.assertIs(type(context.exception), TypeError)
                self.assertEqual(str(context.exception), message)
        for call, message in (
            (lambda: swisseph.azalt(JD, capi.SE_ECL2HOR, GEOPOS, (10.0, 91.0, 0.0)),
             "xin[1] must be between -90 and 90 degrees"),
            (lambda: swisseph.azalt_rev(JD, capi.SE_HOR2ECL, (8.0, 47.0, float("inf"), 0.0), 10, 10),
             "geopos[2] must be finite"),
        ):
            with self.subTest(message):
                with self.assertRaises(ValueError) as context:
                    call()
                self.assertEqual(str(context.exception), message)

    def test_capi_accepted_and_rejected_types(self):
        # The CAPI contract as documented in python_reference.rst: the
        # PySequence_Check() result decides, then each needed item must be
        # a number. Pinned so that a documentation change has to follow a
        # behavior change, and the other way round.
        expected = capi.swe_cotrans((10.0, 5.0, 1.0), 23.4)
        not_sequence = "swisseph.capi.swe_cotrans: xpo is not a sequence"
        rejected = {
            "generator": (value for value in (10.0, 5.0, 1.0)),
            "set": {10.0, 5.0, 1.0},
            "frozenset": frozenset((10.0, 5.0, 1.0)),
            "dict": {0: 10.0, 1: 5.0, 2: 1.0},
            "OrderedDict": OrderedDict({0: 10.0, 1: 5.0, 2: 1.0}),
            "dict.keys()": {10.0: 0, 5.0: 0, 1.0: 0}.keys(),
            "dict.values()": {0: 10.0, 1: 5.0, 2: 1.0}.values(),
            "MappingProxyType": types.MappingProxyType({0: 10.0, 1: 5.0, 2: 1.0}),
        }
        for label, value in rejected.items():
            with self.subTest(label):
                with self.assertRaises(TypeError) as context:
                    capi.swe_cotrans(value, 23.4)
                self.assertEqual(str(context.exception), not_sequence)
        with self.assertRaises(TypeError) as context:
            capi.swe_cotrans("105", 23.4)
        self.assertEqual(str(context.exception),
                         "swisseph.capi.swe_cotrans: xpo[0] is not a number")

        class Indexed:
            def __getitem__(self, index):
                return (10.0, 5.0, 1.0)[index]

        accepted = {
            # Byte values 10, 5 and 1.
            "bytes": b"\x0a\x05\x01",
            "bytearray": bytearray(b"\x0a\x05\x01"),
            # A mapping that is not a dict: its keys, in iteration order.
            "UserDict": UserDict({10.0: "a", 5.0: "b", 1.0: "c"}),
            "__getitem__ only": Indexed(),
        }
        for label, value in accepted.items():
            with self.subTest(label):
                self.assertSameResult(capi.swe_cotrans(value, 23.4), expected)

    def test_capi_converts_held_objects_in_their_current_state(self):
        # The CAPI holds the items it took, not snapshots of their values:
        # converting item 0 changes item 1 before item 1 is converted.
        class Box:
            def __init__(self, value):
                self.value = value

            def __float__(self):
                return self.value

        class Changing:
            def __init__(self, other):
                self.other = other

            def __float__(self):
                self.other.value = 7.0
                return 10.0

        later = Box(5.0)
        self.assertSameResult(capi.swe_cotrans([Changing(later), later, 1.0], 23.4),
                              capi.swe_cotrans((10.0, 7.0, 1.0), 23.4))


class TestHelperSelfChecks(unittest.TestCase):
    """Controlled mutations of the comparison helpers (TESTING.md).

    Each wrong input must make the helper fail; each right one must pass.
    """

    def setUp(self):
        self.case = SequenceLengthTests()

    def assertDetected(self, helper, *args):
        with self.assertRaises(AssertionError):
            helper(*args)

    def test_same_result_detects_mismatches(self):
        # Each pair differs in exactly one property, so that disabling one
        # check of the helper makes exactly its case pass undetected.
        same = self.case.assertSameResult
        nan = math.nan
        angles = swisseph.types.EclipticAngles(1.0, 2.0)
        # NaN must match NaN (assertEqual alone would reject it).
        same((1, (2.0, nan), "x"), (1, (2.0, nan), "x"))
        same(angles, swisseph.types.EclipticAngles(1.0, 2.0))
        for actual, expected in (
                ((1, 2.0), (1, 2.5)),             # value
                ((1, 2.0), (1, 2)),               # float for int, equal value
                ((0.0,), (0.0, 0.0)),             # length, same prefix
                ((1, (2.0, 3.0)), (1, (2.0, 4.0))),  # nested value
                ((nan,), (0.0,)),                 # NaN for a number (value check)
                ((0.0,), (nan,)),                 # number for NaN (NaN branch)
                (("",), ("x",)),                  # message
                ((1.0, 2.0), angles),             # tuple for NamedTuple
        ):
            with self.subTest(actual=actual, expected=expected):
                self.assertDetected(same, actual, expected)

    def test_succeeded_detects_wrong_status_and_message(self):
        # As above: each wrong result differs in one property only.
        succeeded = self.case.assertSucceeded
        lunar = "capi swe_lun_eclipse_when_loc geopos"
        succeeded(lunar, (_LUNAR_ECLIPSE, (), (), ""))
        succeeded("legacy.vis_limit_mag geopos", (0.0, ()))
        for label, result in (
                (lunar, (_LUNAR_ECLIPSE | capi.SE_ECL_PARTIAL, (), (), "")),  # flag
                (lunar, (-1, (), (), "")),                       # error status
                (lunar, (_LUNAR_ECLIPSE, (), (), "error")),      # message
                ("legacy.vis_limit_mag geopos", (0, ())),        # int for float
                ("legacy.vis_limit_mag geopos", (-1.0, ())),     # float value
                ("capi swe_rise_trans geopos", (1, None, 0.0, "")),  # status 1
        ):
            with self.subTest(label, result=result):
                self.assertDetected(succeeded, label, result)
        # A call missing from STATUS is an error, not an unchecked result.
        with self.assertRaises(KeyError):
            succeeded("capi swe_unknown geopos", (0,))


if __name__ == "__main__":
    unittest.main()
