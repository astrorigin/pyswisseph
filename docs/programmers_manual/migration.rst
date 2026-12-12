Migrating from v2.10.03.2
==========================

Update calculation calls
------------------------

With the v2.10.03.2 wrapper:

.. code-block:: python

   import swisseph as swe

   jd = swe.julday(2000, 1, 1, 12.0)
   coordinates, flags = swe.calc_ut(
       jd, swe.SUN, swe.FLG_MOSEPH | swe.FLG_SPEED
   )

With the redesigned package:

.. code-block:: python

   import swisseph as swe
   from swisseph import constants as c

   jd = swe.julday(2000, 1, 1, 12.0)
   flags, coordinates, message = swe.calc_ut(
       jd, c.SE_SUN, flags=c.SEFLG_MOSEPH | c.SEFLG_SPEED
   )

Constants live under :mod:`swisseph.constants` and retain their
``SE_`` or ``SEFLG_`` prefixes. This call now returns the flags first,
followed by coordinates and the original diagnostic message. A fatal
calculation raises :class:`swisseph.SwissEphemerisError`, which preserves
the status and diagnostic. Check each function's return contract when
updating existing code.

Read named results
------------------

The five heliacal and visibility functions return post-call
:class:`swisseph.types.AtmosphericConditions` and
:class:`swisseph.types.ObserverParameters`. You can read fields such as
``result.atmosphere.pressure`` by name, or use the original indices and
unpacking order. Both classes also work as inputs alongside ordinary
sequences. :func:`swisseph.heliacal_angle` similarly exposes fields such
as ``result.angles.sun_altitude`` through
:class:`swisseph.types.HeliacalAngles`.

Eclipse and occultation results now use named nested tuples for dates,
attributes and shadow locations. When migrating from v2.10.03.2,
read the named fields or account for the added diagnostic. The three
Pythonic occultation calls also expose the resolved fixed-star name in
``star_name``, which is ``None`` for a numbered body. Unused trailing
slots are omitted. Lunar eclipse date tuples retain
reserved native index 1. Lunar eclipse attributes retain reserved indices
2 and 3. Every retained field keeps its native index. The
:doc:`Python reference <python_reference>` lists the retained indices.

For example, code that unpacked ``flags, times`` from
``lun_eclipse_when(jd)`` can read ``result.return_flags`` and
``result.julian_days.maximum_julian_day`` in the Pythonic API. Pass
``eclipse_type=`` in place of the historical ``ecltype=``. Use
``backwards=True`` for a backward search and, for occultation searches,
``one_try=True`` to examine one conjunction. A numbered Moon target,
including identifiers 9100 through 9199 that map to the Moon, now
raises ``ValueError`` in all three interfaces (SWE-017).

The nested tuples in :func:`swisseph.heliacal_ut`,
:func:`swisseph.heliacal_pheno_ut` and :func:`swisseph.vis_limit_mag` now
keep the first 3, 28 and 8 native entries, respectively. The meaningful
indices and the outer tuple layout stay the same. CAPI still returns
the full buffers of 50, 50 and 10 entries.

:func:`swisseph.cotrans` and :func:`swisseph.cotrans_sp` return
:class:`swisseph.types.CoordinateTransformResult` and
:class:`swisseph.types.CoordinateTransformWithSpeedsResult`, respectively.
Their values remain unpackable in the original order; exact types and
representations have changed. Longitude and latitude denote right ascension
and declination in equatorial output.

:func:`swisseph.azalt_rev` returns :class:`swisseph.types.EclipticAngles`
or :class:`swisseph.types.EquatorialAngles`, according to the requested
frame. Both remain two-item tuples in the original order; their exact types
and representations have changed. Right ascension remains in degrees.

:func:`swisseph.get_astro_models` returns
:class:`swisseph.types.AstroModelsResult`. Its selection and description
remain unpackable in the original order; its exact type and representation
have changed. A read-only query still returns None for the selection.

:func:`swisseph.split_deg` returns :class:`swisseph.types.SplitDegreesResult`.
Its five values remain unpackable in the original order; the exact type and
representation have changed. The last field, ``sign_or_sector``, depends
on the selected mode.

:func:`swisseph.topo_arcus_visionis` returns an
:class:`swisseph.types.ArcusVisionisResult`. Its status, angle, post-call
observing conditions and diagnostic remain unpackable in the original
order. Its exact type and representation have changed.

