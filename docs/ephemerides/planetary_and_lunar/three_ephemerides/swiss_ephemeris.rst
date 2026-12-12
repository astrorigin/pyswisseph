The Swiss Ephemeris
===================

The core part of the Swiss Ephemeris is a compression of the JPL Ephemeris
DE441, which covers roughly the time range 13000 BCE to 17000 CE. Using a
sophisticated mechanism, we succeeded in reducing JPL's 2.8 GB storage to about
125 MB. The compressed version agrees with the JPL Ephemeris to 0.3 to 1.2
milliarcseconds (0.0003" to 0.0012") for the Sun and the planets and to 1.7
milliarcseconds for the Moon, as the largest deviation over the whole time
range; the average deviation is between 0.02 and 0.21 milliarcseconds (see
"Precision of the compressed ephemeris" below). Since the inherent uncertainty
of the JPL ephemeris for most of its time range is a lot greater, the Swiss
Ephemeris should be completely satisfying even for computations demanding very
high accuracy.

History of the Swiss Ephemeris files:

- Since April 2026 the files are based on JPL Ephemeris DE441. The planetary
  files of 21 November 2026 store Mercury, Venus, the Earth-Moon barycentre,
  Mars, Jupiter and Saturn with a finer resolution than before. With the older
  files, the statement "agrees to 1 milliarcsecond" was true only for the
  average deviation; the largest deviations reached 11 milliarcseconds (Venus
  near inferior conjunction).

- From 2014 (version 2.00) to April 2026 the files were based on JPL Ephemeris
  DE431.

- Before 2014, the Swiss Ephemeris was based on JPL Ephemeris DE406. Its 200 MB
  were compressed to 18 MB. The time range of the DE406 was 3000 BCE to 3000 CE
  or 6000 years. We had extended this time range to 10800 years, from 2 Jan
  5401 BCE to 31 Dec 5399 CE. The details of this extension are described below
  in :doc:`../extension_of_de406_based_ephemerides`.

To make sure that you work with current data, please check the date of the
ephemeris files. The planetary files ``sepl*.se1`` should be of 21 November
2026 or later.

Important: replace all your files ``sepl*.se1`` together. Do not keep old and
new planetary files in the same ephemeris path. With a mix of old and new
files, versions of the Swiss Ephemeris before 2.10.04 can compute wrong
positions of Jupiter and Saturn near the boundary between two files (errors of
degrees), because the new files store these planets in a different format. With
a complete set of old or of new files, there is no such problem. The same
applies to the main asteroid files ``seas*.se1``, which were also renewed in
November 2026.

Each Swiss Ephemeris file covers a period of 600 years; there are 51 planetary
files and 51 Moon files for the whole time range of almost 30000 years, and 29
main-asteroid files for the time range of 17000 years (8000 BCE to 9000 CE).

The file names are as follows:

================  ================  ==================  ========================================================
Planetary file    Moon file         Main asteroid file  Time range
================  ================  ==================  ========================================================
``seplm132.se1``  ``semom132.se1``                      10 Aug 13000 BCE - 12602 BCE
``seplm126.se1``  ``semom126.se1``                      12601 BCE - 12002 BCE
``seplm120.se1``  ``semom120.se1``                      12001 BCE - 11402 BCE
``seplm114.se1``  ``semom114.se1``                      11401 BCE - 10802 BCE
``seplm108.se1``  ``semom108.se1``                      10801 BCE - 10202 BCE
``seplm102.se1``  ``semom102.se1``                      10201 BCE - 9602 BCE
``seplm96.se1``   ``semom96.se1``                       9601 BCE - 9002 BCE
``seplm90.se1``   ``semom90.se1``                       9001 BCE - 8402 BCE
``seplm84.se1``   ``semom84.se1``   ``seasm84.se1``     8401 BCE - 7802 BCE (main asteroids from 7 Mar 8000 BCE)
``seplm78.se1``   ``semom78.se1``   ``seasm78.se1``     7801 BCE - 7202 BCE
``seplm72.se1``   ``semom72.se1``   ``seasm72.se1``     7201 BCE - 6602 BCE
``seplm66.se1``   ``semom66.se1``   ``seasm66.se1``     6601 BCE - 6002 BCE
``seplm60.se1``   ``semom60.se1``   ``seasm60.se1``     6001 BCE - 5402 BCE
``seplm54.se1``   ``semom54.se1``   ``seasm54.se1``     5401 BCE - 4802 BCE
``seplm48.se1``   ``semom48.se1``   ``seasm48.se1``     4801 BCE - 4202 BCE
``seplm42.se1``   ``semom42.se1``   ``seasm42.se1``     4201 BCE - 3602 BCE
``seplm36.se1``   ``semom36.se1``   ``seasm36.se1``     3601 BCE - 3002 BCE
``seplm30.se1``   ``semom30.se1``   ``seasm30.se1``     3001 BCE - 2402 BCE
``seplm24.se1``   ``semom24.se1``   ``seasm24.se1``     2401 BCE - 1802 BCE
``seplm18.se1``   ``semom18.se1``   ``seasm18.se1``     1801 BCE - 1202 BCE
``seplm12.se1``   ``semom12.se1``   ``seasm12.se1``     1201 BCE - 602 BCE
``seplm06.se1``   ``semom06.se1``   ``seasm06.se1``     601 BCE - 2 BCE
``sepl_00.se1``   ``semo_00.se1``   ``seas_00.se1``     1 BCE - 599 CE
``sepl_06.se1``   ``semo_06.se1``   ``seas_06.se1``     600 CE - 1199 CE
``sepl_12.se1``   ``semo_12.se1``   ``seas_12.se1``     1200 CE - 1799 CE
``sepl_18.se1``   ``semo_18.se1``   ``seas_18.se1``     1800 CE - 2399 CE
``sepl_24.se1``   ``semo_24.se1``   ``seas_24.se1``     2400 CE - 2999 CE
``sepl_30.se1``   ``semo_30.se1``   ``seas_30.se1``     3000 CE - 3599 CE
``sepl_36.se1``   ``semo_36.se1``   ``seas_36.se1``     3600 CE - 4199 CE
``sepl_42.se1``   ``semo_42.se1``   ``seas_42.se1``     4200 CE - 4799 CE
``sepl_48.se1``   ``semo_48.se1``   ``seas_48.se1``     4800 CE - 5399 CE
``sepl_54.se1``   ``semo_54.se1``   ``seas_54.se1``     5400 CE - 5999 CE
``sepl_60.se1``   ``semo_60.se1``   ``seas_60.se1``     6000 CE - 6599 CE
``sepl_66.se1``   ``semo_66.se1``   ``seas_66.se1``     6600 CE - 7199 CE
``sepl_72.se1``   ``semo_72.se1``   ``seas_72.se1``     7200 CE - 7799 CE
``sepl_78.se1``   ``semo_78.se1``   ``seas_78.se1``     7800 CE - 8399 CE
``sepl_84.se1``   ``semo_84.se1``   ``seas_84.se1``     8400 CE - 8999 CE (main asteroids until 8 Aug 8999 CE)
``sepl_90.se1``   ``semo_90.se1``                       9000 CE - 9599 CE
``sepl_96.se1``   ``semo_96.se1``                       9600 CE - 10199 CE
``sepl_102.se1``  ``semo_102.se1``                      10200 CE - 10799 CE
``sepl_108.se1``  ``semo_108.se1``                      10800 CE - 11399 CE
``sepl_114.se1``  ``semo_114.se1``                      11400 CE - 11999 CE
``sepl_120.se1``  ``semo_120.se1``                      12000 CE - 12599 CE
``sepl_126.se1``  ``semo_126.se1``                      12600 CE - 13199 CE
``sepl_132.se1``  ``semo_132.se1``                      13200 CE - 13799 CE
``sepl_138.se1``  ``semo_138.se1``                      13800 CE - 14399 CE
``sepl_144.se1``  ``semo_144.se1``                      14400 CE - 14999 CE
``sepl_150.se1``  ``semo_150.se1``                      15000 CE - 15599 CE
``sepl_156.se1``  ``semo_156.se1``                      15600 CE - 16199 CE
``sepl_162.se1``  ``semo_162.se1``                      16200 CE - 16799 CE
``sepl_168.se1``  ``semo_168.se1``                      16800 CE - 16 Feb 16997 CE
================  ================  ==================  ========================================================

All Swiss Ephemeris files have the file suffix ``.se1``. A planetary file is
about 0.9 MB (sepl_18.se1: 865 kB), a lunar file 1.3 MB, a main-asteroid file
0.24 MB. All 51 planetary files together have 47.5 MB, the 51 Moon files 70.2
MB, the 29 main-asteroid files 6.9 MB. Swiss Ephemeris files are available for
download from the directory ephe of the Swiss Ephemeris repository on GitHub:
https://github.com/aloistr/swisseph/tree/master/ephe. See also
:ref:`ephemeris-downloads`.

The time range of the Swiss Ephemeris
+++++++++++++++++++++++++++++++++++++

Versions since 2.00, which are based on JPL Ephemeris DE431 and now DE441, work
for the following time range:

=========== =============================== =============
Start date  10 Aug 13000 BCE (-12999) Jul.  JD -3026605.5
End date    16 Feb 16997 CE Greg.           JD 7929133.5
=========== =============================== =============

Please note that versions prior to 2.00 are not able to correctly handle the
JPL ephemeris DE431.

The compressed files of 2026 can be used with older versions of the Swiss
Ephemeris: we tested them with 35 builds of releases from 1.30 to 2.10.03,
which all read the files and gave the expected results.

A note on year numbering
++++++++++++++++++++++++

There are two numbering systems for years before the year 1 CE. The historical
numbering system (indicated with BCE) has no year zero. Year 1 BCE is followed
directly by year 1 CE.

The astronomical year numbering system does have a year zero; years before the
common era are indicated by negative year numbers. The sequence is year -1,
year 0, year 1 CE.

- the historical year 1 BCE corresponds to astronomical year 0,
- the historical year 2 BCE corresponds to astronomical year -1, etc.

In this and other documents related to the Swiss Ephemeris we use both systems
of year numbering. When we write a negative year number, it is astronomical
style; when we write BCE, it is historical style.

..
