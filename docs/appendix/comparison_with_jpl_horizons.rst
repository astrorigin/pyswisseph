C. How to Compare the Swiss Ephemeris with Ephemerides of the JPL Horizons System
=================================================================================

Time and again people complain that they find serious differences between the
Swiss Ephemeris and JPL Horizons.

Comparing the Swiss Ephemeris with output from JPL Horizons is unfortunately
not trivial. In the following, examples are given how you could proceed to
arrive at "identical" positions. All numbers given below are from tests made in
November 2026 with Swiss Ephemeris 2.10.04.

What you need
-------------

The Swiss Ephemeris test program swetest, in its most recent version. It can be
downloaded from the Swiss Ephemeris repository on GitHub:

- Linux (x86-64): https://github.com/aloistr/swisseph/tree/master/bin

- Windows (``swetest.exe``, swetest64.exe):
  https://github.com/aloistr/swisseph/tree/master/windows/programs

Alternatively, you could use the online Swiss Ephemeris test page at

- https://www.astro.com/swisseph/swetest.htm

If you use swetest on your own computer, you need the JPL data file
``de441.eph`` in your ephemeris path. The swetest option -ejplde441.eph tells
swetest to use it. Using the online test page will be easier, because you need
not worry about correct installation, and you will have the JPL data file
available.

You can also use the compressed files ``sepl*.se1`` and ``semo*.se1`` (for the
year 2016: ``sepl_18.se1`` and ``semo_18.se1``). Then the results differ from
those with the JPL file by the error of the compression, which is at most about
1 to 2 milliarcseconds (mas). But the options -jplhora and -jplhor, which
reproduce the reference frame used by Horizons for apparent positions of date
(tests 3 to 10), work only with the JPL file. With the compressed files they
are ignored (with a warning), and apparent positions of date then differ from
Horizons as described at the end of test 3.

JPL Horizons can be used:

- with the web interface: https://ssd.jpl.nasa.gov/horizons/app.html

- with the Horizons API (for scripts and repeated tests):
  https://ssd.jpl.nasa.gov/api/horizons.api

In both cases, choose an "Observer table", the time scale TT (terrestrial
time), angles in degrees and extra precision. In swetest, a date given with -b
and without -ut is in TT, as is a Julian day given with -bj.

The examples below use the Horizons API with the program curl, which is
available on Linux, macOS and Windows 10 and later. Each request is one
command; the lines end with a backslash, so that the command can be pasted into
a Unix shell as it is (on Windows, write it on one line without the
backslashes). Horizons answers with a text that contains a header, the data
between the lines $$SOE and $$EOE, and an explanation of the columns. Only the
data lines are shown below. With ``CSV_FORMAT='YES'`` the columns are separated
by commas; the first column is the Julian day (TT), the next two are flags
(daylight and moon above the horizon, only for topocentric requests), then
follow the requested quantities.

Planets with moons: the Swiss Ephemeris gives the barycentre of the planet with
its moons (see test 6). For Jupiter to Pluto, compare with the Horizons targets
5, 6, 7, 8, 9 (barycentres), not with 599, 699 etc. (the planet bodies).

.. libswe-source: G135

.. note::

    Pyswisseph does not include ``swetest``. The same positions can be
    computed with :func:`swisseph.calc` and the following flags, from
    :mod:`swisseph.constants`, for the ``swetest`` options used below:

    ======================  =====================================================
    ``swetest``             Pyswisseph
    ======================  =====================================================
    ``-j2000``              ``SEFLG_J2000``
    ``-icrs``               ``SEFLG_ICRS``
    ``-noaberr``            ``SEFLG_NOABERR``
    ``-nodefl``             ``SEFLG_NOGDEFL``
    ``-hel``                ``SEFLG_HELCTR``
    ``-jplhora``            ``SEFLG_JPLHOR_APPROX``
    ``-jplhor``             ``SEFLG_JPLHOR``
    ``-cob``                ``SEFLG_CENTER_BODY``
    ``-ejplde441.eph``      ``SEFLG_JPLEPH``, after ``set_jpl_file("de441.eph")``
    ``-topo``\ *lon,lat,h*  ``SEFLG_TOPOCTR``, after ``set_topo(lon, lat, h)``
    ``-fTad``               ``SEFLG_EQUATORIAL`` (right ascension, declination)
    ``-pv -xv9501``         body 9501 (``SE_PLMOON_OFFSET + 501``)
    ``-pc9599``             :func:`swisseph.calc_pctr` with center 9599
    ======================  =====================================================

    For example, test 1 with the compressed files::

        import swisseph as swe
        from swisseph import constants as c

        flags = (c.SEFLG_SWIEPH | c.SEFLG_J2000 | c.SEFLG_ICRS
                 | c.SEFLG_NOABERR | c.SEFLG_NOGDEFL | c.SEFLG_EQUATORIAL)
        result = swe.calc(2457686.5, c.SE_MARS, flags)

    The coordinates of the result start with the right ascension
    290.60136372 and the declination -24.15937454, within 0.07 mas of
    Horizons.

