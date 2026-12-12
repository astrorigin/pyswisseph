======================
House cusp calculation
======================

The character codes of the most important house methods are:

=============== ===========================
Character       House method
=============== ===========================
``P``           Placidus
``K``           Koch
``O``           Porphyrius
``R``           Regiomontanus
``C``           Campanus
``A`` or ``E``  Equal (cusp 1 is Ascendant)
``W``           Whole sign
=============== ===========================

The complete list of house methods in alphabetical order is:

=============== ================================================
Character       House method
=============== ================================================
``B``           Alcabitus
``Y``           APC houses
``X``           Axial rotation system / Meridian system / Zariel
``H``           Azimuthal or horizontal system
``C``           Campanus
``F``           Carter "Poli-Equatorial"
``A`` or ``E``  Equal (cusp 1 is Ascendant)
``D``           Equal MC (cusp 10 is MC)
``N``           Equal/1=Aries
``G``           Gauquelin sector
--              Goelzer -> Krusinski
--              Horizontal system -> Azimuthal system
``I``           Sunshine (Makransky, solution Treindl)
``i``           Sunshine (Makransky, solution Makransky)
``K``           Koch
``U``           Krusinski-Pisa-Goelzer
--              Meridian system -> Axial rotation
``M``           Morinus
--              Neo-Porphyry -> Pullen SD
--              Pisa -> Krusinski
``P``           Placidus
--              Poli-Equatorial -> Carter
``T``           Polich/Page ("topocentric" system)
``O``           Porphyrius
``L``           Pullen SD (sinusoidal delta) – ex Neo-Porphyry
``Q``           Pullen SR (sinusoidal ratio)
``R``           Regiomontanus
``S``           Sripati
--              "Topocentric" system -> Polich/Page
``V``           Vehlow equal (Asc. in middle of house 1)
``W``           Whole sign
--              Zariel -> Axial rotation system
=============== ================================================

.. autofunction:: swisseph.house_name

.. autofunction:: swisseph.houses

.. autofunction:: swisseph.houses_armc

.. autofunction:: swisseph.houses_armc_ex2

.. autofunction:: swisseph.houses_ex

.. autofunction:: swisseph.houses_ex2

The extended house functions ``houses_ex()`` and ``houses_ex2()`` do exactly
the same calculations as ``houses()``. The difference is that the extended
functions have a parameter ``flags``, which can be set to ``SEFLG_SIDEREAL``, if
sidereal house positions are wanted. The house function returns data based on
the true equator and equinox of date. If the flag ``SEFLG_NONUT`` is set, then
the house cusps will be based on the mean equator and equinox of date. However,
we recommend to use the true equator and equinox. The function ``houses_ex2()``
also provides the speeds ("daily motions") of the house cusps and additional
points.

In libswe 2.10.04, ``houses_ex2()`` and ``houses_armc_ex2()`` use
closed-form cusp speeds. With ``SEFLG_RADIANS`` on ``houses_ex2()``,
the speeds are in radians per day. Earlier libswe versions returned
speeds in degrees per day with that flag.

Before calling ``houses_ex()`` or ``houses_ex2()`` for sidereal house positions,
the sidereal mode can be set by calling the function ``set_sid_mode()``. If
this is not done, the default sidereal mode, i.e. the Fagan/Bradley ayanamsha,
will be used.

.. libswe-source: P086 SWE-028

.. note::

    Prefer uppercase house codes except for Sunshine/alt. (``i``).
    In libswe 2.10.04 the house calculation treats other lowercase
    letters as deprecated, even when the caller receives no warning.
    Preserve the case of ``I`` and ``i`` to select the two Sunshine variants.

    Use ``N`` for equal houses starting at 0° Aries. The wrappers
    pass the house code unchanged. In the traditional sidereal method
    ``N`` and ``n`` agree. With ``SE_SIDBIT_ECL_T0`` or
    ``SE_SIDBIT_SSY_PLANE``, libswe 2.10.04 shifts the cusps for ``n``
    and gives them nonzero speeds even though the call succeeds.

    For whole sign houses (``W``), these projections determine the sign
    boundaries before shifting the cusps into the final frame. The returned
    longitudes can therefore fall between sign boundaries (SWE-028).

