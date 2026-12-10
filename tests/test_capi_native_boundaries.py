# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import json
import os
import subprocess
import sys
import tempfile
import unittest

from ephemeris_data import find_ephemeris_path

from swisseph import capi


# SWE-019: fixed-star calls that bypass the SE_ECL_NUT guard.
# argv: ephemeris directory, star, full name returned by libswe,
# JSON pins or null, and a catalogue-only star expected to be missing ("").
_STAR_SCRIPT = """
import json
import sys

import swisseph
from swisseph import capi as c
from swisseph import legacy

path, star, full_name, pins, missing = sys.argv[1:6]
pins = json.loads(pins)
# Set the path explicitly: without this call libswe searches its compiled
# default, which includes the current directory. The caller removes
# SE_EPHE_PATH, which libswe would otherwise prefer to this argument.
c.swe_set_ephe_path(path)

jd = 2451545.0
flags = c.SEFLG_MOSEPH
site = (8.0, 47.0, 0.0)
R, S = c.SE_CALC_RISE, c.SE_CALC_SET
NOREF, DISC = c.SE_BIT_NO_REFRACTION, c.SE_BIT_DISC_CENTER
OTHERS = (c.SE_ECL_NUT, c.SE_MARS)

def check(condition, *info):
    if not condition:
        raise AssertionError(info)

def close(value, expected, delta, *info):
    check(abs(value - expected) <= delta, value, expected, *info)

def horizontal(t):
    xx = c.swe_fixstar_ut(star, t, flags | c.SEFLG_EQUATORIAL)
    check(xx[0] == flags | c.SEFLG_EQUATORIAL and xx[1] == full_name, xx)
    return c.swe_azalt(t, c.SE_EQU2HOR, site, 0, 0, xx[2])

# Rise, set and transits. libswe ignores ipl for a star, so SE_ECL_NUT and
# Mars must give exactly the canonical result, and swe_rise_trans() must
# equal swe_rise_trans_true_hor() with a zero horizon (no fast path).
events = {"rise": R, "set": S, "rise_noref": R | NOREF,
          "set_noref": S | NOREF, "rise_disc": R | DISC,
          "mtransit": c.SE_CALC_MTRANSIT, "itransit": c.SE_CALC_ITRANSIT}
times = {}
for label, rsmi in events.items():
    canonical = c.swe_rise_trans(jd, c.SE_SUN, star, flags, rsmi, site, 0, 0)
    code, name, t, serr = canonical
    check(code == 0 and name == full_name and serr == "", label, canonical)
    check(jd < t < jd + 1, label, t)
    check(c.swe_rise_trans_true_hor(jd, c.SE_SUN, star, flags, rsmi, site,
                                    0, 0, 0.0) == canonical, label)
    for body in OTHERS:
        check(c.swe_rise_trans(jd, body, star, flags, rsmi, site, 0, 0)
              == canonical, label, body)
        check(c.swe_rise_trans_true_hor(jd, body, star, flags, rsmi, site,
                                        0, 0, 0.0) == canonical, label, body)
    times[label] = t
# A star has no disc: the disc-center bit changes nothing.
check(times["rise_disc"] == times["rise"], times)

# Independent geometry. libswe computes the star position once at the
# start date and reuses it during the search; the apparent place moves by
# under 1 arcsecond per day. Allow 3e-4 degrees (about 1 arcsecond) of
# altitude, and 1e-3 degrees of azimuth on the meridian, where the
# position error is magnified by up to 1 / cos(altitude) (about 2 here).
for label in ("rise_noref", "set_noref"):
    azimuth, true_altitude, _ = horizontal(times[label])
    close(true_altitude, 0.0, 3e-4, label)
azimuth = horizontal(times["mtransit"])[0]  # azimuth is measured from south
close(min(azimuth, 360.0 - azimuth), 0.0, 1e-3, "mtransit", azimuth)
close(horizontal(times["itransit"])[0], 180.0, 1e-3, "itransit")
check(horizontal(times["mtransit"])[1] > 0, "upper culmination below horizon")
if pins is not None:
    for label in ("rise", "set", "mtransit", "itransit"):
        close(times[label], pins[label], 1e-8, label)  # about 1 ms

# Gauquelin sectors: methods 4 and 5 are the guarded ones; 0 and 1 are
# also exempt from the SWE-010 speed guard when a star is named.
sectors = []
for method in range(6):
    canonical = c.swe_gauquelin_sector(jd, c.SE_SUN, star, flags, method,
                                       site, 0, 0)
    code, name, sector, serr = canonical
    check(code == 0 and name == full_name and serr == "", method, canonical)
    check(1.0 <= sector < 37.0, method, sector)
    for body in OTHERS:
        check(c.swe_gauquelin_sector(jd, body, star, flags, method, site, 0, 0)
              == canonical, method, body)
    sectors.append(sector)
for method in (0, 1):
    speed3 = c.swe_gauquelin_sector(jd, c.SE_ECL_NUT, star,
                                    flags | c.SEFLG_SPEED3, method, site, 0, 0)
    check(speed3 == (0, full_name, sectors[method], ""), method, speed3)
# A star has no disc, so methods 4 and 5 equal methods 2 and 3.
check(sectors[4] == sectors[2] and sectors[5] == sectors[3], sectors)

def rise_set_time(t, rsmi):
    code, name, value, serr = c.swe_rise_trans(t, c.SE_SUN, star, flags, rsmi,
                                               site, 0, 0)
    check(code == 0 and serr == "", t, rsmi, code, serr)
    return value

# Methods 2 and 3 from the rise and set times, as documented: 18 sectors
# above the horizon from rise to set, 18 below from set to rise.
for method, bits in ((2, NOREF | DISC), (3, 0)):
    rise = rise_set_time(jd, R | bits)
    setting = rise_set_time(jd, S | bits)
    if rise < setting:
        last = rise_set_time(setting - 1.2, S | bits)
        expected = (jd - last) / (rise - last) * 18 + 19
    else:
        last = rise_set_time(rise - 1.2, R | bits)
        expected = (jd - last) / (setting - last) * 18 + 1
    close(sectors[method], expected, 1e-9, method)
if pins is not None:
    for method, expected in enumerate(pins["sectors"]):
        close(sectors[method], expected, 1e-9, method)

# Python layers pass the star name with ipl 0 and return the CAPI values.
for name, rsmi in (("rise_trans", R), ("rise_trans", S),
                   ("rise_trans_true_hor", R), ("rise_trans_true_hor", S)):
    t = times["rise" if rsmi == R else "set"]
    result = getattr(swisseph, name)(jd, star, rsmi, site, flags=flags)
    check(tuple(result) == (0, t, full_name, ""), name, result)
    result = getattr(legacy, name)(jd, star, rsmi, site, flags=flags)
    check(result == (0, (t,) + (0.0,) * 9), name, result)
for method in range(6):
    result = swisseph.gauquelin_sector(jd, star, method, site, attemp=0.0,
                                       flags=flags)
    check(tuple(result) == (0, sectors[method], full_name, ""), method, result)
    result = legacy.gauquelin_sector(jd, star, method, site, flags=flags)
    check(result == sectors[method], method, result)

# Missing catalogue: the native diagnostic is preserved, never replaced by
# the SWE-019 ValueError.
if missing:
    message = "SwissEph file 'sefstars.txt' not found in PATH '%s/'" % path
    failed = (-1, missing, 0.0, message)
    for body in (c.SE_SUN,) + OTHERS:
        for rsmi in (R, S):
            check(c.swe_rise_trans(jd, body, missing, flags, rsmi, site, 0, 0)
                  == failed, body, rsmi)
            check(c.swe_rise_trans_true_hor(jd, body, missing, flags, rsmi,
                                            site, 0, 0, 0.0) == failed,
                  body, rsmi)
        for method in (4, 5):
            check(c.swe_gauquelin_sector(jd, body, missing, flags, method,
                                         site, 0, 0) == failed, body, method)
    for name, args in (("rise_trans", (jd, missing, R, site)),
                       ("rise_trans_true_hor", (jd, missing, R, site)),
                       ("gauquelin_sector", (jd, missing, 4, site))):
        try:
            getattr(swisseph, name)(*args, flags=flags)
        except swisseph.SwissEphemerisError as exc:
            check(type(exc) is swisseph.SwissEphemerisError, name, exc)
            check((exc.return_code, exc.serr, exc.star, exc.xx)
                  == (-1, message, missing, (0.0,)), name, exc)
        else:
            raise AssertionError(name)
        try:
            getattr(legacy, name)(*args, flags=flags)
        except legacy.Error as exc:
            check(type(exc) is legacy.Error, name, exc)
            check(str(exc) == "swisseph.%s: %s" % (name, message), name, exc)
        else:
            raise AssertionError(name)
"""


