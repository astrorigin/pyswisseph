# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import subprocess
import sys
import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, legacy


class SetSidModeTests(unittest.TestCase):
    def test_modes_and_close_in_fresh_processes(self):
        script = '''
import sys
import swisseph
from swisseph import capi, legacy
setters = {
    "capi": lambda mode, t0=0.0, ayan=0.0: capi.swe_set_sid_mode(mode, t0, ayan),
    "pythonic": lambda mode, t0=0.0, ayan=0.0: swisseph.set_sid_mode(mode=mode, t0=t0, ayan_t0=ayan),
    "legacy": lambda mode, t0=0.0, ayan=0.0: legacy.set_sid_mode(mode=mode, t0=t0, ayan_t0=ayan),
}
capi.swe_set_ephe_path(None)
setter = setters[sys.argv[1]]
jd, flags = 2451545.0, capi.SEFLG_MOSEPH | capi.SEFLG_SIDEREAL

# Explicit checks: a bare assert would be stripped if PYTHONOPTIMIZE is
# inherited from the environment, and the test would then prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

check(setter(capi.SE_SIDM_FAGAN_BRADLEY) is None, "setter result")
fagan = capi.swe_get_ayanamsa(jd)
fagan_pos = capi.swe_calc(jd, capi.SE_MARS, flags)[1]
check(setter(capi.SE_SIDM_LAHIRI, 123, 456) is None, "setter result")
lahiri = capi.swe_get_ayanamsa(jd)
lahiri_pos = capi.swe_calc(jd, capi.SE_MARS, flags)[1]
check(lahiri != fagan and lahiri_pos != fagan_pos, lahiri, fagan)
setter(capi.SE_SIDM_LAHIRI)
check(capi.swe_get_ayanamsa(jd) == lahiri, "Lahiri again")
setter(capi.SE_SIDM_USER, jd, 20)
check(abs(capi.swe_get_ayanamsa(jd) - 20) < 1e-10, "user ayanamsa")
delta = capi.swe_deltat_ex(jd, capi.SEFLG_MOSEPH)[0]
setter(capi.SE_SIDM_USER | capi.SE_SIDBIT_USER_UT, jd, 20)
user_ut = capi.swe_get_ayanamsa(jd + delta)
setter(capi.SE_SIDM_USER, jd + delta, 20)
check(abs(capi.swe_get_ayanamsa(jd + delta) - user_ut) < 1e-9, "user UT")
setter(254)
check(capi.swe_get_ayanamsa(jd) == fagan, "unknown mode 254")
setter(-1)
check(capi.swe_get_ayanamsa(jd) == fagan, "mode -1")
# SWE-027: check the immediate reset and a separate restart with no
# intervening calculation that could itself initialize the default mode.
close = {"capi": capi.swe_close, "pythonic": swisseph.close,
         "legacy": legacy.close}[sys.argv[1]]
for restart in (False, True):
    check(setter(capi.SE_SIDM_LAHIRI) is None)
    check(capi.swe_get_ayanamsa(jd) == lahiri, "before close")
    check(close() is None)
    if restart:
        capi.swe_set_ephe_path(None)
    check(capi.swe_get_ayanamsa(jd) == fagan, "after close", restart)
    check(setter(capi.SE_SIDM_LAHIRI) is None)
    check(capi.swe_get_ayanamsa(jd) == lahiri, "restored mode", restart)
'''
        for layer in ("capi", "pythonic", "legacy"):
            with self.subTest(layer=layer):
                subprocess.run([sys.executable, "-c", script, layer], check=True,
                               timeout=60)

    def test_settings_thread_model(self):
        # Pins the model documented in python_reference.rst, "Native
        # settings and threads", for the bundled libswe: per thread on
        # Linux and macOS, process-wide on Windows (CMake's MSVC flags
        # define WIN32, which disables TLS). A fresh process starts at
        # the default mode.
        if sys.platform.startswith("linux") or sys.platform == "darwin":
            expected = "private"
        elif sys.platform == "win32":
            expected = "shared"
        else:
            self.skipTest(f"thread model not documented for {sys.platform}")
        result = subprocess.run([sys.executable, "-c", """
import threading
from swisseph import capi

def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd = 2451545.0
# Mean ayanamsa (no nutation); the returned flags drop SEFLG_SIDEREAL.
flags = capi.SEFLG_MOSEPH | capi.SEFLG_SIDEREAL | capi.SEFLG_NONUT
returned = capi.SEFLG_MOSEPH | capi.SEFLG_NONUT
# Lahiri at J2000, independent of the code under test: its definition in
# sweph.h (23.245524743 deg at JD 2435553.5) plus general precession
# 5029.0966 arcsec per century over 43.7823 years. The linear rate is
# good to well under 1 arcsec here; tolerance 0.001 deg (3.6 arcsec).
lahiri_reference = 23.245524743 + 5029.0966 / 3600 * (jd - 2435553.5) / 36525

def ayanamsa():
    status, value, message = capi.swe_get_ayanamsa_ex_ut(jd, flags)
    check(status == returned and message == "", status, message)
    return value

default = ayanamsa()            # libswe's default mode, Fagan/Bradley
check(abs(default - lahiri_reference) > 0.5, default)   # clearly not Lahiri

def worker():
    check(capi.swe_set_sid_mode(capi.SE_SIDM_LAHIRI, 0, 0) is None)
    out["worker"] = ayanamsa()

out = {}
thread = threading.Thread(target=worker)
thread.start()
thread.join(10)
check(not thread.is_alive() and "worker" in out, "worker thread failed")
check(abs(out["worker"] - lahiri_reference) < 0.001, out["worker"], lahiri_reference)
main = ayanamsa()
if main == default:
    print("private")
elif main == out["worker"]:
    print("shared")
else:
    raise AssertionError((default, out["worker"], main))
# The same setting in the main thread gives exactly the worker's value.
check(capi.swe_set_sid_mode(capi.SE_SIDM_LAHIRI, 0, 0) is None)
check(ayanamsa() == out["worker"])
"""], capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), expected)

    def test_defaults_keywords_and_validation(self):
        with patch.object(capi, "swe_set_sid_mode", return_value=None) as call:
            self.assertIsNone(swisseph.set_sid_mode(mode=capi.SE_SIDM_LAHIRI))
            call.assert_called_with(capi.SE_SIDM_LAHIRI, 0.0, 0.0)
            self.assertIsNone(legacy.set_sid_mode(mode=legacy.SIDM_LAHIRI, t0=2, ayan_t0=3))
            call.assert_called_with(legacy.SIDM_LAHIRI, 2, 3)
        for field in ("t0", "ayan_t0"):
            for value in (float("nan"), float("inf"), -float("inf"), 10**1000):
                error = OverflowError if value == 10**1000 else ValueError
                with self.subTest(field=field), self.assertRaises(error):
                    swisseph.set_sid_mode(0, **{field: value})
        with self.assertRaises(TypeError):
            swisseph.set_sid_mode(0, t0="1")
        with self.assertRaises(TypeError):
            swisseph.set_sid_mode(1.0)
        with self.assertRaises(TypeError):
            capi.swe_set_sid_mode(sid_mode=0, t0=0, ayan_t0=0)
        with self.assertRaises(TypeError):
            capi.swe_set_sid_mode(0)
        with self.assertRaises(OverflowError):
            capi.swe_set_sid_mode(1 << 100, 0, 0)