Test 1: Astrometric positions, ICRF/J2000
-----------------------------------------

Mars as seen from the geocentre, 25 to 27 October 2016, astrometric right
ascension and declination (Horizons quantity 1).

Horizons API request::

    curl -s -G https://ssd.jpl.nasa.gov/api/horizons.api \
    --data-urlencode "format=text" --data-urlencode "COMMAND='499'" \
    --data-urlencode "OBJ_DATA='NO'" --data-urlencode "MAKE_EPHEM='YES'" \
    --data-urlencode "EPHEM_TYPE='OBSERVER'" --data-urlencode "CENTER='500@399'" \
    --data-urlencode "TLIST='2457686.500000000' '2457687.500000000' '2457688.500000000'" \
    --data-urlencode "TLIST_TYPE='JD'" --data-urlencode "TIME_TYPE='TT'" \
    --data-urlencode "QUANTITIES='1'" --data-urlencode "ANG_FORMAT='DEG'" \
    --data-urlencode "EXTRA_PREC='YES'" --data-urlencode "CSV_FORMAT='YES'" \
    --data-urlencode "CAL_FORMAT='JD'"

Horizons data (JD TT, right ascension and declination in degrees)::

    2457686.500000000, , , 290.601363741, -24.159374526,
    2457687.500000000, , , 291.371749213, -24.041966988,
    2457688.500000000, , , 292.142485196, -23.920696928,

swetest::

    swetest -bj2457686.5 -n3 -s1 -p4 -j2000 -icrs -noaberr -nodefl -ejplde441.eph -fTad -ep -head
    25.10.2016 290.60136375450 -24.15937452363
    26.10.2016 291.37174922689 -24.04196698592
    27.10.2016 292.14248520964 -23.92069692574

(-j2000 -icrs: ICRF/J2000 frame; -noaberr -nodefl: no aberration, no light
deflection; -fTad: date, right ascension and declination in degrees; -ep: more
decimals.)

The difference is 0.05 mas. With the compressed files instead of -ejplde441.eph
it is 0.07 mas.

Test 2: Apparent positions in ICRF
----------------------------------

The same as test 1, but with Horizons quantity 45 (apparent right ascension and
declination in ICRF).

Horizons API request::

    curl -s -G https://ssd.jpl.nasa.gov/api/horizons.api \
    --data-urlencode "format=text" --data-urlencode "COMMAND='499'" \
    --data-urlencode "OBJ_DATA='NO'" --data-urlencode "MAKE_EPHEM='YES'" \
    --data-urlencode "EPHEM_TYPE='OBSERVER'" --data-urlencode "CENTER='500@399'" \
    --data-urlencode "TLIST='2457686.500000000' '2457687.500000000' '2457688.500000000'" \
    --data-urlencode "TLIST_TYPE='JD'" --data-urlencode "TIME_TYPE='TT'" \
    --data-urlencode "QUANTITIES='45'" --data-urlencode "ANG_FORMAT='DEG'" \
    --data-urlencode "EXTRA_PREC='YES'" --data-urlencode "CSV_FORMAT='YES'" \
    --data-urlencode "CAL_FORMAT='JD'"

Horizons data (JD TT, apparent right ascension and declination in ICRF,
degrees)::

    2457686.500000000, , , 290.599900608, -24.159764613,
    2457687.500000000, , , 291.370259376, -24.042366117,
    2457688.500000000, , , 292.140968896, -23.921105301,