:func:`swisseph.gauquelin_sector` returns a
:class:`swisseph.types.GauquelinSectorResult`. Its status, sector, star
name and diagnostic remain unpackable in the original order; its exact type
and representation have changed. The sector is a one-based fractional
position, not a Python cusp-array index.

For fixed stars, both Python and legacy now pass the same placeholder
body number (``-1``) to the Gauquelin and occultation functions as they
do for rise and set. In libswe 2.10.04 a missing rise or set in
``gauquelin_sector()`` can therefore produce a diagnostic mentioning
``planet -1`` instead of ``planet 0``. The star name selects the target.

For methods 2 through 5, :func:`swisseph.gauquelin_sector` now raises
``ValueError`` before calling libswe if the altitude is non-finite or
outside the inclusive range of −500 to 25 000 meters. Previously an
out-of-range altitude could produce a sector or raise
:class:`swisseph.SwissEphemerisError` depending on the search algorithm.

Legacy now applies the same altitude limits to ``gauquelin_sector()``
methods 2 through 5, ``rise_trans()`` and ``rise_trans_true_hor()``.
Invalid heights raise ``legacy.Error`` before the observer can change,
even with ``FLG_TOPOCTR``. Historically some searches succeeded and
even a rejected call could replace the observer. Methods 0 and 1 keep
their previous behaviour. CAPI retains the native check (SWE-029).

:func:`swisseph.house_pos` returns a
:class:`swisseph.types.HousePositionResult`. Its position and diagnostic
remain unpackable in the original order; its exact type and representation
have changed. A zero position remains a normal result.

:func:`swisseph.get_ayanamsa_ex` and :func:`swisseph.get_ayanamsa_ex_ut`
return :class:`swisseph.types.AyanamsaResult`. Its ephemeris flag, angle
and diagnostic remain unpackable in the original order. Its exact type and
representation have changed.

:func:`swisseph.houses_ex2` and :func:`swisseph.houses_armc_ex2` return a
:class:`swisseph.types.HousesWithSpeedsResult`. The historical four-item
result contained cusps, additional points and their speeds. The named
result adds ``return_code`` first and ``message`` last. The ``ascmc`` field
has ten named angles. The ``ascmc_speeds`` field has eight named rates,
omitting the two unused trailing slots exposed in earlier development
builds. Both Pythonic cusp arrays still start at index 0 for house 1.
CAPI uses index 1.

:func:`swisseph.houses`, :func:`swisseph.houses_armc` and
:func:`swisseph.houses_ex` return :class:`swisseph.types.HousesResult`.
The named result adds ``return_code`` before ``cusps`` and ``ascmc``. The
``ascmc`` field is a :class:`swisseph.types.HouseAngles` with ten entries
instead of eight. Pythonic cusp index 0 still holds house 1. CAPI uses
index 1. All five house functions return negative native statuses with
any fallback values supplied by libswe. The historical wrapper raised
an exception on those statuses. For a polar Gauquelin fallback, a
36-entry cusp or speed array contains 12 Porphyry values followed by
24 zeros.

:func:`swisseph.vis_limit_mag` returns a
:class:`swisseph.types.VisibilityLimitResult`. Its status, details, name,
post-call observing conditions and diagnostic remain unpackable in the
original order. Its exact type and representation have changed.

:func:`swisseph.heliacal_angle` returns a
:class:`swisseph.types.HeliacalAngleResult`. Its status, angles, post-call
observing conditions and diagnostic remain unpackable in the original
order. Its exact type and representation have changed.

:func:`swisseph.heliacal_pheno_ut` returns a
:class:`swisseph.types.HeliacalPhenomenaResult`. Its status, details,
post-call observing conditions and diagnostic remain unpackable in the
original order. Its exact type and representation have changed.

:func:`swisseph.heliacal_ut` returns a
:class:`swisseph.types.HeliacalSearchResult`. Its status, dates,
post-call observing conditions and diagnostic remain unpackable in the
original order. Its exact type and representation have changed.

:func:`swisseph.lun_occult_where` returns an
:class:`swisseph.types.OccultationLocation`. Its flags, geographic values,
attributes, star name and diagnostic remain unpackable in the original
order. Its exact type and representation have changed.

:func:`swisseph.lun_occult_when_loc` returns a
:class:`swisseph.types.LocalOccultationResult`. Its flags, times,
attributes, star name and diagnostic remain unpackable in the original
order. Its exact type and representation have changed.

