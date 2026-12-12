# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Named results and data structures for the Python-oriented Swiss Ephemeris API.

Results expose named fields and can also be used as ordinary tuples.
"""

from __future__ import annotations

from typing import NamedTuple as _NamedTuple
from typing import SupportsFloat as _SupportsFloat
from typing import SupportsIndex as _SupportsIndex
from typing import TypeAlias as _TypeAlias

__all__ = (
    "ArcusVisionisResult", "AstroModelsResult", "AtmosphericConditions", "AyanamsaResult",
    "CalculationResult", "CalendarDateTime", "CartesianCoordinates", "CivilDateTime",
    "CoordinateTransformResult", "CoordinateTransformWithSpeedsResult",
    "DateConversionResult",
    "DeltaTResult", "EclipticAngles", "EphemerisFileData", "EquatorialAngles",
    "EquatorialCoordinates", "FloatLike",
    "FixedStarMagnitudeResult", "FixedStarResult",
    "GauquelinSectorResult", "GlobalOccultationResult", "GlobalOccultationTimes", "GlobalSolarEclipseTimes", "HeliacalAngleResult",
    "HeliacalAngles",
    "HeliacalPhenomena", "HeliacalPhenomenaResult",
    "HeliacalSearchResult", "HeliacalVisibilityTimes",
    "HeliocentricCrossingResult",
    "HorizontalCoordinates", "HouseAngles", "HouseAngleSpeeds",
    "HousePositionResult", "HousesResult",
    "HousesWithSpeedsResult",
    "JulianDates",
    "LocalLunarEclipseResult", "LocalLunarEclipseTimes", "LocalOccultationResult", "LocalOccultationTimes", "LocalSolarEclipseResult",
    "LocalSolarEclipseTimes", "LongitudeCrossingResult",
    "LunarEclipseAttributes", "LunarEclipseCircumstances", "LunarEclipseSearchResult",
    "LunarEclipseTimes", "LunarNodeCrossingResult", "NodesApsidesResult",
    "ObliquityNutation", "ObserverParameters",
    "OccultationAttributes", "OccultationLocation",
    "OrbitalDistanceResult", "OrbitalElements", "OrbitalElementsResult",
    "PhenomenaResult", "PlanetaryPhenomena", "PositionCoordinates", "RefractionDetails",
    "RefractionResult",
    "RiseTransitResult", "ShadowLocation", "SolarEclipseAttributes", "SolarEclipseCircumstances", "SolarEclipseLocation",
    "SolarEclipseSearchResult",
    "SolarTimeResult", "SphericalCoordinates", "SplitDegreesResult",
    "TimeEquationResult", "UtcToJdResult", "VisibilityDetails",
    "VisibilityLimitResult",
)

#: Real number argument: an object implementing ``__float__`` or
#: ``__index__``, such as ``float``, ``int``, ``fractions.Fraction`` or a
#: NumPy scalar. Strings and byte buffers are rejected at runtime.
FloatLike: _TypeAlias = _SupportsFloat | _SupportsIndex


class ArcusVisionisResult(_NamedTuple):
    """Topocentric arcus visionis, conditions and native diagnostic.

    :Args: int return_code, float arcus, AtmosphericConditions atmosphere,
        ObserverParameters observer, str message

    :Param int return_code: Nonnegative libswe status.
    :Param float arcus: Topocentric arcus visionis in degrees, object
        altitude minus limiting Sun altitude. Libswe returns at least the
        object altitude; if no solution exists, it uses 99 degrees before
        applying that minimum.
    :Param AtmosphericConditions atmosphere: Four atmospheric values after
        libswe applies defaults and adjustments.
    :Param ObserverParameters observer: Six observer values after libswe
        applies defaults and adjustments.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_code: int
    arcus: float
    atmosphere: AtmosphericConditions
    observer: ObserverParameters
    message: str


class AstroModelsResult(_NamedTuple):
    """Astronomical model selection and its native description.

    :Args: str or None models, str details

    :Param str or None models: Post-call selection, or None for a read-only
        query. An explicit selection can change subsequent calculations.
    :Param str details: Multiline libswe description, optionally listing
        all available models. Text is decoded as UTF-8 with surrogateescape.
    """

    models: str | None
    details: str


class AtmosphericConditions(_NamedTuple):
    """Atmospheric inputs and post-call values for heliacal calculations.

    :Args: float pressure, float temperature, float relative_humidity,
        float visibility

    :Param float pressure: Atmospheric pressure in hPa (mbar).
        Nonpositive values request an estimate from observer altitude.
    :Param float temperature: Air temperature in degrees Celsius.
        Zero requests an altitude-based default when pressure is estimated.
    :Param float relative_humidity: Relative humidity in percent. Zero
        requests 40 percent when pressure is estimated. With positive
        input pressure, the bundled build preserves the supplied value.
        Its derived extinction model can clamp humidity locally without
        updating the returned field.
    :Param float visibility: At least 1 specifies meteorological range
        in km. A value between 0 and 1 specifies the total atmospheric
        extinction coefficient. Zero requests a native estimate and
        remains zero in the returned field. Negative values reach the
        coefficient branch in libswe, outside its documented input range.
    """

    pressure: float
    temperature: float
    relative_humidity: float
    visibility: float


class AyanamsaResult(_NamedTuple):
    """Ayanamsha angle, returned ephemeris flag and native diagnostic.

    :Args: int return_flags, float ayanamsa, str message

    :Param int return_flags: Nonnegative ephemeris flag returned by libswe.
    :Param float ayanamsa: Angle in degrees from the sidereal zero point to
        the tropical vernal point. It includes nutation in longitude unless
        ``SEFLG_NONUT`` was requested. The calling function accepts TT
        or UT.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    ayanamsa: float
    message: str


class CalculationResult(_NamedTuple):
    """Planetary calculation flags, coordinates and native diagnostic.

    :Args: int return_flags, coordinates, str message

    :Param int return_flags: Nonnegative calculation flags returned by
        libswe. These can differ from the requested flags and determine
        how the coordinates are interpreted. For ``calc_pctr``, the
        ephemeris flag can remain set after an internal fallback, so also
        inspect the diagnostic.
    :Param coordinates: A six-component coordinate tuple with named
        components or four :class:`ObliquityNutation` angles for
        ``SE_ECL_NUT``. Certain flag combinations and
        planetocentric calls can return an unlabeled six-tuple. See the
        calling function for the selection rules and units.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    coordinates: (
        PositionCoordinates | ObliquityNutation
        | tuple[float, float, float, float, float, float]
    )
    message: str


class CalendarDateTime(_NamedTuple):
    """Calendar date and decimal hour converted from a Julian day.

    :Args: int year, int month, int day, float hour

    :Param int year: Astronomical year number. Year 0 is 1 BCE and
        year -1 is 2 BCE.
    :Param int month: Month in the selected proleptic calendar.
    :Param int day: Day of the selected calendar month.
    :Param float hour: Decimal hour, normally in [0, 24), with the same
        time scale as the input Julian day. Fractional precision depends
        on floating-point representation.
    """

    year: int
    month: int
    day: int
    hour: float


class CartesianCoordinates(_NamedTuple):
    """Cartesian ephemeris position and velocity.

    :Args: float x, float y, float z, float x_speed, float y_speed,
        float z_speed

    :Param float x: Position along the first axis in AU.
    :Param float y: Position along the second axis in AU.
    :Param float z: Position along the third axis in AU.
    :Param float x_speed: Rate along the first axis in AU per day.
    :Param float y_speed: Rate along the second axis in AU per day.
    :Param float z_speed: Rate along the third axis in AU per day.

    The calling function and its flags govern the axes, origin and
    reference frame. The last three slots retain native zeros when
    rates were omitted or the native values are zero.
    """

    x: float
    y: float
    z: float
    x_speed: float
    y_speed: float
    z_speed: float


class CivilDateTime(_NamedTuple):
    """Calendar date and time with fractional or leap seconds.

    :Args: int year, int month, int day, int hour, int minute, float second

    :Param int year: Astronomical year number. Year 0 is 1 BCE and
        year -1 is 2 BCE.
    :Param int month: Month in the calendar used by the calling function.
    :Param int day: Day of the calendar month.
    :Param int hour: Hour of day.
    :Param int minute: Minute of hour.
    :Param float second: Seconds, including any fractional or positive
        leap second. The calling function determines the time scale.
    """

    year: int
    month: int
    day: int
    hour: int
    minute: int
    second: float


class CoordinateTransformResult(_NamedTuple):
    """Transformed polar coordinates in the caller's destination frame.

    :Args: float longitude, float latitude, float distance

    :Param float longitude: Ecliptic longitude or, in an equatorial frame,
        right ascension, in degrees rather than hours.
    :Param float latitude: Ecliptic latitude or, in an equatorial frame,
        declination, in degrees.
    :Param float distance: Original distance, returned unchanged by libswe.
    """

    longitude: float
    latitude: float
    distance: float


class CoordinateTransformWithSpeedsResult(_NamedTuple):
    """Transformed polar coordinates and speeds in the destination frame.

    :Args: float longitude, float latitude, float distance,
        float longitude_speed, float latitude_speed, float radial_speed

    :Param float longitude: Ecliptic longitude or equatorial right
        ascension, in degrees rather than hours.
    :Param float latitude: Ecliptic latitude or equatorial declination, in
        degrees.
    :Param float distance: Original distance, returned unchanged by libswe.
    :Param float longitude_speed: Longitude or right-ascension speed in
        degrees per the caller's time unit.
    :Param float latitude_speed: Latitude or declination speed in degrees
        per the caller's time unit.
    :Param float radial_speed: Original radial speed, returned unchanged.
    """

    longitude: float
    latitude: float
    distance: float
    longitude_speed: float
    latitude_speed: float
    radial_speed: float


