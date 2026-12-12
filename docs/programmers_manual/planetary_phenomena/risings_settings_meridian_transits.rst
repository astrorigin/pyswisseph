====================================
Risings, settings, meridian transits
====================================

.. libswe-source: P055 SWE-019 SWE-022 SWE-023 SWE-024 SWE-025 SWE-026

The function ``rise_trans()`` computes the times of rising, setting and
meridian transits for all planets, asteroids, the moon, and the fixed stars.
The function ``rise_trans_true_hor()`` does the same for a local horizon that
has an altitude != 0.

The function returns a rising time of an object:

- if at t0 the object is below the horizon and a rising takes place before
  the next culmination of the object;
- if at t0 the object is above the horizon and a rising takes place between
  the next lower and upper culminations of the object.

And it returns a setting time of an object,

- if at t0 the object is above the horizon and a setting takes place before
  the next lower culmination of the object;

- if at t0 the object is below the horizon and a setting takes place between
  the next upper and lower culminations.

.. note::

    "Culmination" does not mean meridian transit, especially not with the Sun,
    Moon, and planets. The culmination of a moving body with changing
    declination does not take place exactly on the meridian but shortly before
    or after the meridian transit. In polar regions, it even happens that the
    moon "rises" shortly after the culmination, on the west side of the
    meridian. I. e., the upper limb if its disk will become visible for a
    short time. The function ``rise_trans()`` should catch these cases.

.. autofunction:: swisseph.rise_trans

.. autofunction:: swisseph.rise_trans_true_hor

Use the ``event`` argument to select what to search for:

- ``SE_CALC_RISE`` and ``SE_CALC_SET`` find rising and setting.
- ``SE_CALC_MTRANSIT`` and ``SE_CALC_ITRANSIT`` find upper and lower
  meridian transits.

Select at most one of them: libswe does not define a combination, and the
event it computes then depends on its internal search method (SWE-024 in
``BUGS.txt``), so the Python functions raise ``ValueError``. Without any of
these bits, including ``event=0``, the rise is computed.

Combine rise and set selectors with modifier flags using ``|``.
For instance, ``SE_BIT_DISC_CENTER`` selects the center of the disc and
``SE_BIT_NO_REFRACTION`` turns off atmospheric refraction. The modifiers
apply only to rising and setting; combined with a meridian transit they
raise ``ValueError`` (SWE-023). Other bits are passed to libswe unchanged,
so that flags added by later versions keep working. The two functions list
the accepted flags and the units for pressure and temperature in their
parameter documentation.

For a rise or set, ``rise_trans()`` selects a search method according to
the body, latitude and event options. Both methods use the ephemeris
selected by ``flags``, but only the general method takes ``SEFLG_TRUEPOS``
and ``SEFLG_NONUT`` into account. To request the general method at the
standard horizon, call ``rise_trans_true_hor()`` with ``horizon=0.0``.
For example, with ``SEFLG_SWIEPH | SEFLG_TRUEPOS``, the two methods
differ by about 1.9 seconds for sunrise on 1 September 2025 at 10° E,
50° N and sea level (SWE-026 in ``BUGS.txt``).

Both functions return ``(code, time, star_name, message)``. Use ``time``
as the event's Julian day in UT only when ``code`` is ``0``. A code of
``-2`` means that libswe found no requested rise or set within about
one day after the start time. In that case ``time`` is ``0.0``.
A fatal calculation error raises
:class:`swisseph.SwissEphemerisError`.

.. note::

    The Swiss Ephemeris programmer's manual (section 8.12) attributes
    ``-2`` to circumpolarity. The code alone cannot establish the cause.
    For example, the Sun can rise and set without reaching the requested
    twilight depth. Polar night or a custom horizon outside the body's
    daily path can also produce ``-2``. See SWE-025 in ``BUGS.txt``.

    In libswe 2.10.04 the general method initially samples heights
    every two hours from two hours before the start to 26 hours after
    it. Only crossings strictly after the start qualify. These sampling
    times are specific to the general method.

Sunrise in astronomy and in Hindu astrology
===========================================

The astronomical sunrise is defined as the time when the upper limb of the
solar disk is seen appearing at the horizon. The astronomical sunset is
defined as the moment the upper limb of the solar disk disappears below the
horizon.

The function ``rise_trans()`` by default follows this definition of
astronomical sunrises and sunsets. Also, astronomical almanacs and newspapers
publish astronomical sunrises and sunset according to this definition.

Hindu astrology and Hindu calendars use a different definition of sunrise and
sunset. They consider the Sun as rising or setting, when the center of the
solar disk is exactly at the horizon. In addition, the Hindu method ignores
atmospheric refraction. Moreover, the geocentric rather than topocentric
position is used and the small ecliptic latitude of the Sun is ignored.

Combine ``SE_BIT_HINDU_RISING`` with ``SE_CALC_RISE`` or
``SE_CALC_SET``. The modifier selects the disc center, disables refraction
and uses the geocentric position with zero ecliptic latitude. It does not
use the observer set by ``set_topo()``, which the example therefore does
not call.

In order to calculate the sunrise of a given date and geographic location, one
can proceed as in the following program.

.. literalinclude:: sunrise.py
    :language: python

..