:func:`swisseph.lun_occult_when_glob` returns a
:class:`swisseph.types.GlobalOccultationResult`. Its flags, times, star
name and diagnostic remain unpackable in the original order. Its exact
type and representation have changed. A ``RuntimeWarning`` now signals
an event of the opposite centrality to the one requested, including
in one-try mode (SWE-005). The search does not retry automatically.

For this function, centrality alone now selects all compatible event
types. Requesting exclusively annular or hybrid events for a non-solar
target raises ``ValueError`` before the search. Previously this could
raise :class:`swisseph.SwissEphemerisError`, return an unrelated event
or exhaust the ephemeris (SWE-020). CAPI and legacy still forward the
original mask.

:func:`swisseph.sol_eclipse_where` returns a
:class:`swisseph.types.SolarEclipseLocation`. Its flags, geographic values,
attributes and diagnostic remain unpackable in the original order. Its
exact type and representation have changed.

:func:`swisseph.sol_eclipse_how` returns
:class:`swisseph.types.SolarEclipseCircumstances`. Its flags, attributes
and diagnostic remain unpackable in the original order. Its exact type and
representation have changed.

:func:`swisseph.lun_eclipse_how` returns
:class:`swisseph.types.LunarEclipseCircumstances`. Its flags, attributes
and diagnostic remain unpackable in the original order. Its exact type and
representation have changed.

:func:`swisseph.sol_eclipse_when_loc` returns a
:class:`swisseph.types.LocalSolarEclipseResult`. Its flags, times,
attributes and diagnostic remain unpackable in the original order. Its
exact type and representation have changed.

:func:`swisseph.sol_eclipse_when_glob` returns a
:class:`swisseph.types.SolarEclipseSearchResult`. Its eclipse flags, times
and diagnostic remain unpackable in the original order. Its exact type and
representation have changed.

:func:`swisseph.lun_eclipse_when_loc` returns a
:class:`swisseph.types.LocalLunarEclipseResult`. Its flags, times,
attributes and diagnostic remain unpackable in the original order. Its
exact type and representation have changed.

:func:`swisseph.lun_eclipse_when` returns a
:class:`swisseph.types.LunarEclipseSearchResult`. Its eclipse flags, times
and diagnostic remain unpackable in the original order. Its exact type and
representation have changed.

:func:`swisseph.get_orbital_elements` returns an
:class:`swisseph.types.OrbitalElementsResult`. Its status, elements and
diagnostic are unpackable in that order. The nested
:class:`swisseph.types.OrbitalElements` preserves native indices 0 through
16 and omits the unused tail of the 50-slot CAPI buffer.

:func:`swisseph.nod_aps` and :func:`swisseph.nod_aps_ut` return a
:class:`swisseph.types.NodesApsidesResult`. Its status, four positions and
diagnostic remain unpackable in the original order. Its exact type and
representation have changed.

:func:`swisseph.helio_cross` and :func:`swisseph.helio_cross_ut` return a
:class:`swisseph.types.HeliocentricCrossingResult`. Its status, time and
diagnostic remain unpackable in the original order. Its exact type and
representation have changed.

The solar and lunar longitude-crossing functions return a
:class:`swisseph.types.LongitudeCrossingResult`. Their time and diagnostic
remain unpackable in the original order. The exact type and representation
have changed.

:func:`swisseph.mooncross_node` and :func:`swisseph.mooncross_node_ut`
return a :class:`swisseph.types.LunarNodeCrossingResult`. Its time,
coordinates and diagnostic remain unpackable in the original order. Its
exact type and representation have changed.

:func:`swisseph.get_current_file_data` returns an
:class:`swisseph.types.EphemerisFileData`. The path, coverage dates and
DE number remain unpackable in the original order. Its exact type and
representation have changed.

:func:`swisseph.fixstar_mag` and :func:`swisseph.fixstar2_mag` return a
:class:`swisseph.types.FixedStarMagnitudeResult`. Its status, magnitude,
star name and diagnostic remain unpackable in the original order. The
exact type and representation have changed.

The four fixed-star position functions return a
:class:`swisseph.types.FixedStarResult`. Their flags, coordinates, star
name and diagnostic remain unpackable in the original order. The exact
type and representation have changed.

:func:`swisseph.calc`, :func:`swisseph.calc_ut` and
:func:`swisseph.calc_pctr` return a :class:`swisseph.types.CalculationResult`.
Its flags, coordinates and diagnostic remain unpackable in the original
order. Its exact type and representation have changed.

