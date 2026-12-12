# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Heliacal events and visibility."""

from __future__ import annotations

from collections.abc import Iterable
from typing import SupportsIndex

from . import capi as _capi
from . import constants
from . import types
from .types import FloatLike
from ._errors import SwissEphemerisError
from ._validation import (
    _check_geopos,
    _finite_float,
    _float_items,
    _geopos_items,
    _integer,
    _leading_items,
    _real_float,
)


def _heliacal_inputs(
    geopos: Iterable[FloatLike],
    atmosphere: Iterable[FloatLike],
    observer: Iterable[FloatLike],
    *,
    check_altitude: bool = False,
) -> tuple[tuple[float, ...], tuple[float, ...], tuple[float, ...]]:
    # CAPI also requires finite values; checking here names the Python
    # arguments in the message.
    geopos = _float_items(_geopos_items(geopos), "geopos")
    atmosphere = _float_items(_leading_items(atmosphere, "atmosphere", 4), "atmosphere")
    observer = _float_items(_leading_items(observer, "observer", 6), "observer")
    _check_geopos(geopos, altitude=check_altitude)
    return geopos, atmosphere, observer


def heliacal_angle(
    tjd_ut: FloatLike,
    geopos: Iterable[FloatLike],
    magnitude: FloatLike,
    object_azimuth: FloatLike,
    sun_azimuth: FloatLike,
    moon_azimuth: FloatLike,
    moon_altitude: FloatLike,
    *,
    atmosphere: Iterable[FloatLike] = (0.0, 0.0, 0.0, 0.0),
    observer: Iterable[FloatLike] = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.HeliacalAngleResult:
    """Calculate the minimum topocentric arcus visionis and associated
    altitudes.

    :Args: float tjd_ut, seq geopos, float magnitude, float object_azimuth,
        float sun_azimuth, float moon_azimuth, float moon_altitude, seq
        atmosphere=(0.0, 0.0, 0.0, 0.0), seq observer=(0.0, 0.0, 0.0, 0.0,
        0.0, 0.0), int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param geopos: Sequence or other iterable of at least three finite
        numbers: geographic longitude in degrees east positive, latitude in
        degrees north positive from -90 to 90, and altitude in meters above
        sea level from -500 to 25000. Additional items are ignored.
    :Type geopos: iterable of float
    :Param float magnitude: Finite visual magnitude of the object.
    :Param float object_azimuth: Finite object azimuth in degrees from north
        toward east.
    :Param float sun_azimuth: Finite Sun azimuth in degrees from north
        toward east.
    :Param float moon_azimuth: Finite Moon azimuth in degrees from north
        toward east.
    :Param float moon_altitude: Finite Moon altitude above the horizon in
        degrees.
    :Param atmosphere: Keyword-only sequence or other iterable of at least
        four finite numbers: pressure in mbar (hPa), temperature in degrees
        Celsius, relative humidity in percent and visibility. Visibility >=
        1 is meteorological range in km; between 0 and 1 it is extinction
        coefficient; zero lets libswe derive it. Nonpositive pressure
        requests an altitude estimate; then zero temperature and humidity
        request defaults. Extra items are ignored; default is four zeros.
        See :class:`swisseph.types.AtmosphericConditions`.
    :Type atmosphere: iterable of float
    :Param observer: Keyword-only sequence or other iterable of at least six
        finite numbers:
        observer age in years, Snellen acuity, binocular flag (0 monocular,
        1 binocular), optical magnification, aperture in mm and optical
        transmission. Zero age and acuity default to 36 and 1; zero
        magnification selects binocular naked eye. The last four are
        relevant with ``SE_HELFLAG_OPTICAL_PARAMS``. Extra items are
        ignored; default is six zeros.
        See :class:`swisseph.types.ObserverParameters`.
    :Type observer: iterable of float
    :Param int flags: Keyword-only ephemeris and heliacal options; default
        ``SEFLG_SWIEPH``. Options include ``SE_HELFLAG_OPTICAL_PARAMS`` and
        the photopic and scotopic vision flags.
    :Return: Native status, :class:`swisseph.types.HeliacalAngles`,
        post-call :class:`swisseph.types.AtmosphericConditions` and
        :class:`swisseph.types.ObserverParameters`, and the native diagnostic
        or an empty string.
    :Rtype: swisseph.types.HeliacalAngleResult
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        exception preserves angles in ``xx``, post-call arrays in
        ``atmosphere`` and ``observer``, and status and message in
        ``return_code`` and ``serr``.
    :Raises TypeError: If an argument has an incompatible type or a sequence
        is too short.
    :Raises ValueError: If a number is non-finite, the date is outside the
        safe native range, latitude is outside [-90, 90], or altitude is
        outside [-500, 25000] meters.
    :Raises OverflowError: If an argument exceeds its C type range.

    Libswe may change tidal acceleration; the change persists after the
    call.
    """
    values = [
        _finite_float(value, name)
        for name, value in (("tjd_ut", tjd_ut), ("magnitude", magnitude),
                            ("object_azimuth", object_azimuth), ("sun_azimuth", sun_azimuth),
                            ("moon_azimuth", moon_azimuth), ("moon_altitude", moon_altitude))
    ]
    geo, atm, obs = _heliacal_inputs(
        geopos, atmosphere, observer, check_altitude=True
    )
    code, angles, atm_out, obs_out, message = _capi.swe_heliacal_angle(
        values[0], geo, atm, obs, flags, *values[1:]
    )
    if code < 0:
        error = SwissEphemerisError("heliacal_angle", code, angles, message)
        error.atmosphere = atm_out
        error.observer = obs_out
        raise error
    return types.HeliacalAngleResult(
        code, types.HeliacalAngles(*angles),
        types.AtmosphericConditions(*atm_out),
        types.ObserverParameters(*obs_out),
        message,
    )


def heliacal_pheno_ut(
    tjd_ut: FloatLike,
    geopos: Iterable[FloatLike],
    objectname: str,
    event_type: SupportsIndex,
    *,
    atmosphere: Iterable[FloatLike] = (0.0, 0.0, 0.0, 0.0),
    observer: Iterable[FloatLike] = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.HeliacalPhenomenaResult:
    """Calculate visibility details for a body at a given Universal Time.

    :Args: float tjd_ut, seq geopos, str objectname, int event_type, seq
        atmosphere=(0.0, 0.0, 0.0, 0.0), seq observer=(0.0, 0.0, 0.0, 0.0,
        0.0, 0.0), int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param geopos: Sequence or other iterable of at least three numbers
        giving geographic longitude in degrees east positive, latitude in
        degrees north positive, and altitude above sea level in meters.
        Libswe accepts altitudes from -500 through 25000 meters. Extra items
        are ignored.
    :Type geopos: iterable of float
    :Param str objectname: ASCII name of a planet or fixed star, without
        NUL. Libswe uses at most 30 initial characters and stops at a
        character other than a letter, digit, space, hyphen or comma.
    :Param int event_type: ``SE_HELIACAL_RISING`` for morning first,
        ``SE_HELIACAL_SETTING`` for evening last, ``SE_EVENING_FIRST`` or
        ``SE_MORNING_LAST``. The last two apply to Mercury, Venus and Moon.
        Integer event identifiers outside 1 through 4 are rejected.
    :Param atmosphere: Keyword-only sequence or other iterable of at least
        four numbers. Pressure in mbar (hPa), temperature in degrees
        Celsius, relative humidity in percent, and atmospheric visibility.
        Visibility at least 1 is the meteorological range in km, a value
        between 0 and 1 is the extinction coefficient, and 0 lets libswe
        derive it. Nonpositive pressure requests an altitude-based estimate;
        in that case zero temperature and humidity request default
        estimates. Extra items are ignored. The default is four zeros. See
        :class:`swisseph.types.AtmosphericConditions`.
    :Type atmosphere: iterable of float
    :Param observer: Keyword-only sequence or other iterable of at least six
        numbers. Observer age in years, Snellen visual acuity, binocular
        flag (0 monocular, 1 binocular), optical magnification, aperture in
        mm, and optical transmission. Zero age and acuity default to 36 and
        1. Zero magnification selects binocular naked-eye observation. The
        last four values are relevant with ``SE_HELFLAG_OPTICAL_PARAMS``.
        Extra items are ignored. The default is six zeros. See
        :class:`swisseph.types.ObserverParameters`.
    :Type observer: iterable of float
    :Param int flags: Keyword-only ephemeris and heliacal bit mask. The
        default is ``SEFLG_SWIEPH``. Options include
        ``SE_HELFLAG_OPTICAL_PARAMS``,
        ``SE_HELFLAG_VISLIM_DARK`` and ``SE_HELFLAG_VISLIM_NOMOON``.
        Search method bits and NO_DETAILS do not select another model
        or disable the VR estimates in this function.
    :Return: ``(return_code, details, atmosphere, observer, message)``.
        The atmosphere and observer tuples contain the values after libswe
        applies defaults and adjustments. The status is normally zero and
        the message contains any diagnostic or an empty string. Details is
        a :class:`swisseph.types.HeliacalPhenomena` with native indices 0
        through 27 of the 50-slot CAPI array. The remaining slots are
        unwritten. A successful call can still return incomplete VR
        estimates, a date near Julian day zero or a negative duration
        (SWE-013). Check the dates and duration before treating them
        as a visibility interval. The wrapper preserves the native values.
        The post-call conditions are
        :class:`swisseph.types.AtmosphericConditions` and
        :class:`swisseph.types.ObserverParameters`.
    :Rtype: swisseph.types.HeliacalPhenomenaResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception retains the status, details in ``xx``, message in
        ``serr``, and post-call values in ``atmosphere`` and ``observer``.
    :Raises TypeError: If an argument has an incompatible type or a sequence
        is too short.
    :Raises ValueError: If the date or a numeric array item is non-finite,
        the date is outside the safe native range, the latitude or event
        identifier is invalid, or *objectname* contains NUL.
    :Raises OverflowError: If an integer or sequence item exceeds its C
        range.
    :Raises UnicodeEncodeError: If *objectname* contains non-ASCII
        characters.

    This gives details at a specified time rather than finding the next
    heliacal event. After checking altitude, libswe sets its topocentric
    position to *geopos* and may change its tidal acceleration. Those
    changes persist, including if a later calculation fails.
    """
    tjd_ut = _real_float(tjd_ut, "tjd_ut must be a real number")
    geopos, atmosphere, observer = _heliacal_inputs(geopos, atmosphere, observer)
    event_type = _integer(event_type, "event_type")
    if not constants.SE_HELIACAL_RISING <= event_type <= constants.SE_MORNING_LAST:
        raise ValueError("event_type must be between 1 and 4")

    code, details, atmosphere_out, observer_out, message = (
        _capi.swe_heliacal_pheno_ut(
            tjd_ut, geopos, atmosphere, observer, objectname, event_type, flags
        )
    )
    if code < 0:
        error = SwissEphemerisError("heliacal_pheno_ut", code, details, message)
        error.atmosphere = atmosphere_out
        error.observer = observer_out
        raise error
    return types.HeliacalPhenomenaResult(
        code, types.HeliacalPhenomena(*details[:28]),
        types.AtmosphericConditions(*atmosphere_out),
        types.ObserverParameters(*observer_out),
        message,
    )


def heliacal_ut(
    tjd_start: FloatLike,
    geopos: Iterable[FloatLike],
    objectname: str,
    event_type: SupportsIndex,
    *,
    atmosphere: Iterable[FloatLike] = (0.0, 0.0, 0.0, 0.0),
    observer: Iterable[FloatLike] = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.HeliacalSearchResult:
    """Find the next heliacal event after a given Universal Time.

    :Args: float tjd_start, seq geopos, str objectname, int event_type, seq
        atmosphere=(0.0, 0.0, 0.0, 0.0), seq observer=(0.0, 0.0, 0.0, 0.0,
        0.0, 0.0), int flags=SEFLG_SWIEPH

    :Param float tjd_start: Finite Julian day in Universal Time (UT) from
        which to search for the next event.
    :Param geopos: Sequence or other iterable of at least three numbers
        giving geographic longitude in degrees east positive, latitude in
        degrees north positive, and altitude above sea level in meters.
        Libswe accepts altitudes from -500 through 25000 meters. Extra items
        are ignored.
    :Type geopos: iterable of float
    :Param str objectname: ASCII name of a planet or fixed star, without
        NUL. Libswe uses at most 30 initial characters and stops at a
        character other than a letter, digit, space, hyphen or comma.
    :Param int event_type: ``SE_HELIACAL_RISING`` for morning first,
        ``SE_HELIACAL_SETTING`` for evening last, ``SE_EVENING_FIRST`` or
        ``SE_MORNING_LAST``. The last two ordinarily apply to Mercury, Venus
        and the Moon. Acronychal events are available with arcus visionis
        methods. Libswe checks object and event combinations.
        Only event identifiers 1 through 6 are accepted. Numbered
        asteroids are unsafe with the visibility-limit method for
        morning first and evening last.
    :Param atmosphere: Keyword-only sequence or other iterable of at least
        four numbers. Pressure in mbar (hPa), temperature in degrees
        Celsius, relative humidity in percent, and atmospheric visibility.
        Visibility at least 1 is the meteorological range in km, a value
        between 0 and 1 is the extinction coefficient, and 0 lets libswe
        derive it. Nonpositive pressure requests an altitude-based estimate;
        in that case zero temperature and humidity request default
        estimates. Extra items are ignored. The default is four zeros. See
        :class:`swisseph.types.AtmosphericConditions`.
    :Type atmosphere: iterable of float
    :Param observer: Keyword-only sequence or other iterable of at least six
        numbers. Observer age in years, Snellen visual acuity, binocular
        flag (0 monocular, 1 binocular), optical magnification, aperture in
        mm, and optical transmission. Zero age and acuity default to 36 and
        1. Zero magnification selects binocular naked-eye observation. The
        last four values are relevant with ``SE_HELFLAG_OPTICAL_PARAMS``.
        Extra items are ignored. The default is six zeros. See
        :class:`swisseph.types.ObserverParameters`.
    :Type observer: iterable of float
    :Param int flags: Keyword-only ephemeris and heliacal bit mask. The
        default is ``SEFLG_SWIEPH``. Options include
        ``SE_HELFLAG_OPTICAL_PARAMS``, ``SE_HELFLAG_NO_DETAILS``,
        ``SE_HELFLAG_VISLIM_DARK``, ``SE_HELFLAG_VISLIM_NOMOON`` and
        ``SE_HELFLAG_SEARCH_1_PERIOD``. With the default visibility-limit
        method, ``SE_HELFLAG_NO_DETAILS`` skips the timing refinement for
        objects other than the Moon. The primary date can change and the
        optimum and end are zero. The lunar search still computes the
        detailed window (SWE-015).
    :Return: ``(return_code, julian_days, atmosphere, observer,
        message)``.
        The :class:`swisseph.types.HeliacalVisibilityTimes` tuple retains
        native dates 0 through 2 of the 50-slot CAPI array. Availability
        and meaning depend on the method, object and status. The status
        is normally zero. Status -2 can carry a partial result or a
        candidate outside the requested search period. The message
        contains any diagnostic or an empty string.
        The post-call conditions are
        :class:`swisseph.types.AtmosphericConditions` and
        :class:`swisseph.types.ObserverParameters`.
    :Rtype: swisseph.types.HeliacalSearchResult
    :Raises SwissEphemerisError: If libswe returns a negative code other
        than -2. The exception retains the status, dates in ``xx``, message
        in ``serr``, and post-call values in ``atmosphere`` and
        ``observer``.
    :Raises TypeError: If an argument has an incompatible type or a sequence
        is too short.
    :Raises ValueError: If the date or a numeric array item is non-finite,
        the date is outside the safe native range, the latitude or event
        identifier is invalid, or *objectname* contains NUL or specifies a
        numbered asteroid for an unsafe search method.
    :Raises OverflowError: If an integer or sequence item exceeds its C
        range.
    :Raises UnicodeEncodeError: If *objectname* contains non-ASCII
        characters.

    Libswe documents a search range of approximately 60 degrees south to 60
    degrees north. Events may be missed at high latitudes or for circumpolar
    stars. After checking altitude, libswe sets its topocentric position to
    *geopos* and may change its tidal acceleration. Those changes persist,
    including if a later calculation fails.
    """
    tjd_start = _real_float(tjd_start, "tjd_start must be a real number")
    geopos, atmosphere, observer = _heliacal_inputs(geopos, atmosphere, observer)

    code, dates, atmosphere_out, observer_out, message = _capi.swe_heliacal_ut(
        tjd_start, geopos, atmosphere, observer, objectname, event_type, flags
    )
    if code < 0 and code != -2:
        error = SwissEphemerisError("heliacal_ut", code, dates, message)
        error.atmosphere = atmosphere_out
        error.observer = observer_out
        raise error
    return types.HeliacalSearchResult(
        code, types.HeliacalVisibilityTimes(*dates[:3]),
        types.AtmosphericConditions(*atmosphere_out),
        types.ObserverParameters(*observer_out),
        message,
    )


def topo_arcus_visionis(
    tjd_ut: FloatLike,
    geopos: Iterable[FloatLike],
    magnitude: FloatLike,
    object_azimuth: FloatLike,
    object_altitude: FloatLike,
    sun_azimuth: FloatLike,
    moon_azimuth: FloatLike,
    moon_altitude: FloatLike,
    *,
    atmosphere: Iterable[FloatLike] = (0.0, 0.0, 0.0, 0.0),
    observer: Iterable[FloatLike] = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.ArcusVisionisResult:
    """Calculate topocentric arcus visionis at a given object altitude.

    :Args: float tjd_ut, seq geopos, float magnitude, float object_azimuth,
        float object_altitude, float sun_azimuth, float moon_azimuth, float
        moon_altitude, seq atmosphere=(0.0, 0.0, 0.0, 0.0), seq
        observer=(0.0, 0.0, 0.0, 0.0, 0.0, 0.0), int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param geopos: Sequence or other iterable of at least three finite
        numbers: geographic longitude in degrees east positive, latitude in
        degrees north positive from -90 to 90, and altitude in meters above
        sea level from -500 to 25000. Additional items are ignored.
    :Type geopos: iterable of float
    :Param float magnitude: Finite visual magnitude of the object.
    :Param float object_azimuth: Finite object azimuth in degrees from north
        toward east.
    :Param float object_altitude: Finite object altitude above the horizon
        in degrees.
    :Param float sun_azimuth: Finite Sun azimuth in degrees from north
        toward east.
    :Param float moon_azimuth: Finite Moon azimuth in degrees from north
        toward east.
    :Param float moon_altitude: Finite Moon altitude above the horizon in
        degrees.
    :Param atmosphere: Keyword-only sequence or other iterable of at least
        four finite numbers: pressure in mbar (hPa), temperature in degrees
        Celsius, relative humidity in percent and visibility. Visibility >=
        1 is meteorological range in km; between 0 and 1 it is extinction
        coefficient; zero lets libswe derive it. Nonpositive pressure
        requests an altitude estimate; then zero temperature and humidity
        request defaults. Extra items are ignored; default is four zeros.
        See :class:`swisseph.types.AtmosphericConditions`.
    :Type atmosphere: iterable of float
    :Param observer: Keyword-only sequence or other iterable of at least six
        finite numbers:
        observer age in years, Snellen acuity, binocular flag (0 monocular,
        1 binocular), optical magnification, aperture in mm and optical
        transmission. Zero age and acuity default to 36 and 1; zero
        magnification selects binocular naked eye. The last four are
        relevant with ``SE_HELFLAG_OPTICAL_PARAMS``. Extra items are
        ignored; default is six zeros.
        See :class:`swisseph.types.ObserverParameters`.
    :Type observer: iterable of float
    :Param int flags: Keyword-only ephemeris and heliacal options; default
        ``SEFLG_SWIEPH``. Options include ``SE_HELFLAG_OPTICAL_PARAMS`` and
        the photopic and scotopic vision flags.
    :Return: ``(code, arcus, atmosphere_out, observer_out, message)``. Code
        is the nonnegative libswe status; message is its diagnostic or an empty
        string. Arcus is the topocentric arcus visionis in degrees, the
        object altitude minus the limiting Sun altitude. Libswe returns at
        least the object altitude; if no solution exists in its search
        interval it uses 99 degrees before applying that minimum. Atmosphere
        and observer contain post-call values, including defaults applied by
        libswe.
        The post-call conditions are
        :class:`swisseph.types.AtmosphericConditions` and
        :class:`swisseph.types.ObserverParameters`.
    :Rtype: swisseph.types.ArcusVisionisResult
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        exception preserves arcus in ``xx`` as a one-item tuple, post-call
        arrays in ``atmosphere`` and ``observer``, status and message in
        ``return_code`` and ``serr``.
    :Raises TypeError: If an argument has an incompatible type or a sequence
        is too short.
    :Raises ValueError: If a number is non-finite, the date is outside the
        safe native range, latitude is outside [-90, 90], or altitude is
        outside [-500, 25000] meters.
    :Raises OverflowError: If an argument exceeds its C type range.

    Libswe may change tidal acceleration; the change persists after the
    call. An initial solar calculation message, even a fallback warning,
    causes an error before atmospheric and observer defaults are applied.
    """
    values = [
        _finite_float(value, name)
        for name, value in (("tjd_ut", tjd_ut), ("magnitude", magnitude),
                            ("object_azimuth", object_azimuth), ("object_altitude", object_altitude),
                            ("sun_azimuth", sun_azimuth),
                            ("moon_azimuth", moon_azimuth), ("moon_altitude", moon_altitude))
    ]
    geo, atm, obs = _heliacal_inputs(
        geopos, atmosphere, observer, check_altitude=True
    )
    code, arcus, atm_out, obs_out, message = _capi.swe_topo_arcus_visionis(
        values[0], geo, atm, obs, flags, *values[1:]
    )
    if code < 0:
        error = SwissEphemerisError("topo_arcus_visionis", code, (arcus,), message)
        error.atmosphere = atm_out
        error.observer = obs_out
        raise error
    return types.ArcusVisionisResult(
        code, arcus,
        types.AtmosphericConditions(*atm_out),
        types.ObserverParameters(*obs_out),
        message,
    )


def vis_limit_mag(
    tjd_ut: FloatLike, geopos: Iterable[FloatLike], objectname: str, *,
    atmosphere: Iterable[FloatLike] = (0.0, 0.0, 0.0, 0.0),
    observer: Iterable[FloatLike] = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.VisibilityLimitResult:
    """Calculate an object's limiting visual magnitude at a given time.

    :Args: float tjd_ut, seq geopos, str objectname, seq atmosphere=(0.0,
        0.0, 0.0, 0.0), seq observer=(0.0, 0.0, 0.0, 0.0, 0.0, 0.0), int
        flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param geopos: Sequence or other iterable of at least three numbers:
        geographic longitude in degrees east positive, latitude in degrees
        north positive and altitude above sea level in meters. Additional
        items are ignored.
    :Type geopos: iterable of float
    :Param str objectname: ASCII planet, asteroid-number or fixed-star name,
        without NUL and shorter than the libswe AS_MAXCH buffer. Numeric
        prefixes must fit the safe asteroid identifier range. The Sun is not
        a valid target. Libswe lowercases the name before the first comma.
    :Param atmosphere: Keyword-only sequence or other iterable of at least
        four numbers:
        pressure in mbar (hPa), temperature in degrees Celsius, relative
        humidity in percent and atmospheric visibility. Visibility >= 1 is
        meteorological range in km; between 0 and 1 it is the extinction
        coefficient; zero lets libswe derive it. Nonpositive pressure asks
        for an altitude estimate, with zero temperature and humidity also
        requesting defaults. Extra items are ignored; default is four zeros.
        See :class:`swisseph.types.AtmosphericConditions`.
    :Type atmosphere: iterable of float
    :Param observer: Keyword-only sequence or other iterable of at least six
        numbers: age in years, Snellen visual acuity, binocular flag (0
        monocular, 1 binocular), optical magnification, aperture in mm and
        optical transmission. Zero age and acuity default to 36 and 1; zero
        magnification selects binocular naked-eye observation. The last four
        values are relevant with ``SE_HELFLAG_OPTICAL_PARAMS``. Extra items
        are ignored; default is six zeros. See
        :class:`swisseph.types.ObserverParameters`.
    :Type observer: iterable of float
    :Param int flags: Keyword-only ephemeris and heliacal options, default
        ``SEFLG_SWIEPH``. Options include ``SE_HELFLAG_OPTICAL_PARAMS``,
        ``SE_HELFLAG_VISLIM_DARK`` (Sun at nadir), and
        ``SE_HELFLAG_VISLIM_NOMOON`` (Moon at nadir).
    :Return: ``(code, details, objectname_out, atmosphere_out, observer_out,
        message)``. Code -2 means the object is below the horizon.
        Only interpret the vision masks for nonnegative codes. Zero
        indicates photopic vision and ``SE_SCOTOPIC_FLAG`` (1) indicates
        scotopic vision. The bundled libswe never sets the documented
        transition mask ``SE_MIXEDOPIC_FLAG`` (2) on success (SWE-014).
        Its absence tells you nothing about proximity to the transition.
        Details is a
        :class:`swisseph.types.VisibilityDetails` tuple of the first eight
        entries of the 10-slot CAPI buffer. The final two slots are unused.
        The name and observing conditions reflect native changes.
        Message is the native diagnostic or an empty string.
        The post-call conditions are
        :class:`swisseph.types.AtmosphericConditions` and
        :class:`swisseph.types.ObserverParameters`.
    :Rtype: swisseph.types.VisibilityLimitResult
    :Raises SwissEphemerisError: If libswe returns -1. The exception retains
        details in ``xx``, the post-call name in ``objectname``, atmospheric
        and observer arrays in ``atmosphere`` and ``observer``, and the
        original status and message in ``return_code`` and ``serr``.
    :Raises TypeError: If an argument has an incompatible type or a sequence
        is too short.
    :Raises ValueError: If the date or a numeric array item is non-finite,
        the date is outside the safe native range, the latitude is invalid,
        or objectname contains NUL or exceeds the safe name or prefix limit.
    :Raises UnicodeEncodeError: If objectname contains non-ASCII characters.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe may change tidal acceleration and sets its topocentric observer;
    these changes persist, including if a later calculation fails.
    """
    tjd_ut = _real_float(tjd_ut, "tjd_ut must be a real number")
    geopos, atmosphere, observer = _heliacal_inputs(geopos, atmosphere, observer)
    code, details, name, atmosphere_out, observer_out, message = _capi.swe_vis_limit_mag(
        tjd_ut, geopos, atmosphere, observer, objectname, flags
    )
    if code == -1:
        error = SwissEphemerisError("vis_limit_mag", code, details, message)
        error.objectname = name
        error.atmosphere = atmosphere_out
        error.observer = observer_out
        raise error
    return types.VisibilityLimitResult(
        code, types.VisibilityDetails(*details[:8]), name,
        types.AtmosphericConditions(*atmosphere_out),
        types.ObserverParameters(*observer_out),
        message,
    )