swetest::

    swetest -bj2457686.5 -n3 -s1 -p4 -j2000 -icrs -ejplde441.eph -fTad -ep -head
    25.10.2016 290.59990062222 -24.15976461108
    26.10.2016 291.37025938960 -24.04236611471
    27.10.2016 292.14096890947 -23.92110529902

Difference: 0.05 mas.

Test 3: Apparent positions, true equinox of date
------------------------------------------------

Horizons quantities 2 (apparent right ascension and declination of date) and 31
(ecliptic longitude and latitude of date). For these, Horizons uses the older
IAU 1976 precession and IAU 1980 nutation (see section :ref:`Swiss Ephemeris
and JPL Horizons System of NASA`). The swetest option -jplhora reproduces this
frame.

Horizons API request::

    curl -s -G https://ssd.jpl.nasa.gov/api/horizons.api \
    --data-urlencode "format=text" --data-urlencode "COMMAND='499'" \
    --data-urlencode "OBJ_DATA='NO'" --data-urlencode "MAKE_EPHEM='YES'" \
    --data-urlencode "EPHEM_TYPE='OBSERVER'" --data-urlencode "CENTER='500@399'" \
    --data-urlencode "TLIST='2457686.500000000' '2457687.500000000' '2457688.500000000'" \
    --data-urlencode "TLIST_TYPE='JD'" --data-urlencode "TIME_TYPE='TT'" \
    --data-urlencode "QUANTITIES='2,31'" --data-urlencode "ANG_FORMAT='DEG'" \
    --data-urlencode "EXTRA_PREC='YES'" --data-urlencode "CSV_FORMAT='YES'" \
    --data-urlencode "CAL_FORMAT='JD'"

Horizons data (JD TT, apparent right ascension and declination of date,
ecliptic longitude and latitude of date, degrees)::

    2457686.500000000, , , 290.852020529, -24.124729253, 288.9700709, -2.0525054,
    2457687.500000000, , , 291.621969555, -24.006179518, 289.6832955, -2.0365322,
    2457688.500000000, , , 292.392251091, -23.883771303, 290.3981125, -2.0204724,

swetest (-fTadlb: date, right ascension, declination, ecliptic longitude and
latitude)::

    swetest -bj2457686.5 -n3 -s1 -p4 -jplhora -ejplde441.eph -fTadlb -ep -head
    25.10.2016 290.85202055550 -24.12472920112 288.97007091318 -2.05250515688
    26.10.2016 291.62196956892 -24.00617946029 289.68329550666 -2.03653198433
    27.10.2016 292.39225106344 -23.88377124163 290.39811243390 -2.02047214246

Difference: 0.24 mas in right ascension and declination, 0.96 mas in ecliptic
longitude and latitude (Horizons gives the ecliptic coordinates with 7 decimals
only, i.e. 0.36 mas).

Without -jplhora, swetest gives positions according to the current IAU models
(as the Astronomical Almanac). For dates between 1962 and 2026, for which
Horizons uses observed Earth orientation data, they differ from Horizons by an
almost constant offset in right ascension of 50 to 54 mas (52 mas in this
example); the declinations agree within about 1 mas. In ecliptic coordinates
the difference is 46 to 49 mas in longitude and up to 41 mas in latitude; the
obliquity of the ecliptic used by Horizons (IAU 1980) is 35 mas larger than
that of the current IAU model. The offset comes from the older IAU 1976/1980
precession-nutation theory used by Horizons (Swiss Ephemeris uses the IAU
2000/2006 theory), from the free nutation, which Swiss Ephemeris does not
consider, and from a small remainder of unknown origin. Outside this period the
difference grows; for Mars it is on average about 0.16 arcsec around 1900, 0.27
arcsec around 2100 and 1 arcsec around 1600.

Test 4: Heliocentric positions
------------------------------

Mars as Mars as seen from the Sun (Horizons center 500@10). We compare
astrometric right ascension and declination (quantity 1): these include the
light-time, but no aberration and no deflection of light, like the heliocentric
positions of the Swiss Ephemeris.

