Precision of the compressed ephemeris
=====================================

We compared the compressed ephemeris (files of 21 November 2026) with the JPL
file ``de441.eph`` at 8.3 million dates for each body, every 1.3171 days over
the whole time range. Both were computed with the same Swiss Ephemeris function
``swe.calc()``, once with the compressed files and once with the JPL file, so
the comparison shows only the effect of the compression.

Two kinds of positions were compared:

- the geocentric apparent position, which is what most users need;

- the barycentric geometric position (relative to the barycentre of the solar
  system, without light-time and aberration), which is what the compressed
  files store.

Deviation from DE441 in milliarcseconds (mas; 1 mas = 0.001"):

========  =======================  =======================  ========================  ========================
**Body**  **geocentric, largest**  **geocentric, average**  **barycentric, largest**  **barycentric, average**
========  =======================  =======================  ========================  ========================
Sun       0.32                     0.05                     (\*)                      (\*)
Moon      1.71                     0.20                     0.19                      0.04
Mercury   0.40                     0.05                     0.69                      0.11
Venus     1.12                     0.06                     0.30                      0.06
Mars      0.53                     0.04                     0.15                      0.02
Jupiter   0.83                     0.14                     0.71                      0.14
Saturn    1.12                     0.17                     1.17                      0.17
Uranus    1.07                     0.20                     1.13                      0.20
Neptune   0.96                     0.19                     0.94                      0.19
Pluto     1.16                     0.21                     1.20                      0.21
Earth                                                       0.19                      0.04
========  =======================  =======================  ========================  ========================

(\*) The Sun is too close to the barycentre for an angle to be meaningful; its
barycentric position deviates by at most 0.17 km.

What this means:

- For the Sun and all planets the largest deviation is between 0.3 and 1.2 mas
  over the whole time range of 30000 years, for the Moon 1.7 mas. In the file
  of 1800 - 2400 CE, the largest geocentric deviation of all bodies is 1.1 mas
  (Pluto).

- The deviations do not grow toward the ends of the time range.

- With the earlier files (DE441 files of 2026 before 21 November, and DE431
  files of 2014) the average deviations were similar, but the largest
  deviations were much greater, for the geocentric positions 11 to 12 mas for
  Venus, 7 to 8 mas for Mars and about 4.7 mas for Mercury. They occurred when
  a planet was close to the Earth (Venus near inferior conjunction, Mars near
  opposition). In the new files, Mercury, Venus, the Earth-Moon barycentre,
  Mars, Jupiter and Saturn are stored with a finer resolution and higher
  polynomial orders.

These deviations are much smaller than the uncertainty of DE441 itself for most
of its time range.

..
