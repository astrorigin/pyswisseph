====================
The use of flag bits
====================

If no bits are set, i.e. if ``flags == 0``, the function ``calc()`` computes
what common astrological ephemerides (as available in book shops) supply, i.e.
an apparent body position in geocentric ecliptic polar coordinates (longitude,
latitude, and distance) relative to the true equinox of the date.

If the speed of the body is required, set ``flags = c.SEFLG_SPEED``.

For mathematical points as the mean lunar node and the mean apogee, there is no
apparent position. ``calc()`` returns true positions for these points.

If you need another kind of computation, use the flags explained in the
following paragraphs. Their names begin with ``SEFLG_``. To combine them, you
have to concatenate them (inclusive-or) as in the following example:

.. code-block:: python

    flags = c.SEFLG_SPEED | c.SEFLG_TRUEPOS

With this value of ``flags``, ``calc()`` will compute true positions (i.e. not
accounted for light-time) with speed.

The flag bits are:

======================= ============================================================================================================================
Constant name           Usage
======================= ============================================================================================================================
``SEFLG_JPLEPH``          Use JPL ephemeris
``SEFLG_SWIEPH``          Use SwissEph ephemeris
``SEFLG_MOSEPH``          Use Moshier ephemeris
``SEFLG_HELCTR``	        Heliocentric position
``SEFLG_TRUEPOS``	        True/geometric position, not apparent position
``SEFLG_J2000``	        No precession, i.e. give J2000 equinox
``SEFLG_NONUT``	        No nutation, i.e. mean equinox of date
``SEFLG_SPEED3``	        Speed from 3 positions (do not use it, ``SEFLG_SPEED`` is faster and more precise)
``SEFLG_SPEED``	        High precision speed
``SEFLG_NOGDEFL``	        Turn off gravitational deflection
``SEFLG_NOABERR``	        Turn off 'annual' aberration of light
``SEFLG_ASTROMETRIC``     Astrometric position, i.e. with light-time, but without aberration and light deflection. Equals (``SEFLG_NOABERR|SEFLG_NOGDEFL``)
``SEFLG_EQUATORIAL``      Equatorial positions are wanted
``SEFLG_XYZ``	            Cartesian, not polar, coordinates
``SEFLG_RADIANS``	        Coordinates in radians, not degrees
``SEFLG_BARYCTR``	        Barycentric position
``SEFLG_TOPOCTR``	        Topocentric position
``SEFLG_ORBEL_AA``        Used for Astronomical Almanac mode in calculation of Kepler elipses. Equals ``SEFLG_TOPOCTR``
``SEFLG_TROPICAL``	    Tropical position (default)
``SEFLG_SIDEREAL``	    Sidereal position
``SEFLG_ICRS``	        ICRS (DE406 reference frame)
``SEFLG_DPSIDEPS_1980``	Reproduce JPL Horizons 1962 - today to 0.002 arcsec
``SEFLG_JPLHOR``	        Equals ``SEFLG_DPSIDEPS_1980``
``SEFLG_JPLHOR_APPROX``	Approximate JPL Horizons 1962 - today
``SEFLG_CENTER_BODY``     Calculate position of center of body (COB) of planet, not barycenter of its system
``SEFLG_TEST_PLMOON``     Test raw data in files sepm9*. Equals (``2*1024*1024|SEFLG_J2000|SEFLG_ICRS|SEFLG_HELCTR|SEFLG_TRUEPOS``)
======================= ============================================================================================================================

.. note::

    Center of body can be calculated either, with a flag:

    .. code-block:: python

        pl = c.SE_JUPITER
        flags |= c.SEFLG_CENTER_BODY

    or, without any additional flags:

    .. code-block:: python

        pl = c.SE_PLMOON_OFFSET + c.SE_JUPITER * 100 + 99
        retflags, xx, message = swe.calc_ut(jd, pl, flags)

    See
    :doc:`/programmers_manual/planetary_positions/bodies/planetary_moons_and_body_centers`

..
