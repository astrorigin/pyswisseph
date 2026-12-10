# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Check the imported package against the source tree and build options.

The same checks apply to the CMake build tree and to an installed wheel:
run them on the package under test, outside the source tree.
"""

import importlib.machinery
import importlib.metadata
import os
from pathlib import Path
import re
import subprocess
import sys
import unittest
import unittest.mock

import swisseph
from swisseph import capi

try:
    import tomllib
except ImportError:  # Python 3.10
    tomllib = None

SOURCE_ROOT = Path(__file__).resolve().parents[1]
SOURCE_PACKAGE = SOURCE_ROOT / "src" / "swisseph"

# Default of the SWISSEPH_EPHE_PATH CMake option, used for the published
# distributions and documented in the installation guide. It is empty on
# Windows, where libswe keeps its own default.
DEFAULT_EPHE_PATHS = {
    "posix": "/usr/share/libswe/ephe:/usr/local/share/libswe/ephe:"
             "/usr/share/swisseph:/usr/local/share/swisseph",
    "nt": "",
}
# libswe default for an empty option (swephexp.h).
LIBSWE_EPHE_PATHS = {"posix": ".:/home/ephe/", "nt": "\\sweph\\ephe\\"}

# Distribution version convention X.XX.XX.N[.devK] (RELEASING): X.XX.XX is
# the bundled libswe version, N the wrapper release, K a development release.
VERSION_PATTERN = re.compile(r"^(\d+)\.(\d+)\.(\d+)\.(\d+)(?:\.dev(\d+))?$")


def expected_ephe_path():
    """Return the built-in ephemeris path expected for the tested build.

    The SWISSEPH_EPHE_PATH environment variable gives the value the build
    was configured with; CTest sets it. Without it, the default of the
    published distributions is expected.
    """
    configured = os.environ.get("SWISSEPH_EPHE_PATH", DEFAULT_EPHE_PATHS[os.name])
    return configured or LIBSWE_EPHE_PATHS[os.name]


def normalize_version(version):
    """Return the PEP 440 normal form of an X.XX.XX.N[.devK] version."""
    match = VERSION_PATTERN.match(version)
    if match is None:
        raise ValueError(f"not an X.XX.XX.N[.devK] version: {version!r}")
    *release, dev = match.groups()
    normal = ".".join(str(int(part)) for part in release)
    return normal if dev is None else f"{normal}.dev{int(dev)}"


def declared_version():
    """Return project.version from pyproject.toml, or None if unavailable."""
    pyproject = SOURCE_ROOT / "pyproject.toml"
    if tomllib is None or not pyproject.is_file():
        return None
    with pyproject.open("rb") as stream:
        return tomllib.load(stream)["project"]["version"]


def provides_imported_package():
    """Tell whether an installed pyswisseph provides the imported swisseph.

    False for a CMake build tree on PYTHONPATH, possibly beside another
    installed version, and for an editable install.
    """
    try:
        distribution = importlib.metadata.distribution("pyswisseph")
    except importlib.metadata.PackageNotFoundError:
        return False
    init = Path(distribution.locate_file("swisseph/__init__.py"))
    return init.is_file() and init.resolve() == Path(swisseph.__file__).resolve()


def installed_files(directory):
    """Return the files below a directory as POSIX paths relative to it,
    leaving out bytecode caches."""
    return {
        path.relative_to(directory).as_posix()
        for path in directory.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    }


def package_files(directory):
    """Return the Python and typing files below a directory, subpackages
    included, as POSIX paths relative to it."""
    return {
        name for name in installed_files(directory)
        if name.endswith((".py", ".pyi"))
        or name.rpartition("/")[2] == "py.typed"
    }


class PackageContentsTests(unittest.TestCase):

    def setUp(self):
        if not SOURCE_PACKAGE.is_dir():
            self.skipTest("the source tree is not available")
        self.package = Path(swisseph.__file__).resolve().parent

    def test_python_files_match_sources(self):
        self.assertEqual(package_files(self.package),
                         package_files(SOURCE_PACKAGE))

    def test_only_extension_module_is_added(self):
        extension = Path(capi.__file__)
        self.assertEqual(extension.parent.resolve(), self.package)
        self.assertTrue(extension.name.startswith("capi."), extension.name)
        self.assertTrue(
            extension.name[len("capi"):]
            in importlib.machinery.EXTENSION_SUFFIXES, extension.name)
        expected = package_files(SOURCE_PACKAGE) | {extension.name}
        self.assertEqual(installed_files(self.package), expected)


class VersionTests(unittest.TestCase):

    def test_normalize_version(self):
        cases = {
            "2.10.04.1": "2.10.4.1",
            "2.10.04.1.dev0": "2.10.4.1.dev0",
            "2.10.04.12.dev03": "2.10.4.12.dev3",
            "3.00.00.1": "3.0.0.1",
            "2.10.4.1.dev0": "2.10.4.1.dev0",
        }
        for version, normal in cases.items():
            with self.subTest(version=version):
                self.assertEqual(normalize_version(version), normal)
        for version in ("2.10.04", "v2.10.04.1", "2.10.04.1rc1",
                        "2.10.04.1.post1", "2.10.04.1.dev", "2.10.04.1.0"):
            with self.subTest(version=version):
                with self.assertRaisesRegex(ValueError, "^not an X.XX.XX.N"):
                    normalize_version(version)

    def test_declared_version_starts_with_libswe_version(self):
        version = declared_version()
        if version is None:
            self.skipTest("pyproject.toml or tomllib (Python 3.11) unavailable")
        # Compared before normalization: the tag keeps the libswe spelling.
        self.assertRegex(version, r"^\d\.\d\d\.\d\d\.\d+(\.dev\d+)?$")
        self.assertEqual(version.split(".")[:3], swisseph.version().split("."))

    def test_installed_distribution_version(self):
        if not provides_imported_package():
            self.skipTest("swisseph is not imported from an installed "
                          "pyswisseph distribution (CMake build tree)")
        version = importlib.metadata.version("pyswisseph")
        # Installed metadata carries the PEP 440 normal form.
        normal = normalize_version(version)
        self.assertEqual(version, normal)
        libswe = [int(part) for part in swisseph.version().split(".")]
        self.assertEqual([int(part) for part in version.split(".")[:3]], libswe)
        declared = declared_version()
        if declared is not None:
            self.assertEqual(version, normalize_version(declared))

    def test_wrapper_date_code_is_separate(self):
        # __version__ is the wrapper's YYYYMMDD date, not a distribution or
        # libswe version.
        self.assertIs(type(swisseph.__version__), int)
        self.assertRegex(str(swisseph.__version__), r"^20\d{2}[01]\d[0-3]\d$")


class EphePathTests(unittest.TestCase):

    def test_expected_ephe_path(self):
        # Default of the published distributions without SWISSEPH_EPHE_PATH;
        # the configured value, or the libswe default if empty, with it.
        cases = (
            (None, DEFAULT_EPHE_PATHS[os.name] or LIBSWE_EPHE_PATHS[os.name]),
            ("", LIBSWE_EPHE_PATHS[os.name]),
            ("/opt/my ephe;C:\\ephe\\:/srv", "/opt/my ephe;C:\\ephe\\:/srv"),
        )
        for configured, expected in cases:
            with self.subTest(configured=configured):
                with unittest.mock.patch.dict(os.environ):
                    os.environ.pop("SWISSEPH_EPHE_PATH", None)
                    if configured is not None:
                        os.environ["SWISSEPH_EPHE_PATH"] = configured
                    self.assertEqual(expected_ephe_path(), expected)

    def test_built_in_ephe_path(self):
        self.assertEqual(capi.SE_EPHE_PATH, expected_ephe_path())
        self.assertEqual(swisseph.constants.SE_EPHE_PATH, capi.SE_EPHE_PATH)

    def test_libswe_searches_the_built_in_path(self):
        # The constant and libswe are compiled with the same SE_EPHE_PATH,
        # whatever its value. libswe names the searched path, with a
        # trailing directory separator, when a file is missing; no such
        # asteroid file exists.
        script = """
from swisseph import capi
print(capi.swe_calc(2451545.0, capi.SE_AST_OFFSET + 999999,
                    capi.SEFLG_SWIEPH)[2])
"""
        env = os.environ.copy()
        env.pop("SE_EPHE_PATH", None)
        result = subprocess.run([sys.executable, "-c", script], env=env,
                                capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        separator = "\\" if os.name == "nt" else "/"
        path = capi.SE_EPHE_PATH
        if not path.endswith(separator):
            path += separator
        self.assertEqual(
            result.stdout,
            f"SwissEph file 's999999s.se1' not found in PATH '{path}'\n")


if __name__ == "__main__":
    unittest.main()
