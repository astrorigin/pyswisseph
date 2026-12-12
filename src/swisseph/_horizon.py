# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Horizontal coordinates, refraction, risings, settings and transits."""

from __future__ import annotations

from collections.abc import Iterable
from typing import SupportsIndex
import operator as _operator

from . import capi as _capi
from . import constants
from . import types
from .types import FloatLike
from ._errors import SwissEphemerisError
from ._validation import (
    _STAR_BODY_PLACEHOLDER,
    _check_geopos,
    _finite_float,
    _float_items,
    _geopos_items,
    _integer,
    _leading_items,
)


_EVENTS = (constants.SE_CALC_RISE | constants.SE_CALC_SET
           | constants.SE_CALC_MTRANSIT | constants.SE_CALC_ITRANSIT)
_TRANSITS = constants.SE_CALC_MTRANSIT | constants.SE_CALC_ITRANSIT
# libswe documents these bits for SE_CALC_RISE and SE_CALC_SET only
# (swephexp.h). On the transit path (calc_mer_trans) it reads none of them,
# except that SE_BIT_GEOCTR_NO_ECL_LAT skips setting the observer (SWE-023).
_RISE_SET_OPTIONS = (
    ("SE_BIT_GEOCTR_NO_ECL_LAT", constants.SE_BIT_GEOCTR_NO_ECL_LAT),
    ("SE_BIT_DISC_CENTER", constants.SE_BIT_DISC_CENTER),
    ("SE_BIT_NO_REFRACTION", constants.SE_BIT_NO_REFRACTION),
    ("SE_BIT_CIVIL_TWILIGHT", constants.SE_BIT_CIVIL_TWILIGHT),
    ("SE_BIT_NAUTIC_TWILIGHT", constants.SE_BIT_NAUTIC_TWILIGHT),
    ("SE_BIT_ASTRO_TWILIGHT", constants.SE_BIT_ASTRO_TWILIGHT),
    ("SE_BIT_DISC_BOTTOM", constants.SE_BIT_DISC_BOTTOM),
    ("SE_BIT_FIXED_DISC_SIZE", constants.SE_BIT_FIXED_DISC_SIZE),
    ("SE_BIT_FORCE_SLOW_METHOD", constants.SE_BIT_FORCE_SLOW_METHOD),
)


def _rise_trans_event(event: SupportsIndex) -> int:
    # Shared by rise_trans() and rise_trans_true_hor(). No event bit is
    # left as is: libswe then computes the rise. Policy: reject only
    # combinations known to be invalid (SWE-023, SWE-024). Bits libswe does
    # not define are passed through for forward compatibility, and the sign
    # of the mask is not a reason to reject it.
    event = _integer(event, "event")
    # CAPI parses rsmi as a C int. Check the range first: masking an
    # out-of-range value would report a misleading event combination.
    if not -(2**31) <= event <= 2**31 - 1:
        raise OverflowError("event must be between -2147483648 and 2147483647")
    selected = event & _EVENTS
    if selected & (selected - 1):
        # SWE-024: with several event bits, the event computed depends on
        # the search method libswe selects (body, latitude, function).
        raise ValueError(
            "event must select at most one of SE_CALC_RISE, SE_CALC_SET, "
            "SE_CALC_MTRANSIT and SE_CALC_ITRANSIT"
        )
    if selected & _TRANSITS:
        options = [name for name, bit in _RISE_SET_OPTIONS if event & bit]
        if options:
            # SWE-023: these bits apply to a rise or set only.
            raise ValueError(
                "a meridian transit does not accept " + ", ".join(options)
            )
    return event


