D. How to compare the Swiss Ephemeris with Ephemerides of the Astronomical Almanac (apparent positions)
=======================================================================================================

.. libswe-source: G147

.. note::

    The tests below use ``swetest``, the test program of the Swiss Ephemeris
    C library, which Pyswisseph does not include.
    :doc:`comparison_with_jpl_horizons` explains where to find it and which
    Pyswisseph flags correspond to its options.

Test 1: Astronomical Almanac online
-----------------------------------

Unfortunately, the geocentric equatorial coordinates of the planets of the AA
are currently (November 2026) not available online. In AA 2016 the position of
Mars for 25 Oct 2016, 0:00 TT, was given as::

    Mars 19 23 24.488 -24 07 29.03 1.2088279

Then call swetest using the following parameters::

    swetest -b25.10.2016 -p4 -fTPADR -ejplde441.eph
    date (dmy) 25.10.2016 greg.   0:00:00 TT            version 2.10.04
    UT:  2457686.499207094     delta t: 68.507111 sec
    TT:  2457686.500000000
    Epsilon (t/m)     23°26' 5.1018   23°26'13.5306
    Nutation          -0° 0' 7.1942   -0° 0' 8.4288
    25.10.2016 Mars              19h23'24.4884  -24° 7'29.0250    1.208903220

There is a difference in the distance value R. The reason is that AA combines
apparent RA and DE with true distance.

To arrive at the same distance value, call swetest as follows::

    swetest -b25.10.2016 -p4 -fTPR -ejplde441.eph -true
    25.10.2016 Mars               1.208827909

which is identical to AA, but has more digits.

Test 2: Astronomical Almanac printed
------------------------------------

If you are not too lazy to get a printed AA of a recent year or manage to get
pages B68-B70 from AA 2016 in google books, there you will find an additional
digit both in right ascension and declination.

Page B68 gives an example how to calculate the apparent position of Venus for
17 April 2016 12:00 UT1, assuming Delta T as 68s.

On p. B69, the corresponding TT is given as JD 2457496.000787.

On p. B70, the result is given as RA = 0h55m53.8912s, DE = 4°23'25.333".

The Swiss Ephemeris provides the same result if called with the following
parameters::

    swetest -bj2457496.000787 -p3 -fTPAD -ejplde441.eph
    date (dmy) 17.4.2016 greg.   12:01:07.997 TT                version 2.10.04
    UT:  2457495.999997064     delta t: 68.250541 sec
    TT:  2457496.000787000
    Epsilon (t/m)     23°26' 5.0046   23°26'13.7749
    Nutation          -0° 0' 3.8526   -0° 0' 8.7703
    17.04.2016 12:01:08 TT Venus              0h55'53.8911    4°23'25.3325

The AA 2016 values were computed with JPL ephemeris DE430; with DE441 the Swiss
Ephemeris still agrees with the AA within 0.0001 seconds of time in RA and
0.001" in declination.

You may find that there is a difference of about 0.052 arcsec between JPL
Horizons and Astronomical Almanac. For more information on this, please read
the following paragraph in the general documentation of the Swiss Ephemeris:

- http://www.astro.com/swisseph/swisseph.htm?lang=g#_Toc443485363

(2.1.2.2 Swiss Ephemeris and JPL Horizons System; in this manual,
:ref:`Swiss Ephemeris and JPL Horizons System of NASA`)

..
