E. How to compare the Swiss Ephemeris Lahiri Ayanamsha with *Indian Astronomical Ephemeris* (IAE)
=================================================================================================

.. libswe-source: G150

.. note::

    The tests below use ``swetest``, the test program of the Swiss Ephemeris
    C library, which Pyswisseph does not include.
    :doc:`comparison_with_jpl_horizons` explains where to find it and which
    Pyswisseph flags correspond to its options.

*Problems*

The ayanamsha values and explanations given in *Indian Astronomical Ephemeris*
are unfortunately confusing. Clarification is difficult to achieve because
older issues of IAE are difficult to get hold of, even for Indian members of
the Swiss Ephemeris mailing list. In May 2020, I (D.K.) contacted the
*Positional Astronomy Centre (PAC)* in Kolkata, the publisher of IAE, for
precise information. On 29 June, I received a reply from L.M. Jyoti of PAC. My
questions were not answered in detail, but Mr. Jyoti confirmed the correctness
of my findings and said they would be important for "further modification of
calculation of Indian Astronomical Ephemeris".

As to the precession model used, we know from IAE 1989, p. 525, that "Use of
the Newcomb's value for general precession has been discontinued in this
publication with effect from 1985". In what follows, a new precession formula
is given which is taken Lieske's publication for the IAU1976 system.

In IAE 2019, p. 445, the following information is given:

"The algorithms for precession were based on the IAU (1976) value for the rate
of general precession in ecliptic longitude. Nutation was given by the 1980 IAU
Theory of Nutation. However, IAU (1976) rate of precession had been
overestimated by approximately 3 milliarcseconds per year. Further observations
also revealed periodic errors of a few milliarcseconds in the 1980 IAU Theory
of Nutation."\ "As part of the 2000 IAU resolutions, the IAU 2000A
precession-nutation model was introduced, based on an updated value for the
rate of precession and a completely new nutation theory."

So, which of the two precession models is used in IAE2019? Model IAU 1976 or
IAU 2000A?

And there is more confusion:

In its original definition, "Lahiri" ayanamsha had the value 23°15'00" on the
21 March 1956, 0:00 Ephemeris Time. The definition was corrected by 0.658" in
Indian Astronomical Ephemeris 1989, page 556, footnote:

"According to new determination of the location of equinox this initial value
has been revised to 23°15'00.658" and used in computing the mean ayanamsha with
effect from 1985'."

Thus, the mean (!) value of ayanamsha on the said date should be 23°15'00.658".

Again, in IAE 2019, p. 385, it says that the ayanamsha on this date was
23°15'00" exactly!

So, which initial value is actually used? Could the former be mean and the
later true? This can be ruled out because nutation on that date was over 16".

More information is unfortunately not given or is hard to get hold of.

*How to reproduce true ayanamshas given in IAE*

IAE 2019, p. 427, gives a table of true ayanamsha values for the year 2019 and
part of 2020. The values are given with a precision of 0.1 arcsec. They can be
reproduced very precisely using the following assumptions:

- The initial value 23°15' 00.658" is true, not mean (!) ayanamsha.

- The precession model used is Lieske 1976 (IAU1976) and the nutation model is
  Wahr 1980.

The swetest command to be used is::

    swetest -b1.1.2019 -ut0 -pb -sid1 -sidbit8192 -fTL -s3 -n130 (SE 2.09 required!)

This program call works from SE 2.09 on. The parameter -sidbit8192 causes the
program to use this ayanamsha's original precession model, which is IAU1976.
Please understand that this is only a test option. If you use it for
horoscopes, the accuracy of the ephemeris will be reduced.

.. note::

    In Pyswisseph, ``-sid1 -sidbit8192`` corresponds to
    ``set_sid_mode(SE_SIDM_LAHIRI | SE_SIDBIT_PREC_ORIG)`` and ``-pb`` to
    :func:`swisseph.get_ayanamsa_ex_ut`. Its ayanamsha for 1 January 2019,
    0:00 UT, is then 24°7'5.9864, as in the table below.

.. image:: iae_2019_true_ayanamsha.png
    :alt: IAE 2019: true ayanamsha, January 2019

::

    swetest -b1.1.2019 -ut0 -pb -sid1 -sidbit8192 -fTL -s3 -n11 (SE 2.09 required!)
    01.01.2019 24° 7' 5.9864
    04.01.2019 24° 7' 6.5976
    07.01.2019 24° 7' 7.3284
    10.01.2019 24° 7' 7.8480
    13.01.2019 24° 7' 8.1073
    16.01.2019 24° 7' 8.3970
    19.01.2019 24° 7' 9.0676
    22.01.2019 24° 7' 9.8815
    25.01.2019 24° 7'10.2273
    28.01.2019 24° 7'10.4251
    31.01.2019 24° 7'10.9122