class DateConversionResult(_NamedTuple):
    """Calendar date validity and its Julian day.

    :Args: bool is_valid, float julian_day

    :Param bool is_valid: Whether converting the Julian day back reproduces
        the supplied year, month and day in the selected calendar.
    :Param float julian_day: Julian day in Universal Time. For an invalid
        date, this represents the normalized date returned by libswe.
    """

    is_valid: bool
    julian_day: float


class DeltaTResult(_NamedTuple):
    """Delta T and the original libswe diagnostic.

    :Args: float duration_days, str message

    :Param float duration_days: Terrestrial Time minus Universal Time in
        days.
        Multiply by 86400 to obtain seconds.
    :Param str message: The original warning or error text from libswe,
        or an empty string if libswe produced no diagnostic.
    """

    duration_days: float
    message: str


class EclipticAngles(_NamedTuple):
    """Ecliptic longitude and latitude in degrees.

    :Args: float longitude, float latitude

    :Param float longitude: Ecliptic longitude in degrees.
    :Param float latitude: Ecliptic latitude in degrees.
    """

    longitude: float
    latitude: float


class EphemerisFileData(_NamedTuple):
    """Metadata for a current Swiss Ephemeris file slot.

    :Args: str or None path, float start_julian_day, float end_julian_day,
        int jpl_de_number

    :Param str or None path: File path, or None if the slot is empty.
    :Param float start_julian_day: Coverage start as a Julian day in
        ephemeris time.
    :Param float end_julian_day: Coverage end as a Julian day in ephemeris
        time.
    :Param int jpl_de_number: JPL DE number from which the Swiss Ephemeris
        file was derived.

    Libswe documents zero dates and DE number for JPL files and fixed-star
    catalogues. An empty slot returns None and three zero values.
    """

    path: str | None
    start_julian_day: float
    end_julian_day: float
    jpl_de_number: int


class EquatorialAngles(_NamedTuple):
    """Equatorial right ascension and declination in degrees.

    :Args: float right_ascension, float declination

    :Param float right_ascension: Right ascension in degrees, not hours.
    :Param float declination: Declination in degrees.
    """

    right_ascension: float
    declination: float


class EquatorialCoordinates(_NamedTuple):
    """Polar equatorial ephemeris position and velocity.

    :Args: float right_ascension, float declination, float distance,
        float right_ascension_speed, float declination_speed,
        float radial_speed

    :Param float right_ascension: Right ascension in degrees or radians,
        according to the calling function's flags.
    :Param float declination: Declination in the same angular unit.
    :Param float distance: Distance from the origin in AU.
    :Param float right_ascension_speed: Right ascension rate in degrees
        or radians per day.
    :Param float declination_speed: Declination rate in the same unit
        per day.
    :Param float radial_speed: Distance rate in AU per day.

    The origin, equinox and reference frame follow the calling function.
    Rate slots retain native zeros when rates were omitted or are zero.
    """

    right_ascension: float
    declination: float
    distance: float
    right_ascension_speed: float
    declination_speed: float
    radial_speed: float


class FixedStarMagnitudeResult(_NamedTuple):
    """Fixed-star catalogue magnitude, status, name and diagnostic.

    :Args: int return_code, float magnitude, str star_name, str message

    :Param int return_code: Nonnegative libswe status, currently zero on
        success; this is not a flag mask.
    :Param float magnitude: Catalogue magnitude, strictly valid for the
        year 2000. Stellar variability and changes in distance are not
        accounted for.
    :Param str star_name: Resolved traditional name and designation,
        separated by a comma.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced. Returned text uses UTF-8 with surrogateescape.
    """

    return_code: int
    magnitude: float
    star_name: str
    message: str


class FixedStarResult(_NamedTuple):
    """Fixed-star position, returned flags, resolved name and diagnostic.

    :Args: int return_flags, coordinates, str star_name,
        str message

    :Param int return_flags: Nonnegative flags returned by libswe. Current
        TT variants return the requested flags; UT variants can return
        adjusted flags. Neither necessarily identifies the ephemeris used.
    :Param coordinates: Six named position and daily-motion values.
        The calling function explains the representation, units, origin
        and speed flags.
    :Param str star_name: Resolved traditional name and designation,
        separated by a comma.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced. Returned text uses UTF-8 with surrogateescape.
    """

    return_flags: int
    coordinates: PositionCoordinates
    star_name: str
    message: str


class GauquelinSectorResult(_NamedTuple):
    """Gauquelin sector position, status, star name and diagnostic.

    :Args: int return_code, float sector, str or None star_name, str message

    :Param int return_code: Nonnegative libswe status, currently zero on
        success.
    :Param float sector: Clockwise, one-based fractional sector position in
        [1, 37). Its integer part identifies the sector and its fraction
        locates the object within it. This is not a cusp-array index:
        Pythonic ``cusps[0]`` and CAPI ``cusps[1]`` hold the sector 1 cusp.
    :Param str or None star_name: Post-call star name, or None for a
        numbered body.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_code: int
    sector: float
    star_name: str | None
    message: str


class GlobalOccultationResult(_NamedTuple):
    """Global lunar occultation classification, times and diagnostic.

    :Args: int return_flags, GlobalOccultationTimes julian_days,
        str or None star_name, str message

    :Param int return_flags: Event type and centrality flags. In one-try
        mode, zero can mean that the tested conjunction has no occultation.
        Libswe can broaden requested centrality filters, so inspect the
        returned flags to determine the event found.
    :Param GlobalOccultationTimes julian_days: Named native values.
        See :class:`GlobalOccultationTimes` for availability and indexing.
    :Param str or None star_name: Post-call star name, or None for a
        numbered object.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    julian_days: GlobalOccultationTimes
    star_name: str | None
    message: str


class GlobalOccultationTimes(_NamedTuple):
    """Global occultation dates in Julian days UT.

    :Args: float maximum_or_retry_julian_day, float
        ra_conjunction_julian_day, float occultation_begin_julian_day,
        float occultation_end_julian_day, float
        core_shadow_begin_julian_day, float core_shadow_end_julian_day,
        float central_line_begin_julian_day, float
        central_line_end_julian_day

    :Param float maximum_or_retry_julian_day: Time of global maximum or the
        native retry value when one_try returns zero flags.
    :Param float ra_conjunction_julian_day: Estimated conjunction in
        geocentric right ascension between the Moon and occulted object, or
        zero when unavailable. For a solar eclipse this is the native
        apparent-noon slot.
    :Param float occultation_begin_julian_day: First instant when the
        occultation occurs anywhere on Earth.
    :Param float occultation_end_julian_day: Last instant when the
        occultation occurs anywhere on Earth.
    :Param float core_shadow_begin_julian_day: First intersection of the
        umbra or antumbra with Earth, when calculated.
    :Param float core_shadow_end_julian_day: Last intersection of the umbra
        or antumbra with Earth, when calculated.
    :Param float central_line_begin_julian_day: First intersection of the
        shadow axis with Earth, for a central event.
    :Param float central_line_end_julian_day: Last intersection of the
        shadow axis with Earth, for a central event.

    Unwritten values are zero. The core shadow and central line times
    depend on the event flags and native search path. For marginal partial
    events, libswe can put the maximum in both core shadow slots and
    skip contact calculations. Those values do not mark core contacts.
    Indices 8 and 9 of the 10-slot CAPI buffer are reserved for hybrid
    transitions and omitted.

    A retry value is only a search cursor, not a precise event date. Some
    branches produce it before TT-to-UT conversion. Other populated values
    can be partial on a zero-flag return.
    """

    maximum_or_retry_julian_day: float
    ra_conjunction_julian_day: float
    occultation_begin_julian_day: float
    occultation_end_julian_day: float
    core_shadow_begin_julian_day: float
    core_shadow_end_julian_day: float
    central_line_begin_julian_day: float
    central_line_end_julian_day: float


class GlobalSolarEclipseTimes(_NamedTuple):
    """Global eclipse dates in Julian days UT.

    :Args: float maximum_julian_day, float ra_conjunction_julian_day, float
        eclipse_begin_julian_day, float eclipse_end_julian_day, float
        core_shadow_begin_julian_day, float core_shadow_end_julian_day,
        float central_line_begin_julian_day, float
        central_line_end_julian_day

    :Param float maximum_julian_day: Time of global maximum.
    :Param float ra_conjunction_julian_day: Estimated conjunction in
        geocentric right ascension between the Moon and Sun, or zero when
        unavailable. For a solar eclipse this is the native apparent-noon
        slot.
    :Param float eclipse_begin_julian_day: First instant when the eclipse
        occurs anywhere on Earth.
    :Param float eclipse_end_julian_day: Last instant when the eclipse
        occurs anywhere on Earth.
    :Param float core_shadow_begin_julian_day: First intersection of the
        umbra or antumbra with Earth, when calculated.
    :Param float core_shadow_end_julian_day: Last intersection of the umbra
        or antumbra with Earth, when calculated.
    :Param float central_line_begin_julian_day: First intersection of the
        shadow axis with Earth, for a central event.
    :Param float central_line_end_julian_day: Last intersection of the
        shadow axis with Earth, for a central event.

    Unwritten values are zero. The core shadow and central line times
    depend on the event flags and native search path. For marginal partial
    events, libswe can put the maximum in both core shadow slots and
    skip contact calculations. Those values do not mark core contacts.
    Indices 8 and 9 of the 10-slot CAPI buffer are reserved for hybrid
    transitions and omitted.
    """

    maximum_julian_day: float
    ra_conjunction_julian_day: float
    eclipse_begin_julian_day: float
    eclipse_end_julian_day: float
    core_shadow_begin_julian_day: float
    core_shadow_end_julian_day: float
    central_line_begin_julian_day: float
    central_line_end_julian_day: float