Horizons API request::

    curl -s -G https://ssd.jpl.nasa.gov/api/horizons.api \
    --data-urlencode "format=text" --data-urlencode "COMMAND='499'" \
    --data-urlencode "OBJ_DATA='NO'" --data-urlencode "MAKE_EPHEM='YES'" \
    --data-urlencode "EPHEM_TYPE='OBSERVER'" --data-urlencode "CENTER='500@10'" \
    --data-urlencode "TLIST='2457686.500000000' '2457687.500000000' '2457688.500000000'" \
    --data-urlencode "TLIST_TYPE='JD'" --data-urlencode "TIME_TYPE='TT'" \
    --data-urlencode "QUANTITIES='1'" --data-urlencode "ANG_FORMAT='DEG'" \
    --data-urlencode "EXTRA_PREC='YES'" --data-urlencode "CSV_FORMAT='YES'" \
    --data-urlencode "CAL_FORMAT='JD'"

Horizons data (JD TT, astrometric right ascension and declination ICRF,
degrees)::

    2457686.500000000, , , 335.886762057, -11.970978760,
    2457687.500000000, , , 336.488994703, -11.735213729,
    2457688.500000000, , , 337.090240853, -11.498172547,

swetest::

    swetest -bj2457686.5 -n3 -s1 -p4 -hel -j2000 -icrs -ejplde441.eph -fTad -ep -head
    25.10.2016 335.88676206732 -11.97097875564
    26.10.2016 336.48899471360 -11.73521372451
    27.10.2016 337.09024086362 -11.49817254247

Difference: 0.04 mas.

Test 5: Ephemerides before 1962
-------------------------------

Mars on 25 to 27 October 1800, apparent positions of date (quantities 2 and
31), same swetest options as in test 3.

Horizons API request::

    curl -s -G https://ssd.jpl.nasa.gov/api/horizons.api \
    --data-urlencode "format=text" --data-urlencode "COMMAND='499'" \
    --data-urlencode "OBJ_DATA='NO'" --data-urlencode "MAKE_EPHEM='YES'" \
    --data-urlencode "EPHEM_TYPE='OBSERVER'" --data-urlencode "CENTER='500@399'" \
    --data-urlencode "TLIST='2378793.500000000' '2378794.500000000' '2378795.500000000'" \
    --data-urlencode "TLIST_TYPE='JD'" --data-urlencode "TIME_TYPE='TT'" \
    --data-urlencode "QUANTITIES='2,31'" --data-urlencode "ANG_FORMAT='DEG'" \
    --data-urlencode "EXTRA_PREC='YES'" --data-urlencode "CSV_FORMAT='YES'" \
    --data-urlencode "CAL_FORMAT='JD'"

Horizons data::

    2378793.500000000, , , 49.431228792, 17.235898346, 51.5928490, -0.9812184,
    2378794.500000000, , , 49.110893537, 17.207694844, 51.2900167, -0.9289468,
    2378795.500000000, , , 48.781398629, 17.177210435, 50.9781913, -0.8760407,

swetest::

    swetest -b25.10.1800 -n3 -p4 -jplhora -ejplde441.eph -fTadlb -ep -head
    25.10.1800 49.43122844439 17.23589830850 51.59284864293 -0.98121838600
    26.10.1800 49.11089318991 17.20769480662 51.29001633692 -0.92894677075
    27.10.1800 48.78139828215 17.17721039689 50.97819097186 -0.87604065358

Difference: 1.2 to 1.3 mas.

If comparing BCE dates, please note that the Swiss Ephemeris uses astronomical
year numbering whereas JPL Horizons uses historical year numbering. The latter
omits the year 0, so that the astronomical year 0 corresponds to the historical
year 1 BCE. For the Sun on 1 and 2 January 9901 BCE in Horizons, the year must
be entered as -9900 in swetest (not -9901). The API request below gives the
dates as Julian days, which avoids the problem.

Horizons API request (Sun, COMMAND='10')::

    curl -s -G https://ssd.jpl.nasa.gov/api/horizons.api \
    --data-urlencode "format=text" --data-urlencode "COMMAND='10'" \
    --data-urlencode "OBJ_DATA='NO'" --data-urlencode "MAKE_EPHEM='YES'" \
    --data-urlencode "EPHEM_TYPE='OBSERVER'" --data-urlencode "CENTER='500@399'" \
    --data-urlencode "TLIST='-1894917.500000000' '-1894916.500000000'" \
    --data-urlencode "TLIST_TYPE='JD'" --data-urlencode "TIME_TYPE='TT'" \
    --data-urlencode "QUANTITIES='2,31'" --data-urlencode "ANG_FORMAT='DEG'" \
    --data-urlencode "EXTRA_PREC='YES'" --data-urlencode "CSV_FORMAT='YES'" \
    --data-urlencode "CAL_FORMAT='JD'"

