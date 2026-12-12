============
Introduction
============

**Swiss Ephemeris** is a function package of astronomical calculations that
serves the needs of astrologers, archeoastronomers, and, depending on purpose,
also the needs of astronomers. It includes long-term ephemerides for the Sun,
the Moon, the planets, almost 900000 asteroids, historically relevant fixed
stars and some "hypothetical" objects.

The precision of the Swiss Ephemeris is at least as good as that of the
Astronomical Almanac, which follows current standards of ephemeris calculation.
Swiss Ephemeris will, as we hope, be able to keep abreast to the scientific
advances in ephemeris computation for the coming decades.

Before release 2.10.04 the basis was JPL Ephemeris DE431. Not all data below
were updated after the transition to DE441, as Swiss Ephemeris 2 will soon be
replaced by Swiss Ephemeris 3, with new documentation.

Licensing
=========

The Swiss Ephemeris is not a product for end users. It is a toolset for
programmers to build into their astrological software.

Swiss Ephemeris is made available by its authors under a dual licensing system.
The software developer, who uses any part of Swiss Ephemeris in his or her
software, must choose between one of the two license models, which are:

a) GNU Affero General Public License (AGPL)

b) Swiss Ephemeris Professional License.

The choice must be made before the software developer distributes software
containing parts of Swiss Ephemeris to others, and before any public service
using the developed software is activated.

If the developer chooses the AGPL software license, he or she must fulfill the
conditions of that license, which includes the obligation to place his or her
whole software project under the AGPL or a compatible license. See
https://www.gnu.org/licenses/agpl-3.0.html

If the developer chooses the Swiss Ephemeris Professional license, he or she
must follow the instructions as found in https://www.astro.com/swisseph/ and
purchase the Swiss Ephemeris Professional Edition from Astrodienst and sign the
corresponding license contract.

The Swiss Ephemeris Professional Edition can be purchased from Astrodienst for
commercial programming projects. The license is just a legal document, based
on a signed contract, which you email to order@astro.com. The software and data
are downloaded from the public GitHub repository.

**Professional license**: The price of a six-year license is Swiss Francs
(CHF) 700.

Status of this documentation
============================

This documentation is tailored to users of the Python extension to the Swiss
Ephemeris library (Pyswisseph).
The general chapters and appendices adapt the Swiss Ephemeris manual
(``libswe/doc/swisseph.md``) for Python. The programmer's manual follows
``libswe/doc/swephprg.md`` and uses the Python docstrings for function
contracts. Where the bundled library behaves differently from the
published description, the programmer's manual describes the observed
behaviour. The original manuals are available on the
`Swiss Ephemeris website`_.

Pyswisseph is not related to the company AstroDienst or astro.com website.

.. _Swiss Ephemeris website: https://www.astro.com/swisseph

..