class HeliacalAngleResult(_NamedTuple):
    """Heliacal visibility angles, conditions and native diagnostic.

    :Args: int return_code, HeliacalAngles angles,
        AtmosphericConditions atmosphere, ObserverParameters observer,
        str message

    :Param int return_code: Nonnegative libswe status.
    :Param HeliacalAngles angles: Visibility angles in degrees.
    :Param AtmosphericConditions atmosphere: Four atmospheric values after
        libswe applies defaults and adjustments.
    :Param ObserverParameters observer: Six observer values after libswe
        applies defaults and adjustments.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_code: int
    angles: HeliacalAngles
    atmosphere: AtmosphericConditions
    observer: ObserverParameters
    message: str


class HeliacalAngles(_NamedTuple):
    """Angles at the heliacal visibility optimum, in degrees.

    :Args: float object_altitude, float arcus_visionis, float sun_altitude

    :Param float object_altitude: Topocentric object altitude at the
        selected optimum.
    :Param float arcus_visionis: Minimum topocentric arcus visionis,
        the object altitude minus the limiting Sun altitude.
    :Param float sun_altitude: Corresponding topocentric Sun altitude,
        calculated by subtracting the arcus visionis from object altitude.

    The native search uses 99 degrees for trials with no solution.
    The returned angles retain the native values.
    """

    object_altitude: float
    arcus_visionis: float
    sun_altitude: float


class HeliacalPhenomena(_NamedTuple):
    """Visibility circumstances and estimates at a supplied UT epoch.

    :Args: float object_true_altitude, float object_apparent_altitude,
        float object_geocentric_altitude, float object_azimuth, float
        sun_true_altitude, float sun_azimuth, float
        topocentric_arcus_visionis, float geocentric_arcus_visionis, float
        sun_minus_object_azimuth, float arcus_separation, float
        extinction_coefficient, float minimum_topocentric_arcus_visionis,
        float vr_first_julian_day, float vr_optimum_julian_day, float
        vr_last_julian_day, float yallop_best_julian_day, float
        lunar_crescent_width, float yallop_q, float yallop_category, float
        altitude_parallax, float object_magnitude, float
        object_rise_set_julian_day, float sun_rise_set_julian_day, float
        rise_set_lag_days, float visibility_duration_days, float
        lunar_crescent_length, float elongation, float illuminated_percent

    :Param float object_true_altitude: Unrefracted topocentric altitude of
        the object, in degrees.
    :Param float object_apparent_altitude: Refracted topocentric altitude
        of the object, in degrees.
    :Param float object_geocentric_altitude: Unrefracted geocentric
        altitude
        of the object for the same site and time, in degrees.
    :Param float object_azimuth: Topocentric object azimuth in degrees.
    :Param float sun_true_altitude: Unrefracted topocentric Sun altitude
        in degrees.
    :Param float sun_azimuth: Topocentric Sun azimuth in degrees.
    :Param float topocentric_arcus_visionis: Object minus Sun true altitude
        in degrees, both topocentric.
    :Param float geocentric_arcus_visionis: Geocentric object altitude
        minus
        topocentric Sun true altitude, in degrees.
    :Param float sun_minus_object_azimuth: Sun minus object azimuth in
        degrees,
        without wrapping.
    :Param float arcus_separation: Angle in degrees from the arccosine of
        the product of the cosines of the geocentric arcus visionis and
        the azimuth difference.
    :Param float extinction_coefficient: Total model extinction in
        magnitudes
        per unit air mass.
    :Param float minimum_topocentric_arcus_visionis: Estimated minimum from
        the
        VR model, in degrees. Zero can mean skipped or no minimum found.
    :Param float vr_first_julian_day: First VR visibility estimate, Julian
        day UT.
    :Param float vr_optimum_julian_day: Optimum VR visibility estimate,
        Julian day UT.
    :Param float vr_last_julian_day: Last VR visibility estimate, Julian
        day UT.
    :Param float yallop_best_julian_day: Lunar Yallop estimate, Julian day
        UT.
        Libswe weights Moon and Sun rise or set times by 4 and 5.
    :Param float lunar_crescent_width: Lunar crescent width in degrees.
    :Param float yallop_q: Dimensionless lunar Yallop visibility score.
    :Param float yallop_category: Lunar class, 1 to 6 for A to F. Exact
        category boundaries can leave this at zero.
    :Param float altitude_parallax: Geocentric minus topocentric object
        true
        altitude in degrees.
    :Param float object_magnitude: Apparent visual magnitude of the object.
    :Param float object_rise_set_julian_day: Object rise or set, Julian day
        UT.
    :Param float sun_rise_set_julian_day: Sun rise or set, Julian day UT.
    :Param float rise_set_lag_days: Object minus Sun rise or set time, in
        days.
        Zero when the object has no rise or set.
    :Param float visibility_duration_days: Native VR duration in days.
        Libswe returns zero for a skipped calculation, ``TJD_INVALID``
        for a missing endpoint, or the signed difference between the
        last and first dates when both are present.
    :Param float lunar_crescent_length: Lunar crescent length in degrees.
    :Param float elongation: Body-Sun elongation in degrees. For fixed
        stars,
        libswe copies the arcus separation into this slot.
    :Param float illuminated_percent: Illuminated fraction on a 0 to 100
        scale.
        Libswe uses 100 for fixed stars.

    Azimuths run from north toward east. Events 1 and 4 select rising;
    events 2 and 3 select setting. A missing rise or set can give zero.
    Lunar crescent and Yallop score and category fields are zero for
    other bodies. Unavailable VR and Yallop times can be TJD_INVALID.
    For events 3 and 4, libswe skips the VR window for fixed stars and
    for body IDs from Mars upward. NO_DETAILS and the search method bits
    do not switch the VR method used here. A VR endpoint can be derived
    from the optimum rather than a detected crossing. Check that the
    endpoints are available, near the expected epoch and in chronological
    order. A negative duration cannot be used as elapsed visibility time
    (SWE-013). The 50-slot CAPI buffer's unwritten indices 28 through 49
    are omitted.
    """

    object_true_altitude: float
    object_apparent_altitude: float
    object_geocentric_altitude: float
    object_azimuth: float
    sun_true_altitude: float
    sun_azimuth: float
    topocentric_arcus_visionis: float
    geocentric_arcus_visionis: float
    sun_minus_object_azimuth: float
    arcus_separation: float
    extinction_coefficient: float
    minimum_topocentric_arcus_visionis: float
    vr_first_julian_day: float
    vr_optimum_julian_day: float
    vr_last_julian_day: float
    yallop_best_julian_day: float
    lunar_crescent_width: float
    yallop_q: float
    yallop_category: float
    altitude_parallax: float
    object_magnitude: float
    object_rise_set_julian_day: float
    sun_rise_set_julian_day: float
    rise_set_lag_days: float
    visibility_duration_days: float
    lunar_crescent_length: float
    elongation: float
    illuminated_percent: float


class HeliacalPhenomenaResult(_NamedTuple):
    """Heliacal visibility details at a supplied time and conditions.

    :Args: int return_code, HeliacalPhenomena details,
        AtmosphericConditions atmosphere, ObserverParameters observer,
        str message

    :Param int return_code: Nonnegative libswe status, normally zero.
    :Param HeliacalPhenomena details: The 28 populated native values.
    :Param AtmosphericConditions atmosphere: Four atmospheric values after
        libswe applies defaults and adjustments.
    :Param ObserverParameters observer: Six observer values after libswe
        applies defaults and adjustments.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.

    This describes a supplied time; it does not search for an event.
    """

    return_code: int
    details: HeliacalPhenomena
    atmosphere: AtmosphericConditions
    observer: ObserverParameters
    message: str


class HeliacalSearchResult(_NamedTuple):
    """Heliacal event search status, dates and observing conditions.

    :Args: int return_code, HeliacalVisibilityTimes julian_days,
        AtmosphericConditions atmosphere, ObserverParameters observer,
        str message

    :Param int return_code: Libswe status, normally zero. A value of -2
        indicates an unsuccessful limited search and is returned normally.
    :Param HeliacalVisibilityTimes julian_days: The three native date slots.
    :Param AtmosphericConditions atmosphere: Four atmospheric values after
        libswe applies defaults and adjustments.
    :Param ObserverParameters observer: Six observer values after libswe
        applies defaults and adjustments.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.

    See :func:`swisseph.heliacal_ut` for observing conditions and limits.
    """

    return_code: int
    julian_days: HeliacalVisibilityTimes
    atmosphere: AtmosphericConditions
    observer: ObserverParameters
    message: str


class HeliacalVisibilityTimes(_NamedTuple):
    """Native heliacal search dates as Julian days in UT.

    :Args: float primary_julian_day, float optimum_julian_day, float
        end_julian_day

    :Param float primary_julian_day: Start of a detailed visibility window,
        or the event estimate when the method returns just one date.
        Skipping refinement with ``SE_HELFLAG_NO_DETAILS`` can change
        this estimate in a non-lunar visibility-limit search. The VR
        arcus method can put the refined optimum here. On status -2,
        this can be a search start, an out-of-period candidate or a
        partial result.
    :Param float optimum_julian_day: Optimum of the detailed visibility
        window.
        Zero when the method does not populate this slot.
    :Param float end_julian_day: End of the detailed visibility window.
        Zero
        when the method does not populate this slot.

    Libswe arranges the endpoints for morning and evening events. The
    lunar visibility-limit search can use sunrise or sunset as an
    endpoint and populate all three slots even with
    ``SE_HELFLAG_NO_DETAILS`` (SWE-015).
    Read the status and diagnostic before interpreting a date as a
    visible event. Native slots 3 through 49 are unused and omitted.
    """

    primary_julian_day: float
    optimum_julian_day: float
    end_julian_day: float


class HeliocentricCrossingResult(_NamedTuple):
    """Heliocentric longitude crossing status, time and diagnostic.

    :Args: int return_code, float julian_day, str message

    :Param int return_code: Nonnegative libswe status, normally zero;
        this is not a flag mask.
    :Param float julian_day: Crossing Julian day in TT for
        :func:`swisseph.helio_cross` or UT for
        :func:`swisseph.helio_cross_ut`.
    :Param str message: Original libswe diagnostic, including any ephemeris
        fallback, or an empty string if none was produced.
    """

    return_code: int
    julian_day: float
    message: str


class HorizontalCoordinates(_NamedTuple):
    """Horizontal azimuth and geometric and apparent altitudes.

    :Args: float azimuth, float true_altitude, float apparent_altitude

    :Param float azimuth: Azimuth in degrees, measured from south towards
        west.
    :Param float true_altitude: Geometric altitude above the horizon, in
        degrees.
    :Param float apparent_altitude: Altitude above the horizon in degrees,
        corrected for atmospheric refraction.
    """

    azimuth: float
    true_altitude: float
    apparent_altitude: float


class HouseAngles(_NamedTuple):
    """House angles in native ascmc order, including the reserved slot.

    :Args: float ascendant, float midheaven, float armc, float vertex,
        float equatorial_ascendant, float koch_coascendant, float
        munkasey_coascendant, float polar_ascendant, float reserved_8,
        float sunshine_solar_declination

    :Param float ascendant: Ecliptic longitude of the ascendant. Libswe
        can swap the axes for some systems or polar locations. The first
        cusp need not coincide with the ascendant.
    :Param float midheaven: Ecliptic longitude of the midheaven (MC).
    :Param float armc: Right ascension of the midheaven, measured on the
        equator in the calculation frame.
    :Param float vertex: Ecliptic longitude of the western intersection
        with the prime vertical, using libswe's hemisphere selection.
    :Param float equatorial_ascendant: Ecliptic longitude of the point
        whose right ascension is ARMC plus 90 degrees, equivalent to the
        ascendant at geographic latitude zero.
    :Param float koch_coascendant: Walter Koch's co-ascendant longitude,
        opposite the ascendant calculated using ARMC plus 180 degrees.
    :Param float munkasey_coascendant: Michael Munkasey's co-ascendant
        longitude, calculated as an ascendant at the complementary
        latitude measured from the pole of the observer's hemisphere.
    :Param float polar_ascendant: Munkasey's polar ascendant longitude,
        opposite Koch's co-ascendant.
    :Param float reserved_8: Raw native slot with no defined meaning or unit.
        It can be nonzero in sidereal projections (SWE-028). Retaining it
        keeps the solar declination at index 9.
    :Param float sunshine_solar_declination: Solar declination for
        Sunshine houses, always in degrees. It is zero for other systems
        and may be zero when a solar solution is unavailable. Check the
        result status before interpreting it.

    Indices 0 through 7 use degrees, or radians when requested in
    the date-based extended calls. The calling function and flags
    determine the tropical or sidereal frame and nutation convention.
    """

    ascendant: float
    midheaven: float
    armc: float
    vertex: float
    equatorial_ascendant: float
    koch_coascendant: float
    munkasey_coascendant: float
    polar_ascendant: float
    reserved_8: float
    sunshine_solar_declination: float


class HouseAngleSpeeds(_NamedTuple):
    """Daily motions of the first eight :class:`HouseAngles` fields.

    :Args: float ascendant, float midheaven, float armc, float vertex,
        float equatorial_ascendant, float koch_coascendant, float
        munkasey_coascendant, float polar_ascendant

    :Param float ascendant: Ascendant longitude rate.
    :Param float midheaven: Midheaven longitude rate.
    :Param float armc: Midheaven right ascension rate.
    :Param float vertex: Vertex longitude rate.
    :Param float equatorial_ascendant: Equatorial ascendant longitude rate.
    :Param float koch_coascendant: Koch co-ascendant longitude rate.
    :Param float munkasey_coascendant: Munkasey co-ascendant longitude rate.
    :Param float polar_ascendant: Munkasey polar ascendant longitude rate.

    Rates are in degrees per day, or radians per day when requested in
    ``houses_ex2``. Libswe holds obliquity and Sunshine solar declination
    fixed in the underlying calculation and includes the applicable frame
    motion for sidereal houses. Native indices 8 and 9 are unused and
    omitted. Libswe supplies no Sunshine solar declination rate.
    """

    ascendant: float
    midheaven: float
    armc: float
    vertex: float
    equatorial_ascendant: float
    koch_coascendant: float
    munkasey_coascendant: float
    polar_ascendant: float


class HousePositionResult(_NamedTuple):
    """Fractional house or Gauquelin sector position and diagnostic.

    :Args: float position, str message

    :Param float position: Normally a house position in [1, 13), with the
        fraction locating the object within a house. Gauquelin sectors use
        [1, 37) and are numbered clockwise. Koch may return 0.0 when the
        calculation is impossible, including for circumpolar objects below
        the polar circle.
    :Param str message: Original libswe diagnostic, or an empty
        string if none was produced. Some systems report a simplified
        algorithm. A zero position is returned without a new exception.
    """

    position: float
    message: str


class HousesResult(_NamedTuple):
    """House cusps, additional points and native status.

    :Args: int return_code, tuple[float, ...] cusps, HouseAngles ascmc

    :Param int return_code: Libswe status, zero on success and negative on
        failure. A negative status can accompany Porphyry fallback cusps.
    :Param tuple[float, ...] cusps: Twelve cusps, or 36 entries for a
        Gauquelin request. On success Gauquelin sectors run clockwise.
        On polar fallback the first 12 are Porphyry cusps and the last
        24 are zero. Pythonic ``cusps[0]`` corresponds to native index 1.
    :Param HouseAngles ascmc: Ten named angles in native order,
        including the reserved slot and Sunshine solar declination.

    The calling function and flags determine angular units. Sunshine solar
    declination remains in degrees, including when radians are requested.
    """

    return_code: int
    cusps: tuple[float, ...]
    ascmc: HouseAngles


class HousesWithSpeedsResult(_NamedTuple):
    """House cusps, additional points, speeds and native diagnostic.

    :Args: int return_code, tuple[float, ...] cusps, HouseAngles ascmc,
        tuple[float, ...] cusp_speeds, HouseAngleSpeeds ascmc_speeds,
        str message

    :Param int return_code: Libswe status, zero on success and negative on
        failure. A negative status can accompany Porphyry fallback values.
    :Param tuple[float, ...] cusps: Twelve cusps, or 36 entries for a
        Gauquelin request. On success Gauquelin sectors run clockwise.
        On polar fallback the first 12 are Porphyry cusps and the last
        24 are zero. Pythonic ``cusps[0]`` corresponds to native index 1.
    :Param HouseAngles ascmc: Ten named angles in native order,
        including the reserved slot and Sunshine solar declination.
    :Param tuple[float, ...] cusp_speeds: Daily motions corresponding to
        cusps, with the same Pythonic indexing. For Gauquelin polar
        fallback, the 12 Porphyry rates are followed by 24 zeros.
    :Param HouseAngleSpeeds ascmc_speeds: Eight daily motions corresponding
        to the first eight angles.
    :Param str message: Original libswe diagnostic, or an empty
        string if none was produced.

    Angles and speeds use degrees and degrees per day unless the calling
    function accepts and uses the radians flag. Sunshine solar declination
    remains in degrees.
    """

    return_code: int
    cusps: tuple[float, ...]
    ascmc: HouseAngles
    cusp_speeds: tuple[float, ...]
    ascmc_speeds: HouseAngleSpeeds
    message: str


class JulianDates(_NamedTuple):
    """Julian days for an instant in Terrestrial Time and UT1.

    :Args: float jd_tt, float jd_ut1

    :Param float jd_tt: Julian day in Terrestrial Time (TT), historically
        called Ephemeris Time (ET).
    :Param float jd_ut1: Julian day in Universal Time (UT1).
    """

    jd_tt: float
    jd_ut1: float


class LocalLunarEclipseResult(_NamedTuple):
    """Local lunar eclipse classification, circumstances and diagnostic.

    :Args: int return_flags, LocalLunarEclipseTimes julian_days,
        LunarEclipseAttributes attributes, str message

    :Param int return_flags: Eclipse-type and local visibility flags,
        including flags for visible phases.
    :Param LocalLunarEclipseTimes julian_days: Named native values.
        See :class:`LocalLunarEclipseTimes` for availability and indexing.
    :Param LunarEclipseAttributes attributes: Named native values.
        See :class:`LunarEclipseAttributes` for availability and indexing.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    julian_days: LocalLunarEclipseTimes
    attributes: LunarEclipseAttributes
    message: str