Horizons data (the ecliptic longitude and latitude are compared)::

    -1894917.50000000, , , 204.200229325, -10.421880725, 206.2243356, -0.0001315,
    -1894916.50000000, , , 205.111718256, -10.781008767, 207.1895614, -0.0001634,

swetest::

    swetest -b1.1.-9900 -n2 -p0 -jplhora -ejplde441.eph -fTlb -ep -head
    01.01.-9900j 206.22433468694 -0.00013115477
    02.01.-9900j 207.18956052972 -0.00016302139

Difference: 3.5 mas.

Test 6: Jupiter versus Jupiter barycentre
-----------------------------------------

Horizons target 599 (Jupiter) against swetest -p5.

Horizons API request::

    curl -s -G https://ssd.jpl.nasa.gov/api/horizons.api \
    --data-urlencode "format=text" --data-urlencode "COMMAND='599'" \
    --data-urlencode "OBJ_DATA='NO'" --data-urlencode "MAKE_EPHEM='YES'" \
    --data-urlencode "EPHEM_TYPE='OBSERVER'" --data-urlencode "CENTER='500@399'" \
    --data-urlencode "TLIST='2457686.500000000' '2457687.500000000' '2457688.500000000'" \
    --data-urlencode "TLIST_TYPE='JD'" --data-urlencode "TIME_TYPE='TT'" \
    --data-urlencode "QUANTITIES='2,31'" --data-urlencode "ANG_FORMAT='DEG'" \
    --data-urlencode "EXTRA_PREC='YES'" --data-urlencode "CSV_FORMAT='YES'" \
    --data-urlencode "CAL_FORMAT='JD'"

Horizons data::

    2457686.500000000, , , 189.396982812, -2.837945527, 189.7497495, 1.1132097,
    2457687.500000000, , , 189.588722565, -2.918265712, 189.9574451, 1.1144607,
    2457688.500000000, , , 189.779925492, -2.998256668, 190.1645062, 1.1157484,

swetest::

    swetest -bj2457686.5 -n3 -s1 -p5 -jplhora -ejplde441.eph -fTadlb -ep -head
    25.10.2016 189.39697790515 -2.83794289675 189.74974391541 1.11321021208
    26.10.2016 189.58871247754 -2.91826076160 189.95743389388 1.11446129186
    27.10.2016 189.77991623814 -2.99825251991 190.16449611428 1.11574866338

Here we find a difference that did not appear with Mars: 40 mas. This is
explained by the fact that the Swiss Ephemeris provides the position of the
barycentre of the system of Jupiter with its moons, whereas Horizons target 599
is the planet itself.

With Horizons target 5 (Jupiter barycentre), i.e. the same request with
COMMAND='5', the Horizons data are::

    2457686.500000000, , , 189.396977861, -2.837942941, 189.7497439, 1.1132101,
    2457687.500000000, , , 189.588712442, -2.918260811, 189.9574339, 1.1144612,
    2457688.500000000, , , 189.779916236, -2.998252586, 190.1644961, 1.1157486,

and the difference from the swetest output above is 0.24 to 0.41 mas.

A similar effect occurs with the other planets that have moons. With Mars, the
moons are so small that the effect does not appear in our comparison.

The JPL ephemeris DE441 does not provide the position of the centre of the disk
of a planet, but only the centre of gravity of the planet's satellite system.

Test 7: Jupiter's centre of body
--------------------------------

Since Swiss Ephemeris version 2.10 (Nov. 2020), the centre of Jupiter's body
can also be calculated. The Horizons request and data are those of target 599
in test 6.

swetest::

    swetest -bj2457686.5 -n3 -s1 -p5 -cob -jplhora -ejplde441.eph -fTadlb -ep -head
    25.10.2016 189.39698285700 -2.83794548367 189.74974948068 1.11320977361
    26.10.2016 189.58872260017 -2.91826566233 189.95744511760 1.11446074900
    27.10.2016 189.77992549427 -2.99825660142 190.16450621981 1.11574853197

The same output can also be generated with -pv -xv9599 instead of -p5 -cob.
Compared with Horizons target 599, the difference is 0.24 to 0.48 mas.

