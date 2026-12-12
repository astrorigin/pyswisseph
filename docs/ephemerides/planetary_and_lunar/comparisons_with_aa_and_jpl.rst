=======================================================================
The Swiss Ephemeris Compared with Astronomical Almanac and JPL Horizons
=======================================================================

Swiss Ephemeris and the Astronomical Almanac
============================================

The original JPL ephemeris provides barycentric equatorial Cartesian positions
relative to the equinox 2000/ICRS. Moshier provides heliocentric positions. The
conversions to apparent geocentric ecliptical positions were done using the
algorithms and constants of the Astronomical Almanac as described in the
"Explanatory Supplement to the Astronomical Almanac". Using the DE200 data
file, it is possible to reproduce the positions given by the Astronomical
Almanac 1984, 1995, 1996, and 1997 (on p. B37-38 in all editions) to the last
digit. Editions of other years have not been checked. DE200 was used by
Astronomical Almanac from 1984 to 2002. The sample positions given in the
mentioned editions of Astronomical Almanac can also be reproduced using a
recent version of the Swiss Ephemeris and a recent JPL ephemeris. The number of
digits given in AA do not allow to see a difference. The Swiss Ephemeris has
used DE405/DE406 since its beginning in 1997.

From 2003 to 2015, the Astronomical Almanac has been using JPL ephemeris DE405,
and since Astronomical Almanac 2006 all relevant resolutions of the
International Astronomical Union (IAU) have been implemented. Versions 1.70 and
higher of the Swiss Ephemeris also follow these resolutions and reproduce the
sample calculation given by AA2006 (p. B61-B63), AA2011 and AA2013 (both p.
B68-B70) to the last digit, i.e. to better than 0.001 arc second. (To avoid
confusion when checking AA2006, it may be useful to know that the JD given on
page B62 does not have enough digits in order to produce the correct final
result. With later AA2011 and AA2013, there is no such problem.)

The Swiss Ephemeris uses JPL Ephemeris DE431 since version 2.0 (2014). The
Astronomical Almanac uses JPL Ephemeris DE430 since 2016. The Swiss Ephemeris
and the Astronomical Almanac still perfectly agree.

.. libswe-source: G012

.. note::

    Since release 2.10.04, the Swiss Ephemeris files are based on JPL
    Ephemeris DE441 (see :doc:`three_ephemerides/swiss_ephemeris`).

Detailed instructions how to compare planetary positions as given by the Swiss
Ephemeris with those of Astronomical Almanac are given in
:doc:`Appendix D </appendix/comparison_with_astronomical_almanac>` at the end
of this documentation.

.. _Swiss Ephemeris and JPL Horizons System of NASA:

Swiss Ephemeris and JPL Horizons System of NASA
===============================================

The Swiss Ephemeris, from version 1.70 on, reproduces astrometric planetary
positions of the JPL Horizons System precisely. However, there have been small
differences of about 53 mas (milli-arcseconds) with apparent positions. The
same deviations also occur if Horizons is compared with the example
calculations given in the Astronomical Almanac.

With ephemerides relative to the equinox of date, Horizons uses a different
reference ecliptic than Astronomical Almanac and Swiss Ephemeris. It follows
IERS Conventions 1996 (p. 22), which is based on the old precession models IAU
1976 (Lieske) and nutation IAU 1980 (Wahr). On the other hand, the Astronomical
Almanac and the Swiss Ephemeris follow IERS Conventions 2003 and 2010 with more
recent precession and nutation models. As a result of the different reference
ecliptics used, there is a constant offset of 53 mas in RA between Horizons and
the Swiss Ephemeris.

It should be understood that these differences in apparent ephemerides are not
the result of an error on the side of the Swiss Ephemeris and much less on the
side of Horizons. Both systems are valid. According to private communication
with Jon Giorgini (5 April 2021), there are also (low-priority) plans to
implement the more recent conventions in Horizons as an option. With this
option, the 53 mas-difference should disappear and the remaining error of about
1 mas will be due to free core nutation, which is considered by Horizons, but
not by the Swiss Ephemeris.

Swiss Ephemeris versions 2.00 and higher contain code to reproduce positions of
Horizons with a precision of about 1 mas for 1799 CE -- today. From version
2.07 on, Horizons can be reproduced with a similar precision for its whole time
range. This code works only with the JPL file (swetest option -ejplde441.eph);
from version 2.10.04 on, the library ignores the Horizons mode with the
compressed files and returns a warning.

Our tests of November 2026 (Swiss Ephemeris 2.10.04, Horizons API, details in
:doc:`Appendix C </appendix/comparison_with_jpl_horizons>`) gave the following
agreement:

