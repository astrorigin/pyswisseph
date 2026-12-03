========================
Asteroid ephemeris files
========================

The standard distribution of SwissEph includes the main asteroids Ceres,
Pallas, Juno, Vesta, as well as 2060 Chiron, and 5145 Pholus. To compute them,
one must have the main-asteroid ephemeris files in the ephemeris directory.

The names of these files are of the following form:

    ``seas_18.se1`` (main asteroids for 600 years from 1800 - 2400)

The file is about 0.24 MB. The current series covers roughly 8000 BCE
to 9000 CE. See :doc:`ceres_pallas_juno_vesta` for the precise coverage
of those four bodies.

All other asteroids are available in separate files. The names of additional
asteroid files look like:

    ``se00433.se1`` (the file of asteroid no. 433 (= Eros))

These files cover the period 3000 BCE - 3000 CE.

A short version for the years 1500 – 2100 CE has the file name with an ``s``
embedded, ``se00433s.se1``.

The numerical integration of the all numbered asteroids is an ongoing effort.
In December 1998, 8000 asteroids were numbered, and their orbits computed by
the developers of Swiss Ephemeris. In January 2001, the list of numbered
asteroids reached 20957, in January 2014 more than 380.000, and it is still
growing very fast. In November 2026 the upstream inventory recorded
895,910 numbered asteroids, 895,906 short files and 25,802 long files.
The four main asteroids Ceres, Pallas, Juno and Vesta use the shared
``seas*.se1`` files.

Any asteroid can be called either with the JPL, the Swiss, or the Moshier
ephemeris flag, and the results will be slightly different. The reason is that
the solar position (which is needed for geocentric positions) will be taken
from the ephemeris that has been specified.

Availability of asteroid files
------------------------------

The GitHub ``ephe/`` directory carries the shared ``seas*.se1`` files.
Use the `asteroid archive <https://ephe.scryr.io/ephe/>`_ to download
individual files for other numbered asteroids. The installation guide lists
both sources and the Dropbox alternative. See :ref:`ephemeris-downloads`.

The subdirectory name is ``astN``, where ``N`` is the asteroid number
divided by 1,000, rounded down. For example, files for asteroid 3768 are in
``ast3/``. Keep that subdirectory under your local ephemeris directory.
Short files, such as ``se03768s.se1``, end in ``s.se1``. Where available,
the long file, such as ``se03768.se1``, is in the same subdirectory.

..