Important: All hitherto ephemerides and astrology softwares provide only the
barycentre of the Jupiter system, i.e. the centre of mass of Jupiter together
with all its moons, not the centre of Jupiter's body or the real planet.

Software developers who want to implement centres of body have to know that the
performance of this calculation is not as good as with the barycentres.
Moreover, the time range is limited by the files: for Jupiter
(sat/``sepm9599.se1``) from 27 Dec 1799 to 30 Dec 2199.

Test 8: Geocentric position of a planetary moon
-----------------------------------------------

This test requires the ephemeris files sepm* of the directory sat. Io (Horizons
target 501), geocentric, apparent positions of date (quantities 2 and 31).

Horizons API request::

    curl -s -G https://ssd.jpl.nasa.gov/api/horizons.api \
    --data-urlencode "format=text" --data-urlencode "COMMAND='501'" \
    --data-urlencode "OBJ_DATA='NO'" --data-urlencode "MAKE_EPHEM='YES'" \
    --data-urlencode "EPHEM_TYPE='OBSERVER'" --data-urlencode "CENTER='500@399'" \
    --data-urlencode "TLIST='2457686.500000000' '2457687.500000000' '2457688.500000000'" \
    --data-urlencode "TLIST_TYPE='JD'" --data-urlencode "TIME_TYPE='TT'" \
    --data-urlencode "QUANTITIES='2,31'" --data-urlencode "ANG_FORMAT='DEG'" \
    --data-urlencode "EXTRA_PREC='YES'" --data-urlencode "CSV_FORMAT='YES'" \
    --data-urlencode "CAL_FORMAT='JD'"

Horizons data::

    2457686.500000000, , , 189.392032664, -2.836723330, 189.7447214, 1.1123936,
    2457687.500000000, , , 189.584387619, -2.915157982, 189.9522428, 1.1156213,
    2457688.500000000, , , 189.792966290, -3.005217220, 190.1792182, 1.1144498,

swetest::

    swetest -bj2457686.5 -n3 -s1 -pv -xv9501 -jplhora -ejplde441.eph -fTadlb -ep -head
    25.10.2016 189.39203269123 -2.83672327795 189.74472142397 1.11239364475
    26.10.2016 189.58438765090 -2.91515793018 189.95224278109 1.11562138336
    27.10.2016 189.79296627975 -3.00521714807 190.17921813674 1.11444990991

(For the numbering of the planetary moons, we use Horizons' number + 9000, thus
for Io 9000+501.) Difference: 0.26 to 0.46 mas.

Test 9: Planetocentric position of a planetary moon
---------------------------------------------------

Io as seen from Jupiter (Horizons center 500@599, i.e. Jupiter, centre of
body), quantity 1 (astrometric, ICRF).

Horizons API request::

    curl -s -G https://ssd.jpl.nasa.gov/api/horizons.api \
    --data-urlencode "format=text" --data-urlencode "COMMAND='501'" \
    --data-urlencode "OBJ_DATA='NO'" --data-urlencode "MAKE_EPHEM='YES'" \
    --data-urlencode "EPHEM_TYPE='OBSERVER'" --data-urlencode "CENTER='500@599'" \
    --data-urlencode "TLIST='2457686.500000000' '2457687.500000000' '2457688.500000000'" \
    --data-urlencode "TLIST_TYPE='JD'" --data-urlencode "TIME_TYPE='TT'" \
    --data-urlencode "QUANTITIES='1'" --data-urlencode "ANG_FORMAT='DEG'" \
    --data-urlencode "EXTRA_PREC='YES'" --data-urlencode "CSV_FORMAT='YES'" \
    --data-urlencode "CAL_FORMAT='JD'"

Horizons data::

    2457686.500000000, , , 184.721291959, -3.156546561,
    2457687.500000000, , , 26.237872466, 12.675203108,
    2457688.500000000, , , 229.952562594, -20.550150774,

swetest::

    swetest -bj2457686.5 -n3 -s1 -pv -xv9501 -pc9599 -j2000 -icrs -noaberr -nodefl -ejplde441.eph -fTad -ep -head
    25.10.2016 184.72129510785 -3.15654801427
    26.10.2016 26.23787562381 12.67520432412
    27.10.2016 229.95256665102 -20.55015171381