def azalt(
    tjd_ut: FloatLike,
    calc_flag: SupportsIndex,
    geopos: Iterable[FloatLike],
    xin: Iterable[FloatLike],
    *,
    atpress: FloatLike = 0.0,
    attemp: FloatLike = 15.0,
) -> types.HorizontalCoordinates:
    """Compute horizontal coordinates from ecliptic or equatorial coordinates.

    :Args: float tjd_ut, int calc_flag, seq geopos, seq xin, float
        atpress=0.0, float attemp=15.0

    :Param float tjd_ut: Finite Julian day in Universal Time. The date and
        time are used to determine the local sidereal time at the observer's
        longitude.
    :Param int calc_flag: Input coordinate system, either
        :data:`swisseph.constants.SE_ECL2HOR` for ecliptic coordinates or
        :data:`swisseph.constants.SE_EQU2HOR` for equatorial coordinates.
    :Param geopos: Sequence or other iterable of at least three numbers
        describing the observer's geographic position. Only the first three
        items are read; additional items are ignored:

        * ``geopos[0]`` is geographic longitude in degrees, positive east
          and negative west;
        * ``geopos[1]`` is geographic (geodetic) latitude in degrees,
          positive north and negative south, in the range -90 to +90;
        * ``geopos[2]`` is altitude in meters relative to sea level.

        Longitude is used to determine local sidereal time, latitude to
        transform the coordinates to the local horizon, and altitude to
        estimate atmospheric pressure when *atpress* is zero.
    :Type geopos: iterable of float
    :Param xin: Sequence or other iterable of at least two numbers
        containing the input coordinates. Only the first two items are read;
        additional items, such as the distance and speeds of a calculation
        result, are ignored because libswe does not use them. Their meaning
        depends on *calc_flag*:

        For ``SE_ECL2HOR``:

        * ``xin[0]`` is ecliptic longitude in degrees;
        * ``xin[1]`` is ecliptic latitude in degrees, in the range -90 to
          +90.

        For ``SE_EQU2HOR``:

        * ``xin[0]`` is right ascension in degrees;
        * ``xin[1]`` is declination in degrees, in the range -90 to +90.
    :Type xin: iterable of float
    :Param float atpress: Atmospheric pressure in mbar (hPa). The default
        zero makes libswe estimate pressure from ``geopos[2]``. Pressure
        affects only the apparent altitude. This parameter is keyword-only.
    :Param float attemp: Atmospheric temperature in degrees Celsius. The
        default is 15 degrees Celsius. Temperature affects only the apparent
        altitude. This parameter is keyword-only.
    :Return: A tuple containing:

        * item 0: azimuth in degrees, measured from south towards west;
        * item 1: true altitude above the horizon in degrees;
        * item 2: apparent altitude above the horizon in degrees, corrected
          for atmospheric refraction.

    :Rtype: swisseph.types.HorizontalCoordinates
    :Raises TypeError: If *geopos* or *xin* has an incompatible type or too
        few items, or a value required for validation is not numeric.
    :Raises ValueError: If a numeric input is non-finite, or if *calc_flag*,
        a latitude, a declination, or *atpress* is invalid.
    """
    calc_flag = _operator.index(calc_flag)
    if calc_flag not in (
        constants.SE_ECL2HOR,
        constants.SE_EQU2HOR,
    ):
        raise ValueError(
            "calc_flag must be constants.SE_ECL2HOR or constants.SE_EQU2HOR"
        )

    geopos = _float_items(_leading_items(geopos, "geopos", 3), "geopos")
    _check_geopos(geopos, altitude=False)

    # Libswe replaces the distance with 1, so only two items are read.
    xin = _float_items(_leading_items(xin, "xin", 2), "xin")
    if not -90 <= xin[1] <= 90:
        raise ValueError("xin[1] must be between -90 and 90 degrees")
    xin += (0.0,)

    tjd_ut = _finite_float(tjd_ut, "tjd_ut")
    atpress = _finite_float(atpress, "atpress")
    attemp = _finite_float(attemp, "attemp")
    if atpress < 0:
        raise ValueError("atpress must be greater than or equal to zero")

    return types.HorizontalCoordinates(*_capi.swe_azalt(
        tjd_ut,
        calc_flag,
        geopos,
        atpress,
        attemp,
        xin,
    ))