- Astrometric positions and apparent positions in ICRF (Horizons quantities 1
  and 45), Sun to Pluto, 200 dates between 1600 and 2500: with the JPL file
  ``de441.eph`` within 0.003 to 0.14 mas; with the compressed files within 0.2
  to 0.74 mas, which is the precision of the compression. For the Moon the
  difference is up to 2.0 mas with the JPL file and 2.1 mas with the compressed
  files; we have not yet found the cause. One date was left out: Mercury behind
  the solar disk, 0.15 degrees from the centre of the Sun, where the apparent
  positions differ by 0.9".

- Apparent positions relative to the true equinox of date (quantities 2 and
  31), with the JPL file and the Horizons mode: 0.6 to 1.6 mas between 1600 and
  2025, 1.3 mas in 1800, 3.5 mas in 9901 BCE. After the end of the Earth
  orientation predictions of Horizons (at the time of the test: February 2027),
  the difference grows by about 3.3 mas per year (1.5" in 2470).

- Topocentric positions depend also on the rotation of the Earth, i.e. on Delta
  T. Horizons uses 64.184 s for TT-UT on 1 Jan 2000, the Swiss Ephemeris 63.829
  s; for future dates Horizons keeps its last value (69.18 s), whereas the
  Swiss Ephemeris uses a prediction (75.5 s in 2050, 93.0 s in 2099). For the
  topocentric Moon this gives differences of up to 0.16" between 1900 and 2024,
  1.3" in 2049 and 5" in 2099. For the planets the effect is much smaller
  (Venus at Jerusalem in 2015: 0.9 mas).

- The JPL ephemerides are defined in TDB; the Swiss Ephemeris evaluates them
  with TT (TDB - TT is below 2 ms). This causes differences from JPL Horizons
  of less than 1 mas for the Moon and less than 0.1 mas for the planets.

For best agreement with Horizons, current data files with Earth orientation
parameters (EOP) must be downloaded from the IERS website and put into the
ephemeris path. If they are not available, the Swiss Ephemeris uses an
approximation which reproduces Horizons still with an accuracy of about 2 mas
between 1962 and present.

It must be noted that correct values for Earth orientation delta_psi and
delta_epsilon are only available between 1962 and present. For all calculations
before that, Horizons uses the *first* values of the EOP data, and for all
calculations in the future, it uses the *last* values of the existing data. The
resulting positions before 1962 thus do not have the same precision, but the
ephemeris is at least continuous.

More information on this and technical details are found in the programmer's
documentation and in the source code, file ``swephlib.h``.

IERS Conventions 1996, 2003, and 2010 can be read or downloaded from here:

http://www.iers.org/IERS/EN/DataProducts/Conventions/conventions.html

Detailed instructions how to compare planetary positions as given by the Swiss
Ephemeris with those of JPL are given in
:doc:`Appendix C </appendix/comparison_with_jpl_horizons>` at the end of this
documentation.

Many thanks to Jon Giorgini, developer of the Horizons System, for explaining
us the methods used at JPL.

Differences between Swiss Ephemeris 1.70 and older versions
===========================================================

With version 1.70, the standard algorithms recommended by the IAU resolutions
up to 2005 were implemented. The following calculations have been added or
changed with Swiss Ephemeris version 1.70:

- "Frame Bias" transformation from ICRS to J2000;

- Nutation IAU 2000B (could be switched to 2000A by the user);

- Precession model P03 (Capitaine/Wallace/Chapront 2003), including
  improvements in ecliptic obliquity and sidereal time that were achieved by
  this model.

The differences between the old and new planetary positions in ecliptic
longitude (arc seconds) are:

========  ==============
**Year**  **New -- Old**
========  ==============
2000      -0.00108
1995      0.02448
1980      0.05868
1970      0.10224
1950      0.15768
1900      0.30852
1800      0.58428
1799      -0.04644
1700      -0.07524
1500      -0.12636
1000      -0.25344
0         -0.53316
-1000     -0.85824
-2000     -1.40796
-3000     -3.33684
-4000     -10.64808
-5000     -32.68944
-5400     -49.15188
========  ==============

The discontinuity of the curve between 1800 and 1799 is explained by the fact
that old versions of the Swiss Ephemeris used different precession models for
different time ranges: the model IAU 1976 by Lieske for 1800-2200, and the
precession model by Williams 1994 outside that time range.

**Note**: Precession model P03 is said to be accurate to 0.00005 arc second for
CE 1000-3000.

The differences between version 1.70 and older versions for the future are as
follows:

========  ==============
**Year**  **Difference**
========  ==============
2000      -0.00108
2010      -0.01620
2050      -0.14004
2100      -0.29448
2200      -0.61452
2201      0.05940
3000      0.27252
4000      0.48708
5000      0.47592
5400      0.40032
========  ==============

The discontinuity in 2200 has the same explanation as the one in 1800.

Jyotish / sidereal ephemerides

The ephemeris changes by a constant value of about +0.3 arc second. This is
because all our ayanamshas have the start epoch 1900, for which epoch
precession was corrected by the same amount.

Fictitious planets / bodies from the orbital elements file ``seorbel.txt``

There are changes of several 0.1 arcsec, depending on the epoch of the orbital
elements and the correction of precession as can be seen in the tables above.

The differences for ecliptic obliquity in arc seconds (new - old) are:

========  ==============
**Year**  **Difference**
========  ==============
5400      -1.71468
5000      -1.25244
4000      -0.63612
3000      -0.31788
2100      -0.06336
2000      -0.04212
1900      -0.02016
1800      0.01296
1700      0.04032
1600      0.06696
1500      0.09432
1000      0.22716
0         0.51444
-1000     1.07064
-2000     2.62908
-3000     6.68016
-4000     15.73272
-5000     33.54480
-5400     44.22924
========  ==============

The differences for sidereal time in seconds (new - old) are:

========  ==============
**Year**  **Difference**
========  ==============
5400      -2.544
5000      -1.461
4000      -0.122
3000      0.126
2100      0.019
2000      0.001
1900      0.019
1000      0.126
0         -0.122
-500      -0.594
-1000     -1.461
-2000     -5.029
-3000     -12.355
-4000     -25.330
-5000     -46.175
-5400     -57.273
========  ==============

Differences between Swiss Ephemeris 1.78 and 1.77
=================================================

Former versions of the Swiss Ephemeris had used the precession model by
Capitaine, Wallace, and Chapront of 2003 for the time range -5500 until 9500
and the precession model Laskar 1986 for epochs outside this time range. (Since
planetary ephemerides are restricted to -5400 to +5400, Laskar precession is
only relevant for calculations of fixed stars.)

Version 1.78 calculates precession and ecliptic obliquity according to Vondrák,
Capitaine, and Wallace, "New precession expressions, valid for long time
intervals", A&A 534, A22 (2011), which is good for +- 200 millennia.

This change has almost no ramifications for historical epochs. Planetary
positions and the obliquity of the ecliptic change by less than an arc minute
in 5400 BCE. However, for research concerning the prehistoric cave paintings
(Lascaux, Altamira, etc., some of which may represent celestial
constellations), fixed star positions are required for 15000 BCE or even
earlier (the Chauvet cave was painted in 33000 BCE). Such calculations are now
possible using the Swiss Ephemeris version 1.78 or higher. However, the Sun,
Moon, and the planets remain restricted to the time range 5400 BCE to 5400 CE.

Differences (in arc sec) in precession (v. 1.78 -- v. 1.77, test star was
Aldebaran)

Only differences between -5500 and +9500 are differences Vondrák -- P03. Those
outside this time range are actually differences Vondrák -- Laskar 1986.

========  ==============
**Year**  **Difference**
========  ==============
-20000    -26716"
-15000    -2691"
-10000    -256"
-5000     -3.95352"
-4000     -9.77940"
-3000     -7.00524"
-2000     -3.40524"
-1000     -1.23732"
0         -0.33948"
1000      -0.05400"
1800      -0.00108"
1900      -0.00036"
2000      0.00000"
2100      -0.00036"
2200      -0.00072"
3000      0.03528"
4000      0.59904"
5000      2.90160"
10000     77"
15000     228"
19000     2839"
20000     5218"
========  ==============

Differences (in arc sec) in ecliptic obliquity:

========  ==============
**Year**  **Difference**
========  ==============
-20000    11074.43664"
-15000    3321.50652"
-10000    632.60532"
-5000     -33.42636"
0         0.01008"
1000      0.00972"
2000      0.00000"
3000      -0.01008"
4000      -0.05868"
10000     -72.91980"
15000     -772.91712"
20000     -3521.23488"
========  ==============

Differences between Swiss Ephemeris 2.00 and 1.80
=================================================

These differences are explained by the fact that the Swiss Ephemeris is now
based on JPL Ephemeris DE431, whereas before release 2.00 it was based on
DE406. The differences are listed above in
:doc:`three_ephemerides/jpl_ephemeris`, see paragraph on "Comparison of JPL
ephemerides DE406 (1998) with DE431 (2013)".

Differences between Swiss Ephemeris 2.05.01 and 2.06
====================================================

Swiss Ephemeris 2.06 has a new Delta T algorithm based on:

- Stephenson, F.R., Morrison, L.V., and Hohenkerk, C.Y., "Measurement of the
  Earth's Rotation: 720 BCE to CE 2015", Royal Society Proceedings A, 7 Dec
  2016,

http://rspa.royalsocietypublishing.org/lookup/doi/10.1098/rspa.2016.0404

The Swiss Ephemeris uses it for calculations before 1948.

Differences resulting from this update are shown in :doc:`/delta_t`.

..
