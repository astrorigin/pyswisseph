============
Installation
============

Build the development version
=============================

You need Git, CMake 3.18 or later, a C compiler and Python 3.10 or later
with its development headers.
Clone the repository with its submodules. If the repository is already
cloned, initialize the submodules with ``git submodule update --init``.

From the repository root, configure and build the extension:

.. code-block:: sh

   cmake -S . -B build
   cmake --build build
   PYTHONPATH=build python -c "import swisseph; print(swisseph.version())"

Use the same Python interpreter that CMake selected. On Unix, the
``PYTHONPATH`` assignment above applies to one command. On Windows, set
``PYTHONPATH`` in your shell to the build directory before running Python.

With a multi-configuration generator such as Visual Studio, Xcode or
Ninja Multi-Config, build with ``cmake --build build --config Release``.
Set ``PYTHONPATH`` to ``build/Release`` for that configuration. Use the same
directory when building this manual or passing ``--build-dir`` to the stub
generator.

Running the tests
=================

After building, run the test suite from the repository root:

.. code-block:: sh

   ctest --test-dir build --output-on-failure

For a multi-configuration build, add ``-C Release`` to test the Release
configuration. Integration tests that require ephemeris files are skipped
when the files are unavailable. To use your own files, set ``SE_EPHE_PATH``
to their directory. See ``tests/README.txt`` in the source tree for details.

The published release
=====================

The existing `PyPI distribution <https://pypi.org/project/pyswisseph/>`_
provides the previous API. This manual describes the redesigned development
package built from this checkout. See :doc:`/programmers_manual/migration` for the changes
that affect existing Python code.

.. _ephemeris-downloads:

Ephemeris files
===============

The Moshier ephemeris used in
:doc:`/programmers_manual/steps_to_get_a_planets_position` needs no files.
Choose the download source for the bodies you need:

- **Base files** are in the upstream
  `GitHub ephe directory <https://github.com/aloistr/swisseph/tree/master/ephe>`_.
  This includes the planetary, lunar, and main-asteroid files and the
  fixed-star catalogue.
- **Additional numbered asteroids** are in the
  `complete asteroid archive <https://ephe.scryr.io/ephe/>`_.
  The `public Dropbox archive <https://www.dropbox.com/scl/fo/y3naz62gy6f6qfrhquu7u/h?rlkey=ejltdhb262zglm7eo6yfj2940&dl=0>`_
  is another source. See :doc:`/ephemerides/asteroids/asteroid_ephemeris_files`
  for the naming and directory layout.

Place the files in an ephemeris directory and keep their subdirectories.
Direct JPL calculations require a separate binary JPL ephemeris file.
On Debian, the
``swe-data`` packages provide Swiss Ephemeris files in
``/usr/share/libswe/ephe``. For details, see :ref:`The ephemeris path`.

Building this manual
====================

With Sphinx installed for the build interpreter, run from the repository
root:

.. code-block:: sh

   PYTHONPATH=build python -m sphinx -b html -n -W --keep-going docs docs/_build/html

Open ``docs/_build/html/index.html`` in a browser. The build imports the
compiled package so it can render the API docstrings.
