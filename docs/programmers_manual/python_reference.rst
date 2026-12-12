Python modules and constants
============================

.. automodule:: swisseph

.. automodule:: swisseph.capi

CAPI keeps the native function names and positional calling conventions.
For calls that can run safely, it preserves native results, return codes
and diagnostic strings, including behavior affected by known libswe defects.
The CAPI safety checks also apply to the Python and legacy interfaces.
See ``BUGS.txt`` in the source tree for affected versions and mitigations.

.. py:module:: swisseph.legacy

The compatibility interface retains the calling conventions of the original
wrapper. See :doc:`migration` for examples of adapting code to the current
Python interface.

Version information
-------------------

``swisseph.__version__`` is the wrapper date as a ``YYYYMMDD`` integer.
``swisseph.version()`` and ``swisseph.capi.swe_version()`` return the bundled
Swiss Ephemeris version as a string. The ``pyswisseph`` distribution version
uses its own release number.

Input validation
----------------

Integer arguments accept objects that implement the integer index protocol,
including ``IntEnum`` and ``IntFlag`` values. Real arguments accept the numeric
float or index protocol. Numeric strings and byte buffers do not stand in
for numbers. Booleans are accepted as numbers, but options documented as
booleans, such as ``backwards`` and ``one_try``, require ``bool``.

Use ordered sequences for coordinates and other positional arrays. A
sequence argument must contain at least the documented number of items.
Only those leading items are used; trailing items are ignored, so a result
of another function can be passed without slicing. Any iterable is
accepted except a mapping, a set (including set-like views such as
``dict.keys()``), ``str``, ``bytes`` and ``bytearray``. Its items are taken
in iteration order, and iteration stops after the items needed, so a
generator is not advanced further. ``TypeError`` is raised for a shorter
argument, for the rejected types above, and for an object that is not
iterable or whose ``__iter__()`` raises ``TypeError``. Other exceptions
raised by the argument while it is iterated propagate unchanged. Each
function documents the expected length and units; docstrings call these
arguments sequences, and an incompatible type means one of the cases
above. Geographic longitude is
east-positive and remains unnormalized by the Python layer. Latitude is
north-positive. Altitude limits depend on the calculation.

The other interfaces ignore trailing items too but read arguments
differently. :mod:`swisseph.capi` accepts an object for which
``PySequence_Check()`` is true: a type with item access (for a Python
class, any ``__getitem__``) that is not a ``dict`` or a subclass of it.
Generators, sets, dictionary views and ``types.MappingProxyType`` are
rejected. No other type check is made; each needed item must be a number.
So ``str`` fails on its first item, ``bytes`` and ``bytearray`` give their
byte values, and ``collections.UserDict`` gives its keys. The CAPI asks
the object's iterator for the leading items only, holds references to
them, then converts them. Changes to the container during the conversion
therefore do not change which objects are converted, but each object is
converted in its state at that moment. :mod:`swisseph.legacy` keeps the
historical behavior: it reads the length, then the leading items by
index, and accepts only ``int`` and ``float`` items.

Expect ``TypeError`` for incompatible input types, ``ValueError`` for values
outside a supported domain, and ``OverflowError`` when a number cannot be
represented by the conversion. The native boundary also rejects arguments
that would make a call unsafe. Calculation failures from libswe retain
their diagnostics in :class:`swisseph.SwissEphemerisError` where documented.
The first error reported for a call with several invalid inputs may vary.

Type annotations
~~~~~~~~~~~~~~~~

The annotations of the Python layer describe these rules for static type
checkers. A real argument is annotated :data:`swisseph.types.FloatLike`
(``SupportsFloat | SupportsIndex``), an integer argument
``typing.SupportsIndex``, and a body that may name a fixed star
``SupportsIndex | str``. A coordinate or other positional array is
``Iterable[FloatLike]``. Paths accept ``str``, ``bytes`` and
``os.PathLike``. Results are annotated with their concrete types: ``float``,
``int``, ``str`` and the named tuples below, where
:data:`swisseph.types.PositionCoordinates` gathers the position classes
selected by the flags.

Some rules cannot be expressed statically, and are only checked when the
function runs: the minimum number of items, the rejection of mappings,
sets and set-like views (which are iterable), finiteness and other value
ranges, and the options that require ``bool``. Booleans are integers for
type checkers too, so they satisfy ``SupportsIndex`` and ``FloatLike`` as
they do at runtime. :mod:`swisseph.capi` keeps its own annotations, which
describe its native conversions, and :mod:`swisseph.legacy` is not
annotated.

