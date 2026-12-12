==============================
How accurate the positions are
==============================

We compared our files with JPL Horizons for 100 randomly chosen asteroids
(numbers 100000 to 119999). The table shows, for each period, the largest
difference of each asteroid, as seen from the Sun (heliocentric), in
arcseconds:

===========  ===============================  ===============================  ======================
**period**   **half of the asteroids below**  **90 % of the asteroids below**  **largest difference**
===========  ===============================  ===============================  ======================
1920 - 2050  0.25                             0.66                             1.7
1900 - 2100  0.31                             0.78                             2.0
1700 - 1900  0.73                             1.96                             8.9
1600 - 1700  0.98                             2.59                             8.7
===========  ===============================  ===============================  ======================

Seen from the Earth (geocentric), the same asteroids give the following
differences, in arcseconds. They are larger because most asteroids are closer
to the Earth than to the Sun for part of the time, and the same distance in
space then appears as a larger angle:

===========  ===============================  ===============================  ======================
**period**   **half of the asteroids below**  **90 % of the asteroids below**  **largest difference**
===========  ===============================  ===============================  ======================
1920 - 2050  0.46                             1.16                             4.0
1900 - 2100  0.56                             1.42                             5.4
1700 - 1900  1.28                             3.55                             26.0
1600 - 1700  1.78                             4.91                             23.5
===========  ===============================  ===============================  ======================

For the older files made with only three perturbing asteroids, the values were
about four to six times larger, for example 1.08 instead of 0.25 arcsecond
(heliocentric) and 1.85 instead of 0.46 arcsecond (geocentric) for half of the
asteroids between 1920 and 2050, and 5.68 instead of 0.98 arcsecond
(heliocentric) between 1600 and 1700.

What remains is most likely the difference between the orbit determinations of
Lowell Observatory, which we use, and of JPL, which Horizons uses. Both fit the
same observations, but in slightly different ways. Near the time of the
observations they agree very well; the further we go into the past, the more
their predictions diverge.

Horizons provides asteroid positions only from 1600 on. For earlier times
nobody can check the positions against observations. Every orbit also has an
uncertainty of its own, which grows into the past. For Chiron, for example, JPL
gives an uncertainty (3 sigma) of 0.015 arcsecond for today and of 3.7
arcseconds for the year 1700.

..