This looks like perfect agreement. Only some very few values, outside the above
list, differ by 0.1", which seems to be due to a systematic difference smaller
than 0.001" (apparently in precession, not nutation!) which can show up in a
different rounding.

However, the tabe in IAE 2020 gives greater differences. The rounded value
often differs by 0.1". Something seems to have been changed, whatever that may
be.

.. image:: iae_2020_true_ayanamsha.png
    :alt: IAE 2020: true ayanamsha, January 2020

::

    swetest -b1.1.2020 -ut0 -pb -sid1 -sidbit8192 -fTL -s3 -n11 (SE 2.09 required!)
    01.01.2020 24° 7'54.8411
    04.01.2020 24° 7'55.0918
    07.01.2020 24° 7'55.5135
    10.01.2020 24° 7'56.2988
    13.01.2020 24° 7'57.0629
    16.01.2020 24° 7'57.3750
    19.01.2020 24° 7'57.6643
    22.01.2020 24° 7'58.3258
    25.01.2020 24° 7'59.0403
    28.01.2020 24° 7'59.4289
    31.01.2020 24° 7'59.5804

This is very strange. Is it bad manual rounding?

The table in IAE 1989, p. 512, can be reproduced with high accuracy again,
except that it seems there are some typos. E.g., for 10 May 1989, we get the
value 23°42'37.4128, whereas IAE has 23°42'37.0, which must be a typo because
almost all other values are very accurate.

*How to reproduce mean ayanamshas given in IAE*

The mean ayanamshas given in IAE are more difficult to reproduce. This is
strange, since the only difference between the true and the mean ayanamsha
should be the nutation, as is also stated on the same page: "True Ayanamsa =
Mean Ayanamsa + Nutation in Longitude". Since we can reproduce true ayanamshas
so well, mean ayanamshas should not cause any problem. Unfortunately also, it
is not clear what is meant by epoch "1989.0". Is it 1 Jan. 0:00 TT or 12:00 TT
or is it the Besselian epoch?

Using precession IAU 1976 and interpreting "1989.0" as 0:00 TT of 1 Jan., our
results compare as follows with the mean ayanamshas in IAE 1989, p. 512 (Swiss
Ephemeris version 2.09 is required for all these calculations)::

    swetest -b1.1.1950 -nonut -fPZ -p -sid1 -sidbit8192 |grep ayanamsa
    TT:  2433282.500000000   ayanamsa =   23°09'31.2539 (Lahiri) (IAE 1989: 23°09'30.79") diff = 0.46"
    swetest -b1.1.1989 -nonut -fPZ -p -sid1 -sidbit8192 |grep ayanamsa
    TT:  2447527.500000000   ayanamsa =   23°42'12.3717 (Lahiri) (IAE 1989: 23°42'12.34") diff = 0.03"
    swetest -b1.1.1990 -nonut -fPZ -p -sid1 -sidbit8192 |grep ayanamsa
    TT:  2447892.500000000   ayanamsa =   23°43'02.6259 (Lahiri) (IAE 1989: 23°43'02.62") diff = 0.01"

The 1950 value has a considerably greater difference. This is explained by the
fact that exactly the same value is given in "Indian Ephemeris and Nautical
Almanac" (IENA) 1965, thus in a publication from a time before precession IAU
1976 existed. (IENA is the predecessor of IAE, which started in 1978.) It
therefore seems that this value was taken over from an older publication, not
calculated anew.

This obvious inconsistency of data is unfortunately not documented.

For IAE 2019, p. 429, we find the following differences in mean ayanamshas, if
the time assumed is 12:00 TT on 1 Jan.(!)::

    swetest -b1.1.2000 -t12 -p -sid1 -fTL -nonut -sidbit8192
    TT: 2451545.000000000 ayanamsa = 23°51'25.5324 (Lahiri) (IAE 2019: 23°51'25.53") diff = 0.00"
    swetest -b1.1.2019 -t12 -p -sid1 -fTL -nonut -sidbit8192
    TT: 2458485.000000000 ayanamsa = 24° 7'21.1353 (Lahiri) (IAE 2019: 24°07'21.20") diff = 0.06"
    swetest -b1.1.2020 -t12 -p -sid1 -fTL -nonut -sidbit8192
    TT: 2458850.000000000 ayanamsa = 24° 8'11.3962 (Lahiri) (IAE 2019: 24°08'11.46") diff = 0.06"