For quantity 45 (apparent, ICRF), use the same request with QUANTITIES='45',
and swetest without -noaberr -nodefl. Horizons data::

    2457686.500000000, , , 184.723479483, -3.157483958,
    2457687.500000000, , , 26.235776236, 12.674457400,
    2457688.500000000, , , 229.954234375, -20.550493277,

swetest::

    swetest -bj2457686.5 -n3 -s1 -pv -xv9501 -pc9599 -j2000 -icrs -ejplde441.eph -fTad -ep -head
    25.10.2016 184.72348263173 -3.15748541093
    26.10.2016 26.23577939340 12.67445861606
    27.10.2016 229.95423843257 -20.55049421763

Difference: 14 mas in both cases. Depending on the selected moon, the accuracy
will usually be better than 1 arcsec, but not always. With some very
fast-moving moons, such as Phobos and Deimos, we cannot reach that.

Before a comparison is made, it should be made sure that Horizons has not
updated the ephemeris of the moon since our file was made. Horizons gives the
date of its ephemeris in the header of its output ("Revised"); the date of the
Swiss Ephemeris file is in its header. If the Horizons date is younger, then
our file may be outdated.

Please note that for quantity 2 (apparent right ascension and declination of
date) agreement between Horizons and swetest is not possible in planetocentric
mode, because Horizons uses the equator of the planet (e.g. Jupiter) whereas
swetest always uses the true equator of date of the Earth.

If you want to compare other quantities in planetocentric mode, read the
explanations at the end of the Horizons output to understand what exactly
Horizons does, and find out if swetest can do the same. In case it does not
work, you are welcome to ask for help in the Swiss Ephemeris mailing list.

Test 10: Topocentric position of a planet
-----------------------------------------

Venus as seen from Jerusalem (geographic longitude 35.233305 E, latitude
31.766694 N, altitude 0), 1 and 2 September 2015, 5h TT, apparent positions of
date (quantities 2 and 31).

Horizons API request (the observer is given with CENTER='coord@399',
``COORD_TYPE='GEODETIC'`` and ``SITE_COORD='longitude,latitude,altitude in
km'``)::

    curl -s -G https://ssd.jpl.nasa.gov/api/horizons.api \
    --data-urlencode "format=text" --data-urlencode "COMMAND='299'" \
    --data-urlencode "OBJ_DATA='NO'" --data-urlencode "MAKE_EPHEM='YES'" \
    --data-urlencode "EPHEM_TYPE='OBSERVER'" --data-urlencode "CENTER='coord@399'" \
    --data-urlencode "TLIST='2457266.708333333' '2457267.708333333'" \
    --data-urlencode "TLIST_TYPE='JD'" --data-urlencode "TIME_TYPE='TT'" \
    --data-urlencode "QUANTITIES='2,31'" --data-urlencode "ANG_FORMAT='DEG'" \
    --data-urlencode "EXTRA_PREC='YES'" --data-urlencode "CSV_FORMAT='YES'" \
    --data-urlencode "CAL_FORMAT='JD'" --data-urlencode "COORD_TYPE='GEODETIC'" \
    --data-urlencode "SITE_COORD='35.233305,31.766694,0'"

Horizons data (the flags * and m after the date: daylight, Moon above the
horizon)::

    2457266.708333333,*,m, 135.133735844, 9.053781649, 134.9240535, -7.6248476,
    2457267.708333333,*,m, 134.985403678, 9.211971677, 134.7370776, -7.5147578,

swetest::

    swetest -bj2457266.708333333 -n2 -s1 -p3 -jplhora -topo35.233305,31.766694,0 -ejplde441.eph -fTadlb -ep -head
    01.09.2015 5:00:00 TT 135.13373582304 9.05378189712 134.92405336790 -7.62484746438
    02.09.2015 5:00:00 TT 134.98540358858 9.21197191575 134.73707742116 -7.51475764890

Difference: 0.9 mas.

Topocentric positions depend on the rotation of the Earth, i.e. on Delta T, and
Horizons and the Swiss Ephemeris use slightly different values. For the Moon,
which is close to the Earth, this gives larger differences: up to 0.16" between
1900 and 2024, and growing for future dates (1.3" in 2049, 5" in 2099), because
for the future Horizons keeps its last value of Delta T while the Swiss
Ephemeris uses a prediction. See section
:ref:`Swiss Ephemeris and JPL Horizons System of NASA`.

..