class LocalLunarEclipseTimes(_NamedTuple):
    """Local lunar eclipse dates in Julian days UT.

    :Args: float maximum_julian_day, float reserved_1,
        float partial_begin_julian_day, float
        partial_end_julian_day, float totality_begin_julian_day, float
        totality_end_julian_day, float penumbral_begin_julian_day, float
        penumbral_end_julian_day, float moonrise_julian_day, float
        moonset_julian_day

    :Param float maximum_julian_day: Maximum observable eclipse,
        potentially at moonrise or moonset.
    :Param float reserved_1: Reserved native index 1, retained unchanged.
    :Param float partial_begin_julian_day: Start of the partial (umbral)
        phase.
    :Param float partial_end_julian_day: End of the partial (umbral) phase.
    :Param float totality_begin_julian_day: Start of totality.
    :Param float totality_end_julian_day: End of totality.
    :Param float penumbral_begin_julian_day: Start of the penumbral phase.
    :Param float penumbral_end_julian_day: End of the penumbral phase.
    :Param float moonrise_julian_day: Moonrise during the eclipse.
    :Param float moonset_julian_day: Moonset during the eclipse.

    Zero denotes an unavailable phase or boundary. Libswe can clear
    contacts outside the observable interval and report moonrise or moonset
    separately. Reserved index 1 retains its native value.
    """

    maximum_julian_day: float
    reserved_1: float
    partial_begin_julian_day: float
    partial_end_julian_day: float
    totality_begin_julian_day: float
    totality_end_julian_day: float
    penumbral_begin_julian_day: float
    penumbral_end_julian_day: float
    moonrise_julian_day: float
    moonset_julian_day: float