With no other precession model can we arrive at a better agreement with the
mean ayanamsha. Perhaps they used some simplified precession algorithm,
starting from an accurate value in 2000.

*How to reproduce mean ayanamshas in Indian Ephemeris and Nautical Almanac
(IENA)*

IENA is the predecessor of IAE by which it was replaced in 1978. Its ayanamsha
tables have exactly the same layout as IAE. Since ayanamsha was still based on
the original ICRC definition (exactly 23°15' on 21 March 1956, its values must
be compared with Swiss Ephemeris ayanamsha No. 46 (``SE_SIDM_LAHIRI_ICRC``).

The edition of 1973 explains the calculation of ayanamsha as follows:

.. image:: iena_1973_ayanamsha_explanation.png
    :alt: IENA 1973, p. 474: explanation of the ayanamsha

Unfortunately, we are not informed, that the value adopted in 1956 is true
ayanamsha, what nutation value was subtracted, and how they arrived ath the
given formulae.

On p. 445, it provides the following mean ayanamshas:

.. image:: iena_1973_mean_ayanamsha.jpeg
    :alt: IENA 1973, p. 445: mean ayanamsha formulae

Using the above formula and the Besselian epoch, we get::

    1950.0 tjd=2433282.42345905 23.1585533205 23°09'30.79195
    1973.0 tjd=2441682.99403101 23.4797232708 23°28'47.00377
    1974.0 tjd=2442048.23622979 23.4936879217 23°29'37.27652

This is pretty accurate. Now, the Swiss Ephemeris does not use the above
formula but a rigorous precession calculation using the Kinoshita (1975)
formulation of Newcomb precession. The mean ayanamshas for the same dates are:

(Swiss Ephemeris version 2.09 is required for all these calculations)

::

    swetest -pb -fTL -bj2433282.42345905 -nonut -sid46 -sidbit8192 -s3 -n1
    31.12.1949 22:09:47 TT 23° 9'30.72050620 (diff = 0.07")
    swetest -pb -fTL -bj2441682.99403101 -nonut -sid46 -sidbit8192 -s3 -n1
    31.12.1972 11:51:24 TT 23°28'46.93310 (diff = 0.07")
    swetest -pb -fTL -bj2442048.23622979 -nonut -sid46 -sidbit8192 -s3 -n1
    31.12.1973 17:40:10 TT 23°29'37.20587 (diff = 0.07")

The initital date for the above formula, i.e. 1900, Jan 0.5 ET = 31 Dec. 1899,
12 ET provides::

    swetest -pb -fTL -bj2415020.0 -nonut -sid1 -sidbit8192 -s3 -n1
    31.12.1899 12:00:00 TT 22°27'37.54705 (diff 0.1")

The reason for the constant difference of 0.07" from 1950 to 1973 could be that
we chose the wrong initial ayanamsha value. True ayanamsha on 21 March 1956 was
23°15'. For mean aynamasha, we have to subtract nutation. We chose to subtract
Woolard nutation, which was published 1953, however used by IENA/IAE only from
1960 on. Thus, a small correction of our initial value by 0.07" could help to
reproduce the mean ayanamshas. With true ayanamshas, as given in IENA, however,
an error of about 0.1 arcsec will remain, for unknown reasons.

Thus, there is currently no way to reproduce these values precisely using the
Swiss Ephemeris because we do not have accurate information about what
algorithms exactly were used. Another problem may be that the Swiss Ephemeris
does its calculations in full precision, whereas IENA used some simplified
algorithms.

*How to reproduce true ayanamsha values given in the Report of the Calendar
Reform Committee and in Rashtriya Panchang*

The *Report of the ICRC* gives the ayanamsha value 23°15' 0" for the 1st of
Caitra = 21 March 1956 (there are no page numbers).

.. image:: icrc_report_caitra_1956.jpeg
    :alt: Report of the ICRC: Caitra 1956, ayanamsha 23°15'0"
    :width: 100%

This can be reproduced as follows::

    swetest -b21.3.1956 -p -sid46 -sidbit8192
    date (dmy) 21.3.1956 greg. 0:00:00 TT version 2.08.00b
    UT: 2435553.499636440 delta t: 31.411589 sec
    TT: 2435553.500000000 ayanamsa = 23°15' 0.0000 (Lahiri ICRC)

For the 1st of Phalguna = 20 February 1959, it gives the ayanamsha value
23°17'16". Using swetest, this is reproduced as follows::

    swetest -b20.2.1959 -p -sid46 -sidbit8192
    date (dmy) 20.2.1959 greg. 0:00:00 TT version 2.08.00b
    UT: 2436619.499620988 delta t: 32.746598 sec
    TT: 2436619.500000000 ayanamsa = 23°17'15.9648 (Lahiri ICRC)

*Rashtriya Panchang* of *1961*, using the same ayanamsha, provides ayanamsha
23°18'47" on 1st of Caitra = 22 March 1961:

.. image:: rashtriya_panchang_1961.png
    :alt: Rashtriya Panchang 1961: ayanamsha 23°18'47" on 1 Caitra

Using sweetest, we get::

    swetest -b22.3.1961 -p -sid46 -sidbit8192
    date (dmy) 22.3.1961 greg. 0:00:00 TT version 2.08.00b
    UT: 2437380.499610181 delta t: 33.680306 sec
    TT: 2437380.500000000 ayanamsa = 23°18'47.3511 (Lahiri ICRC)

*Rashtriya Panchang* of 2019 has the following value for the 1st of Caitra or
22 March 2019:

.. note::

    The upstream documentation shows here the image of the Krishnamurti
    ayanamsha table (see :doc:`/ephemerides/sidereal/krishnamurti_ayanamshas`)
    instead of the page of the *Rashtriya Panchang* 2019; it is not
    reproduced.

::

    swetest -b22.3.2019 -p -sid1 -sidbit8192
    date (dmy) 22.3.2019 greg. 0:00:00 TT version 2.08.00b
    UT: 2458564.499198334 delta t: 69.263905 sec
    TT: 2458564.500000000 ayanamsa = 24° 7'16.2053 (Lahiri)

In a nutshell: Publications of IENA and IAE provide confusing and incomplete
explanations for their calculation of ayanamsha. Due to the lack of reliable
information, possibly also due to manual rounding errors and typos, it is
difficult to accurately reproduce all data of IAE. Nevertheless, there is
agreement to a second of arc or better.

It seems that precession IAU 1976 and nutation 1980 (Wahr) have been used since
1985 for true ayanamshas, and the Swiss Ephemeris can reproduce them accurately
using ayanamsha No. 1 (``SE_SIDM_LAHIRI``), with some exceptions which are
difficult to explain (IAE 2020). In editions of IAE/IENA before 1985, Newcomb
precession and Woolard nutation was used, and their true ayanamshas can be
reproduced with an accuracy of 0.1" using ayanamsha No. 46
(``SE_SIDM_LAHIRI_ICRC``). The reason for the remaining small error is unknown.

**Important:** In your software, *you should* **not** *use the option
-sidbit8192 or the* ``SE_SIDBIT``... that corresponds to it. It really only
serves the purpose to test IAE values of ayanamsha, i.e. whether they are
theoretically consistent with the Swiss Ephemeris. *Nor should you aim at exact
agreement of Swiss Ephemeris ayanamsha values with IAE values* (up to 2020 at
least), because the latter are based on outdated precession and nutation
models. Also note that the option has practically no effect for planetary
positions. E.g. let us calculate the position of the Sun for 3000 BCE with and
without the option::

    swetest -b21.3.-3000 -ut0 -p0 -sid1 -fTPL -s3 -n1 -nonut -sidbit8192
    date (dmy) 21.3.-3000 jul. 0:00:00 UT version 2.09.01
    UT: 625387.500000000 delta t: 75045.869961 sec
    TT: 625388.368586458 ayanamsa = 314°45'13.0909 (Lahiri)
    Epsilon (m) 24° 1'34.0132
    21.03.-3000 Sun 21°24' 5.8667
    swetest -b21.3.-3000 -ut0 -p0 -sid1 -fTPL -s3 -n1 -nonut
    date (dmy) 21.3.-3000 jul. 0:00:00 UT version 2.09.01
    UT: 625387.500000000 delta t: 75045.869961 sec
    TT: 625388.368586458 ayanamsa = 314°44'30.0027 (Lahiri)
    Epsilon (m) 24° 1'16.5231
    21.03.-3000 Sun 21°24' 5.9904

As can be seen, the position of the Sun is practically identical in both
calculations, only the value of ayanamsha differs considerably. The reason is
that the one calculation gives the ayanamsha relative to a tropical ephemeris
which is based on the precession model IAU 1976 whereas the other provides a
value relative to a tropical ephemeris which is based on the more modern
precession model Vondrák 2011. Of course, the latter is desirable, not the
former. For an in-depth understanding of this phenomenon, please study chapter
:doc:`/ephemerides/sidereal/ayanamshas_with_different_precession_rates`.

..
