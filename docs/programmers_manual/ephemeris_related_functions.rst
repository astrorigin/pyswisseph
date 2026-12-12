====================================
The Ephemeris file related functions
====================================

.. _The ephemeris path:

The ephemeris path
==================

Set the ephemeris directory before making calculations that use data files.
The :doc:`first calculation <steps_to_get_a_planets_position>` uses the
analytical ephemeris.

.. autofunction:: swisseph.set_ephe_path

For example, on Debian with the ``swe-data`` packages installed:

.. code-block:: python

    import swisseph as swe

    swe.set_ephe_path("/usr/share/libswe/ephe")

To confirm that the requested data files were used, inspect the returned
flags as well as the message:

.. code-block:: python

    from swisseph import constants as c

    jd = swe.julday(2000, 1, 1)
    flags, coordinates, message = swe.calc_ut(jd, c.SE_SUN, flags=c.SEFLG_SWIEPH)
    if message:
        print(message)
    if not (flags & c.SEFLG_SWIEPH):
        print("The requested Swiss Ephemeris files were not used.")

A valid, nonempty ``SE_EPHE_PATH`` environment setting takes precedence.
To use a path selected by your application, clear the setting before
configuring the path.

Without a path, libswe searches its built-in path, which
``swisseph.constants.SE_EPHE_PATH`` reports and which is
:ref:`chosen at build time <default-ephemeris-path>`. Libswe reads the
environment setting only when the path is set. Call ``set_ephe_path()``
before the first calculation, without an argument to use the environment
setting or the built-in path. Otherwise, some files, such as the fixed-star
catalogue, are only looked for in the built-in path.

Asteroid ephemerides are looked for in the subdirectories ``ast0``, ``ast1``,
``ast2`` .. ``ast9`` of the ephemeris directory and, if not found there, in the
ephemeris directory itself. Asteroids with numbers 0 -- 999 are expected in
directory ``ast0``, those with numbers 1000 -- 1999 in directory ``ast1`` etc.

The environment variable ``SE_EPHE_PATH`` is most convenient when a user has
several applications installed which all use the Swiss Ephemeris but would
normally expect the ephemeris files in different application-specific
directories. The use can override this by setting the environment variable,
which forces all the different applications to use the same ephemeris
directory. This allows him to use only one set of installed ephemeris files for
all different applications. A developer should accept this override feature and
allow the sophisticated users to exploit it.

Release memory
==============

.. libswe-source: P003 SWE-027

.. autofunction:: swisseph.close

The JPL files
=============

.. autofunction:: swisseph.set_jpl_file

In libswe 2.10.04 the default JPL filename is ``de441.eph``.
Inspect returned flags and diagnostics to detect fallback.

Library version
===============

.. autofunction:: swisseph.version

The integer ``swisseph.__version__`` is the wrapper date code.
:func:`swisseph.version` reports the bundled Swiss Ephemeris version.
See :doc:`migration` for how these relate to the distribution version.

Library path
============

.. autofunction:: swisseph.get_library_path

Inspect ephemeris files
=======================

.. autofunction:: swisseph.get_current_file_data

.. autofunction:: swisseph.get_denum

Advanced settings
=================

.. autofunction:: swisseph.get_astro_models

.. autofunction:: swisseph.set_astro_models

.. autofunction:: swisseph.set_interpolate_nut