class LocalOccultationResult(_NamedTuple):
    """Local lunar occultation classification, circumstances and name.

    :Args: int return_flags, LocalOccultationTimes julian_days,
        OccultationAttributes attributes, str or None star_name, str message

    :Param int return_flags: Event type and visibility flags. In one-try
        mode, zero can mean no occultation at the tested conjunction.
    :Param LocalOccultationTimes julian_days: Named native values.
        See :class:`LocalOccultationTimes` for availability and indexing.
    :Param OccultationAttributes attributes: Named native values.
        See :class:`OccultationAttributes` for availability and indexing.
    :Param str or None star_name: Post-call star name, or None for a
        numbered object.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    julian_days: LocalOccultationTimes
    attributes: OccultationAttributes
    star_name: str | None
    message: str


class LocalOccultationTimes(_NamedTuple):
    """Local occultation dates in Julian days UT.

    :Args: float maximum_or_retry_julian_day, float
        first_contact_julian_day, float second_contact_julian_day, float
        third_contact_julian_day, float fourth_contact_julian_day, float
        object_rise_julian_day, float object_set_julian_day

    :Param float maximum_or_retry_julian_day: Time of local maximum, or a
        native retry value for a zero-flag one_try result.
    :Param float first_contact_julian_day: First outer contact of the
        apparent discs.
    :Param float second_contact_julian_day: First inner contact, or zero if
        unavailable.
    :Param float third_contact_julian_day: Last inner contact, or zero if
        unavailable.
    :Param float fourth_contact_julian_day: Last outer contact of the
        apparent discs.
    :Param float object_rise_julian_day: Rise of the occulted object
        between first and fourth contact, when calculated.
    :Param float object_set_julian_day: Set of the occulted object between
        first and fourth contact, when calculated.

    Unwritten and unavailable times are zero. Contact dates can exist when
    the corresponding visibility bit is clear. Indices 7 through 9 of the
    10-slot CAPI buffer are unused and omitted.

    For a point source, first and second contacts coincide, as do third and
    fourth. Daylight flags refer to the Sun. The retry value is a search
    cursor; some native branches compute it before TT-to-UT conversion.
    """

    maximum_or_retry_julian_day: float
    first_contact_julian_day: float
    second_contact_julian_day: float
    third_contact_julian_day: float
    fourth_contact_julian_day: float
    object_rise_julian_day: float
    object_set_julian_day: float


class LocalSolarEclipseResult(_NamedTuple):
    """Local solar eclipse classification, circumstances and diagnostic.

    :Args: int return_flags, LocalSolarEclipseTimes julian_days,
        SolarEclipseAttributes attributes, str message

    :Param int return_flags: Eclipse-type and local visibility flags,
        including flags for maximum and individual contacts.
    :Param LocalSolarEclipseTimes julian_days: Named native values.
        See :class:`LocalSolarEclipseTimes` for availability and indexing.
    :Param SolarEclipseAttributes attributes: Named native values.
        See :class:`SolarEclipseAttributes` for availability and indexing.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    julian_days: LocalSolarEclipseTimes
    attributes: SolarEclipseAttributes
    message: str


class LocalSolarEclipseTimes(_NamedTuple):
    """Local eclipse dates in Julian days UT.

    :Args: float maximum_julian_day, float first_contact_julian_day, float
        second_contact_julian_day, float third_contact_julian_day, float
        fourth_contact_julian_day, float sunrise_julian_day, float
        sunset_julian_day

    :Param float maximum_julian_day: Local observable maximum, potentially
        moved to sunrise or sunset.
    :Param float first_contact_julian_day: First outer contact of the
        apparent discs.
    :Param float second_contact_julian_day: First inner contact, or zero if
        unavailable.
    :Param float third_contact_julian_day: Last inner contact, or zero if
        unavailable.
    :Param float fourth_contact_julian_day: Last outer contact of the
        apparent discs.
    :Param float sunrise_julian_day: Rise of the Sun between first and
        fourth contact, when calculated.
    :Param float sunset_julian_day: Set of the Sun between first and fourth
        contact, when calculated.

    Unwritten and unavailable times are zero. Contact dates can exist when
    the corresponding visibility bit is clear. Indices 7 through 9 of the
    10-slot CAPI buffer are unused and omitted.
    """

    maximum_julian_day: float
    first_contact_julian_day: float
    second_contact_julian_day: float
    third_contact_julian_day: float
    fourth_contact_julian_day: float
    sunrise_julian_day: float
    sunset_julian_day: float


class LongitudeCrossingResult(_NamedTuple):
    """Solar or lunar angular crossing time and native diagnostic.

    :Args: float julian_day, str message

    :Param float julian_day: Crossing Julian day in TT or UT, according to
        the calling function. The target is ecliptic longitude, or right
        ascension when ``SEFLG_EQUATORIAL`` is used.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    julian_day: float
    message: str


class LunarEclipseAttributes(_NamedTuple):
    """Native lunar eclipse magnitude and observing geometry.

    :Args: float umbral_magnitude, float penumbral_magnitude, float
        reserved_2, float reserved_3, float moon_azimuth, float
        moon_true_altitude, float moon_apparent_altitude, float
        distance_from_opposition, float eclipse_magnitude, float
        saros_series, float saros_member

    :Param float umbral_magnitude: Fraction of the Moon's diameter immersed
        in Earth's umbra. Zero for a solely penumbral event.
    :Param float penumbral_magnitude: Native fraction of the Moon's
        diameter immersed in Earth's penumbra. Can be negative outside
        eclipse.
    :Param float reserved_2: Reserved native index 2, retained unchanged.
    :Param float reserved_3: Reserved native index 3, retained unchanged.
    :Param float moon_azimuth: Topocentric Moon azimuth, degrees from south
        through west. Zero if no site was supplied.
    :Param float moon_true_altitude: Unrefracted topocentric Moon altitude
        in degrees. Zero if no site was supplied.
    :Param float moon_apparent_altitude: Refracted topocentric Moon
        altitude in degrees. Zero if no site was supplied.
    :Param float distance_from_opposition: Geocentric angular distance from
        exact opposition in degrees. Left at zero without an eclipse.
    :Param float eclipse_magnitude: Duplicate of umbral magnitude at native
        index 8.
    :Param float saros_series: Lunar Saros series number, or -99999999 when
        unavailable.
    :Param float saros_member: Lunar Saros member number, or -99999999 when
        unavailable.

    Native indices 2 and 3 are reserved and retained. Trailing indices
    11 through 19 are omitted. A supplied site can suppress
    the return flags when the Moon is below the horizon while leaving these
    values available.
    """

    umbral_magnitude: float
    penumbral_magnitude: float
    reserved_2: float
    reserved_3: float
    moon_azimuth: float
    moon_true_altitude: float
    moon_apparent_altitude: float
    distance_from_opposition: float
    eclipse_magnitude: float
    saros_series: float
    saros_member: float


class LunarEclipseCircumstances(_NamedTuple):
    """Lunar eclipse classification, attributes and native diagnostic.

    :Args: int return_flags, LunarEclipseAttributes attributes, str message

    :Param int return_flags: Lunar eclipse-type flags. Zero means no
        eclipse or, for a supplied site, that the Moon's apparent altitude
        is at or below the horizon. Attributes and message remain available.
    :Param LunarEclipseAttributes attributes: Named native values.
        See :class:`LunarEclipseAttributes` for availability and indexing.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    attributes: LunarEclipseAttributes
    message: str


