# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""The Pythonic annotations describe what the functions accept and return.

The annotations are the only source of the expected types. For each public
function, a sample call (the one table below, keyed by function) is made
with plain values, then again with each annotated argument replaced by an
object implementing only the annotated protocol:

- SupportsFloat: an object with __float__ only;
- SupportsIndex: an object with __index__ only (for a real value, the
  rounded value, compared with a call made with that rounded real);
- Iterable[X]: a generator of such objects;
- os.PathLike[str] or os.PathLike[bytes]: an object with __fspath__ only.

Each variant must give the same outcome as the plain call, and convert
each stand-in at most once: a second conversion of the same argument may
see another value. Every plain result must match the return annotation,
and every member of every
parameter annotation (str, bytes, None, bool, protocols) must be exercised
by a sample or a stand-in. The calls run in a child process: several
functions change libswe settings.
"""

from collections.abc import Iterable
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types as pytypes
import typing
import unittest

JD = 2451545.0
SITE = (8.55, 47.37, 400.0)
MOSEPH = 4  # SEFLG_MOSEPH; checked against constants in the probe.

# Sample calls: (args, kwargs), or a list of them; a third item "data"
# marks a call that may raise SwissEphemerisError without ephemeris files.
# Defaults not given here are exercised too.
STAR = "Spica"
CALLS = {
    "azalt": ((JD, 0, SITE, (100.0, 10.0)), {"atpress": 1013.25}),
    "azalt_rev": ((JD, 0, SITE, 100.0, 10.0), {}),
    "calc": ((JD, 4, MOSEPH), {}),
    "calc_pctr": ((JD, 4, 3, MOSEPH), {}, "data"),
    "calc_ut": ((JD, 4, MOSEPH), {}),
    "close": ((), {}),
    "cotrans": (((10.0, 20.0, 1.0), -23.0), {}),
    "cotrans_sp": (((10.0, 20.0, 1.0, 1.0, 1.0, 1.0), -23.4), {}),
    "cs2degstr": ((123456,), {}),
    "cs2lonlatstr": ((123456,), {}),
    "cs2timestr": ((123456,), {}),
    "csnorm": ((123456,), {}),
    "csroundsec": ((123456,), {}),
    "d2l": ((1.5,), {}),
    "date_conversion": ((2000, 1, 1, 12.5), {}),
    "day_of_week": ((JD,), {}),
    "deg_midp": ((10.0, 350.0), {}),
    "degnorm": ((370.0,), {}),
    "deltat": ((JD,), {}),
    "deltat_ex": ((JD, MOSEPH), {}),
    "difcs2n": ((100, 200), {}),
    "difcsn": ((100, 200), {}),
    "difdeg2n": ((10.0, 350.0), {}),
    "difdegn": ((10.0, 350.0), {}),
    "difrad2n": ((1.0, 6.0), {}),
    "fixstar": ((STAR, JD, MOSEPH), {}, "data"),
    "fixstar2": ((STAR, JD, MOSEPH), {}, "data"),
    "fixstar2_mag": ((STAR,), {}, "data"),
    "fixstar2_ut": ((STAR, JD, MOSEPH), {}, "data"),
    "fixstar_mag": ((STAR,), {}, "data"),
    "fixstar_ut": ((STAR, JD, MOSEPH), {}, "data"),
    "gauquelin_sector": [((JD, 4, 0, SITE), {"flags": MOSEPH}),
                         ((JD, STAR, 0, SITE), {"flags": MOSEPH}, "data")],
    "get_astro_models": [((), {}), (("",), {})],
    "get_ayanamsa": ((JD,), {}),
    "get_ayanamsa_ex": ((JD, MOSEPH), {}),
    "get_ayanamsa_ex_ut": ((JD, MOSEPH), {}),
    "get_ayanamsa_name": ((1,), {}),
    "get_ayanamsa_ut": ((JD,), {}),
    "get_current_file_data": ((0,), {}),
    "get_denum": ((), {}),
    "get_library_path": ((), {}),
    "get_orbital_elements": ((JD, 4, MOSEPH), {}),
    "get_planet_name": ((4,), {}),
    "get_tid_acc": ((), {}),
    "heliacal_angle": ((JD, SITE, -4.0, 100.0, 120.0, 200.0, -10.0),
                       {"flags": MOSEPH}),
    "heliacal_pheno_ut": ((JD, SITE, "Venus", 1), {"flags": MOSEPH}),
    "heliacal_ut": ((JD, SITE, "Venus", 1), {"flags": MOSEPH}),
    "helio_cross": ((4, 0.0, JD), {"flags": MOSEPH}),
    "helio_cross_ut": ((4, 0.0, JD), {"flags": MOSEPH}),
    "house_name": (("P",), {}),
    "house_pos": ((100.0, 47.0, 23.4, (10.0, 0.0)), {}),
    "houses": ((JD, 47.0, 8.0), {}),
    "houses_armc": [((100.0, 47.0, 23.4), {}),
                    ((100.0, 47.0, 23.4, "I"), {"sun_declination": 10.0})],
    "houses_armc_ex2": [((100.0, 47.0, 23.4), {}),
                        ((100.0, 47.0, 23.4, "I"), {"sun_declination": 10.0})],
    "houses_ex": ((JD, 47.0, 8.0), {}),
    "houses_ex2": ((JD, 47.0, 8.0), {}),
    "jdet_to_utc": ((JD,), {}),
    "jdut1_to_utc": ((JD,), {}),
    "julday": ((2000, 1, 1, 12.5), {}),
    "lat_to_lmt": ((JD, 8.55), {}),
    "lmt_to_lat": ((JD, 8.55), {}),
    "lun_eclipse_how": [((JD, SITE), {"flags": MOSEPH}),
                        ((JD,), {"flags": MOSEPH})],
    "lun_eclipse_when": ((JD,), {"flags": MOSEPH}),
    "lun_eclipse_when_loc": ((JD, SITE), {"flags": MOSEPH}),
    "lun_occult_when_glob": [((JD, 4), {"flags": MOSEPH}),
                             ((JD, STAR), {"flags": MOSEPH}, "data")],
    "lun_occult_when_loc": [((JD, 4, SITE), {"flags": MOSEPH}),
                            ((JD, STAR, SITE), {"flags": MOSEPH}, "data")],
    "lun_occult_where": [((JD, 4), {"flags": MOSEPH}),
                         ((JD, STAR), {"flags": MOSEPH}, "data")],
    "mooncross": ((0.0, JD), {"flags": MOSEPH}),
    "mooncross_node": ((JD,), {"flags": MOSEPH}),
    "mooncross_node_ut": ((JD,), {"flags": MOSEPH}),
    "mooncross_ut": ((0.0, JD), {"flags": MOSEPH}),
    "nod_aps": ((JD, 4), {"flags": MOSEPH}),
    "nod_aps_ut": ((JD, 4), {"flags": MOSEPH}),
    "orbit_max_min_true_distance": ((JD, 4), {"flags": MOSEPH}),
    "pheno": ((JD, 4), {"flags": MOSEPH}),
    "pheno_ut": ((JD, 4), {"flags": MOSEPH}),
    "rad_midp": ((1.0, 6.0), {}),
    "radnorm": ((7.0,), {}),
    "refrac": ((10.0, 1013.25, 15.0, 0), {}),
    "refrac_extended": ((10.0, 0.0, 1013.25, 15.0, 0.0065, 0), {}),
    "revjul": ((JD,), {}),
    "rise_trans": [((JD, 0, 1, SITE), {"pressure": 1013.25, "flags": MOSEPH}),
                   ((JD, STAR, 1, SITE), {"flags": MOSEPH}, "data")],
    "rise_trans_true_hor": [((JD, 0, 1, SITE),
                             {"pressure": 1013.25, "horizon": 0.5,
                              "flags": MOSEPH}),
                            ((JD, STAR, 1, SITE), {"flags": MOSEPH}, "data")],
    "set_astro_models": (("",), {}),
    "set_delta_t_userdef": ((-1e-10,), {}),
    "set_ephe_path": [((tempfile.gettempdir(),), {}),
                      ((os.fsencode(tempfile.gettempdir()),), {}), ((), {})],
    "set_interpolate_nut": ((False,), {}),
    "set_jpl_file": [(("de441.eph",), {}), ((b"de441.eph",), {})],
    "set_lapse_rate": ((0.0065,), {}),
    "set_sid_mode": ((1, 0.0, 0.0), {}),
    "set_tid_acc": ((-25.8,), {}),
    "set_topo": ((8.55, 47.37, 400.0), {}),
    "sidtime": ((JD,), {}),
    "sidtime0": ((JD, 23.4, 0.0), {}),
    "sol_eclipse_how": ((JD, SITE), {"flags": MOSEPH}),
    "sol_eclipse_when_glob": ((JD,), {"flags": MOSEPH}),
    "sol_eclipse_when_loc": ((JD, SITE), {"flags": MOSEPH}),
    "sol_eclipse_where": ((JD,), {"flags": MOSEPH}),
    "solcross": ((0.0, JD), {"flags": MOSEPH}),
    "solcross_ut": ((0.0, JD), {"flags": MOSEPH}),
    "split_deg": ((123.4567,), {}),
    "time_equ": ((JD,), {}),
    "topo_arcus_visionis": ((JD, SITE, -4.0, 100.0, 10.0, 120.0, 200.0, -10.0),
                            {"flags": MOSEPH}),
    "utc_time_zone": ((2000, 1, 1, 12, 0, 30.5, 1.0), {}),
    "utc_to_jd": ((2000, 1, 1, 12, 0, 30.5), {}),
    "version": ((), {}),
    "vis_limit_mag": ((JD, SITE, "Venus"), {"flags": MOSEPH}),
}


def samples(name):
    entry = CALLS[name]
    return entry if isinstance(entry, list) else [entry]


# The stand-ins created since the last clear(), to count their conversions.
STAND_INS = []


class FloatOnly:
    def __init__(self, value):
        self.value = float(value)
        self.conversions = 0
        STAND_INS.append(self)

    def __float__(self):
        self.conversions += 1
        return self.value

    def __repr__(self):
        return f"FloatOnly({self.value!r})"


class IndexOnly:
    def __init__(self, value):
        self.value = value
        self.conversions = 0
        STAND_INS.append(self)

    def __index__(self):
        self.conversions += 1
        return self.value

    def __repr__(self):
        return f"IndexOnly({self.value!r})"


class PathOnly:
    def __init__(self, value):
        self.value = value
        self.conversions = 0
        STAND_INS.append(self)

    def __fspath__(self):
        self.conversions += 1
        return self.value


def members(annotation):
    """The members of a union annotation, or the annotation itself."""
    if typing.get_origin(annotation) in (typing.Union, pytypes.UnionType):
        return typing.get_args(annotation)
    return (annotation,)


def variants(annotation, value):
    """Yield (label, factory, baseline) for each protocol-only stand-in.

    factory builds a fresh stand-in per call (generators are single use);
    baseline is the plain value it must behave like: value itself, or the
    rounded real behind an __index__ stand-in. Stand-ins follow the members
    of the annotation, nothing else.
    """
    seen = set()
    for member in members(annotation):
        origin = typing.get_origin(member)
        found = []
        if origin is Iterable:
            if value is not None and not isinstance(value, (str, bytes)):
                item, = typing.get_args(member)
                per_item = [{label: (factory, base)
                             for label, factory, base in variants(item, v)}
                            for v in value]
                # A stand-in kind applies only if every item supports it.
                for label in per_item[0]:
                    if all(label in kinds for kinds in per_item):
                        found.append((
                            f"iterable of {label}",
                            lambda label=label: (kinds[label][0]()
                                                 for kinds in per_item),
                            tuple(kinds[label][1] for kinds in per_item)))
        elif origin is os.PathLike:
            kind, = typing.get_args(member)
            if type(value) is kind:
                found.append(("__fspath__", lambda: PathOnly(value), value))
        elif member is typing.SupportsFloat:
            if type(value) in (int, float):
                found.append(("__float__", lambda: FloatOnly(value), value))
        elif member is typing.SupportsIndex:
            if type(value) is int:
                found.append(("__index__", lambda: IndexOnly(value), value))
            elif type(value) is float:
                rounded = round(value)
                found.append(("__index__", lambda: IndexOnly(rounded),
                              float(rounded)))
        for label, factory, baseline in found:
            if label not in seen:
                seen.add(label)
                yield label, factory, baseline


def admits(annotation, value):
    """Whether value itself is an instance of the annotation."""
    member_list = members(annotation)
    if len(member_list) > 1:
        return any(admits(member, value) for member in member_list)
    origin = typing.get_origin(annotation)
    if annotation is type(None):
        return value is None
    if annotation in (str, bytes, bool, int, float):
        return type(value) is annotation
    if annotation is typing.SupportsFloat:
        return type(value) in (int, float)
    if annotation is typing.SupportsIndex:
        return type(value) is int
    if origin is os.PathLike:
        return isinstance(value, os.PathLike)
    if origin is Iterable:
        item, = typing.get_args(annotation)
        return (type(value) is tuple
                and all(admits(item, v) for v in value))
    raise AssertionError(f"unsupported annotation {annotation!r}")


def exercised(member, value):
    """Whether calling with value exercises this annotation member."""
    if member is type(None):
        return value is None
    if member in (str, bytes, bool, int, float):
        return type(value) is member
    return any(True for _ in variants(member, value))


def check_value(value, annotation, path):
    """Return the mismatches between value and annotation (exact types)."""
    origin = typing.get_origin(annotation)
    if annotation is None or annotation is type(None):
        return [] if value is None else [f"{path}: {value!r} is not None"]
    if origin in (typing.Union, pytypes.UnionType):
        for member in typing.get_args(annotation):
            if not check_value(value, member, path):
                return []
        return [f"{path}: {type(value).__name__} matches no member of "
                f"{annotation}"]
    if origin is tuple:
        args = typing.get_args(annotation)
        if type(value) is not tuple:
            return [f"{path}: {type(value).__name__} is not a tuple"]
        if len(args) == 2 and args[1] is Ellipsis:
            args = (args[0],) * len(value)
        if len(args) != len(value):
            return [f"{path}: {len(value)} items, annotation has {len(args)}"]
        return [m for i, (v, a) in enumerate(zip(value, args))
                for m in check_value(v, a, f"{path}[{i}]")]
    if isinstance(annotation, type) and hasattr(annotation, "_fields"):
        if type(value) is not annotation:
            return [f"{path}: {type(value).__name__} is not "
                    f"{annotation.__name__}"]
        hints = typing.get_type_hints(annotation)
        return [m for field in annotation._fields
                for m in check_value(getattr(value, field), hints[field],
                                     f"{path}.{field}")]
    if annotation in (int, float, str, bool):
        if type(value) is not annotation:
            return [f"{path}: {type(value).__name__} is not "
                    f"{annotation.__name__} ({value!r})"]
        return []
    return [f"{path}: unsupported annotation {annotation!r}"]


def probe():
    """Run every sample call and its variants; print a JSON report."""
    import inspect
    import swisseph

    report = {}

    def outcome(function, args, kwargs):
        try:
            return "ok", function(*args, **kwargs)
        except swisseph.SwissEphemerisError as error:
            return "error", (error.function, error.return_code, error.serr)

    def outcome_with(function, signature, arguments):
        # BoundArguments keeps positional-only parameters positional.
        call = inspect.BoundArguments(signature, arguments)
        return outcome(function, call.args, call.kwargs)

    for name in swisseph.__all__:
        function = getattr(swisseph, name)
        if not inspect.isfunction(function):
            continue
        entry = report[name] = {"problems": [], "variants": []}
        problems = entry["problems"]
        if name not in CALLS:
            problems.append("no sample call")
            continue
        signature = inspect.signature(function)
        hints = typing.get_type_hints(function)
        for parameter in signature.parameters.values():
            if parameter.name not in hints:
                problems.append(f"{parameter.name} is not annotated")
        if "return" not in hints:
            problems.append("no return annotation")
        missing = {(p.name, m) for p in signature.parameters.values()
                   for m in members(hints.get(p.name))}
        for args, kwargs, *data in samples(name):
            bound = signature.bind(*args, **kwargs)
            bound.apply_defaults()
            try:
                status, plain = outcome(function, args, kwargs)
            except Exception as error:  # reported; the parent asserts
                problems.append(f"{args}: {type(error).__name__}: {error}")
                continue
            if status != "ok" and not data:
                problems.append(f"{args}: {plain}")
            if status == "ok":
                problems += check_value(plain, hints["return"], "return")
            for parameter in signature.parameters.values():
                annotation = hints[parameter.name]
                value = bound.arguments[parameter.name]
                if not admits(annotation, value):
                    problems.append(f"{parameter.name}={value!r} is not "
                                    f"admitted by {annotation}")
                missing -= {(parameter.name, m) for m in members(annotation)
                            if exercised(m, value)}
                for label, factory, baseline in variants(annotation, value):
                    reference = bound.arguments.copy()
                    reference[parameter.name] = baseline
                    expected = repr(outcome_with(function, signature, reference)
                                    if baseline != value else (status, plain))
                    stand_in = bound.arguments.copy()
                    STAND_INS.clear()
                    stand_in[parameter.name] = factory()
                    try:
                        result = repr(outcome_with(function, signature,
                                                   stand_in))
                    except Exception as error:
                        result = f"{type(error).__name__}: {error}"
                    entry["variants"].append(f"{parameter.name}: {label}")
                    problems += [f"{parameter.name} as {label}: {made!r} "
                                 f"converted {made.conversions} times"
                                 for made in STAND_INS if made.conversions > 1]
                    if result != expected:
                        problems.append(f"{parameter.name} as {label}: "
                                        f"{result} != {expected}")
        problems += [f"{p}: {m} never exercised"
                     for p, m in sorted(missing, key=str)]
    print(json.dumps(report))


class AnnotationFidelityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        result = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--probe"],
            capture_output=True, text=True, timeout=300,
        )
        if result.returncode != 0:
            raise AssertionError(f"probe failed:\n{result.stderr}")
        cls.report = json.loads(result.stdout)

    def test_moseph_flag(self):
        # The sample table spells SEFLG_MOSEPH as a literal.
        from swisseph import constants
        self.assertEqual(MOSEPH, constants.SEFLG_MOSEPH)

    def test_every_function_has_a_sample_call(self):
        self.assertEqual(sorted(self.report), sorted(CALLS))

    def test_annotations_match_behavior(self):
        for name, entry in sorted(self.report.items()):
            with self.subTest(function=name):
                self.assertEqual(entry["problems"], [])

    def test_variants_were_exercised(self):
        # Spot checks that the stand-ins follow the annotations.
        expected = {
            "calc_ut": {"tjd_ut: __float__", "tjd_ut: __index__",
                        "body: __index__", "flags: __index__"},
            "rise_trans": {"body: __index__", "geopos: iterable of __float__",
                           "event: __index__"},
            "house_pos": {"objcoord: iterable of __float__"},
            "cotrans": {"coordinates: iterable of __float__",
                        "coordinates: iterable of __index__"},
            "set_ephe_path": {"path: __fspath__"},
            "houses_armc": {"sun_declination: __float__",
                            "sun_declination: __index__"},
        }
        for name, labels in expected.items():
            with self.subTest(function=name):
                self.assertLessEqual(labels, set(self.report[name]["variants"]))


class HelperTests(unittest.TestCase):
    """Mutation checks for variants() and check_value()."""

    def test_variants(self):
        from swisseph.types import FloatLike
        cases = (
            (FloatLike, 2.0, {"__float__", "__index__"}),
            (FloatLike, 2.5, {"__float__", "__index__"}),
            (typing.SupportsIndex, 3, {"__index__"}),
            (typing.SupportsIndex | str, "Spica", set()),
            (FloatLike | None, None, set()),
            (Iterable[FloatLike], (1.0, 2.5),
             {"iterable of __float__", "iterable of __index__"}),
            (Iterable[FloatLike], "ab", set()),
            (Iterable[FloatLike] | None, None, set()),
            (str | bytes | os.PathLike[str], "/tmp", {"__fspath__"}),
            (str | bytes | os.PathLike[bytes], "/tmp", set()),
            (os.PathLike[bytes], b"/tmp", {"__fspath__"}),
            (bool, True, set()),
            (int, 3, set()),
        )
        for annotation, value, labels in cases:
            with self.subTest(annotation=annotation, value=value):
                found = {label: (factory, baseline)
                         for label, factory, baseline in variants(annotation,
                                                                  value)}
                self.assertEqual(set(found), labels)
                for label, (factory, baseline) in found.items():
                    made = factory()
                    items = tuple(made) if isinstance(value, tuple) else (made,)
                    bases = baseline if isinstance(value, tuple) else (baseline,)
                    self.assertEqual(len(items), len(bases))
                    for item, base in zip(items, bases):
                        if label.endswith("__fspath__"):
                            self.assertIs(type(item), PathOnly)
                            self.assertEqual(os.fspath(item), base)
                        elif label.endswith("__index__"):
                            self.assertIs(type(item), IndexOnly)
                            self.assertEqual(item.__index__(), base)
                        else:
                            self.assertIs(type(item), FloatOnly)
                            self.assertEqual(float(item), base)
                    # The baseline is the value, or its rounding for
                    # __index__ stand-ins.
                    expected = (tuple(float(round(v)) for v in value)
                                if label == "iterable of __index__"
                                else float(round(value))
                                if label == "__index__" and type(value) is float
                                else value)
                    self.assertEqual(baseline, expected)

    def test_admits(self):
        from swisseph.types import FloatLike
        cases = (
            (FloatLike, 1.5, True), (FloatLike, 1, True), (FloatLike, "1", False),
            (FloatLike, True, False), (typing.SupportsIndex, 1.0, False),
            (typing.SupportsIndex | str, "Spica", True),
            (Iterable[FloatLike] | None, None, True),
            (Iterable[FloatLike], (1.0, 2), True),
            (Iterable[FloatLike], (1.0, "2"), False),
            (Iterable[FloatLike], [1.0], False),  # samples use tuples
            (str | os.PathLike[str], b"p", False),
            (os.PathLike[str], PathOnly("p"), True),
        )
        for annotation, value, result in cases:
            with self.subTest(annotation=annotation, value=value):
                self.assertIs(admits(annotation, value), result)

    def test_exercised(self):
        from swisseph.types import FloatLike
        cases = (
            (type(None), None, True), (type(None), 0, False),
            (str, "x", True), (str, b"x", False), (bytes, b"x", True),
            (bool, False, True), (int, False, False),
            (typing.SupportsFloat, 1.5, True), (typing.SupportsIndex, "1", False),
            (Iterable[FloatLike], (1.0,), True), (Iterable[FloatLike], None, False),
            (os.PathLike[str], "p", True), (os.PathLike[str], b"p", False),
        )
        for member, value, result in cases:
            with self.subTest(member=member, value=value):
                self.assertIs(exercised(member, value), result)

    def test_check_value(self):
        from swisseph import types
        good = types.JulianDates(1.0, 2.0)
        self.assertEqual(check_value(good, types.JulianDates, "r"), [])
        self.assertEqual(check_value(types.JulianDates(1, 2.0),
                                     types.JulianDates, "r"),
                         ["r.jd_tt: int is not float (1)"])
        self.assertEqual(check_value((1.0, "x"), tuple[float, ...], "t"),
                         ["t[1]: str is not float ('x')"])
        self.assertEqual(check_value((1.0,), tuple[float, float], "t"),
                         ["t: 1 items, annotation has 2"])
        self.assertEqual(check_value(None, str | None, "s"), [])
        self.assertEqual(check_value(1.0, str | None, "s"),
                         ["s: float matches no member of str | None"])
        self.assertEqual(check_value(True, int, "i"),
                         ["i: bool is not int (True)"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--probe"]:
        probe()
    else:
        unittest.main()