If you passed ``SEFLG_XYZ | SEFLG_RADIANS`` to :func:`swisseph.calc_pctr`,
remove ``SEFLG_RADIANS`` for Cartesian output or ``SEFLG_XYZ`` for polar
angles in radians. Combining them now raises :exc:`ValueError` because
libswe scales only some Cartesian components. CAPI and legacy still
return the native values.

Ordinary planet, fixed-star and node or apsis vectors use
:class:`~swisseph.types.SphericalCoordinates`,
:class:`~swisseph.types.EquatorialCoordinates` or
:class:`~swisseph.types.CartesianCoordinates`. Each preserves six slots,
including all three rates. Use indexing or unpacking as before, or narrow
with ``isinstance()`` to access representation-specific attributes. Code
requiring an exact built-in tuple can call ``tuple(coordinates)``.

Ordinary ``SE_ECL_NUT`` calls to ``calc`` or ``calc_ut`` now unpack into the
four angles of :class:`~swisseph.types.ObliquityNutation`. The omitted
native tail contains no meaningful output. Calls with ambiguous native
results retain all six values in a plain tuple. The function reference
lists those cases.

:func:`swisseph.pheno` and :func:`swisseph.pheno_ut` return a
:class:`swisseph.types.PhenomenaResult`. The outer tuple still contains
the filtered native flag mask, attributes and a diagnostic. The TT call
can omit the implicit default ephemeris bit. The nested
:class:`swisseph.types.PlanetaryPhenomena` preserves native indices 0
through 5 and omits the unused tail of the 20-slot CAPI buffer.

:func:`swisseph.refrac_extended` returns a
:class:`swisseph.types.RefractionResult`. The outer tuple still contains
the converted altitude and details. The nested
:class:`swisseph.types.RefractionDetails` preserves native indices 0
through 3 and omits the unwritten tail of the 20-slot CAPI buffer.

:func:`swisseph.azalt` returns a
:class:`swisseph.types.HorizontalCoordinates`. Its azimuth and two
altitudes remain unpackable in the original order. Its exact type and
representation have changed.

:func:`swisseph.rise_trans` and :func:`swisseph.rise_trans_true_hor`
return a :class:`swisseph.types.RiseTransitResult`. Its status, time,
star name and message remain unpackable in the original order. Its exact
type and representation have changed; status -2 still indicates that no
rise or set was found. In both interfaces, twilight bits no longer apply
the solar twilight horizon to a fixed star (SWE-022). When libswe finds
no requested rise or set for a star, its message names planet -1
instead of 0. The
Python functions raise ``ValueError`` for an ``event`` that selects several
events or combines a meridian transit with a rise or set option such as
``SE_BIT_HINDU_RISING``: libswe does not define these masks, and a transit
with ``SE_BIT_GEOCTR_NO_ECL_LAT`` combines the meridian of ``geopos`` with
the topocentric position of the observer set by an earlier call (SWE-023,
SWE-024). ``swisseph.legacy`` still passes them to libswe.

:func:`swisseph.orbit_max_min_true_distance` returns an
:class:`swisseph.types.OrbitalDistanceResult` with named distances in AU,
the native status and diagnostic. It remains a tuple in the original
order, though its exact type and representation have changed.

:func:`swisseph.lat_to_lmt` and :func:`swisseph.lmt_to_lat` return a
:class:`swisseph.types.SolarTimeResult` with a ``julian_day`` field.
:func:`swisseph.time_equ` returns a :class:`swisseph.types.TimeEquationResult`
with an ``equation_days`` field. Each result retains its native status and
message. Both remain tuple subclasses in their original field order, with
new exact types and named representations.

:func:`swisseph.utc_to_jd` returns a
:class:`swisseph.types.UtcToJdResult`. Its ``dates`` field is a
:class:`swisseph.types.JulianDates` with ``jd_tt`` and ``jd_ut1`` fields.
Both levels remain tuple subclasses and retain their existing field order.
Their exact types and representations now identify the named results.

:func:`swisseph.jdet_to_utc`, :func:`swisseph.jdut1_to_utc` and
:func:`swisseph.utc_time_zone` return a
:class:`swisseph.types.CivilDateTime`. Its six named fields support the
same unpacking and indexing as before. The exact type and representation
now identify ``CivilDateTime``. Use ``isinstance(result, tuple)`` when
checking for a tuple.

