# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from ephemeris_data import find_ephemeris_path

import swisseph
from swisseph import capi, legacy


class SetEphePathTests(unittest.TestCase):
    def test_types_defaults_and_lengths(self):
        default = ("C:\\sweph\\ephe" if os.name == "nt" else
                   "/usr/share/swisseph:/usr/local/share/swisseph")
        with patch.object(capi, "swe_set_ephe_path", return_value=None) as call:
            self.assertIsNone(swisseph.set_ephe_path())
            call.assert_called_with(None)
            swisseph.set_ephe_path(path=Path("étoiles"))
            call.assert_called_with(os.fsencode("étoiles"))
            swisseph.set_ephe_path(b"x" * 242)
            call.assert_called_with(b"x" * 242)
            self.assertIsNone(legacy.set_ephe_path())
            call.assert_called_with(default.encode("utf-8"))
            legacy.set_ephe_path(path=None)
            call.assert_called_with(None)
            legacy.set_ephe_path(path="étoiles")
            call.assert_called_with("étoiles".encode("utf-8"))
        for value in (b"x" * 243, "é" * 122, "x\0y", b"x\0y"):
            with self.subTest(value=repr(value)[:30]), self.assertRaises(ValueError):
                swisseph.set_ephe_path(value)
        for value in (b"data", Path("data"), 123):
            with self.assertRaises(TypeError):
                legacy.set_ephe_path(value)
        with self.assertRaises(TypeError):
            capi.swe_set_ephe_path(path=None)
        with self.assertRaises(ValueError):
            capi.swe_set_ephe_path(b"a\0b")
        with self.assertRaises(TypeError):
            capi.swe_set_ephe_path(Path("data"))

    def test_path_switch_and_environment_precedence(self):
        data = find_ephemeris_path("sepl_18.se1", "semo_18.se1")
        if data is None:
            self.skipTest("Swiss Ephemeris data files are not installed")
        with tempfile.TemporaryDirectory() as empty:
            script = '''
import os, sys
from pathlib import Path
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

data, empty, mode = sys.argv[1:]
setters = {
    "capi": capi.swe_set_ephe_path,
    "pythonic": lambda p: swisseph.set_ephe_path(Path(p)),
    "legacy": legacy.set_ephe_path,
}
setter = setters[mode]
jd, flags = 2451545.0, capi.SEFLG_SWIEPH
check(setter(data) is None)
code, _, message = capi.swe_calc(jd, capi.SE_MARS, flags)
check(code & flags and not message, (code, message))
check(Path(capi.swe_get_current_file_data(0)[0]).resolve().parent == Path(data).resolve())
setter(empty)
check(capi.swe_get_current_file_data(0)[0] is None)
code, _, message = capi.swe_calc(jd, capi.SE_MARS, flags)
check(code & capi.SEFLG_MOSEPH and not code & flags, (code, message))
os.environ["SE_EPHE_PATH"] = data
setter(empty)
code, _, message = capi.swe_calc(jd, capi.SE_MARS, flags)
check(code & flags and not message, (code, message))
check(Path(capi.swe_get_current_file_data(0)[0]).resolve().parent == Path(data).resolve())
os.environ["SE_EPHE_PATH"] = ""
setter(empty)
code, _, _ = capi.swe_calc(jd, capi.SE_MARS, flags)
check(code & capi.SEFLG_MOSEPH and not code & flags)
'''
            env = os.environ.copy()
            env.pop("SE_EPHE_PATH", None)
            for layer in ("capi", "pythonic", "legacy"):
                with self.subTest(layer=layer):
                    subprocess.run([sys.executable, "-c", script, str(data.resolve()), empty, layer],
                                   env=env, check=True, timeout=60)

    def test_observer_preserved_and_raw_null_empty_in_fresh_process(self):
        with tempfile.TemporaryDirectory() as directory:
            script = '''
from swisseph import capi
import sys

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

jd, flags = 2451545.0, capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(8.55, 47.37, 400)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
for path in (None, "", b"", b"x" * 243, sys.argv[1]):
    check(capi.swe_set_ephe_path(path) is None)
    check(capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1] == before)
'''
            env = os.environ.copy()
            env.pop("SE_EPHE_PATH", None)
            subprocess.run([sys.executable, "-c", script, directory], env=env, check=True,
                           timeout=60)
