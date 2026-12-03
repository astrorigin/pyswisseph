# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Select optional Swiss Ephemeris test data and isolate fallback tests."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def find_ephemeris_path(*filenames):
    """Return the first configured directory containing every required file."""
    configured = os.environ.get("SE_EPHE_PATH")
    directories = configured.split(os.pathsep) if configured else ["/usr/share/libswe/ephe"]
    for directory in directories:
        if directory:
            path = Path(directory).expanduser().resolve()
            if all((path / name).is_file() for name in filenames):
                return path
    return None


def calc_without_ephemeris_files(function, *args):
    """Call a calculation in a fresh process using an empty data directory."""
    script = """
from importlib import import_module
import json
import sys

from swisseph import capi

module, function, *args = json.loads(sys.argv[1])
capi.swe_set_ephe_path(None)
print(json.dumps(getattr(import_module(module), function)(*args)))
"""
    request = json.dumps((function.__module__, function.__name__, *args))
    with tempfile.TemporaryDirectory() as directory:
        env = dict(os.environ, SE_EPHE_PATH=directory)
        result = subprocess.check_output(
            [sys.executable, "-c", script, request], env=env, text=True
        )
    code, coordinates, message = json.loads(result)
    return code, tuple(coordinates), message