def azalt_rev(
    tjd_ut: FloatLike,
    calc_flag: SupportsIndex,
    geopos: Iterable[FloatLike],
    azimuth: FloatLike,
    true_altitude: FloatLike,
) -> types.EclipticAngles | types.EquatorialAngles:
    """Compute ecliptic or equatorial coordinates from horizontal coordinates.

    :Args: float tjd_ut, int calc_flag, seq geopos, float azimuth, float
        true_altitude

    :Param float tjd_ut: Finite Julian day in Universal Time. The date and
        time are used to determine the local sidereal time at the observer's
        longitude and, for an ecliptic result, the true obliquity of the
        ecliptic.
    :Param int calc_flag: Output coordinate system, either
        :data:`swisseph.constants.SE_HOR2ECL` for ecliptic coordinates or
        :data:`swisseph.constants.SE_HOR2EQU` for equatorial coordinates.
    :Param geopos: Sequence or other iterable of at least three numbers
        describing the observer's geographic position. Only the first three
        items are read; additional items are ignored:

        * ``geopos[0]`` is geographic longitude in degrees. Eastern
          longitudes are positive and western longitudes are negative. The
          longitude is used with *tjd_ut* to determine local sidereal time.
        * ``geopos[1]`` is geographic (geodetic) latitude in degrees.
          Northern latitudes are positive and southern latitudes are
          negative. It must be in the range -90 to +90 degrees.
        * ``geopos[2]`` is altitude in meters relative to sea level. It is
          retained for consistency with the geographic position accepted by
          other Swiss Ephemeris functions, but ``azalt_rev`` does not use
          it.

    :Type geopos: iterable of float
    :Param float azimuth: Azimuth in degrees, measured from the south point
        towards the west. Because azimuth is periodic, values outside the
        range 0 to 360 degrees are accepted and normalized by libswe.
    :Param float true_altitude: True geometric altitude above the horizon in
        degrees, in the range -90 to +90. This must not be an apparent
        altitude corrected for atmospheric refraction.
    :Return: ``EclipticAngles`` for ``SE_HOR2ECL`` or
        ``EquatorialAngles`` for ``SE_HOR2EQU``. Both are tuples containing:

        * item 0: ecliptic longitude for ``SE_HOR2ECL``, or right ascension
          for ``SE_HOR2EQU``, in degrees;
        * item 1: ecliptic latitude for ``SE_HOR2ECL``, or declination for
          ``SE_HOR2EQU``, in degrees.

    :Rtype: swisseph.types.EclipticAngles or swisseph.types.EquatorialAngles
    :Raises TypeError: If *geopos* has an incompatible type or fewer than
        three items, or a value required for validation is not numeric.
    :Raises ValueError: If a numeric input is non-finite, or if *calc_flag*,
        the latitude of *geopos*, or *true_altitude* is invalid.

    This function is not the exact inverse of :func:`swisseph.azalt` when an
    apparent altitude is used. Convert an apparent altitude to a true
    altitude before calling this function.
    """
    calc_flag = _operator.index(calc_flag)
    if calc_flag not in (
        constants.SE_HOR2ECL,
        constants.SE_HOR2EQU,
    ):
        raise ValueError(
            "calc_flag must be constants.SE_HOR2ECL or constants.SE_HOR2EQU"
        )

    geopos = _float_items(_leading_items(geopos, "geopos", 3), "geopos")
    _check_geopos(geopos, altitude=False)

    tjd_ut = _finite_float(tjd_ut, "tjd_ut")
    azimuth = _finite_float(azimuth, "azimuth")
    true_altitude = _finite_float(true_altitude, "true_altitude")
    if not -90 <= true_altitude <= 90:
        raise ValueError("true_altitude must be between -90 and 90 degrees")

    values = _capi.swe_azalt_rev(
        tjd_ut,
        calc_flag,
        geopos,
        (azimuth, true_altitude),
    )
    if calc_flag == constants.SE_HOR2ECL:
        return types.EclipticAngles(*values)
    return types.EquatorialAngles(*values)