class LunarEclipseSearchResult(_NamedTuple):
    """Global lunar eclipse classification, times and diagnostic.

    :Args: int return_flags, LunarEclipseTimes julian_days, str message

    :Param int return_flags: Eclipse-type flags returned by libswe, such
        as total, partial or penumbral.
    :Param LunarEclipseTimes julian_days: Named native values.
        See :class:`LunarEclipseTimes` for availability and indexing.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    julian_days: LunarEclipseTimes
    message: str


class LunarEclipseTimes(_NamedTuple):
    """Global lunar eclipse dates in Julian days UT.

    :Args: float maximum_julian_day, float reserved_1,
        float partial_begin_julian_day, float
        partial_end_julian_day, float totality_begin_julian_day, float
        totality_end_julian_day, float penumbral_begin_julian_day, float
        penumbral_end_julian_day

    :Param float maximum_julian_day: Global maximum eclipse.
    :Param float reserved_1: Reserved native index 1, retained unchanged.
    :Param float partial_begin_julian_day: Start of the partial (umbral)
        phase.
    :Param float partial_end_julian_day: End of the partial (umbral) phase.
    :Param float totality_begin_julian_day: Start of totality.
    :Param float totality_end_julian_day: End of totality.
    :Param float penumbral_begin_julian_day: Start of the penumbral phase.
    :Param float penumbral_end_julian_day: End of the penumbral phase.

    Zero denotes an unavailable phase or boundary. Reserved index 1
    retains its native value. Trailing indices 8 and 9 are omitted.
    """

    maximum_julian_day: float
    reserved_1: float
    partial_begin_julian_day: float
    partial_end_julian_day: float
    totality_begin_julian_day: float
    totality_end_julian_day: float
    penumbral_begin_julian_day: float
    penumbral_end_julian_day: float


class LunarNodeCrossingResult(_NamedTuple):
    """Lunar ecliptic crossing time, position and native diagnostic.

    :Args: float julian_day, float longitude, float latitude, str message

    :Param float julian_day: Crossing Julian day in TT for
        :func:`swisseph.mooncross_node` or UT for
        :func:`swisseph.mooncross_node_ut`.
    :Param float longitude: Lunar ecliptic longitude at the crossing, in
        degrees.
    :Param float latitude: Lunar ecliptic latitude at the crossing, in
        degrees, within one milliarcsecond of zero.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    julian_day: float
    longitude: float
    latitude: float
    message: str


class NodesApsidesResult(_NamedTuple):
    """Orbital node and apsis positions, status and diagnostic.

    :Args: int return_code, ascending_node,
        descending_node, periapsis,
        apoapsis_or_second_focus, str message

    :Param int return_code: Nonnegative libswe status, normally zero;
        this is not a flag mask.
    :Param ascending_node: Six position and speed values
        for the ascending node.
    :Param descending_node: Six position and speed values
        for the descending node.
    :Param periapsis: Six position and speed values for
        periapsis.
    :Param apoapsis_or_second_focus: Six values for the
        apoapsis, or the second orbital focus with ``SE_NODBIT_FOPOINT``.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.

    Position representation, frame, units and speed components depend on
    the requested flags; see the calling function for details.
    """

    return_code: int
    ascending_node: PositionCoordinates
    descending_node: PositionCoordinates
    periapsis: PositionCoordinates
    apoapsis_or_second_focus: PositionCoordinates
    message: str


class ObliquityNutation(_NamedTuple):
    """Obliquity of the ecliptic and nutation at the calculation date.

    :Args: float true_obliquity, float mean_obliquity,
        float nutation_longitude, float nutation_obliquity

    :Param float true_obliquity: Mean obliquity plus nutation in obliquity.
    :Param float mean_obliquity: Obliquity of the mean ecliptic at the
        calculation date.
    :Param float nutation_longitude: Nutation in ecliptic longitude.
    :Param float nutation_obliquity: Nutation in obliquity.

    All angles are in degrees or, with ``SEFLG_RADIANS``, radians. The
    fields correspond to native indices 0 through 3. Libswe does not
    calculate rates or other output values for this body identifier.
    """

    true_obliquity: float
    mean_obliquity: float
    nutation_longitude: float
    nutation_obliquity: float


class ObserverParameters(_NamedTuple):
    """Observer inputs and post-call values for heliacal calculations.

    :Args: float age, float visual_acuity, float binocular,
        float magnification, float aperture, float transmission

    :Param float age: Observer age in years. Zero requests 36.
    :Param float visual_acuity: Snellen ratio. Zero requests 1, normal
        acuity.
    :Param float binocular: Zero for monocular vision, 1 for binocular
        vision. The optical model treats any nonzero value as binocular.
    :Param float magnification: Optical magnification. Zero selects
        binocular naked-eye viewing and sets both fields to 1. A value
        of 1 selects naked-eye viewing.
    :Param float aperture: Optical aperture diameter in millimeters.
    :Param float transmission: Optical transmission as a fraction.

    Without ``SE_HELFLAG_OPTICAL_PARAMS``, libswe clears the last four
    fields before applying binocular naked-eye defaults. At magnification
    1, the optical model uses pupil diameter and full transmission
    internally without writing them back to the last two fields.
    """

    age: float
    visual_acuity: float
    binocular: float
    magnification: float
    aperture: float
    transmission: float


class OccultationAttributes(_NamedTuple):
    """Native occultation attributes in native index order.

    :Args: float diameter_magnitude, float moon_to_object_diameter_ratio,
        float obscuration, float core_shadow_diameter_km, float
        object_azimuth, float object_true_altitude, float
        object_apparent_altitude, float moon_object_separation, float
        nasa_magnitude, float saros_series, float saros_member

    :Param float diameter_magnitude: Linear magnitude from the apparent
        Moon and occulted object radii and their center separation. It is
        dimensionless and is not clipped to [0, 1]. Libswe uses 1 for a
        point source.
    :Param float moon_to_object_diameter_ratio: Ratio of the apparent lunar
        diameter to that of the occulted object. Zero for a zero-radius
        target.
    :Param float obscuration: Normally the fraction covered for partial
        overlap. For total or annular phases, the apparent area of the
        lunar disc divided by that of the object. This exceeds 1 in
        totality for a finite disc (SWE-016). Libswe uses 1 for a
        point source.
        See :ref:`occultation-magnitude` for the formulas.
    :Param float core_shadow_diameter_km: Signed core-shadow diameter in
        kilometers. Negative denotes an umbral core and positive an
        antumbral core when a central or maximum shadow solution exists.
        Consult the event flags.
    :Param float object_azimuth: Topocentric azimuth of the occulted
        object, in degrees from south through west.
    :Param float object_true_altitude: Unrefracted topocentric altitude of
        the occulted object, in degrees.
    :Param float object_apparent_altitude: Refracted topocentric altitude
        of the occulted object, in degrees.
    :Param float moon_object_separation: Angular separation of the Moon and
        occulted object centers in degrees.
    :Param float nasa_magnitude: Solar eclipse magnitude. It uses the
        linear magnitude for partial geometry and the diameter ratio for
        total or annular geometry.
    :Param float saros_series: Solar Saros series number, or -99999999 when
        a lookup yields no series.
    :Param float saros_member: Solar Saros member number, or -99999999 when
        unavailable.

    All values retain their native meanings and may be partial or lack
    event significance when no event was returned. CAPI slots 11 through 19
    are unwritten and omitted.

    NASA magnitude and Saros are calculated only for the Sun. Other objects
    leave these slots zero in CAPI. A zero-flag one_try result can retain
    circumstances evaluated during the unsuccessful search. With zero
    flags, ``lun_occult_where`` can report an obscuration of 1.0 as a
    placeholder (SWE-016).
    """

    diameter_magnitude: float
    moon_to_object_diameter_ratio: float
    obscuration: float
    core_shadow_diameter_km: float
    object_azimuth: float
    object_true_altitude: float
    object_apparent_altitude: float
    moon_object_separation: float
    nasa_magnitude: float
    saros_series: float
    saros_member: float