Native validation limits
~~~~~~~~~~~~~~~~~~~~~~~~

The bundled libswe's heliacal search uses an event and body to index a
conjunction table for the visibility-limit method. The wrapper rejects
out-of-range event numbers and numbered asteroid searches that would use
that table. An upstream fix could check the event, bounds-check the table
index, and compute asteroid conjunctions without the planet table.

Parts of libswe convert Julian days or derived dates to C integers.
The wrappers guard the affected date inputs before calling those paths.
An upstream fix could validate dates and intermediate conversions before
using integer calendar fields or starting a rise and set search.

Fixed-star lookups also accept catalogue numbers as strings. The wrapper
rejects a number that would overflow libswe's integer conversion. Upstream,
the lookup could use a checked conversion and report the out-of-range
number through its normal error result.

Libswe 2.10.04 can broaden an explicit centrality filter during a global
occultation search (SWE-005). Check the ``return_flags`` of
:func:`swisseph.lun_occult_when_glob` before using the event. For example,
a total occultation can be central even when the caller requested a
noncentral total occultation. The Python API warns about this mismatch
and preserves the native result. CAPI and legacy pass it through silently.

.. _native-settings-and-threads:

Native settings and threads
---------------------------

libswe keeps its settings (ephemeris path, topocentric observer, sidereal
mode, tidal acceleration, delta T) and its open files and caches as native
state. Where that state lives depends on the libswe version and the
platform:

* With the bundled Swiss Ephemeris 2.10.04, it is per thread on Linux
  and macOS, and shared by the whole process on Windows (MSVC builds).
* Swiss Ephemeris 3 keeps it per thread on all supported platforms.

Builds with MinGW or with libswe's ``TLSOFF`` option are not supported.

Native calls currently hold the GIL, so two calls never run inside libswe
at the same time. That does not make a sequence of calls consistent.
Where the state is shared, another thread can change a setting between
``set_sid_mode()`` and the calculation that relies on it. Where it is per
thread, a setting made in one thread does not apply in another. Make the
settings in each thread that calculates, do not change shared settings from
several threads, and call ``swe_close()`` from each thread that used
libswe. Neither per-thread state nor the GIL is a thread-safety guarantee
for concurrent use, and free-threaded Python builds are not supported.

Result types
------------

Structured Python results are named tuples. You can read values by field
name or use ordinary tuple indexing and unpacking. Each result documents the
meaning and order of its fields, including units, unavailable values and
any interpretation that depends on the arguments or native return flags.

Read the status or flags before using the remaining fields. A negative
house status can accompany Porphyry fallback values. A status of -2 from a
rise, heliacal or visibility calculation has a function-specific meaning.
An occultation search in one-try mode can return zero flags with a retry
date and partial circumstances. Zero flags from a location routine can
accompany geometry, including the native obscuration placeholder of 1.0
(SWE-016).

Sentinels depend on the result. Heliacal estimates can contain
``TJD_INVALID``, unavailable Saros information can be -99999999, and
unavailable contacts can be zero. Check the type and function descriptions
before treating those values as measurements. A returned flag mask
describes the native return contract for that function. For example,
planetary phenomena report a filtered mask, and some coordinate
calculations retain requested bits after internal normalization.

.. automodule:: swisseph.types

Two type aliases are public and can be reused in annotations:

.. autodata:: swisseph.types.FloatLike
   :annotation:

.. autodata:: swisseph.types.PositionCoordinates
   :annotation:

.. autoclass:: swisseph.types.ArcusVisionisResult

:func:`swisseph.topo_arcus_visionis` returns the angle, native status,
post-call observing conditions and diagnostic.

.. autoclass:: swisseph.types.AstroModelsResult

:func:`swisseph.get_astro_models` returns the post-call selection and
description; the selection is None for a read-only query.

.. autoclass:: swisseph.types.AtmosphericConditions

Pass this type or an ordinary sequence as the ``atmosphere`` argument to
the heliacal and visibility functions. Their results contain the native
post-call values.

.. autoclass:: swisseph.types.AyanamsaResult

:func:`swisseph.get_ayanamsa_ex` and :func:`swisseph.get_ayanamsa_ex_ut`
return the ephemeris flag, ayanamsha angle and original diagnostic.

.. autoclass:: swisseph.types.CalculationResult