def refrac(
    altitude: FloatLike,
    pressure: FloatLike,
    temperature: FloatLike,
    direction: SupportsIndex,
) -> float:
    """Convert between true and apparent altitude using atmospheric refraction.

    :Args: float altitude, float pressure, float temperature, int direction

    :Param float altitude: Finite input altitude between -90 and 90 degrees
        above the geometric horizon, the plane perpendicular to gravity. It
        is true or apparent according to direction.
    :Param float pressure: Finite atmospheric pressure at the observer in
        millibars (hPa), at least zero. Zero makes the pressure factor zero;
        this function does not estimate pressure from observer height.
    :Param float temperature: Finite atmospheric temperature at the observer
        in degrees Celsius, strictly greater than -273. Libswe's formula
        divides by 273 + temperature.
    :Param int direction: ``SE_TRUE_TO_APP`` converts true to apparent
        altitude; ``SE_APP_TO_TRUE`` converts apparent to true altitude.
        These constants are available from :mod:`swisseph.constants`.
    :Return: Converted altitude in degrees. Libswe leaves the input
        unchanged when its horizon conditions do not permit applying the
        correction. The simplified formula does not model an elevated
        observer seeing below the geometric horizon.
    :Rtype: float
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If a numeric argument is non-finite or outside its
        stated range, or direction is not a supported conversion constant.
    :Raises OverflowError: If a numeric argument exceeds its C type range.
    """
    altitude, pressure, temperature = [
        _finite_float(value, name)
        for name, value in (("altitude", altitude), ("pressure", pressure),
                            ("temperature", temperature))
    ]
    if not -90 <= altitude <= 90:
        raise ValueError("altitude must be between -90 and 90 degrees")
    if pressure < 0:
        raise ValueError("pressure must not be negative")
    if temperature <= -273:
        raise ValueError("temperature must be greater than -273 degrees Celsius")
    direction = _operator.index(direction)
    if direction not in (constants.SE_TRUE_TO_APP, constants.SE_APP_TO_TRUE):
        raise ValueError("direction must be SE_TRUE_TO_APP or SE_APP_TO_TRUE")
    return _capi.swe_refrac(altitude, pressure, temperature, direction)


def refrac_extended(
    altitude: FloatLike,
    observer_altitude: FloatLike,
    pressure: FloatLike,
    temperature: FloatLike,
    lapse_rate: FloatLike,
    direction: SupportsIndex,
) -> types.RefractionResult:
    """Convert true and apparent altitude, accounting for horizon dip.

    :Args: float altitude, float observer_altitude, float pressure, float
        temperature, float lapse_rate, int direction

    :Param float altitude: Finite input altitude from -90 to 90 degrees
        above the geometric horizon, the plane perpendicular to gravity. It
        is true or apparent according to direction.
    :Param float observer_altitude: Finite observer altitude above sea level
        in meters, at least zero. The current dip formula does not calculate
        a real horizon dip for a negative observer altitude.
    :Param float pressure: Finite atmospheric pressure at the observer in
        millibars (hPa), at least zero. Unlike ``refrac``, zero pressure
        does not necessarily eliminate the correction. It does not trigger a
        pressure estimate from observer altitude.
    :Param float temperature: Finite atmospheric temperature at the observer
        in degrees Celsius, strictly greater than -273.
    :Param float lapse_rate: Finite atmospheric temperature gradient in
        kelvin per meter, used to calculate horizon dip.
    :Param int direction: ``SE_TRUE_TO_APP`` converts true to apparent
        altitude; ``SE_APP_TO_TRUE`` converts apparent to true altitude.
        These constants are available from :mod:`swisseph.constants`.
    :Return: ``(converted_altitude, details)``, in degrees. Details is a
        :class:`swisseph.types.RefractionDetails` tuple with native indices
        0 through 3. It omits unwritten indices 4 through 19 of the CAPI
        buffer. Libswe generally returns the input when the body is below
        the observable horizon. An elevated observer can have a negative
        horizon dip and still see a body below zero geometric altitude.
    :Rtype: swisseph.types.RefractionResult
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If a number is non-finite or outside its stated
        range, or direction is not a supported conversion constant.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    .. rubric:: Known issues

    SWE-008. The horizon dip formula can yield NaN below sea level or with
    some atmospheric inputs. This interface rejects negative observer
    altitudes. If the dip is NaN, the true-to-apparent branch can apply
    refraction while the apparent-to-true branch returns the input.

    SWE-012. With ``SE_APP_TO_TRUE``, use ``converted_altitude`` for the
    true altitude, including when the apparent altitude equals the
    horizon dip. At equality, libswe can repeat the input in both
    detail altitudes and report zero correction even when it converts
    the scalar. The wrapper preserves the native details.
    """
    altitude, observer_altitude, pressure, temperature, lapse_rate = [
        _finite_float(value, name)
        for name, value in (("altitude", altitude), ("observer_altitude", observer_altitude),
                            ("pressure", pressure), ("temperature", temperature),
                            ("lapse_rate", lapse_rate))
    ]
    if not -90 <= altitude <= 90:
        raise ValueError("altitude must be between -90 and 90 degrees")
    if observer_altitude < 0:
        raise ValueError("observer_altitude must not be negative")
    if pressure < 0:
        raise ValueError("pressure must not be negative")
    if temperature <= -273:
        raise ValueError("temperature must be greater than -273 degrees Celsius")
    direction = _operator.index(direction)
    if direction not in (constants.SE_TRUE_TO_APP, constants.SE_APP_TO_TRUE):
        raise ValueError("direction must be SE_TRUE_TO_APP or SE_APP_TO_TRUE")
    converted, details = _capi.swe_refrac_extended(
        altitude, observer_altitude, pressure, temperature, lapse_rate, direction
    )
    return types.RefractionResult(converted, types.RefractionDetails(*details[:4]))