class OccultationLocation(_NamedTuple):
    """Lunar occultation location, classification and native diagnostic.

    :Args: int return_flags, ShadowLocation geopos,
        OccultationAttributes attributes, str or None star_name, str message

    :Param int return_flags: Event type and centrality flags. Zero means
        no occultation occurs at the requested time.
    :Param ShadowLocation geopos: Named native values.
        See :class:`ShadowLocation` for availability and indexing.
    :Param OccultationAttributes attributes: Named native values.
        See :class:`OccultationAttributes` for availability and indexing.
    :Param str or None star_name: Post-call star name, or None for a
        numbered object.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    geopos: ShadowLocation
    attributes: OccultationAttributes
    star_name: str | None
    message: str


class OrbitalDistanceResult(_NamedTuple):
    """Orbital distance estimates and the original libswe diagnostic.

    :Args: int return_code, float maximum, float minimum, float current,
        str message

    :Param int return_code: Nonnegative libswe status, normally zero;
        this is not a mask of effective flags.
    :Param float maximum: Estimated maximum distance in astronomical
        units (AU), based on the instantaneous osculating orbit or orbits.
    :Param float minimum: Estimated minimum distance in AU, based on the
        same orbit or orbits; the search can rarely miss the global minimum.
    :Param float current: Distance in AU at the requested epoch, derived
        from the osculating elements.
    :Param str message: Original libswe diagnostic, or an empty string
        if none was produced.

    The selected centre determines how the distances are calculated; see
    :func:`swisseph.orbit_max_min_true_distance` for details.
    """

    return_code: int
    maximum: float
    minimum: float
    current: float
    message: str


class OrbitalElements(_NamedTuple):
    """Osculating orbital elements in the mean J2000 ecliptic and equinox.

    :Args: float semimajor_axis, float eccentricity, float inclination,
        float ascending_node_longitude, float argument_of_periapsis,
        float periapsis_longitude, float mean_anomaly, float true_anomaly,
        float eccentric_anomaly, float mean_longitude, float
        sidereal_period, float mean_daily_motion, float tropical_period,
        float synodic_period, float periapsis_julian_day, float
        periapsis_distance, float apoapsis_distance

    :Param float semimajor_axis: Semimajor axis in astronomical units (AU).
    :Param float eccentricity: Dimensionless orbital eccentricity.
    :Param float inclination: Orbit inclination to the reference ecliptic
        in degrees.
    :Param float ascending_node_longitude: Ecliptic longitude of the
        ascending node in degrees.
    :Param float argument_of_periapsis: Angle in the orbital plane from the
        ascending node to periapsis, in degrees.
    :Param float periapsis_longitude: Node longitude plus argument of
        periapsis modulo 360 degrees. It is a formal orbital longitude,
        distinct from the ecliptic projection of periapsis.
    :Param float mean_anomaly: Mean anomaly at the input epoch in degrees.
    :Param float true_anomaly: Angle at the orbital focus from periapsis to
        the body at the input epoch, in degrees.
    :Param float eccentric_anomaly: Eccentric anomaly at the input epoch
        in degrees, the auxiliary angle of the Kepler ellipse.
    :Param float mean_longitude: Periapsis longitude plus mean anomaly at
        the input epoch, modulo 360 degrees.
    :Param float sidereal_period: Sidereal orbital period in tropical years.
    :Param float mean_daily_motion: Mean motion in degrees per day.
    :Param float tropical_period: Tropical orbital period in tropical years.
    :Param float synodic_period: Signed synodic period in days. Negative
        for the Moon and bodies moving faster than the reference mean
        motion of Earth. Libswe returns zero for Earth.
    :Param float periapsis_julian_day: Estimated periapsis passage in TT,
        computed by subtracting mean anomaly divided by mean daily motion
        from the input Julian day.
    :Param float periapsis_distance: Distance from orbital focus to
        periapsis in AU.
    :Param float apoapsis_distance: Distance from orbital focus to
        apoapsis in AU.

    These 17 values describe the instantaneous two-body orbit. Degenerate
    elements may be undefined. The lunar orbit is particularly poorly
    approximated. Libswe advises against using these elements to calculate
    ephemerides. See :func:`swisseph.get_orbital_elements` for the center
    selection. Native buffer indices 17 through 49 are unused and omitted.
    """

    semimajor_axis: float
    eccentricity: float
    inclination: float
    ascending_node_longitude: float
    argument_of_periapsis: float
    periapsis_longitude: float
    mean_anomaly: float
    true_anomaly: float
    eccentric_anomaly: float
    mean_longitude: float
    sidereal_period: float
    mean_daily_motion: float
    tropical_period: float
    synodic_period: float
    periapsis_julian_day: float
    periapsis_distance: float
    apoapsis_distance: float


class OrbitalElementsResult(_NamedTuple):
    """Osculating orbital elements, native status and diagnostic.

    :Args: int return_code, OrbitalElements elements, str message

    :Param int return_code: Nonnegative libswe status, normally zero;
        this is not a flag mask.
    :Param OrbitalElements elements: The 17 populated orbital elements
        in native order.
    :Param str message: Original libswe diagnostic, including any ephemeris
        fallback, or an empty string if none was produced.
    """

    return_code: int
    elements: OrbitalElements
    message: str


class PhenomenaResult(_NamedTuple):
    """Planetary phenomena, returned flags and native diagnostic.

    :Args: int return_flags, PlanetaryPhenomena attributes, str message

    :Param int return_flags: Native mask. Libswe filters the request and
        adjusts its ephemeris bits from the first body calculation.
        The TT call can omit the implicit default ephemeris bit.
    :Param PlanetaryPhenomena attributes: The six native phenomena fields.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    attributes: PlanetaryPhenomena
    message: str


class PlanetaryPhenomena(_NamedTuple):
    """Visibility and illumination quantities for a solar system body.

    :Args: float phase_angle, float illuminated_fraction, float elongation,
        float apparent_diameter, float magnitude, float lunar_parallax

    :Param float phase_angle: Observer-body-Sun angle in degrees.
    :Param float illuminated_fraction: Illuminated fraction of the disc,
        dimensionless.
    :Param float elongation: Angular separation from the Sun as seen
        from the observer, in degrees. Left at zero for the Sun and Earth.
    :Param float apparent_diameter: Angular diameter of the disc in
        degrees. The native inside-radius convention can return 180 for
        Earth. A missing diameter model can yield zero.
    :Param float magnitude: Apparent visual magnitude. A missing magnitude
        model can yield zero. The lunar model approximates magnitude from
        phase angle and distances.
    :Param float lunar_parallax: Lunar horizontal parallax in degrees.
        With ``SEFLG_TOPOCTR``, this is the angular separation between
        the geocentric and topocentric lunar directions. Left at zero for
        bodies other than the Moon.

    Libswe leaves the phase angle and illuminated fraction at zero for the
    Sun, Earth, mean and true lunar nodes, and mean and osculating lunar
    apogees. These zeros do not imply a measured phase. The TT and UT
    entry points use the same layout. Native indices 6 through 19 are
    cleared but contain no phenomena values and are omitted.
    """

    phase_angle: float
    illuminated_fraction: float
    elongation: float
    apparent_diameter: float
    magnitude: float
    lunar_parallax: float


class RefractionDetails(_NamedTuple):
    """Extended refraction details in degrees, in native index order.

    :Args: float true_altitude, float apparent_altitude, float refraction,
        float horizon_dip

    :Param float true_altitude: Unrefracted altitude measured from the
        geometric horizon.
    :Param float apparent_altitude: Refracted altitude measured from the
        geometric horizon.
    :Param float refraction: Native correction added to true altitude
        or subtracted from apparent altitude.
    :Param float horizon_dip: Signed altitude of the ideal horizon,
        normally nonpositive. Atmospheric inputs can produce NaN.

    When the native detail branch does not apply refraction, both
    altitude fields repeat the input and the correction is zero.
    At apparent altitude equal to the dip the scalar conversion can
    still differ from these details (SWE-012). Native buffer indices
    4 through 19 are unwritten and omitted.
    """

    true_altitude: float
    apparent_altitude: float
    refraction: float
    horizon_dip: float


class RefractionResult(_NamedTuple):
    """Extended refraction conversion and native detail values.

    :Args: float converted_altitude, RefractionDetails details

    :Param float converted_altitude: Converted altitude in degrees, or the
        input altitude when libswe does not apply a conversion.
    :Param RefractionDetails details: Four native values in degrees.
        For apparent-to-true conversion at the exact horizon dip, use
        ``converted_altitude``. The native ``details.true_altitude`` can
        repeat the apparent altitude (SWE-012).
    """

    converted_altitude: float
    details: RefractionDetails


class RiseTransitResult(_NamedTuple):
    """Rise, set or meridian transit status and event details.

    :Args: int return_code, float julian_day, str or None star_name,
        str message

    :Param int return_code: Zero for an event, or -2 if libswe found no
        requested rise or set within about one day after the start time.
        Circumpolarity is one possible cause (SWE-025).
    :Param float julian_day: Event Julian day in Universal Time (UT) on
        success. The wrapper initializes the native output to zero.
        Interpret this date as an event time only on success.
    :Param str or None star_name: Star name returned by libswe, or None
        when the input identified a numbered body.
    :Param str message: Original libswe diagnostic, or an empty string
        if none was produced.
    """

    return_code: int
    julian_day: float
    star_name: str | None
    message: str


class ShadowLocation(_NamedTuple):
    """Position of the central or maximum shadow point.

    :Args: float longitude, float latitude

    :Param float longitude: Geographic longitude in degrees, east positive.
    :Param float latitude: Geographic latitude in degrees, north positive.

    Only native indices 0 and 1 are calculated. CAPI also returns eight
    unused slots for umbral and penumbral limits. The position has no
    elevation field. With zero event flags it need not identify an eclipse
    or occultation.
    """

    longitude: float
    latitude: float


class SolarEclipseAttributes(_NamedTuple):
    """Native eclipse attributes in native index order.

    :Args: float diameter_magnitude, float moon_to_sun_diameter_ratio,
        float obscuration, float core_shadow_diameter_km, float
        sun_azimuth, float sun_true_altitude, float sun_apparent_altitude,
        float moon_sun_separation, float nasa_magnitude, float
        saros_series, float saros_member

    :Param float diameter_magnitude: Linear magnitude from the apparent
        Moon and Sun radii and their center separation. It is dimensionless
        and is not clipped to [0, 1].
    :Param float moon_to_sun_diameter_ratio: Ratio of the apparent lunar
        diameter to that of the Sun.
    :Param float obscuration: Normally the fraction covered for partial
        overlap. For total or annular phases, the apparent area of the
        lunar disc divided by that of the Sun. This exceeds 1 in
        totality for a finite disc (SWE-016).
        See :ref:`occultation-magnitude` for the formulas.
    :Param float core_shadow_diameter_km: Signed core-shadow diameter in
        kilometers. Negative denotes an umbral core and positive an
        antumbral core when a central or maximum shadow solution exists.
        Consult the event flags.
    :Param float sun_azimuth: Topocentric azimuth of the Sun, in degrees
        from south through west.
    :Param float sun_true_altitude: Unrefracted topocentric altitude of the
        Sun, in degrees.
    :Param float sun_apparent_altitude: Refracted topocentric altitude of
        the Sun, in degrees.
    :Param float moon_sun_separation: Angular separation of the Moon and
        Sun centers in degrees.
    :Param float nasa_magnitude: Solar eclipse magnitude. It uses the
        linear magnitude for partial geometry and the diameter ratio for
        total or annular geometry.
    :Param float saros_series: Solar Saros series number, or -99999999 when
        a lookup yields no series.
    :Param float saros_member: Solar Saros member number, or -99999999 when
        unavailable.

    All values retain their native meanings and may be partial or lack
    event significance when no event was returned. CAPI slots 11 through 19
    are unwritten and omitted.

    With zero flags, ``sol_eclipse_where`` can report an obscuration
    of 1.0 as a placeholder (SWE-016).

    For a zero-flag sol_eclipse_how result, libswe clears indices 0 through
    3 and 8 through 10 but preserves horizontal coordinates and separation.
    """

    diameter_magnitude: float
    moon_to_sun_diameter_ratio: float
    obscuration: float
    core_shadow_diameter_km: float
    sun_azimuth: float
    sun_true_altitude: float
    sun_apparent_altitude: float
    moon_sun_separation: float
    nasa_magnitude: float
    saros_series: float
    saros_member: float


