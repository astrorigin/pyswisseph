============================
Topocentric planet positions
============================

.. autofunction:: swisseph.set_topo

This function must be called before topocentric planet positions for a certain
birth place can be computed. It tells Swiss Ephemeris, what geographic position
is to be used. Geographic longitude and latitude must be in degrees, the
altitude above sea must be in meters. Polar motion is not applied: the
observer's place can be off by some meters (1 January 2025: 3 m in latitude,
7 m in longitude at 47 N), the topocentric Moon by a few mas. Neglecting the
altitude can result in an error of about 2 arc seconds with the Moon and at an
altitude 3000 m. After
calling ``set_topo()``, add ``SEFLG_TOPOCTR`` to ``flags`` and call ``calc()`` as
with an ordinary computation. E.g.:

.. code-block:: python

    swe.set_topo(lon, lat, alt)
    flags |= c.SEFLG_TOPOCTR
    retflags, xx, message = swe.calc(tjd, pl, flags)

.. libswe-source: P075 SWE-009 SWE-027

In libswe 2.10.04, ``close()`` clears the observer's location. Call
``set_topo()`` again before the next topocentric calculation.
See SWE-027 in ``BUGS.txt``.

**Functions that change the geographic position.** The following functions
call ``set_topo()`` themselves with the place given to them and do not
restore the previous one: ``sol_eclipse_when_loc()``, ``sol_eclipse_how()``,
``lun_occult_when_loc()``, ``lun_eclipse_when_loc()``, ``lun_eclipse_how()``
(if ``geopos`` is not ``None``), ``rise_trans()`` and
``rise_trans_true_hor()`` (except with ``SE_BIT_GEOCTR_NO_ECL_LAT``),
``gauquelin_sector()`` with methods 2 - 5, ``heliacal_ut()``,
``heliacal_pheno_ut()`` and ``vis_limit_mag()``. ``sol_eclipse_where()``,
``lun_occult_where()`` and ``sol_eclipse_when_glob()`` set the place where
the eclipse or occultation is greatest at the time they compute. After such
a call, topocentric positions refer to that place. If it is not your place,
call ``set_topo()`` again.

..
