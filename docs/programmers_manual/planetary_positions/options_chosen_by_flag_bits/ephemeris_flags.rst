===============
Ephemeris flags
===============

- :data:`swisseph.constants.SEFLG_SWIEPH` requests the compressed Swiss
  Ephemeris files. This is the default for :func:`swisseph.calc` and
  :func:`swisseph.calc_ut`.
- :data:`swisseph.constants.SEFLG_MOSEPH` requests the built-in analytical
  ephemeris.
- :data:`swisseph.constants.SEFLG_JPLEPH` requests a binary JPL file.

A missing file can cause a successful calculation to use a different
ephemeris. Check the returned flags and diagnostic message. See
:doc:`/ephemerides/planetary_and_lunar/three_ephemerides/index` to compare
the three ephemerides.
