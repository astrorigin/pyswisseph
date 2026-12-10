# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""SWE-017 guards run in a subprocess so a missing guard cannot hang CTest."""

import os
import subprocess
import sys
import unittest

from ephemeris_data import find_ephemeris_path


class LunarSelfOccultationTests(unittest.TestCase):
    def test_native_guards_and_layer_propagation(self):
        script = """
from swisseph import capi, legacy
import swisseph

jd = 2451545.0
site = (0.0, 0.0, 0.0)
flags = capi.SEFLG_MOSEPH
one_try = capi.SE_ECL_ONE_TRY
bodies = (capi.SE_MOON, 9100, 9142, 9199)
for body in bodies:
    calls = (
        lambda: capi.swe_lun_occult_where(jd, body, "", flags),
        lambda: capi.swe_lun_occult_when_glob(jd, body, "", flags, 0, one_try),
        lambda: capi.swe_lun_occult_when_loc(jd, body, "", flags, site, one_try),
        lambda: swisseph.lun_occult_where(jd, body, flags=flags),
        lambda: swisseph.lun_occult_when_glob(jd, body, flags=flags, one_try=True),
        lambda: swisseph.lun_occult_when_loc(jd, body, site, flags=flags, one_try=True),
        lambda: legacy.lun_occult_where(jd, body, flags),
        lambda: legacy.lun_occult_when_glob(jd, body, flags, 0, one_try),
        lambda: legacy.lun_occult_when_loc(jd, body, site, flags, one_try),
    )
    for call in calls:
        try:
            call()
        except ValueError as exc:
            if not ("Moon" in str(exc)):
                raise AssertionError(str(exc))
        else:
            raise AssertionError((body, call))
# Exercise the guard despite flags that normally participate in moon remapping.
for body in bodies:
    for flag in (flags | capi.SEFLG_TEST_PLMOON, flags | capi.SEFLG_CENTER_BODY):
        try:
            capi.swe_lun_occult_where(jd, body, "", flag)
        except ValueError:
            pass
        else:
            raise AssertionError((body, flag))
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=15)

    def test_star_name_has_precedence(self):
        path = find_ephemeris_path("sefstars.txt", "sepl_18.se1", "semo_18.se1")
        if path is None:
            self.skipTest("Spica catalogue and Swiss ephemeris files unavailable")
        script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

capi.swe_set_ephe_path(None)
maximum = 2453620.77948
site = (-176.76, 61.08, 0.0)
flags = capi.SEFLG_SWIEPH
one_try = capi.SE_ECL_ONE_TRY
total = capi.SE_ECL_NONCENTRAL | capi.SE_ECL_TOTAL
local = (total | capi.SE_ECL_VISIBLE | capi.SE_ECL_MAX_VISIBLE
         | capi.SE_ECL_1ST_VISIBLE | capi.SE_ECL_2ND_VISIBLE
         | capi.SE_ECL_OCC_BEG_DAYLIGHT)
for body in (0, capi.SE_MOON, 9100, 9199):
    where = capi.swe_lun_occult_where(maximum, body, "Spica", flags)
    glob = capi.swe_lun_occult_when_glob(
        maximum - 1, body, "Spica", flags, 0, one_try)
    loc = capi.swe_lun_occult_when_loc(
        maximum - 1, body, "Spica", flags, site, one_try)
    # Same occultation whatever the ignored body: regression pins with the
    # Swiss Ephemeris files, libswe 2.10.04.
    for result, expected in ((where, total), (glob, total), (loc, local)):
        check(result[0] == expected and result[1] == "Spica,alVir", (body, result))
    check(abs(where[2][0] - site[0]) < 0.1, where)
    check(abs(where[2][1] - site[1]) < 0.1, where)
    check(abs(glob[2][0] - maximum) < 0.01, glob)
    check(loc[0] & capi.SE_ECL_VISIBLE and abs(loc[2][0] - maximum) < 0.01, loc)
"""
        subprocess.run(
            [sys.executable, "-c", script], check=True, timeout=30,
            env=dict(os.environ, SE_EPHE_PATH=str(path)),
        )

    def test_neighboring_identifiers_reach_native_calls(self):
        script = """
from swisseph import capi

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd = 2451545.0
flags = capi.SEFLG_MOSEPH
site = (0.0, 0.0, 0.0)
for body in (capi.SE_SUN, capi.SE_MARS, 9099, 9200):
    calls = (
        lambda: capi.swe_lun_occult_where(jd, body, "", flags),
        lambda: capi.swe_lun_occult_when_glob(
            jd, body, "", flags, 0, capi.SE_ECL_ONE_TRY),
        lambda: capi.swe_lun_occult_when_loc(
            jd, body, "", flags, site, capi.SE_ECL_ONE_TRY),
    )
    for call in calls:
        result = call()
        check(isinstance(result, tuple), (body, result))
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=30)