def rise_trans(
    tjd_ut: FloatLike,
    body: SupportsIndex | str,
    event: SupportsIndex,
    geopos: Iterable[FloatLike],
    *,
    pressure: FloatLike = 0.0,
    temperature: FloatLike = 0.0,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.RiseTransitResult:
    """Find a rise, set or meridian transit after a given time.

    :Args: float tjd_ut, int or str body, int event, sequence geopos, float
        pressure=0.0, float temperature=0.0, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite starting Julian day in Universal Time (UT).
    :Param body: Swiss Ephemeris body identifier or nonempty fixed-star
        search string. Star names follow swe_fixstar conventions, cannot
        contain NUL and must fit within twice SE_MAX_STNAME UTF-8 bytes.
    :Type body: int or str
    :Param int event: Event and option mask. Select at most one event:
        ``SE_CALC_RISE`` (rise), ``SE_CALC_SET`` (set),
        ``SE_CALC_MTRANSIT`` (upper meridian transit) or
        ``SE_CALC_ITRANSIT`` (lower meridian transit). Without an event
        bit, including zero, libswe computes the rise. It then always uses
        its general search method, whereas ``SE_CALC_RISE`` and
        ``SE_CALC_SET`` use a faster method for the Sun, Moon, Mercury to
        Pluto and the lunar nodes up to latitude 60 degrees (65 for the
        Sun) without twilight bits, so the two rise times can differ
        slightly.
        The following options apply only to a rise or set; a meridian
        transit rejects them. ``SE_BIT_DISC_CENTER`` or
        ``SE_BIT_DISC_BOTTOM`` selects the disc point; the default is upper
        limb. ``SE_BIT_NO_REFRACTION`` disables refraction and
        ``SE_BIT_FIXED_DISC_SIZE`` fixes disc size.
        ``SE_BIT_CIVIL_TWILIGHT``, ``SE_BIT_NAUTIC_TWILIGHT`` and
        ``SE_BIT_ASTRO_TWILIGHT`` select solar twilight; they do not apply
        to a fixed star (SWE-022).
        ``SE_BIT_GEOCTR_NO_ECL_LAT`` uses geocentric position with ecliptic
        latitude zero; ``SE_BIT_HINDU_RISING`` combines that option with
        disc center and no refraction. ``SE_BIT_FORCE_SLOW_METHOD``, an
        Astrodienst test flag, forces the general search method.
        Other bits, including the sign bit, are passed to libswe
        unchanged for forward compatibility: only combinations known to
        be invalid are rejected.
        Constants are in ``constants``.
    :Param geopos: Sequence or other iterable of at least three finite
        numbers: geographic longitude in degrees east positive, latitude in
        degrees north positive from -90 to 90, and altitude in meters above
        sea level from -500 to 25000. Extra items are ignored.
    :Type geopos: iterable of float
    :Param float pressure: Keyword-only finite pressure in mbar/hPa, default
        0. Zero requests an estimate from observer altitude and temperature.
        Not used for a meridian transit.
    :Param float temperature: Keyword-only finite atmospheric temperature in
        degrees Celsius, default 0. Not used for a meridian transit.
    :Param int flags: Keyword-only ephemeris and calculation flags, default
        ``SEFLG_SWIEPH``. Libswe uses only the ephemeris bits, except that
        its general rise and set method also applies ``SEFLG_TRUEPOS`` and
        ``SEFLG_NONUT`` (SWE-026).
    :Return: ``(return_code, julian_day, star_name, message)``.
        Julian_day is a Julian day UT,
        initialized to zero before the call. Star_name is the post-call name
        or None for a numbered body; message is the original libswe text.
        Code is 0 for an event or -2 when libswe finds no rise or set
        within about one day after tjd_ut: a circumpolar body, a body below
        the horizon all day, or a twilight depth the Sun does not reach
        (SWE-025). Meridian transit is not generally culmination.
    :Rtype: swisseph.types.RiseTransitResult
    :Raises SwissEphemerisError: If libswe returns a negative code other
        than -2. The exception preserves time in ``xx``, name in ``star``,
        code in ``return_code`` and the original text in ``serr``.
    :Raises TypeError: If an argument is incompatible or geopos is too
        short.
    :Raises ValueError: If a number is non-finite, latitude or observer
        altitude is outside the stated range, a star name is empty,
        contains NUL or exceeds its byte limit, body is ``SE_ECL_NUT``
        for a rise or set without ``SE_BIT_DISC_CENTER`` (SWE-019), event
        selects several events (SWE-024), or a meridian transit is combined
        with a rise or set option (SWE-023).
    :Raises OverflowError: If a numeric argument exceeds its C type range,
        including event outside the C int range, checked before its bits.

    Except with ``SE_BIT_GEOCTR_NO_ECL_LAT``, libswe sets its topocentric
    observer to geopos and leaves it changed (SWE-009).

    .. rubric:: Known issues

    SWE-023. For a meridian transit, libswe ignores the rise and set
    options, except that ``SE_BIT_GEOCTR_NO_ECL_LAT`` makes it skip setting
    the observer to geopos. The transit then uses the meridian of geopos
    but the topocentric position for the observer set by an earlier call,
    a mixture of two sites (minutes off for the Moon), or fails if no
    observer is set. These options are rejected with a transit.

    SWE-024. With several event bits, the event libswe computes depends on
    its search method, which depends on the function, body and latitude:
    the same mask can give a rise, a set or a transit. Several event bits
    are rejected.

    SWE-026. The fast method ignores ``SEFLG_TRUEPOS`` and ``SEFLG_NONUT``,
    which the general method applies. The resulting rise or set times can
    differ by more than a second. Use rise_trans_true_hor() with
    ``horizon=0.0`` to select the general method at the standard horizon.
    """
    if isinstance(body, str):
        if not body:
            raise ValueError("body must not be an empty star name")
        # SWE-022: libswe applies solar twilight to a star when ipl is
        # SE_SUN. It ignores ipl for stars otherwise; SWE-019 exempts them.
        planet, star = _STAR_BODY_PLACEHOLDER, body
    else:
        planet, star = _operator.index(body), None
    event = _rise_trans_event(event)
    coordinates = _geopos_items(geopos)
    tjd_ut, lon, lat, altitude, pressure, temperature = [
        _finite_float(value, name)
        for name, value in (("tjd_ut", tjd_ut), ("geopos[0]", coordinates[0]),
                            ("geopos[1]", coordinates[1]), ("geopos[2]", coordinates[2]),
                            ("pressure", pressure), ("temperature", temperature))
    ]
    _check_geopos((lon, lat, altitude), altitude=True)
    code, star_out, time, message = _capi.swe_rise_trans(
        tjd_ut, planet, star, flags, event, (lon, lat, altitude), pressure, temperature
    )
    if code < 0 and code != -2:
        error = SwissEphemerisError("rise_trans", code, (time,), message)
        error.star = star_out
        raise error
    return types.RiseTransitResult(code, time, star_out, message)


def rise_trans_true_hor(
    tjd_ut: FloatLike,
    body: SupportsIndex | str,
    event: SupportsIndex,
    geopos: Iterable[FloatLike],
    *,
    pressure: FloatLike = 0.0,
    temperature: FloatLike = 0.0,
    horizon: FloatLike = 0.0,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.RiseTransitResult:
    """Find a rise, set or meridian transit after a given time.

    :Args: float tjd_ut, int or str body, int event, sequence geopos, float
        pressure=0.0, float temperature=0.0, float horizon=0.0, int
        flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite starting Julian day in Universal Time (UT).
    :Param body: Swiss Ephemeris body identifier or nonempty fixed-star
        search string. Star names follow swe_fixstar conventions, cannot
        contain NUL and must fit within twice SE_MAX_STNAME UTF-8 bytes.
    :Type body: int or str
    :Param int event: Event and option mask. Select at most one event:
        ``SE_CALC_RISE`` (rise), ``SE_CALC_SET`` (set),
        ``SE_CALC_MTRANSIT`` (upper meridian transit) or
        ``SE_CALC_ITRANSIT`` (lower meridian transit). Without an event
        bit, including zero, libswe computes the rise. This function always
        uses libswe's general search method.
        The following options apply only to a rise or set; a meridian
        transit rejects them. ``SE_BIT_DISC_CENTER`` or
        ``SE_BIT_DISC_BOTTOM`` selects the disc point; the default is upper
        limb. ``SE_BIT_NO_REFRACTION`` disables refraction and
        ``SE_BIT_FIXED_DISC_SIZE`` fixes disc size.
        ``SE_BIT_CIVIL_TWILIGHT``, ``SE_BIT_NAUTIC_TWILIGHT`` and
        ``SE_BIT_ASTRO_TWILIGHT`` select solar twilight; they do not apply
        to a fixed star (SWE-022).
        ``SE_BIT_GEOCTR_NO_ECL_LAT`` uses geocentric position with ecliptic
        latitude zero; ``SE_BIT_HINDU_RISING`` combines that option with
        disc center and no refraction. ``SE_BIT_FORCE_SLOW_METHOD``, an
        Astrodienst test flag, forces the general search method (no
        effect here).
        Other bits, including the sign bit, are passed to libswe
        unchanged for forward compatibility: only combinations known to
        be invalid are rejected.
        Constants are in ``constants``.
    :Param geopos: Sequence or other iterable of at least three finite
        numbers: geographic longitude in degrees east positive, latitude in
        degrees north positive from -90 to 90, and altitude in meters above
        sea level from -500 to 25000. Extra items are ignored.
    :Type geopos: iterable of float
    :Param float pressure: Keyword-only finite pressure in mbar/hPa, default
        0. Zero requests an estimate from observer altitude and temperature.
        Not used for a meridian transit.
    :Param float temperature: Keyword-only finite atmospheric temperature in
        degrees Celsius, default 0. Not used for a meridian transit.
    :Param float horizon: Keyword-only finite local horizon height at the
        rise or set point, in degrees, default 0. The special value -100
        selects horizon dip calculated using the supplied pressure directly.
        Solar twilight flags override this height. Not used for a
        meridian transit.
    :Param int flags: Keyword-only ephemeris and calculation flags, default
        ``SEFLG_SWIEPH``. Libswe uses only the ephemeris bits, plus
        ``SEFLG_TRUEPOS`` and ``SEFLG_NONUT`` for a rise or set; rise_trans()
        can ignore these two (SWE-026).
    :Return: ``(return_code, julian_day, star_name, message)``.
        Julian_day is a Julian day UT,
        initialized to zero before the call. Star_name is the post-call name
        or None for a numbered body; message is the original libswe text.
        Code is 0 for an event or -2 when libswe finds no rise or set
        within about one day after tjd_ut: a circumpolar body, a body below
        the horizon all day, or a horizon height or twilight depth that the
        body does not reach (SWE-025). Meridian transit is not generally
        culmination.
    :Rtype: swisseph.types.RiseTransitResult
    :Raises SwissEphemerisError: If libswe returns a negative code other
        than -2. The exception preserves time in ``xx``, name in ``star``,
        code in ``return_code`` and the original text in ``serr``.
    :Raises TypeError: If an argument is incompatible or geopos is too
        short.
    :Raises ValueError: If a number is non-finite, latitude or observer
        altitude is outside the stated range, a star name is empty,
        contains NUL or exceeds its byte limit, body is ``SE_ECL_NUT``
        for a rise or set without ``SE_BIT_DISC_CENTER`` (SWE-019), event
        selects several events (SWE-024), or a meridian transit is combined
        with a rise or set option (SWE-023).
    :Raises OverflowError: If a numeric argument exceeds its C type range,
        including event outside the C int range, checked before its bits.

    Except with ``SE_BIT_GEOCTR_NO_ECL_LAT``, libswe sets its topocentric
    observer to geopos and leaves it changed (SWE-009).

    .. rubric:: Known issues

    SWE-008. Automatic horizon dip (-100) can be undefined below sea level
    even within the accepted altitude range. Supply an explicit horizon
    altitude to avoid this formula.

    SWE-023. For a meridian transit, libswe ignores the rise and set
    options, except that ``SE_BIT_GEOCTR_NO_ECL_LAT`` makes it skip setting
    the observer to geopos. The transit then uses the meridian of geopos
    but the topocentric position for the observer set by an earlier call,
    a mixture of two sites (minutes off for the Moon), or fails if no
    observer is set. These options are rejected with a transit.

    SWE-024. With several event bits, the event libswe computes depends on
    its search method, which depends on the function, body and latitude:
    the same mask can give a rise, a set or a transit. Several event bits
    are rejected.
    """
    if isinstance(body, str):
        if not body:
            raise ValueError("body must not be an empty star name")
        # SWE-022: libswe applies solar twilight to a star when ipl is
        # SE_SUN. It ignores ipl for stars otherwise; SWE-019 exempts them.
        planet, star = _STAR_BODY_PLACEHOLDER, body
    else:
        planet, star = _operator.index(body), None
    event = _rise_trans_event(event)
    coordinates = _geopos_items(geopos)
    tjd_ut, lon, lat, altitude, pressure, temperature, horizon = [
        _finite_float(value, name)
        for name, value in (("tjd_ut", tjd_ut), ("geopos[0]", coordinates[0]),
                            ("geopos[1]", coordinates[1]), ("geopos[2]", coordinates[2]),
                            ("pressure", pressure), ("temperature", temperature),
                            ("horizon", horizon))
    ]
    _check_geopos((lon, lat, altitude), altitude=True)
    code, star_out, time, message = _capi.swe_rise_trans_true_hor(
        tjd_ut, planet, star, flags, event, (lon, lat, altitude), pressure, temperature, horizon
    )
    if code < 0 and code != -2:
        error = SwissEphemerisError("rise_trans_true_hor", code, (time,), message)
        error.star = star_out
        raise error
    return types.RiseTransitResult(code, time, star_out, message)
