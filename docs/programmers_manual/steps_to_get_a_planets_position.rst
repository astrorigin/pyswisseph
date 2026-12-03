================================================
The programming steps to get a planet's position
================================================

Calculate the Sun's position
============================

After :doc:`installation`, use the analytical Moshier ephemeris for your
first calculation. It needs no ephemeris files.

.. code-block:: pycon

   >>> import swisseph as swe
   >>> from swisseph import constants as c
   >>> jd = swe.julday(2000, 1, 1, 12.0)
   >>> jd
   2451545.0
   >>> flags, coordinates, message = swe.calc_ut(
   ...     jd, c.SE_SUN, flags=c.SEFLG_MOSEPH | c.SEFLG_SPEED
   ... )
   >>> f"{coordinates[0]:.6f}"
   '280.368920'
   >>> bool(flags & c.SEFLG_MOSEPH)
   True

The first coordinate is the Sun's apparent geocentric ecliptic longitude
in degrees. The returned flags tell you which options Swiss Ephemeris
actually used. The message is empty here. Check it when using a file-based
ephemeris, where a successful calculation can also report a fallback.

Using ephemeris data files
==========================

To compute a celestial body or point with *Pyswisseph*, you have to do the
following steps. The details of the functions will be explained in the
following chapters.

.. code-block:: python

    # import the library
    import swisseph as swe
    from swisseph import constants as c
    # set the directory path of the ephemeris files
    swe.set_ephe_path("/usr/share/libswe/ephe")
    # from the birth date, compute the julian day number
    jul_day_ut = swe.julday(year, month, day, hour, cal=c.SE_GREG_CAL)
    # compute a planet or other bodies
    retflags, xx, message = swe.calc_ut(jul_day_ut, planet_no, flags)
    # or a fixed star
    retflags, xx, retnam, message = swe.fixstar_ut(star_nam, jul_day_ut, flags)

If you want to work with Ephemeris Time, you have to proceed as follows
instead.

.. code-block:: python

    # if necessary, convert universal time (ut) to ephemeris time (et)
    jul_day_et = jul_day_ut + swe.deltat(jul_day_ut)
    # then compute a planet or other bodies
    retflags, xx, message = swe.calc(jul_day_et, planet_no, flags)
    # or a fixed star
    retflags, xx, retnam, message = swe.fixstar(star_nam, jul_day_et, flags)
    # at the end of your computations close all files and free memory
    swe.close()

Here is a miniature sample script.

.. literalinclude:: swemini.py
    :language: python

.. note::

    Throughout this manual, expect to see the module name ``swisseph``
    imported as ``swe`` and ``swisseph.constants`` imported as ``c``.

..