The function ``houses()``, ``houses_ex()``, and ``houses_ex2()`` are most
comfortable, as long as houses are to be calculated for a given date and
geographic position. Sometimes, however, one will need to compute houses from a
given ARMC, e.g. with the composite horoscope, which has no date, only a
composite ARMC which is computed from two natal ARMCs. In this case, the
function ``houses_armc()`` or ``houses_armc_ex2()``  can be used. Since these
functions require the ecliptic obliquity ``eps``, one will probably want to
calculate a composite value for this parameter also. To do this, one has to
call ``calc()`` with ``SE_ECL_NUT`` for both birth dates and then calculate the
average of both ``eps``.

"Sunshine" or Makransky houses require a special handling with the function
``houses_armc()`` or ``houses_armc_ex2()``. The house system requires as a
parameter the declination of the Sun. The user has to calculate the declination
of the Sun and pass it as ``sun_declination`` in degrees. For house cusps of a
composite chart, one has to calculate the composite declination of the Sun
(= average of the declinations of the natal Suns).

The ARMC-based functions do not take a sidereal flag. To compute the cusps
of a traditional sidereal composite chart with Placidus houses, apply
the ayanamsha to the ecliptic longitudes after the calculation:

.. code-block:: python

    # sidereal composite house computation
    # Use true obliquity and apparent sidereal time at Greenwich.
    rflags, x1, message = swe.calc_ut(tjdut1, c.SE_ECL_NUT, 0)
    rflags, x2, message = swe.calc_ut(tjdut2, c.SE_ECL_NUT, 0)
    armc1 = swe.sidtime(tjdut1) * 15
    armc2 = swe.sidtime(tjdut2) * 15
    armc_comp = composite(armc1, armc2)  # user-defined function
    eps_comp = (x1[0] + x2[0]) / 2
    # ayanamsha for the middle of the two birth dates
    tjd_comp = (tjdut1 + tjdut2) / 2
    rflags, aya, message = swe.get_ayanamsa_ex_ut(tjd_comp, flags)
    status, cusps, ascmc = swe.houses_armc(armc_comp, geolat, eps_comp, "P")
    cusps = tuple(swe.degnorm(cusp - aya) for cusp in cusps)
    # Leave ARMC, the reserved slot and the declination unchanged.
    ascmc = tuple(
        swe.degnorm(point - aya) if i < c.SE_NASCMC and i != c.SE_ARMC else point
        for i, point in enumerate(ascmc)
    )

Or if you want to calculate sidereal progressions, do as follows:

- Calculate the tropical ``radix_armc``;
- ``radix_armc + direction_arc = directed_armc``
- Use ``houses_armc(directed_armc, ...)`` or ``houses_armc_ex2()`` for the
  house cusps
- Subtract ayanamsha (``get_ayanamsa_ex_ut()``) from the ecliptic longitudes only.

.. note::

    In the array ``ascmc``, the function returns the following values:

    - ``ascmc[0]`` = Ascendant
    - ``ascmc[1]`` = MC
    - ``ascmc[2]`` = ARMC
    - ``ascmc[3]`` = Vertex
    - ``ascmc[4]`` = "equatorial ascendant"
    - ``ascmc[5]`` = "co-ascendant" (Walter Koch)
    - ``ascmc[6]`` = "co-ascendant" (Michael Munkasey)
    - ``ascmc[7]`` = "polar ascendant" (M. Munkasey)
    - ``ascmc[8]`` is reserved. It can be nonzero even with
      ``SEFLG_RADIANS``. Do not interpret it as an angle.
    - ``ascmc[9]`` holds the Sunshine solar declination in degrees.

    The following constants identify the eight points. ``SE_NASCMC``
    gives their count.

    - ``SE_ASC`` = 0
    - ``SE_MC`` = 1
    - ``SE_ARMC`` = 2
    - ``SE_VERTEX`` = 3
    - ``SE_EQUASC`` = 4
    - ``SE_COASC1`` = 5
    - ``SE_COASC2`` = 6
    - ``SE_POLASC`` = 7
    - ``SE_NASCMC`` = 8

..