:func:`swisseph.calc`, :func:`swisseph.calc_ut` and
:func:`swisseph.calc_pctr` return the flags, coordinates and diagnostic.
The ordinary six-component vectors expose named fields and preserve CAPI
slot order. Safe obliquity and nutation calls expose four angles. Some
combinations described in the function reference retain an unlabeled
six-tuple because libswe can return stale values or mixed units.
Consult the flags to interpret the coordinates, and the diagnostic for
possible fallback, particularly for ``calc_pctr``. That function rejects
requests combining ``SEFLG_XYZ`` and ``SEFLG_RADIANS``.

.. autoclass:: swisseph.types.CalendarDateTime

:func:`swisseph.revjul` returns this named tuple. Its decimal hour uses the
time scale of the input Julian day.

.. autoclass:: swisseph.types.CartesianCoordinates

.. autoclass:: swisseph.types.CivilDateTime

:func:`swisseph.jdet_to_utc`, :func:`swisseph.jdut1_to_utc` and
:func:`swisseph.utc_time_zone` return this named tuple. The calling
function determines the calendar and time scale.

.. autoclass:: swisseph.types.CoordinateTransformResult

.. autoclass:: swisseph.types.CoordinateTransformWithSpeedsResult

:func:`swisseph.cotrans` and :func:`swisseph.cotrans_sp` return neutral
polar-coordinate names. In an equatorial frame, longitude and latitude
mean right ascension and declination; right ascension is in degrees.
Angular speeds use the caller's time unit.

.. autoclass:: swisseph.types.DateConversionResult

:func:`swisseph.date_conversion` returns this named tuple. Its Julian day
remains available if the supplied date is invalid.

.. autoclass:: swisseph.types.DeltaTResult

:func:`swisseph.deltat_ex` returns this result. Use either named fields
or the two-item tuple interface.

.. code-block:: python

   import swisseph as swe
   from swisseph.constants import SEFLG_MOSEPH

   jd_ut = 2451545.0
   result = swe.deltat_ex(jd_ut, SEFLG_MOSEPH)
   jd_tt = jd_ut + result.duration_days
   days, message = result

.. autoclass:: swisseph.types.EclipticAngles

.. autoclass:: swisseph.types.EquatorialAngles

:func:`swisseph.azalt_rev` returns the type selected by its coordinate flag.
Both types are two-item tuples and express angles in degrees:

.. code-block:: python

   import swisseph as swe
   from swisseph import constants as c

   site = (8.55, 47.37, 400)
   ecliptic = swe.azalt_rev(2451545, c.SE_HOR2ECL, site, 30, 20)
   equatorial = swe.azalt_rev(2451545, c.SE_HOR2EQU, site, 30, 20)
   longitude, latitude = ecliptic
   right_ascension = equatorial.right_ascension  # Degrees, not hours

.. autoclass:: swisseph.types.EphemerisFileData

:func:`swisseph.get_current_file_data` returns file-slot metadata as a
named tuple, including the path, coverage dates and JPL DE number.

.. autoclass:: swisseph.types.EquatorialCoordinates

.. autoclass:: swisseph.types.FixedStarMagnitudeResult

:func:`swisseph.fixstar_mag` and :func:`swisseph.fixstar2_mag` return the
catalogue magnitude, resolved star name, native status and diagnostic.

.. autoclass:: swisseph.types.FixedStarResult

The four fixed-star position functions return coordinates, the resolved
star name, returned flags and a diagnostic. Consult the calling function
for how its returned flags relate to the calculation.

.. autoclass:: swisseph.types.GauquelinSectorResult

:func:`swisseph.gauquelin_sector` returns a clockwise one-based fractional
sector position. It is not a cusp-array index: Pythonic ``cusps[0]`` and
CAPI ``cusps[1]`` hold the sector 1 cusp.

.. autoclass:: swisseph.types.GlobalOccultationResult

:func:`swisseph.lun_occult_when_glob` returns event flags, the complete
time array, any resolved star name and the original diagnostic. In
one-try mode, zero flags can still provide a time for the next search.

.. autoclass:: swisseph.types.HeliacalAngleResult

:func:`swisseph.heliacal_angle` returns visibility angles, native status,
post-call observing conditions and the diagnostic.

.. autoclass:: swisseph.types.HeliacalAngles

.. autoclass:: swisseph.types.HeliacalPhenomena

.. autoclass:: swisseph.types.HeliacalPhenomenaResult

