===================
The call parameters
===================

``calc_ut()`` was introduced with Swisseph version 1.60 and makes planetary
calculations a bit simpler. For the steps required, see the chapter
:doc:`/programmers_manual/steps_to_get_a_planets_position`.

``calc_ut()`` and ``calc()`` work exactly the same way except that ``calc()``
requires Ephemeris Time (more accurate: Terrestrial Time (TT)) as a parameter
whereas ``calc_ut()`` expects Universal Time (UT). For common astrological
calculations, you will only need ``calc_ut()`` and will not have to think any
more about the conversion between Universal Time and Ephemeris Time.

``calc_ut()`` and ``calc()`` compute positions of planets, asteroids, lunar
nodes and apogees. They are defined as follows:

.. autofunction:: swisseph.calc_ut

.. autofunction:: swisseph.calc

.. libswe-source: P010 SWE-018

``calc_pctr()`` calculates the position of a target
relative to a specified body. For example, to obtain the Cartesian position
of Mars relative to Jupiter at J2000 TT, use::

    import swisseph as swe
    from swisseph import constants as c

    result = swe.calc_pctr(2451545.0, c.SE_MARS, c.SE_JUPITER,
                           c.SEFLG_SWIEPH | c.SEFLG_XYZ)

.. autofunction:: swisseph.calc_pctr

A detailed description of these variables will be given in the following
sections.

..
