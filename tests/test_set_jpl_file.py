# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, constants, legacy


class SetJplFileTests(unittest.TestCase):
    def test_defaults_types_and_length(self):
        self.assertEqual(constants.SE_FNAME_DFT, capi.SE_FNAME_DE441)
        with patch.object(capi, "swe_set_jpl_file", return_value=None) as call:
            self.assertIsNone(swisseph.set_jpl_file(name=Path("étoile.eph")))
            call.assert_called_with(os.fsencode("étoile.eph"))
            swisseph.set_jpl_file(b"x" * 255)
            call.assert_called_with(b"x" * 255)
            self.assertIsNone(legacy.set_jpl_file(name="étoile.eph"))
            call.assert_called_with("étoile.eph".encode("utf-8"))
            legacy.set_jpl_file("x" * 300)
            call.assert_called_with(b"x" * 300)
        for value in ("", b"", b"x" * 256, "é" * 128, "x\0y", b"x\0y",
                      "folder" + os.sep + "name.eph"):
            with self.subTest(value=repr(value)[:30]), self.assertRaises(ValueError):
                swisseph.set_jpl_file(value)
        for value in (None, b"name.eph", Path("name.eph"), 42):
            with self.assertRaises(TypeError):
                legacy.set_jpl_file(value)
        with self.assertRaises(TypeError):
            legacy.set_jpl_file()
        with self.assertRaises(TypeError):
            capi.swe_set_jpl_file(fname="name.eph")
        with self.assertRaises(TypeError):
            capi.swe_set_jpl_file(None)
        with self.assertRaises(ValueError):
            capi.swe_set_jpl_file(b"x\0y")

    def test_missing_file_and_preserved_topo(self):
        with tempfile.TemporaryDirectory() as directory:
            script = '''
import sys
import swisseph
from swisseph import capi, legacy

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

directory, mode = sys.argv[1:]
capi.swe_set_ephe_path(directory)
jd = 2451545.0
flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
capi.swe_set_topo(8.55, 47.37, 400)
before = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
setters = (capi.swe_set_jpl_file, swisseph.set_jpl_file, legacy.set_jpl_file)
check(setters[int(mode)]("absent.eph") is None)
after = capi.swe_calc_ut(jd, capi.SE_MOON, flags)[1]
check(before == after)
code, _, message = capi.swe_calc(jd, capi.SE_MARS, capi.SEFLG_JPLEPH)
check(code == capi.SEFLG_MOSEPH, (code, message))
# libswe falls back to SWIEPH then Moshier; the warning names the last step.
check("using Moshier eph." in message, message)
'''
            env = os.environ.copy()
            env.pop("SE_EPHE_PATH", None)
            for layer in range(3):
                with self.subTest(layer=layer):
                    subprocess.run([sys.executable, "-c", script, directory, str(layer)],
                                   env=env, check=True, timeout=60)

    def test_optional_real_jpl_file(self):
        names = ("de441.eph", "de440.eph", "de431.eph", "de430.eph")
        directories = [Path(p) for p in os.environ.get("SE_EPHE_PATH", "").split(os.pathsep) if p]
        candidates = [directory / name for directory in directories for name in names
                      if (directory / name).is_file()]
        if not candidates:
            self.skipTest("no JPL ephemeris file found in SE_EPHE_PATH")
        script = '''
import sys
import swisseph
from swisseph import capi, legacy
directory, name, layer = sys.argv[1:]
capi.swe_set_ephe_path(directory)
setter = (capi.swe_set_jpl_file, swisseph.set_jpl_file, legacy.set_jpl_file)[int(layer)]
setter(name)
code, _, message = capi.swe_calc(2451545.0, capi.SE_MARS, capi.SEFLG_JPLEPH)
if not (code >= 0 and code & capi.SEFLG_JPLEPH and not message):
    sys.exit(5)
'''
        env = os.environ.copy()
        env.pop("SE_EPHE_PATH", None)
        for candidate in candidates:
            args = [sys.executable, "-c", script, str(candidate.resolve().parent), candidate.name]
            probe = subprocess.run(args + ["0"], env=env, capture_output=True,
                                   timeout=60)
            if probe.returncode == 5:
                continue
            self.assertEqual(probe.returncode, 0, probe.stderr.decode(errors="replace"))
            for layer in ("1", "2"):
                subprocess.run(args + [layer], env=env, check=True, timeout=60)
            return
        self.skipTest("no detected JPL file is usable for the test date")
