=======================================
Coordinate systems, degrees and radians
=======================================

- ``SEFLG_EQUATORIAL`` returns right ascension and declination.
- ``SEFLG_XYZ`` returns Cartesian coordinates.
- ``SEFLG_RADIANS`` returns angles in radians.

E.g. to compute right ascension and declination, write:

.. code-block:: python

    flags = c.SEFLG_SWIEPH | c.SEFLG_SPEED | c.SEFLG_EQUATORIAL

.. note::

    Concerning equatorial coordinates: with sidereal modes ``SE_SIDM_J2000``,
    ``SE_SIDM_B1950``, ``SE_SIDM_J1900``, ``SE_SIDM_GALALIGN_MARDYKS`` or if the
    sidereal flag ``SE_SIDBIT_ECL_T0`` is set, the function provides right
    ascension and declination relative to the mean equinox of the reference
    epoch (J2000, B1950, J1900, etc.).

    With other sidereal modes or ayanamshas right ascension and declination are
    given relative to the mean equinox of date.

..
