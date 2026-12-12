====================================
Find the next solar eclipse globally
====================================

.. libswe-source: P046 SWE-003 SWE-020

This function requires the time parameter ``tjd_start`` in Universal Time and also
yields the return values ``times`` in UT. For conversions between ET and UT, use
the function :func:`swisseph.deltat`.

.. note::

    An implementation of this function with parameters in Ephemeris Time would
    have been possible. The question when the next solar eclipse will happen
    anywhere on Earth is independent of the rotational position of the Earth
    and therefore independent of Delta T. However, the function is often used
    in combination with other eclipse functions (see :doc:`example`), for which
    input and output in ET makes no sense, because they concern local
    circumstances of an eclipse and therefore are dependent on the rotational
    position of the Earth. For this reason, UT has been chosen for the time
    parameters of all eclipse functions.

.. autofunction:: swisseph.sol_eclipse_when_glob

The parameter ``eclipse_type`` specifies the eclipse type wanted. It can be a
combination of the following bits:

- ``SE_ECL_CENTRAL``
- ``SE_ECL_NONCENTRAL``
- ``SE_ECL_TOTAL``
- ``SE_ECL_ANNULAR``
- ``SE_ECL_PARTIAL``
- ``SE_ECL_ANNULAR_TOTAL`` (equals ``SE_ECL_HYBRID``)
- ``SE_ECL_ALLTYPES_SOLAR`` (or ``0`` for any type)

Recommended values for ``eclipse_type``:

- Search for any eclipse, no matter which: ``eclipse_type = 0``
- Search a total eclipse (nb: non-central total eclipses are very rare):
  ``eclipse_type = SE_ECL_TOTAL | SE_ECL_CENTRAL | SE_ECL_NONCENTRAL``
- Search an annular eclipse: ``eclipse_type = SE_ECL_ANNULAR | SE_ECL_CENTRAL |
  SE_ECL_NONCENTRAL``
- Search an annular-total (hybrid) eclipse: ``eclipse_type = SE_ECL_ANNULAR_TOTAL
  | SE_ECL_CENTRAL | SE_ECL_NONCENTRAL``
- Search a partial eclipse: ``eclipse_type = SE_ECL_PARTIAL``

..
