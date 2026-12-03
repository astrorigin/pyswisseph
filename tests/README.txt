Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
SPDX-License-Identifier: AGPL-3.0-or-later

Testing
=======

Configure and build the project outside the source tree:

    cmake -S . -B build
    cmake --build build

Run the Python test suite through CTest:

    ctest --test-dir build --output-on-failure

The suite can also be run directly against the build:

    PYTHONPATH=build python -m unittest discover -s tests -v

With a multi-configuration generator, build with --config Release and run
CTest with -C Release. For direct runs, use PYTHONPATH=build/Release.

To run the optional integration tests with your own Swiss Ephemeris files:

    SE_EPHE_PATH="/path/to/ephe" ctest --test-dir build --output-on-failure

SE_EPHE_PATH takes precedence over the Debian swe-data directory
/usr/share/libswe/ephe. When the variable contains multiple directories,
in the platform's path-list syntax, each test selects the first directory
containing all the files it needs. When the variable is unset or empty,
tests look in the Debian directory. Use an empty directory as an explicit
path to run with no data. Tests skip unavailable data and exercise
Moshier fallback independently in fresh processes with an empty directory.

Use the current upstream files to exercise DE441. The test for that data
set checks the DE number of the planetary, lunar, and main-asteroid files.
It skips if the planetary data are from a different DE series; the general
Swiss Ephemeris tests still run. Older files from swe-data can therefore
still be used for those tests.

The planetary and lunar files and the sefstars.txt catalogue are available
from https://github.com/aloistr/swisseph/tree/master/ephe. Put the star
catalogue alongside the data files to enable the fixed-star tests.

The optional JPL integration test searches directories in SE_EPHE_PATH for
de441.eph, de440.eph, de431.eph or de430.eph. A valid binary JPL ephemeris
file covering the test date is required; the .se1 data packages are separate.
The test is skipped when no suitable file is present.

To validate a future wheel, install it in a clean environment and run the same
unittest command without setting PYTHONPATH. Run wheel tests outside the source
tree so local files cannot hide the installed package.