:func:`swisseph.heliacal_pheno_ut` returns visibility details at a given
time, post-call observing conditions, native status and diagnostic.

.. autoclass:: swisseph.types.HeliacalSearchResult

:func:`swisseph.heliacal_ut` returns the search status, named dates,
post-call observing conditions and diagnostic. Status -2 denotes an
unsuccessful limited search and remains a normal result.

.. autoclass:: swisseph.types.HeliacalVisibilityTimes

.. autoclass:: swisseph.types.HeliocentricCrossingResult

:func:`swisseph.helio_cross` and :func:`swisseph.helio_cross_ut` return
the native status, crossing time and diagnostic. The calling function
determines the time scale.

.. autoclass:: swisseph.types.HorizontalCoordinates

:func:`swisseph.azalt` returns azimuth, true altitude and apparent
altitude as named values in degrees.

.. autoclass:: swisseph.types.HouseAngles

.. autoclass:: swisseph.types.HouseAngleSpeeds

.. autoclass:: swisseph.types.HousePositionResult

:func:`swisseph.house_pos` returns the fractional house or sector position
and the native diagnostic. A zero Koch position can indicate that libswe
could not perform the calculation.

.. autoclass:: swisseph.types.HousesResult

:func:`swisseph.houses`, :func:`swisseph.houses_armc` and
:func:`swisseph.houses_ex` return this result. The Pythonic interface starts
the cusps at index 0, while CAPI preserves the traditional C indexing with
an unused index 0:

.. code-block:: python

   import swisseph as swe
   from swisseph import capi

   jd, latitude, longitude = 2451545.0, 47.37, 8.55
   result = swe.houses(jd, latitude, longitude)
   code, cusps, ascmc = capi.swe_houses(jd, latitude, longitude, ord("P"))
   assert result.cusps[0] == cusps[1]  # House 1
   ascendant = result.ascmc.ascendant

The relationship between house 1 and the ascendant depends on the house
system. On a polar Gauquelin fallback, the negative status accompanies
12 Porphyry cusps followed by 24 zeros. The same layout applies to
the cusp speeds when requested.

.. autoclass:: swisseph.types.HousesWithSpeedsResult

:func:`swisseph.houses_ex2` and :func:`swisseph.houses_armc_ex2` return
cusps, additional points and their speeds with status and diagnostic. Both
Pythonic cusp arrays start at house 1 at index 0; in the corresponding CAPI
arrays house 1 is at index 1, with index 0 unused.
The nested speed tuple contains eight rates. Native speed slots 8 and 9
are unused and omitted. The angle tuple retains slot 8 to keep the
Sunshine declination at its native index 9.

.. autoclass:: swisseph.types.JulianDates

.. autoclass:: swisseph.types.LocalLunarEclipseResult

:func:`swisseph.lun_eclipse_when_loc` returns local visibility flags,
event times, attributes and the original diagnostic.

.. autoclass:: swisseph.types.LocalOccultationResult

:func:`swisseph.lun_occult_when_loc` returns local event flags, times,
attributes, any resolved star name and the original diagnostic.

.. autoclass:: swisseph.types.LocalSolarEclipseResult

:func:`swisseph.sol_eclipse_when_loc` returns local visibility flags,
contact times, attributes and the original diagnostic.

.. autoclass:: swisseph.types.LongitudeCrossingResult

The solar and lunar longitude-crossing functions return the crossing time
and diagnostic. The calling function determines the time scale.

.. autoclass:: swisseph.types.LunarEclipseCircumstances

:func:`swisseph.lun_eclipse_how` returns eclipse flags, the named
attributes and the diagnostic, including when the flags are zero.

.. autoclass:: swisseph.types.LunarEclipseSearchResult

:func:`swisseph.lun_eclipse_when` returns eclipse-type flags, the named global lunar eclipse dates and the original diagnostic.

.. autoclass:: swisseph.types.LunarNodeCrossingResult

:func:`swisseph.mooncross_node` and :func:`swisseph.mooncross_node_ut`
return the crossing time, ecliptic position and diagnostic. The calling
function determines the time scale.

.. autoclass:: swisseph.types.NodesApsidesResult

:func:`swisseph.nod_aps` and :func:`swisseph.nod_aps_ut` return the
node and apsis positions, native status and diagnostic. The last position
is the second focus when requested by the method flags.

.. autoclass:: swisseph.types.ObliquityNutation

.. autoclass:: swisseph.types.ObserverParameters