class SolarEclipseCircumstances(_NamedTuple):
    """Local solar eclipse classification, attributes and diagnostic.

    :Args: int return_flags, SolarEclipseAttributes attributes, str message

    :Param int return_flags: Eclipse type and centrality flags. Zero means
        no eclipse is visible at the site and time, including when the
        Sun's apparent altitude is at or below the horizon.
    :Param SolarEclipseAttributes attributes: Named native values.
        See :class:`SolarEclipseAttributes` for availability and indexing.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    attributes: SolarEclipseAttributes
    message: str


class SolarEclipseLocation(_NamedTuple):
    """Solar eclipse location, classification, attributes and diagnostic.

    :Args: int return_flags, ShadowLocation geopos,
        SolarEclipseAttributes attributes, str message

    :Param int return_flags: Eclipse type and centrality flags. Zero means
        no solar eclipse occurs at the requested time.
    :Param ShadowLocation geopos: Named native values.
        See :class:`ShadowLocation` for availability and indexing.
    :Param SolarEclipseAttributes attributes: Named native values.
        See :class:`SolarEclipseAttributes` for availability and indexing.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    geopos: ShadowLocation
    attributes: SolarEclipseAttributes
    message: str


class SolarEclipseSearchResult(_NamedTuple):
    """Global solar eclipse classification, times and diagnostic.

    :Args: int return_flags, GlobalSolarEclipseTimes julian_days,
        str message

    :Param int return_flags: Eclipse-type and centrality flags returned
        by libswe.
    :Param GlobalSolarEclipseTimes julian_days: Named native values.
        See :class:`GlobalSolarEclipseTimes` for availability and indexing.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_flags: int
    julian_days: GlobalSolarEclipseTimes
    message: str


class SolarTimeResult(_NamedTuple):
    """Local solar-time conversion and original libswe diagnostic.

    :Args: int return_code, float julian_day, str message

    :Param int return_code: Nonnegative status returned by libswe.
    :Param float julian_day: Julian day in the destination local solar
        time scale, determined by the calling conversion function.
    :Param str message: Original libswe diagnostic, or an empty string
        if none was produced.
    """

    return_code: int
    julian_day: float
    message: str


class SphericalCoordinates(_NamedTuple):
    """Longitude, latitude, distance and their ephemeris rates.

    :Args: float longitude, float latitude, float distance,
        float longitude_speed, float latitude_speed, float radial_speed

    :Param float longitude: Longitude in degrees or radians.
    :Param float latitude: Latitude in the same angular unit.
    :Param float distance: Distance from the origin in AU.
    :Param float longitude_speed: Longitude rate in degrees or radians
        per day.
    :Param float latitude_speed: Latitude rate in the same unit per day.
    :Param float radial_speed: Distance rate in AU per day.

    The reference plane is normally ecliptic. A sidereal projection can
    select another plane or longitude origin. See the calling function
    and its flags for the units and reference conventions. Rate slots
    retain native zeros when rates were omitted or are zero.
    """

    longitude: float
    latitude: float
    distance: float
    longitude_speed: float
    latitude_speed: float
    radial_speed: float


_RawCoordinates: _TypeAlias = tuple[float, float, float, float, float, float]

#: Position vector of a body, fixed star, node or apsis. The class depends
#: on the flags: CartesianCoordinates with SEFLG_XYZ, EquatorialCoordinates
#: with SEFLG_EQUATORIAL unless the function documents an exception, and
#: SphericalCoordinates otherwise.
PositionCoordinates: _TypeAlias = (
    SphericalCoordinates | EquatorialCoordinates | CartesianCoordinates
)


class SplitDegreesResult(_NamedTuple):
    """An angle split into degrees, arcminutes, arcseconds and a marker.

    :Args: int degrees, int minutes, int seconds, float second_fraction,
        int sign_or_sector

    :Param int degrees: Whole degrees after any selected sector reduction
        and rounding.
    :Param int minutes: Whole arcminutes after any selected rounding.
    :Param int seconds: Whole arcseconds after any selected rounding.
    :Param float second_fraction: Fractional arcsecond when unrounded, or
        zero when rounding is requested.
    :Param int sign_or_sector: +1 or -1 in ordinary mode; in zodiacal or
        nakshatra mode, a zero-based sector index. For negative angles,
        libswe skips the nakshatra branch; zodiacal mode replaces the sign
        with its sector index.

    Rounding and sector-boundary behavior depends on the flags. Angles are
    not generally normalized to a revolution. See
    :func:`swisseph.split_deg`.
    """

    degrees: int
    minutes: int
    seconds: int
    second_fraction: float
    sign_or_sector: int


class TimeEquationResult(_NamedTuple):
    """Equation of time and original libswe diagnostic.

    :Args: int return_code, float equation_days, str message

    :Param int return_code: Nonnegative status returned by libswe.
    :Param float equation_days: Local apparent time minus local mean time,
        expressed in days. Multiply by 1440 to obtain minutes.
    :Param str message: Original libswe diagnostic, or an empty string
        if none was produced.
    """

    return_code: int
    equation_days: float
    message: str


class UtcToJdResult(_NamedTuple):
    """UTC conversion status, Julian days and libswe diagnostic.

    :Args: int return_code, JulianDates julian_days, str message

    :Param int return_code: Nonnegative status returned by libswe.
    :Param JulianDates julian_days: Julian days in TT and UT1.
    :Param str message: Original libswe diagnostic, or an empty string
        if none was produced.
    """

    return_code: int
    julian_days: JulianDates
    message: str


class VisibilityDetails(_NamedTuple):
    """Visual magnitude threshold and observing geometry.

    :Args: float limiting_magnitude, float object_true_altitude, float
        object_azimuth, float sun_true_altitude, float sun_azimuth, float
        moon_true_altitude, float moon_azimuth, float object_magnitude

    :Param float limiting_magnitude: Limiting visual magnitude. The model
        predicts
        visibility if this exceeds the object magnitude. With status -2,
        this is the sentinel -100 and the other slots are zero.
    :Param float object_true_altitude: Unrefracted topocentric object
        altitude.
    :Param float object_azimuth: Topocentric object azimuth.
    :Param float sun_true_altitude: Unrefracted topocentric Sun altitude.
    :Param float sun_azimuth: Topocentric Sun azimuth.
    :Param float moon_true_altitude: Unrefracted topocentric Moon altitude.
    :Param float moon_azimuth: Topocentric Moon azimuth.
    :Param float object_magnitude: Apparent visual magnitude of the target.

    All angles are in degrees. Azimuths run from north toward east.
    VISLIM_DARK substitutes altitude -90 and azimuth 0 for both the
    Sun and Moon. VISLIM_NOMOON makes that substitution for the Moon,
    as does observing the Moon itself. The 10-slot CAPI buffer's
    unwritten indices 8 and 9 are omitted.
    """

    limiting_magnitude: float
    object_true_altitude: float
    object_azimuth: float
    sun_true_altitude: float
    sun_azimuth: float
    moon_true_altitude: float
    moon_azimuth: float
    object_magnitude: float


class VisibilityLimitResult(_NamedTuple):
    """Limiting visual magnitude, status and observing conditions.

    :Args: int return_code, VisibilityDetails details, str object_name,
        AtmosphericConditions atmosphere, ObserverParameters observer,
        str message

    :Param int return_code: Native status. A value of -2 means the object
        is below the horizon. Test masks only on nonnegative codes.
        Zero indicates photopic vision and ``SE_SCOTOPIC_FLAG`` (1) indicates
        scotopic vision. The bundled libswe leaves ``SE_MIXEDOPIC_FLAG`` (2)
        unset on success, even near the transition (SWE-014).
    :Param VisibilityDetails details: The eight native visibility slots.
    :Param str object_name: Object name after libswe's changes.
    :Param AtmosphericConditions atmosphere: Four atmospheric values after
        libswe applies defaults and adjustments.
    :Param ObserverParameters observer: Six observer values after libswe
        applies defaults and adjustments.
    :Param str message: Original libswe diagnostic, or an empty string if
        none was produced.
    """

    return_code: int
    details: VisibilityDetails
    object_name: str
    atmosphere: AtmosphericConditions
    observer: ObserverParameters
    message: str
