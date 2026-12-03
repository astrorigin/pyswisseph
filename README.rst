==========
Pyswisseph
==========

Pyswisseph provides Python access to the Swiss Ephemeris by Astrodienst.
It calculates positions of celestial bodies, eclipses, and other astronomical
phenomena. The available bodies and date ranges depend on the ephemeris and
data files used.

Usage Example
=============

Use ``swisseph`` for new Python code. It supports keyword arguments, provides
defaults where appropriate, and raises ``SwissEphemerisError`` for fatal
calculation errors. Constants are available from ``swisseph.constants``.

This example calculates the Sun's ecliptic longitude using the built-in
Moshier ephemeris, which needs no data files::

    >>> import swisseph as swe
    >>> from swisseph import constants as c
    >>> jd = swe.julday(2000, 1, 1, hour=12.0)
    >>> flags, coordinates, message = swe.calc_ut(
    ...     jd, c.SE_SUN, flags=c.SEFLG_MOSEPH | c.SEFLG_SPEED
    ... )
    >>> round(coordinates[0], 6)
    280.36892
    >>> bool(flags & c.SEFLG_MOSEPH), message
    (True, '')

Use ``swisseph.capi`` when porting C code or when you need to handle native
return codes directly. It keeps the ``swe_*`` names and positional arguments
of the C interface. The same calculation looks like this::

    >>> from swisseph import capi
    >>> jd = capi.swe_julday(2000, 1, 1, 12.0, capi.SE_GREG_CAL)
    >>> code, coordinates, message = capi.swe_calc_ut(
    ...     jd, capi.SE_SUN, capi.SEFLG_MOSEPH | capi.SEFLG_SPEED
    ... )
    >>> round(coordinates[0], 6)
    280.36892

For this calculation, a nonnegative code contains the flags actually used.
Both interfaces return diagnostic messages on success. On a fatal calculation
error, CAPI returns the negative code and message, and the Python API raises
``SwissEphemerisError`` with both available as attributes.

Existing code written for the original Python API can use ``swisseph.legacy``
as a compatibility layer.

Links
=====

:Python Package Index:  https://pypi.org/project/pyswisseph
:AstroDienst:           https://www.astro.com/swisseph
:Ephemeris downloads:   https://github.com/aloistr/swisseph#compressed-swiss-ephemeris-planet-and-main-asteroid-files

Source code
===========

Clone the Github repository with command:

``git clone --recurse-submodules https://github.com/astrorigin/pyswisseph``

See the `installation guide <docs/programmers_manual/installation.rst>`_
for build and test instructions.

Licensing
=========

The Pyswisseph package adopts the GNU Affero General Public License version 3.
See the ``LICENSE.txt`` file.

The original swisseph library is distributed under a dual licensing system:
GNU Affero General Public License, or Swiss Ephemeris Professional License.
For more information, see file ``libswe/LICENSE``.

Credits
=======

Author: Stanislas Marquis <stan(at)astrorigin.com>

PyPI/CI: Jonathan de Jong <jonathan(at)automatia.nl>

..
