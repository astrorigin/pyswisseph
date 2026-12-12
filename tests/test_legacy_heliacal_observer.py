# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Legacy heliacal functions leave the observer to libswe.

pyswisseph.c called swe_set_topo(geopos) before libswe when flags
contained SEFLG_TOPOCTR. In heliacal flags that bit is
SE_HELFLAG_VISLIM_SCOTOPIC, and libswe sets the observer to geopos itself
once its first checks pass. Legacy no longer makes the early call
(ARCHITECTURE "Legacy API", 2026-12-11): success is unchanged, and an
error no longer changes the observer.
"""

import subprocess
import sys
import unittest


SCRIPT = r'''
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

SCOTOPIC = capi.SE_HELFLAG_VISLIM_SCOTOPIC
check(SCOTOPIC == capi.SEFLG_TOPOCTR == legacy.FLG_TOPOCTR, SCOTOPIC)
flags = capi.SEFLG_MOSEPH | SCOTOPIC
jd = 2451545.0
site, other = (8.55, 47.37, 400.0), (-70.0, -30.0, 0.0)
atmo, obs = (0.0,) * 4, (0.0,) * 6

def observer():
    """The topocentric Moon identifies the configured observer."""
    return capi.swe_calc_ut(jd, capi.SE_MOON,
                            capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR)[1]

capi.swe_set_topo(*other)
at_other = observer()
capi.swe_set_topo(*site)
at_site = observer()
check(at_other != at_site, at_other, at_site)

def args(name, geopos, objname="venus"):
    if name == "vis_limit_mag":
        return (jd, geopos, atmo, obs, objname, flags)
    return (jd, geopos, atmo, obs, objname, 1, flags)

# Success: legacy returns the CAPI result for the same flags, and libswe
# leaves the observer at geopos, as before the change.
# vis_limit_mag returns 1 (scotopic vision): the bit reaches libswe with
# its heliacal meaning.
for name, code in (("heliacal_ut", 0), ("heliacal_pheno_ut", 0),
                   ("vis_limit_mag", 1)):
    capi.swe_set_topo(*other)
    raw = getattr(capi, "swe_" + name)(*args(name, site))
    check(raw[0] == code and raw[-1] == "", name, raw)
    check(observer() == at_site, name, "CAPI observer")
    expected = {"heliacal_ut": raw[1][:3], "heliacal_pheno_ut": raw[1],
                "vis_limit_mag": (float(raw[0]), raw[1])}[name]
    capi.swe_set_topo(*other)
    result = getattr(legacy, name)(*args(name, site))
    check(result == expected, name, result, expected)
    check(observer() == at_site, name, "legacy observer")

# Errors before libswe sets the observer: native checks and a CAPI
# rejection. With the bit, the observer must stay as it was.
# libswe ends this message with a newline in swe_heliacal_ut() only.
altitude = ("location for heliacal events must be between -500 and 25000 m"
            " above sea")
high = (site[0], site[1], 25001.0)
nan = (float("nan"), site[1], site[2])
errors = (
    ("heliacal_ut", args("heliacal_ut", high), legacy.Error,
     "swisseph.heliacal_ut: " + altitude + "\n"),
    ("heliacal_pheno_ut", args("heliacal_pheno_ut", high), legacy.Error,
     "swisseph.heliacal_pheno_ut: " + altitude),
    ("vis_limit_mag", args("vis_limit_mag", site, "sun"), legacy.Error,
     "swisseph.vis_limit_mag: it makes no sense to call swe_vis_limit_mag()"
     " for the Sun"),
    ("heliacal_ut", args("heliacal_ut", nan), ValueError,
     "dgeo[0] must be finite"),
    ("heliacal_pheno_ut", args("heliacal_pheno_ut", nan), ValueError,
     "dgeo[0] must be finite"),
    ("vis_limit_mag", args("vis_limit_mag", nan), ValueError,
     "dgeo[0] must be finite"),
)
for name, call_args, error, message in errors:
    capi.swe_set_topo(*other)
    try:
        getattr(legacy, name)(*call_args)
    except error as exc:
        check(str(exc) == message, name, str(exc))
    else:
        raise AssertionError((name, "no error"))
    check(observer() == at_other, name, message, observer())
'''


class LegacyHeliacalObserverTests(unittest.TestCase):
    def test_scotopic_bit_does_not_set_observer(self):
        # Fresh process: the test changes libswe's observer.
        result = subprocess.run([sys.executable, "-c", SCRIPT],
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