# Sequence arguments read by capi_sequence_to_doubles while Python code runs.
# Converting an item calls its __float__, which can mutate the container
# being read. The CAPI used to read a list in place with borrowed
# references and a length checked once: a __float__ that cleared the list
# made the next read go past its end and crashed the interpreter. Each
# case runs in a subprocess so that a regression shows as a failing exit
# status (for example -11, SIGSEGV) instead of killing the whole test run.
_MUTATION_SCRIPT = """
from swisseph import capi as c

def check(condition, *info):
    if not condition:
        raise AssertionError(info)

class Clearing:
    # Clears the list that holds it, then converts normally.
    def __init__(self, container, value):
        self.container, self.value = container, value

    def __float__(self):
        self.container.clear()
        return self.value

class Replacing:
    # Replaces the other items, dropping the last references to them.
    def __init__(self, container, value):
        self.container, self.value = container, value

    def __float__(self):
        self.container[1:] = [object()] * 20
        return self.value

def hostile(kind, values):
    container = []
    container.extend([kind(container, values[0]), *values[1:]])
    return container

geopos = (8.0, 47.0, 0.0)
atm = (1013.25, 15.0, 40.0, 0.0)
obs = (25.0, 1.0, 0.0, 0.0, 0.0, 0.0)
xpo = (10.0, 5.0, 1.0, 0.1, 0.2, 0.3)
calls = (
    # Generic arrays (capi_sequence_to_doubles).
    ("swe_cotrans", xpo[:3], lambda s: c.swe_cotrans(s, 23.4)),
    ("swe_cotrans_sp", xpo, lambda s: c.swe_cotrans_sp(s, 23.4)),
    ("swe_azalt", geopos, lambda s: c.swe_azalt(
        2451545.0, c.SE_ECL2HOR, s, 0.0, 15.0, (10.0, 5.0, 1.0))),
    ("swe_houses_armc", (0.0,) * 9 + (10.0,), lambda s: c.swe_houses_armc(
        120.0, 47.0, 23.4, ord("I"), s)),
    # Heliacal arrays (capi_heliacal_arrays, same helper).
    ("swe_vis_limit_mag dobs", obs, lambda s: c.swe_vis_limit_mag(
        2451545.0, geopos, atm, s, "Venus", c.SEFLG_MOSEPH)),
)
for kind in (Clearing, Replacing):
    for name, values, call in calls:
        # The objects taken from the list are converted, whatever happens
        # to the list afterwards: the result must equal the one for an
        # untouched tuple, not merely not crash.
        expected = call(tuple(values))
        # Guard the reference itself: swe_houses_armc and swe_vis_limit_mag
        # return status 0 first; the others return coordinates.
        if name in ("swe_houses_armc", "swe_vis_limit_mag dobs"):
            check(expected[0] == 0, name, expected)
        actual = call(hostile(kind, values))
        check(actual == expected, kind.__name__, name, actual, expected)
"""


