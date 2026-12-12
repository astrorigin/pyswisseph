=============================
Which asteroids are available
=============================

The four main asteroids Ceres, Pallas, Juno and Vesta, as well as 2060 Chiron
and 5145 Pholus, are contained in the files ``seas*.se1``. Like the planetary
files ``sepl*.se1``, each of them covers 600 years.

All other numbered asteroids have files of their own. Their names contain the
asteroid number:

================  =============================
``se00433.se1``   asteroid 433 (Eros), long file
``se00433s.se1``  asteroid 433, short file
``s123456.se1``   asteroid 123456, long file
``s123456s.se1``  asteroid 123456, short file
================  =============================

The files are stored in subdirectories by thousands: ``ast0/`` contains the
asteroids 1 to 999, ``ast123/`` the asteroids 123000 to 123999, and so on.

- Short files cover the years 1500 to 2100. Every numbered asteroid has a short
  file.

- Long files cover the years 3000 BCE to 3000 CE. They exist for the named
  asteroids, because these are the ones astrologers use most, and for some
  other bodies of special interest.

In November 2026, 895910 asteroids were numbered. There were 895906 short
files, one for every numbered asteroid except Ceres, Pallas, Juno and Vesta,
which are in the files ``seas*.se1``, and 25802 long files. Every few months
about 20000 asteroids receive new numbers; we then compute their files and add
them to the distribution.

A few objects without an official number have files with pseudo-numbers from
99999000 upwards, for example comets (1P/Halley as 99999044), interstellar
objects (1I/'Oumuamua as 99999045) and some distant bodies not yet numbered.
Two of these files describe only a short period of a very close approach to the
Earth, computed with a step of 10 minutes:

- 99999942: asteroid 99942 Apophis during the year 2029 (close approach to the
  Earth on 13 April 2029),

- 99999943: asteroid 367943 Duende during the year 2013 (close approach on 15
  February 2013).

All pseudo-numbered files are computed from data of JPL Horizons.

Availability of asteroid files
------------------------------

.. libswe-source: G028

.. note::

    The GitHub ``ephe/`` directory carries the shared ``seas*.se1`` files.
    Use the `asteroid archive <https://ephe.scryr.io/ephe/>`_ to download
    individual files for other numbered asteroids, and keep each ``astN/``
    subdirectory under your local ephemeris directory. The installation
    guide lists both sources and the Dropbox alternative. See
    :ref:`ephemeris-downloads`.

..
