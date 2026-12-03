======
Bodies
======

To tell ``calc()`` which celestial body or factor should be computed, a fixed
set of body numbers is used. The body numbers are integer constants from
:mod:`swisseph.constants`.

- ``SE_ECL_NUT`` (-1) — Obliquity of ecliptic and nutation
- ``SE_SUN`` (0)
- ``SE_MOON`` (1)
- ``SE_MERCURY`` (2)
- ``SE_VENUS`` (3)
- ``SE_MARS`` (4)
- ``SE_JUPITER`` (5)
- ``SE_SATURN`` (6)
- ``SE_URANUS`` (7)
- ``SE_NEPTUNE`` (8)
- ``SE_PLUTO`` (9)
- ``SE_MEAN_NODE`` (10) — Mean lunar node
- ``SE_TRUE_NODE`` (11) — True lunar node
- ``SE_MEAN_APOG`` (12) — Mean lunar apogee
- ``SE_OSCU_APOG`` (13) — Osculating lunar apogee
- ``SE_EARTH`` (14)
- ``SE_CHIRON`` (15)
- ``SE_PHOLUS`` (16)
- ``SE_CERES`` (17)
- ``SE_PALLAS`` (18)
- ``SE_JUNO`` (19)
- ``SE_VESTA`` (20)
- ``SE_INTP_APOG`` (21) — Interpolated lunar apogee
- ``SE_INTP_PERG`` (22) — Interpolated lunar perigee

Some other related constants:

- ``SE_NPLANETS`` (23) — Number of "planets"
- ``SE_FICT_OFFSET`` (40) — Offset for fictitious objects
- ``SE_NFICT_ELEM`` (15) — Number of fictitious objects
- ``SE_PLMOON_OFFSET`` (9000) — Offset for planetary moons
- ``SE_AST_OFFSET`` (10000) — Offset for asteroids

Hamburger or Uranian "planets":

- ``SE_CUPIDO`` (40)
- ``SE_HADES`` (41)
- ``SE_ZEUS`` (42)
- ``SE_KRONOS`` (43)
- ``SE_APOLLON`` (44)
- ``SE_ADMETOS`` (45)
- ``SE_VULKANUS`` (46)
- ``SE_POSEIDON`` (47)

Other fictitious bodies:

- ``SE_ISIS`` (48)
- ``SE_NIBIRU`` (49)
- ``SE_HARRINGTON`` (50)
- ``SE_NEPTUNE_LEVERRIER`` (51)
- ``SE_NEPTUNE_ADAMS`` (52)
- ``SE_PLUTO_LOWELL`` (53)
- ``SE_PLUTO_PICKERING`` (54)

.. toctree::
    :caption: See also:
    :maxdepth: 3

    additional_asteroids
    planetary_moons_and_body_centers
    fictitious_planets
    obliquity_and_nutation

..