Pass this type or an ordinary sequence as the ``observer`` argument to the
heliacal and visibility functions. The result reports the post-call array,
which may differ from values used only inside the native optical model.

.. autoclass:: swisseph.types.OccultationLocation

:func:`swisseph.lun_occult_where` returns event flags, geographic values,
attributes, any resolved star name and the original diagnostic.

.. autoclass:: swisseph.types.OrbitalDistanceResult

:func:`swisseph.orbit_max_min_true_distance` returns named maximum,
minimum and current distances, along with the native status and diagnostic.

.. autoclass:: swisseph.types.OrbitalElements

.. autoclass:: swisseph.types.OrbitalElementsResult

:func:`swisseph.get_orbital_elements` returns the native status, the 17
orbital elements from the 50-slot native buffer, and the diagnostic.

.. autoclass:: swisseph.types.PhenomenaResult

:func:`swisseph.pheno` and :func:`swisseph.pheno_ut` return the native
filtered flag mask, six phenomena values from the 20-slot native buffer,
and the original diagnostic. The TT call can omit the bit for the
implicit default ephemeris.

.. autoclass:: swisseph.types.PlanetaryPhenomena

.. autoclass:: swisseph.types.RefractionDetails

.. autoclass:: swisseph.types.RefractionResult

:func:`swisseph.refrac_extended` returns the converted altitude and the
four populated details from the 20-slot CAPI buffer, including the
horizon dip.

.. autoclass:: swisseph.types.RiseTransitResult

:func:`swisseph.rise_trans` and :func:`swisseph.rise_trans_true_hor`
return this result. A status of -2 indicates that no rise or set was found;
in that case the time must not be interpreted as an event time.

.. autoclass:: swisseph.types.UtcToJdResult

:func:`swisseph.utc_to_jd` returns the conversion result with named Julian
days in TT and UT1. Its status and original libswe diagnostic remain
available alongside the dates.

.. autoclass:: swisseph.types.SolarEclipseCircumstances

:func:`swisseph.sol_eclipse_how` returns eclipse flags, the named
attributes and the diagnostic, including when the flags are zero.

.. autoclass:: swisseph.types.SolarEclipseLocation

:func:`swisseph.sol_eclipse_where` returns eclipse flags, geographic
values, attributes and the original diagnostic.

.. autoclass:: swisseph.types.SolarEclipseSearchResult

:func:`swisseph.sol_eclipse_when_glob` returns eclipse-type and centrality
flags, the named global solar eclipse dates and the diagnostic.

.. autoclass:: swisseph.types.SolarTimeResult

:func:`swisseph.lat_to_lmt` and :func:`swisseph.lmt_to_lat` return this
result, with the Julian day in the destination time scale.

.. autoclass:: swisseph.types.SphericalCoordinates

.. autoclass:: swisseph.types.SplitDegreesResult

:func:`swisseph.split_deg` returns the split angle and a marker whose
meaning depends on the selected sign or sector mode.

.. autoclass:: swisseph.types.TimeEquationResult

:func:`swisseph.time_equ` returns the equation of time in days.

.. autoclass:: swisseph.types.VisibilityDetails

.. autoclass:: swisseph.types.VisibilityLimitResult

:func:`swisseph.vis_limit_mag` returns visibility details, the post-call
name and observing conditions, native status and diagnostic. Status -2
indicates that the object is below the horizon.

Eclipse and occultation detail types
------------------------------------

The table lists native indices retained by the nested Python results.
Only trailing native indices are omitted. Internal reserved indices are
retained, so Python and native indices correspond. CAPI and legacy retain
their existing array contracts.

================================  ==============  =================
Type                              Native indices  Python indices
================================  ==============  =================
GlobalSolarEclipseTimes           0–7             0–7
GlobalOccultationTimes            0–7             0–7
LocalSolarEclipseTimes            0–6             0–6
LocalOccultationTimes             0–6             0–6
LunarEclipseTimes                 0–7             0–7
LocalLunarEclipseTimes            0–9             0–9
SolarEclipseAttributes            0–10            0–10
LunarEclipseAttributes            0–10            0–10
OccultationAttributes             0–10            0–10
ShadowLocation                    0–1             0–1
================================  ==============  =================

.. autoclass:: swisseph.types.GlobalSolarEclipseTimes

.. autoclass:: swisseph.types.GlobalOccultationTimes

.. autoclass:: swisseph.types.LocalSolarEclipseTimes

