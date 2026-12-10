# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""SwissEphemerisError annotations, attribute presence and documentation."""

import ast
import inspect
import json
from pathlib import Path
import pickle
import re
import subprocess
import sys
import typing
import unittest

import swisseph
from swisseph import SwissEphemerisError

OUTPUTS = tuple[float, ...] | tuple[tuple[float, ...], ...]
CORE = {"function": str, "return_code": int, "xx": OUTPUTS, "serr": str}
OPTIONAL = {
    "star": str | None,
    "magnitude": float,
    "sector": float,
    "attributes": tuple[float, ...],
    "atmosphere": tuple[float, ...],
    "observer": tuple[float, ...],
    "objectname": str,
}
# Every public function that raises SwissEphemerisError, with the optional
# attributes it sets. A function missing here fails
# test_raisers_match_table; an error raised with other attributes fails
# test_raised_errors_match_table.
RAISERS = {
    "calc": set(), "calc_pctr": set(), "calc_ut": set(),
    "fixstar": {"star"}, "fixstar2": {"star"}, "fixstar2_ut": {"star"},
    "fixstar_ut": {"star"},
    "fixstar_mag": {"star", "magnitude"}, "fixstar2_mag": {"star", "magnitude"},
    "get_orbital_elements": set(), "nod_aps": set(), "nod_aps_ut": set(),
    "orbit_max_min_true_distance": set(), "pheno": set(), "pheno_ut": set(),
    "gauquelin_sector": {"star", "sector"},
    "get_ayanamsa_ex": set(), "get_ayanamsa_ex_ut": set(),
    "lat_to_lmt": set(), "lmt_to_lat": set(), "time_equ": set(),
    "utc_to_jd": set(),
    "helio_cross": set(), "helio_cross_ut": set(),
    "mooncross": set(), "mooncross_ut": set(), "mooncross_node": set(),
    "mooncross_node_ut": set(), "solcross": set(), "solcross_ut": set(),
    "lun_eclipse_how": set(), "lun_eclipse_when": set(),
    "lun_eclipse_when_loc": {"attributes"},
    "lun_occult_when_glob": {"star"},
    "lun_occult_when_loc": {"attributes", "star"},
    "lun_occult_where": {"attributes", "star"},
    "sol_eclipse_how": set(), "sol_eclipse_when_glob": set(),
    "sol_eclipse_when_loc": {"attributes"}, "sol_eclipse_where": {"attributes"},
    "heliacal_angle": {"atmosphere", "observer"},
    "heliacal_pheno_ut": {"atmosphere", "observer"},
    "heliacal_ut": {"atmosphere", "observer"},
    "topo_arcus_visionis": {"atmosphere", "observer"},
    "vis_limit_mag": {"atmosphere", "observer", "objectname"},
    "rise_trans": {"star"}, "rise_trans_true_hor": {"star"},
}


def construction_sites(source, filename):
    """Return (function name, first line, last line) for each call of
    SwissEphemerisError in source, the name being its first argument."""
    return [(ast.literal_eval(node.args[0]), node.lineno, node.end_lineno)
            for node in ast.walk(ast.parse(source, filename))
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == "SwissEphemerisError"]


def failing(real):
    """Wrap a CAPI function so that its result reports a failure.

    A tuple result starting with the native status (int) gets status -1;
    one starting with a date (float, the crossing searches) gets a date
    before any start date. Other results are unchanged.
    """
    def call(*args):
        result = real(*args)
        if isinstance(result, tuple) and result:
            if type(result[0]) is int:
                return (-1,) + result[1:]
            if type(result[0]) is float:
                return (-1e9,) + result[1:]
        return result
    return call


def probe():
    """Make every sample call of test_annotations fail, one CAPI function at
    a time, and report each SwissEphemerisError raised: its construction
    site and the optional attributes present when it was caught."""
    import swisseph
    from swisseph import capi
    from test_annotations import CALLS, samples

    built = []
    original_init = SwissEphemerisError.__init__

    def init(self, *args, **kwargs):
        caller = sys._getframe(1)
        built.append((self, caller.f_code.co_filename, caller.f_lineno))
        original_init(self, *args, **kwargs)

    SwissEphemerisError.__init__ = init
    names = [name for name in dir(capi) if name.startswith("swe_")]
    originals = {name: getattr(capi, name) for name in names}
    raised = []
    for function_name in sorted(CALLS):
        function = getattr(swisseph, function_name)
        for args, kwargs, *_ in samples(function_name):
            # The CAPI functions this call uses, in order.
            used = []
            for name in names:
                setattr(capi, name, lambda *a, name=name: (
                    used.append(name), originals[name](*a))[1])
            try:
                function(*args, **kwargs)
            except Exception:
                pass
            for name in names:
                setattr(capi, name, originals[name])
            for name in dict.fromkeys(used):
                setattr(capi, name, failing(originals[name]))
                built.clear()
                try:
                    function(*args, **kwargs)
                except SwissEphemerisError as error:
                    site = [(f, line) for e, f, line in built if e is error]
                    raised.append({
                        "call": function_name, "capi": name,
                        "function": error.function, "site": site,
                        "attributes": sorted(set(vars(error)) - set(CORE)),
                    })
                except Exception:  # validation of a failed result
                    pass
                finally:
                    setattr(capi, name, originals[name])
    print(json.dumps(raised))