def _env_without_ephe_path():
    # libswe gives SE_EPHE_PATH priority over swe_set_ephe_path().
    env = dict(os.environ)
    env.pop("SE_EPHE_PATH", None)
    return env


class CapiNativeBoundariesTests(unittest.TestCase):
    def test_sequence_mutated_during_conversion(self):
        # Memory safety of capi_sequence_to_doubles: see _MUTATION_SCRIPT.
        result = subprocess.run([sys.executable, "-c", _MUTATION_SCRIPT],
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_sequence_prefix_only_is_read(self):
        # Trailing items are never requested. Before, PySequence_Fast copied
        # a non-list sequence in full. The guarded sequence detects that
        # without any allocation: a defective version fails at the first
        # extra index, and the recorded indices catch one that would
        # swallow the error. Do not use a huge sequence such as
        # range(10**12) instead: a defective version would try to copy it
        # and could exhaust memory before the timeout (see TESTING.md).
        result = subprocess.run([sys.executable, "-c", """
from swisseph import capi as c

class Guarded:
    # Six items, of which three are required; any later index fails.
    def __init__(self, values):
        self.values, self.read = values, []

    def __len__(self):
        return 6

    def __getitem__(self, index):
        self.read.append(index)
        if index >= len(self.values):
            raise AssertionError(f"item {index} read past the prefix")
        return self.values[index]

expected = c.swe_cotrans((10.0, 5.0, 1.0), 23.4)
guarded = Guarded((10.0, 5.0, 1.0))
actual = c.swe_cotrans(guarded, 23.4)
if actual != expected:
    raise AssertionError((actual, expected))
if guarded.read != [0, 1, 2]:
    raise AssertionError(guarded.read)
"""], capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_eclipse_lunation_bounds(self):
        subprocess.run([sys.executable, "-c", """
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

site = (0, 0, 0)
flags = capi.SEFLG_MOSEPH
for index in (2**31 + 1, -2**31 - 1):
    jd = 2451545.0 + index * 365.2425 / 12.3685
    for name in ("sol_eclipse_when_glob", "sol_eclipse_when_loc",
                 "lun_eclipse_when", "lun_eclipse_when_loc"):
        local = name.endswith("_loc")
        raw_args = (jd, flags, site if local else 0, 0)
        wrapper_args = (jd, site) if local else (jd,)
        for module, fn_name, args in (
            (capi, "swe_" + name, raw_args),
            (swisseph, name, wrapper_args),
            (legacy, name, wrapper_args),
        ):
            fn = getattr(module, fn_name)
            try:
                fn(*args)
            except ValueError as exc:
                check("safe lunation range" in str(exc), (fn, exc))
            else:
                raise AssertionError((fn, jd))
"""], check=True, timeout=10)

    def test_ecl_nut_three_point_speed_rejected(self):
        # SWE-010. Isolate failures if a regression reaches the native path.
        subprocess.run([sys.executable, "-c", """
import swisseph
from swisseph import capi as c
from swisseph import legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd = 2451545.0
ecl = c.SE_ECL_NUT
base = c.SEFLG_MOSEPH
explicit = base | c.SEFLG_SPEED3
implicit = base | c.SEFLG_SPEED | c.SEFLG_TOPOCTR
site = (0, 0, 0)
for fn, args in (
    (c.swe_calc, (jd, ecl, explicit)),
    (c.swe_calc_ut, (jd, ecl, explicit)),
    (c.swe_calc, (jd, ecl, implicit | c.SEFLG_TRUEPOS)),
    (c.swe_calc_ut, (jd, ecl, implicit | c.SEFLG_HELCTR)),
    (c.swe_calc_ut, (jd, ecl, implicit | c.SEFLG_SPEED3)),
    (c.swe_calc_pctr, (jd, c.SE_MARS, c.SE_EARTH, explicit)),
    (c.swe_calc_pctr, (jd, c.SE_MARS, c.SE_EARTH, implicit)),
    (c.swe_gauquelin_sector, (jd, ecl, None, explicit, 0, site, 0, 0)),
    (c.swe_gauquelin_sector, (jd, ecl, "", implicit, 1, site, 0, 0)),
    *((layer.calc, (jd, ecl, explicit))
      for layer in (swisseph, legacy)),
    *((layer.calc_ut, (jd, ecl, implicit))
      for layer in (swisseph, legacy)),
    *((layer.calc_pctr, (jd, c.SE_MARS, c.SE_EARTH, explicit))
      for layer in (swisseph, legacy)),
):
    try:
        fn(*args)
    except ValueError as exc:
        check("three-point speed" in str(exc), (fn, exc))
    else:
        raise AssertionError((fn, args))

for layer in (swisseph, legacy):
    try:
        layer.gauquelin_sector(jd, ecl, 1, site, flags=implicit)
    except ValueError as exc:
        check("three-point speed" in str(exc), (layer, exc))
    else:
        raise AssertionError(layer)
"""], check=True, timeout=10)

    def test_ecl_nut_table_reads_rejected(self):
        # SWE-019. Libswe indexes pla_diam[] and mag_elem[] with SE_ECL_NUT.
        # The unguarded native path is never executed here. A broken guard
        # fails in a subprocess, with a timeout, instead of the whole run.
        subprocess.run([sys.executable, "-c", """
import swisseph
from swisseph import capi as c
from swisseph import legacy

jd = 2451545.0
ecl = c.SE_ECL_NUT
flags = c.SEFLG_MOSEPH
site = (8, 47, 0)
rise, setting = c.SE_CALC_RISE, c.SE_CALC_SET
mtr, itr = c.SE_CALC_MTRANSIT, c.SE_CALC_ITRANSIT
disc = c.SE_BIT_DISC_CENTER
PHENO = "SE_ECL_NUT is not a celestial body for phenomena"
RISE = "SE_ECL_NUT is not supported for rise or set without SE_BIT_DISC_CENTER"

def check(condition, *info):
    if not condition:
        raise AssertionError(info)

def rejected(message, fn, *args, **kw):
    try:
        fn(*args, **kw)
    except ValueError as exc:
        check(type(exc) is ValueError and str(exc) == message, fn, exc)
    else:
        raise AssertionError((fn, args))

# Phenomena: every layer, TT and UT.
for fn in (c.swe_pheno, c.swe_pheno_ut):
    rejected(PHENO, fn, jd, ecl, flags)
for layer in (swisseph, legacy):
    for name in ("pheno", "pheno_ut"):
        rejected(PHENO, getattr(layer, name), jd, ecl)
        rejected(PHENO, getattr(layer, name), jd, ecl, flags=flags)

# Rise and set without the disc center, with no star: rejected.
for name in ("swe_rise_trans", "swe_rise_trans_true_hor"):
    fn = getattr(c, name)
    extra = (0.0,) if name.endswith("hor") else ()
    for rsmi in (rise, setting, 0, rise | c.SE_BIT_NO_REFRACTION):
        for star in (None, ""):
            rejected(RISE, fn, jd, ecl, star, flags, rsmi, site, 0, 0, *extra)
    # Native behavior where the diameter table is not read: success with
    # the same event time for a missing and an empty star name.
    for rsmi, expected in ((rise | disc, 2451545.083333254),
                           (mtr, 2451545.198187733),
                           (itr, 2451545.6968225082)):
        results = [fn(jd, ecl, star, flags, rsmi, site, 0, 0, *extra)
                   for star in (None, "")]
        for (code, star, tret, serr), name_in in zip(results, (None, "")):
            check(code == 0 and star == name_in and serr == "", name, rsmi,
                  code, star, serr)
            # Moshier is deterministic; the value is a regression pin.
            check(abs(tret - expected) < 1e-6, name, rsmi, tret)
for layer in (swisseph, legacy):
    for name in ("rise_trans", "rise_trans_true_hor"):
        for rsmi in (rise, setting):
            rejected(RISE, getattr(layer, name), jd, ecl, rsmi, site,
                     flags=flags)

# Gauquelin: methods 4 and 5 are rejected; 0 to 3 keep native results.
for method in (4, 5):
    rejected(RISE, c.swe_gauquelin_sector, jd, ecl, None, flags, method,
             site, 0, 0)
    for layer in (swisseph, legacy):
        rejected(RISE, layer.gauquelin_sector, jd, ecl, method, site,
                 flags=flags)
for method, expected in ((0, 4.204165562824483), (1, 1.6000765269047974),
                         (2, 17.65671779479059), (3, 17.65671779479059)):
    code, star, sector, serr = c.swe_gauquelin_sector(
        jd, ecl, None, flags, method, site, 0, 0)
    check(code == 0 and star is None and serr == "", method, code, serr)
    check(abs(sector - expected) < 1e-9, method, sector)

# Neighbors keep native behavior: no blanket rejection.
# Fictitious bodies need seorbel.txt, so they are not used here.
for body in (c.SE_SUN, c.SE_MOON, c.SE_MARS):
    for fn in (c.swe_pheno, c.swe_pheno_ut):
        code, attr, serr = fn(jd, body, flags)
        check(code == flags and serr == "" and len(attr) == 20,
              fn, body, code, serr)
        check(attr[3] > 0, fn, body, attr[3])
    code, name, tret, serr = c.swe_rise_trans(
        jd, body, None, flags, rise, site, 0, 0)
    check(code == 0 and name is None and serr == "" and tret > jd,
          body, code, tret, serr)
# Remapping of SE_AST_OFFSET + 1 to Ceres is a native behavior.
for fn in (c.swe_pheno, c.swe_pheno_ut):
    check(fn(jd, c.SE_AST_OFFSET + 1, flags) == fn(jd, c.SE_CERES, flags), fn)
# The Python layers pass valid bodies through unchanged.
raw = c.swe_pheno(jd, c.SE_MARS, flags)
result = swisseph.pheno(jd, c.SE_MARS, flags=flags)
check(tuple(result) == (raw[0], raw[1][:6], raw[2]), result)
# Other negative identifiers keep the native diagnostic.
for fn in (c.swe_pheno, c.swe_pheno_ut):
    code, attr, serr = fn(jd, -2, flags)
    check(code == -1 and serr == "illegal planet number -2.", code, serr)
    check(attr == (0.0,) * 20, attr)
"""], check=True, timeout=30)

    def test_ecl_nut_with_star_name_keeps_native_results(self):
        # SWE-019. With a star name libswe ignores ipl: rise, set and
        # transits use swe_fixstar() and a zero diameter, so the guard lets
        # SE_ECL_NUT through. An empty data directory makes the run
        # reproducible: Spica comes from the built-in list, and a
        # catalogue-only star must keep the native missing-file error.
        with tempfile.TemporaryDirectory() as directory:
            pins = {
                # Regression pins: libswe 2.10.04 (011021b), Moshier,
                # built-in Spica, 8E 47N 0 m, 2000-01-01 12:00 UT.
                "rise": 2451545.5377331586, "set": 2451545.973887207,
                "mtransit": 2451545.7558101513,
                "itransit": 2451545.2571753766,
                "sectors": [19.825525422292078, 19.580128950540708,
                            19.82552321307727, 19.750077290726043,
                            19.82552321307727, 19.750077290726043],
            }
            subprocess.run(
                [sys.executable, "-c", _STAR_SCRIPT, directory, "Spica",
                 "Spica,alVir", json.dumps(pins), "Aldebaran"],
                env=_env_without_ephe_path(), check=True, timeout=60)

    def test_ecl_nut_with_catalogue_star_keeps_native_results(self):
        # SWE-019, integration: a star that only the catalogue provides.
        path = find_ephemeris_path("sefstars.txt")
        if path is None:
            self.skipTest("sefstars.txt not found in SE_EPHE_PATH or the "
                          "Debian ephemeris directory")
        # No pins: values depend on the installed catalogue version.
        subprocess.run(
            [sys.executable, "-c", _STAR_SCRIPT, str(path), "Aldebaran",
             "Aldebaran,alTau", "null", ""],
            env=_env_without_ephe_path(), check=True, timeout=60)

    def test_heliacal_and_catalogue_guards_propagate(self):
        # SWE-001 and SWE-004. Assert CAPI diagnostics through both wrappers.
        subprocess.run([sys.executable, "-c", """
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd, site = 2451545.0, (0, 0, 0)
atmosphere, observer = (0,) * 4, (0,) * 6
flags = capi.SEFLG_SWIEPH
for name, event, diagnostic in (
    ("Mercury", 100, "event_type must be between 1 and 6"),
    (" 001", capi.SE_HELIACAL_RISING, "numbered asteroids"),
):
    for fn, args, kwargs in (
        (swisseph.heliacal_ut, (jd, site, name, event), {"flags": flags}),
        (legacy.heliacal_ut, (jd, site, atmosphere, observer, name, event, flags), {}),
    ):
        try:
            fn(*args, **kwargs)
        except ValueError as exc:
            check(diagnostic in str(exc), (fn, exc))
        else:
            raise AssertionError((fn, name, event))

for fn in (swisseph.fixstar2_mag, legacy.fixstar2_mag):
    try:
        fn(" 999 999 999 999")
    except ValueError as exc:
        check("star number exceeds" in str(exc), (fn, exc))
    else:
        raise AssertionError(fn)
"""], check=True, timeout=10)

    def test_ecl_nut_safe_speed_combinations(self):
        jd, body, base = 2451545.0, capi.SE_ECL_NUT, capi.SEFLG_MOSEPH
        both = capi.SEFLG_SPEED3 | capi.SEFLG_SPEED
        topo = capi.SEFLG_SPEED | capi.SEFLG_TOPOCTR
        for fn, extra in (
            (capi.swe_calc, both),
            (capi.swe_calc_ut, both),
            (capi.swe_calc, topo | capi.SEFLG_NOABERR),
            (capi.swe_calc_ut, topo | capi.SEFLG_TRUEPOS),
            (capi.swe_calc, capi.SEFLG_TRUEPOS),
        ):
            with self.subTest(function=fn.__name__, flags=extra):
                code, angles, message = fn(jd, body, base | extra)
                self.assertGreaterEqual(code, 0, message)
                self.assertTrue(23 < angles[0] < 24)
        code, _, message = capi.swe_calc_pctr(
            jd, capi.SE_MARS, capi.SE_MARS, base | capi.SEFLG_SPEED3,
        )
        self.assertLess(code, 0)
        self.assertIn("identical", message)

    def test_arithmetic_boundaries(self):
        int_max = 2**31 - 1
        self.assertEqual(capi.swe_d2l(int_max), int_max)
        self.assertEqual(capi.swe_csroundsec(int_max - 50), 2147483600)
        self.assertEqual(capi.swe_split_deg(int_max, 0), (int_max, 0, 0, 0.0, 1))
        for function, args in (
            (capi.swe_d2l, (-2147483647.5,)),
            (capi.swe_day_of_week, (float("inf"),)),
            (capi.swe_split_deg, (2**31, 0)),
            (capi.swe_difcsn, (int_max, -1)),
            (capi.swe_difcs2n, (-2**31, 1)),
            (capi.swe_csroundsec, (int_max - 49,)),
            (capi.swe_cs2timestr, (int_max, ord(":"), 0)),
            (capi.swe_cs2lonlatstr, (-2**31, b"E", b"W")),
        ):
            with self.subTest(function=function.__name__), self.assertRaises(ValueError):
                function(*args)

    def test_calendar_checks_preserve_native_validation(self):
        for function, args in (
            (capi.swe_date_conversion, (2000, 1, 1, float("nan"), b"g")),
            (capi.swe_revjul, (1e100, capi.SE_GREG_CAL)),
            (capi.swe_jdet_to_utc, (1e100, capi.SE_GREG_CAL)),
            (capi.swe_jdut1_to_utc, (1e100, capi.SE_GREG_CAL)),
            (capi.swe_utc_time_zone, (2000, 1, 1, 0, 0, 0, float("inf"))),
            (capi.swe_utc_to_jd, (220000, 1, 1, 0, 0, 0, capi.SE_GREG_CAL)),
            (capi.swe_utc_to_jd, (2000, 1, 1, 0, 0, float("nan"), capi.SE_GREG_CAL)),
        ):
            with self.subTest(function=function.__name__), self.assertRaises(ValueError):
                function(*args)
        code, dates, message = capi.swe_utc_to_jd(2023, 2, 29, 0, 0, 0, capi.SE_GREG_CAL)
        self.assertEqual((code, dates), (-1, (0.0, 0.0)))
        self.assertIn("invalid date", message)

    def test_crossing_validation(self):
        jd = 2451545.0
        for function in (capi.swe_solcross, capi.swe_solcross_ut,
                         capi.swe_mooncross, capi.swe_mooncross_ut):
            with self.subTest(function=function.__name__):
                with self.assertRaises(ValueError):
                    function(float("nan"), jd, capi.SEFLG_MOSEPH)
                with self.assertRaises(ValueError):
                    function(90, jd, capi.SEFLG_MOSEPH | capi.SEFLG_RADIANS)
        with self.assertRaises(ValueError):
            capi.swe_sol_eclipse_when_glob(float("inf"), capi.SEFLG_MOSEPH, 0, 0)

    def test_heliacal_numeric_names_fit_asteroid_ids(self):
        for function in (capi.swe_heliacal_ut, capi.swe_heliacal_pheno_ut):
            with self.subTest(function=function.__name__), self.assertRaisesRegex(
                ValueError, "unsafe numeric prefix"
            ):
                function(2451545.0, (0, 0, 0), (0,) * 4, (0,) * 6,
                         str(2**31 - capi.SE_AST_OFFSET),
                         capi.SE_HELIACAL_RISING, capi.SEFLG_MOSEPH)

    def test_nul_follow_libswe(self):
        self.assertEqual(capi.swe_cs2lonlatstr(123456, b"\0", b"W"), "0")
        self.assertEqual(capi.swe_cs2timestr(123456, 0, 0), "00")

    @unittest.skipUnless(os.name == "posix", "requires a POSIX byte path")
    def test_non_utf8_fallback_diagnostic(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.fsencode(directory) + b"/ephe_\xff"
            os.mkdir(path)
            env = dict(os.environ, SE_EPHE_PATH=os.fsdecode(path))
            subprocess.run([sys.executable, "-c", """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

for calc in (capi.swe_calc, capi.swe_calc_ut):
    code, position, message = calc(2451545, capi.SE_MARS, capi.SEFLG_SWIEPH)
    check(code & capi.SEFLG_MOSEPH and not code & capi.SEFLG_SWIEPH, code)
    check(len(position) == 6, position)
    if not (b'ephe_\\xff' in message.encode('utf-8', 'surrogateescape')):
        raise AssertionError(repr(message))
"""], env=env, check=True, timeout=60)
