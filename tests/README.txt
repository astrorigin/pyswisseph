Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
SPDX-License-Identifier: AGPL-3.0-or-later

Testing
=======

Configure and build the project outside the source tree:

    cmake -S . -B build
    cmake --build build

Run the Python test suite through CTest:

    ctest --test-dir build --output-on-failure

When libswe/doc is present, CTest also runs manual-sources to check the
reviewed Markdown sections and their links to Sphinx. See
tools/libswe_docs.md for the review procedure.

The Python suite can also be run directly against the build:

    PYTHONPATH=build python -m unittest discover -s tests -v

With a multi-configuration generator, build with --config Release and run
CTest with -C Release. For direct runs, use PYTHONPATH=build/Release.

The build directory keeps copies of Python modules that no longer exist
in the source tree, for example swisseph/legacy.py after it became the
swisseph/legacy/ package; reconfiguring or the clean target does not
remove them, and test_distribution.py then fails on the extra file. After
an update that removes, renames or moves a Python module, delete the
build directory and build again.

To enable upstream characterization and see observations from passing cases:

    cmake -S . -B build -DSWISSEPH_TEST_UPSTREAM=ON
    cmake --build build
    ctest --test-dir build -V -R '^upstream-characterization$'

The verbose output includes the native version, bug identifiers, observed
results, and reasons for skipped cases.

To run the optional integration tests with your own Swiss Ephemeris files:

    SE_EPHE_PATH="/path/to/ephe" ctest --test-dir build --output-on-failure

SE_EPHE_PATH takes precedence over the Debian swe-data directory
/usr/share/libswe/ephe. When the variable contains multiple directories,
in the platform's path-list syntax, each test selects the first directory
containing all the files it needs. When the variable is unset or empty,
tests look in the Debian directory. Use an empty directory as an explicit
path to run with no data. Tests skip unavailable data and exercise
Moshier fallback independently in fresh processes with an empty directory.
The Debian swe-data meta-package installs the basic, standard, and extra
ephemeris data packages for this directory.

Use the current upstream files to exercise DE441. The test for that data
set checks the DE number of the planetary, lunar, and main-asteroid files.
It skips if the planetary data are from a different DE series; the general
Swiss Ephemeris tests still run. Older files from swe-data can therefore
still be used for those tests.

The planetary and lunar files and the sefstars.txt catalogue are available
from https://github.com/aloistr/swisseph/tree/master/ephe. Put the star
catalogue alongside the data files to enable the fixed-star tests.

The SWE-013 and SWE-015 upstream probes use Swiss planetary and lunar
data in isolated processes when both files are available together.
Otherwise they use Moshier if supported. SWE-013 records partial VR
estimates and signed durations without assuming a physical interpretation.
SWE-015 compares lunar and Venus searches with and without NO_DETAILS,
including changes to the primary date.

The SWE-018 upstream probe requires sepl_18.se1 and semo_18.se1 covering
J2000 in one ephemeris directory. It runs in a child process with
SE_EPHE_PATH set to the first directory containing both files. It checks
the engine flags, diagnostics, active file paths and coverage before
comparing ecliptic and equatorial vectors with and without speed.

The optional JPL integration test searches directories in SE_EPHE_PATH for
de441.eph, de440.eph, de431.eph or de430.eph. A valid binary JPL ephemeris
file covering the test date is required; the .se1 data packages are separate.
The test is skipped when no suitable file is present.

With mypy available, check the public argument, coordinate, constant and
exception annotations against the built package. The static fixtures use
typing.assert_type (Python 3.11+); expected errors carry a type: ignore
comment, which --strict reports as unused if the error disappears.

    MYPYPATH=build mypy --strict --follow-imports=silent tests/typing/inputs.py tests/typing/inputs_rejected.py tests/typing/coordinates.py tests/typing/constants.py tests/typing/errors.py

mypy reads constants.pyi instead of constants.py. Name the implementation
files to check them too:

    mypy --strict --follow-imports=silent build/swisseph/constants.py build/swisseph/_errors.py

The positive fixtures also pass with Pyright and ty. Pyright needs the
build directory as an extra path (pyrightconfig.json:
{"extraPaths": ["build"]}). ty does not honor codes in type: ignore
comments, so it skips the fixtures with expected errors. Pyright skips
tests/typing/constants.py: it reports the deliberate second import of
Final constants through the star import as a reassignment.

    pyright tests/typing/inputs.py tests/typing/coordinates.py tests/typing/errors.py
    ty check --extra-search-path build tests/typing/inputs.py tests/typing/coordinates.py

test_annotations.py checks the annotations against behavior: each annotated
argument of a sample call is replaced by an object implementing only the
annotated protocol, which must give the same result and be converted at
most once.

To validate a wheel or a source distribution, install it in a clean virtual
environment and run the suite without PYTHONPATH, from a directory outside
the source tree so that local files cannot hide the installed package:

    python -m venv /tmp/venv
    /tmp/venv/bin/python -m pip install dist/pyswisseph-*.whl
    cd /tmp && /tmp/venv/bin/python -m unittest discover -s /path/to/pyswisseph/tests

The [tool.cibuildwheel] test command in pyproject.toml runs the suite this
way. The tests need the source tree beside them: test_distribution.py
compares the imported package with src/swisseph and the declared version
with the libswe version, and test_rise_trans.py runs an example from docs/.

test_distribution.py also checks, when swisseph is imported from an
installed pyswisseph distribution, that importlib.metadata reports the
PEP 440 normal form of the version in pyproject.toml. It skips that check
for a CMake build tree, even beside another installed version.

The built-in ephemeris path is compared with the SWISSEPH_EPHE_PATH
environment variable, which gives the value the build was configured with;
CTest sets it. Without the variable, the tests expect the default of the
published distributions documented in
docs/programmers_manual/installation.rst. To test a wheel built with
another path, run the suite with the same value:

    SWISSEPH_EPHE_PATH="/opt/my ephe" /tmp/venv/bin/python -m unittest discover -s /path/to/pyswisseph/tests

In every case, the tests check that libswe searches the path reported by
SE_EPHE_PATH.

With an editable install (pip install -e), the Python files stay in src/ and
the extension is installed apart: the package layout checks of
test_distribution.py and test_constants_stub.py fail. Use the CMake build
tree for development.