.. autoclass:: swisseph.types.LocalOccultationTimes

.. autoclass:: swisseph.types.LunarEclipseTimes

.. autoclass:: swisseph.types.LocalLunarEclipseTimes

.. autoclass:: swisseph.types.SolarEclipseAttributes

.. autoclass:: swisseph.types.LunarEclipseAttributes

.. autoclass:: swisseph.types.OccultationAttributes

.. autoclass:: swisseph.types.ShadowLocation

.. _occultation-magnitude:

Magnitude and obscuration of occultations and solar eclipses
------------------------------------------------------------

Check the event flags first. All three interfaces preserve the values
computed by libswe. For a total occultation of a planet, **both** the
linear magnitude and the native obscuration can be much greater than 1.
The fraction of the planet's visible disc covered by the Moon is then
exactly 1.

For a target with an apparent angular radius :math:`R > 0`, let :math:`r`
be the Moon's apparent angular radius and :math:`d` the angular separation
of the centres, all measured in degrees at the observer. The bundled
libswe 2.10.04 uses the following quantities in ``eclipse_how()``.

* **Linear magnitude** (``diameter_magnitude``, index 0) is
  :math:`(R + r - d)/(2R)`. It exceeds 1 when :math:`d < r - R`.
  The solar ``nasa_magnitude`` (index 8) uses this value for a partial
  eclipse and the diameter ratio :math:`r/R` (index 1) for a total or
  annular eclipse.
* **Obscuration** (``obscuration``, index 2) conventionally measures the
  fraction of the target's area covered. For partial overlap, libswe
  divides the intersection area of the two discs by :math:`\pi R^2`.
  For a total or annular phase (:math:`d < |r - R|`), it returns
  :math:`(r/R)^2`, the ratio of the two full disc areas. This equals
  the covered fraction in an annular phase and exceeds 1 in totality.
  The partial phase calculation also uses this ratio as a numerical
  fallback when :math:`2dr < 10^{-9}`.

For a point source such as a fixed star, libswe uses 1, 0 and 1 at
indices 0, 1 and 2 respectively. Without overlap, the location functions
can return zero flags, a negative linear magnitude and 1 at index 2.
That value alone does not establish an event. With zero flags,
:func:`swisseph.sol_eclipse_how` clears all three values.

The version 2 manual omits the totality convention. The Swiss Ephemeris 3
programmer's manual explicitly describes it in sections 8.2 and 8.8
(see SWE-016 in ``BUGS.txt``). In version 3.00.01, index 1 uses a reduced
lunar radius while indices 0 and 2 use the full radius. Squaring index 1
therefore does not reproduce index 2 in totality across versions.

Calculation errors
------------------

.. autoclass:: swisseph.SwissEphemerisError

   .. py:attribute:: function

      Name of the public Python function that reported the error.

   .. py:attribute:: return_code

      Negative status associated with the failure.

   .. py:attribute:: xx

      Output values available when the calculation failed: a tuple of
      floats, or four tuples of floats for :func:`swisseph.nod_aps` and
      :func:`swisseph.nod_aps_ut`.

   .. py:attribute:: serr

      Original Swiss Ephemeris diagnostic message.

   The following attributes exist only on errors raised by the functions
   listed in the class description; elsewhere, reading them raises
   ``AttributeError``. Each raising function documents what it sets.

   .. py:attribute:: star

      Star name returned by libswe, or ``None`` when a planet was
      requested (``str | None``).

   .. py:attribute:: magnitude

      Visual magnitude returned by libswe (``float``).

   .. py:attribute:: sector

      Gauquelin sector position returned by libswe (``float``).

   .. py:attribute:: attributes

      Eclipse or occultation attributes returned by libswe
      (``tuple[float, ...]``).

   .. py:attribute:: atmosphere

      Atmospheric conditions after the call (``tuple[float, ...]``).

   .. py:attribute:: observer

      Observer parameters after the call (``tuple[float, ...]``).

   .. py:attribute:: objectname

      Object name returned by libswe (``str``).

Constants
---------

.. autofunction:: swisseph.constants.describe

This alphabetical reference lists every public constant with its value
and description from the bundled extension. The names retain their
original Swiss Ephemeris spelling. See :doc:`planetary_positions/bodies/index`
for body numbers and
:doc:`planetary_positions/options_chosen_by_flag_bits/index`
for guidance on combining calculation flags.

.. automodule:: swisseph.constants