:func:`swisseph.revjul` returns a :class:`swisseph.types.CalendarDateTime`
with ``year``, ``month``, ``day`` and decimal ``hour`` fields. The result
remains a tuple and supports unpacking and indexing in the same order. Its
exact type and representation now identify ``CalendarDateTime``. Use
``isinstance(result, tuple)`` when checking for a tuple.

:func:`swisseph.date_conversion` returns a
:class:`swisseph.types.DateConversionResult`. Its ``is_valid`` and
``julian_day`` fields can also be unpacked or indexed in that order. An
invalid input date still produces the normalized Julian day. The result is
a tuple subclass with a named representation. Code that checks its exact
type should use ``isinstance(result, tuple)`` to accept it. The historical
legacy function also returns a corrected calendar date as a third item.

:func:`swisseph.deltat_ex` returns a
:class:`swisseph.types.DeltaTResult`. Use ``result.duration_days`` for Delta T
in days and ``result.message`` for the original libswe diagnostic.
Calls that unpack ``days, message`` or index the two items still work.
The exact result type is now ``DeltaTResult``. For tuple checks, use
``isinstance(result, tuple)``. Its representation includes the type and
field names. When migrating from the historical scalar return, use
``result.duration_days`` for arithmetic.

Choose an interface
-------------------

Use ``swisseph`` for new Python code. Existing code can import
``from swisseph import legacy as swe`` to use the compatibility interface.
Use ``swisseph.capi`` if you need the positional calls and raw return
codes of the native interface.

The legacy interface keeps the historical calling conventions and
return shapes. Bug fixes can change individual results. For example,
``legacy.utc_time_zone()`` now preserves seconds for whole-minute
offsets within ±24 hours with ordinary clock fields, including leap
seconds. Subtracting 2.05 hours from noon gives exactly 09:57:00.
The ``minutes`` and ``seconds`` keywords and plain six-item tuple remain
available. Use ``capi.swe_utc_time_zone()`` for native rounding (SWE-006).

Another correction affects ``legacy.lun_occult_when_loc()``.
The historical wrapper capped magnitude (``attr[0]``) and obscuration
(``attr[2]``) at 1. Both now retain the values from libswe, as in
``legacy.lun_occult_where()``. If you display the percentage of a
finite disc covered, use 100% for a total occultation. Multiplying the
native area ratio by 100 can give a much larger number.
See :ref:`occultation-magnitude`.

The published Pyswisseph distribution version follows the historical
scheme of the library version plus a wrapper release counter, such as
``2.10.03.2``. The optional ``.devN`` suffix marks a development release.
In Python, ``swisseph.__version__`` is the separate wrapper date code
(currently |wrapper-date-code|), and ``swisseph.version()`` reports the
bundled Swiss Ephemeris version.

Installation and the ephemeris path
-----------------------------------

The package requires Python 3.10 or later. Its wheels and source builds
include the Swiss Ephemeris library: the build no longer uses a system
``libswe`` found with ``pkg-config``.

Previous releases set the ephemeris path when the module was imported.
The redesigned package does not. Libswe uses a default path compiled into
it, which ``swisseph.constants.SE_EPHE_PATH`` reports; see
:ref:`default-ephemeris-path`. On Linux and macOS, it still includes
``/usr/share/swisseph`` and ``/usr/local/share/swisseph``. On Windows, it is
``\sweph\ephe\`` on the current drive instead of ``C:\sweph\ephe``. Call
:func:`swisseph.set_ephe_path` to choose a directory. The default argument
of ``legacy.set_ephe_path()`` is unchanged.

Changes in the bundled Swiss Ephemeris
--------------------------------------

The development package bundles Swiss Ephemeris |libswe-version|. The current
planetary and lunar files described in the upstream manual are based on
JPL DE441, which is also the default for direct JPL lookups. The updated
Delta T model and ephemeris files can change numerical results. Calculation
results at file boundaries no longer depend on the call history, and
supported house systems now use closed-form cusp speeds.

On macOS, configure native settings such as sidereal mode in each thread
that uses them. The bundled library now keeps these settings per thread.
See :ref:`native-settings-and-threads`.

Record the libswe version and the data files used when comparing results
against an older installation. See :func:`swisseph.get_denum` for the DE
number associated with the Swiss planetary ephemeris and
:func:`swisseph.get_current_file_data` for the active file metadata.