class AnnotationTests(unittest.TestCase):
    def test_type_hints(self):
        # Evaluated at runtime: the annotations must resolve on Python 3.10+.
        self.assertEqual(typing.get_type_hints(SwissEphemerisError),
                         {**CORE, **OPTIONAL})
        init = typing.get_type_hints(SwissEphemerisError.__init__)
        self.assertEqual(init, {"function": str, "return_code": int,
                                "xx": OUTPUTS, "serr": str})

    def test_optional_attributes_are_not_class_attributes(self):
        # Annotations only: no default, so absence still raises.
        error = SwissEphemerisError("calc", -1, (1.0,), "msg")
        self.assertEqual(vars(error), {"function": "calc", "return_code": -1,
                                       "xx": (1.0,), "serr": "msg"})
        for name in {**CORE, **OPTIONAL}:
            with self.subTest(name=name):
                self.assertNotIn(name, vars(SwissEphemerisError))
        for name in OPTIONAL:
            with self.subTest(name=name):
                with self.assertRaises(AttributeError):
                    getattr(error, name)

    def test_pickle_keeps_presence(self):
        error = SwissEphemerisError("nod_aps", -1, ((1.0,), (2.0,), (3.0,), (4.0,)),
                                    "msg")
        error.star = None
        restored = pickle.loads(pickle.dumps(error))
        self.assertEqual(vars(restored), vars(error))
        self.assertIsNone(restored.star)
        self.assertFalse(hasattr(restored, "magnitude"))


class RaiseSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        package = Path(swisseph.__file__).parent
        cls.sites = {(str(path), *site[1:]): site[0]
                     for path in sorted(package.glob("*.py"))
                     for site in construction_sites(
                         path.read_text(encoding="utf-8"), path.name)}
        result = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--probe"],
            capture_output=True, text=True, timeout=300,
        )
        if result.returncode != 0:
            raise AssertionError(f"probe failed:\n{result.stderr}")
        cls.raised = json.loads(result.stdout)

    def site_of(self, report):
        # The construction site whose lines contain the caller's line.
        (filename, line), = report["site"]
        return next(site for site in self.sites
                    if site[0] == filename and site[1] <= line <= site[2])

    def test_raisers_match_table(self):
        self.assertEqual(sorted(set(self.sites.values())), sorted(RAISERS))
        for name in RAISERS:
            with self.subTest(name=name):
                self.assertTrue(callable(getattr(swisseph, name)))

    def test_raised_errors_match_table(self):
        # Each error, from each site, carries exactly the attributes of its
        # function: an omission at one of several sites is not hidden.
        for report in self.raised:
            with self.subTest(call=report["call"], capi=report["capi"]):
                site = self.site_of(report)
                self.assertEqual(report["function"], self.sites[site])
                self.assertEqual(set(report["attributes"]),
                                 RAISERS[report["function"]])

    def test_every_site_raises(self):
        # Behavioral coverage: each construction site was reached.
        reached = {self.site_of(report) for report in self.raised}
        self.assertEqual(sorted(set(self.sites) - reached), [])

    def test_docstring_lists_the_setters(self):
        doc = inspect.cleandoc(SwissEphemerisError.__doc__)
        bullets = re.findall(r"^- (.*(?:\n  .*)*)", doc, re.MULTILINE)
        documented = {}
        for bullet in bullets:
            attributes = re.findall(r"``(\w+)``:?", bullet.split(":")[0])
            functions = set(re.findall(r"(\w+)\(\)", bullet))
            for attribute in attributes:
                documented[attribute] = functions
        expected = {name: {f for f, attrs in RAISERS.items() if name in attrs}
                    for name in OPTIONAL}
        self.assertEqual(documented, expected)


class HelperTests(unittest.TestCase):
    """Mutation checks for construction_sites() and failing()."""

    def test_construction_sites(self):
        source = (
            "def f():\n"
            "    error = SwissEphemerisError(\n"
            "        'f', -1, (), '')\n"
            "    raise SwissEphemerisError('g', -1, (), '')\n"
            "def h():\n"
            "    other.SwissEphemerisError('x', -1, (), '')\n"
            "    ValueError('h')\n"
        )
        self.assertEqual(construction_sites(source, "test"),
                         [("f", 2, 3), ("g", 4, 4)])

    def test_failing(self):
        cases = (
            ((0, (1.0,), "m"), (-1, (1.0,), "m")),
            ((2451545.5, "m"), (-1e9, "m")),
            ((True, 1.0), (True, 1.0)),  # bool is not a status
            (1.5, 1.5),
            ((), ()),
        )
        for result, expected in cases:
            with self.subTest(result=result):
                self.assertEqual(failing(lambda: result)(), expected)


if __name__ == "__main__":
    if sys.argv[1:] == ["--probe"]:
        probe()
    else:
        unittest.main()
