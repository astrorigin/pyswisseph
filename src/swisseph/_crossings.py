# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Crossings of the Sun, the Moon, the lunar node and planets."""

from __future__ import annotations

from typing import SupportsIndex
import operator as _operator

from . import capi as _capi
from . import constants
from . import types
from .types import FloatLike
from ._errors import SwissEphemerisError
from ._validation import _c_double


def helio_cross(
    body: SupportsIndex,
    longitude: FloatLike,
    tjd_et: FloatLike,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
    backwards: bool = False,
) -> types.HeliocentricCrossingResult:
    """Find a heliocentric longitude crossing in Terrestrial Time.

    :Args: int body, float longitude, float tjd_et, int flags=SEFLG_SWIEPH,
        bool backwards=False

    :Param int body: Swiss Ephemeris identifier of an object with a
        heliocentric orbit, such as ``SE_MARS``. Libswe rejects the Sun,
        Moon, lunar nodes and apsides. Numbered asteroids use
        ``SE_AST_OFFSET`` plus their catalog number.
    :Param float longitude: Finite target heliocentric ecliptic longitude in
        degrees. Libswe normalizes angular differences to a full revolution.
    :Param float tjd_et: Finite starting Julian day in Terrestrial Time
        (TT), historically called Ephemeris Time (ET).
    :Param int flags: Keyword-only calculation mask, defaulting to
        ``SEFLG_SWIEPH``. Libswe adds ``SEFLG_HELCTR`` and ``SEFLG_SPEED``.
        The search uses heliocentric ecliptic longitude and its speed
        in degrees. Cartesian, equatorial, radian, barycentric and
        topocentric flags are rejected.
    :Param bool backwards: Keyword-only search direction. False searches
        forward and True searches backward. The default is False.
    :Return: ``(return_code, jd_cross, message)``. The crossing is a Julian
        day in TT. The code is the nonnegative libswe status, normally zero;
        the message is its diagnostic text or an empty string. A successful
        calculation can report an ephemeris fallback in the message.
    :Rtype: swisseph.types.HeliocentricCrossingResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the status, the crossing output in ``xx`` as a
        one-item tuple, and the original message in ``serr``.
    :Raises TypeError: If a number cannot be converted to its C type, or
        *backwards* is not a bool.
    :Raises ValueError: If *longitude* or *tjd_et* is non-finite, the date
        is outside the
        safe ephemeris range, or *flags* includes an incompatible
        coordinate, unit or center flag.
        Also raised if *body* is ``SE_ECL_NUT`` or between 9000 and 9099.
    :Raises OverflowError: If *body* or *flags* exceeds the C integer range.

    Libswe iterates without a fixed iteration limit. A forward search can
    return the starting time itself if it is already at the crossing.

    .. rubric:: Known issues

    SWE-011. Libswe uses longitude and longitudinal speed to update the
    trial date. SE_ECL_NUT supplies obliquity and nutation instead, so
    the divisor can be zero and the search can fail to converge.
    CAPI rejects this body before entering the native search. It also
    rejects SEFLG_TOPOCTR, which overrides the heliocentric center
    in libswe and can yield zero longitudinal speed for Earth.
    CAPI rejects identifiers 9000 through 9099 because libswe can
    remap them to the Sun after checking the original identifier.
    This applies even in raw planetary moon test mode.
    """
    flags = _operator.index(flags)
    if flags & constants.SEFLG_EQUATORIAL:
        raise ValueError("flags must request heliocentric ecliptic longitude in degrees")
    if not isinstance(backwards, bool):
        raise TypeError("backwards must be a bool")
    code, crossing, message = _capi.swe_helio_cross(
        body, longitude, tjd_et, flags, -1 if backwards else 1
    )
    if code < 0:
        raise SwissEphemerisError("helio_cross", code, (crossing,), message)
    return types.HeliocentricCrossingResult(code, crossing, message)


def helio_cross_ut(
    body: SupportsIndex,
    longitude: FloatLike,
    tjd_ut: FloatLike,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
    backwards: bool = False,
) -> types.HeliocentricCrossingResult:
    """Find a heliocentric longitude crossing in Universal Time.

    :Args: int body, float longitude, float tjd_ut, int flags=SEFLG_SWIEPH,
        bool backwards=False

    :Param int body: Swiss Ephemeris identifier of an object with a
        heliocentric orbit, such as ``SE_MARS``. Libswe rejects the Sun,
        Moon, lunar nodes and apsides. Numbered asteroids use
        ``SE_AST_OFFSET`` plus their catalog number.
    :Param float longitude: Finite target heliocentric ecliptic longitude in
        degrees. Libswe normalizes angular differences to a full revolution.
    :Param float tjd_ut: Finite starting Julian day in Universal Time (UT).
    :Param int flags: Keyword-only calculation mask, defaulting to
        ``SEFLG_SWIEPH``. Libswe adds ``SEFLG_HELCTR`` and ``SEFLG_SPEED``.
        The search uses heliocentric ecliptic longitude and its speed
        in degrees. Cartesian, equatorial, radian, barycentric and
        topocentric flags are rejected.
    :Param bool backwards: Keyword-only search direction. False searches
        forward and True searches backward. The default is False.
    :Return: ``(return_code, jd_cross, message)``. The crossing is a Julian
        day in UT. The code is the nonnegative libswe status, normally zero;
        the message is its diagnostic text or an empty string. A successful
        calculation can report an ephemeris fallback in the message.
    :Rtype: swisseph.types.HeliocentricCrossingResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the status, the crossing output in ``xx`` as a
        one-item tuple, and the original message in ``serr``.
    :Raises TypeError: If a number cannot be converted to its C type, or
        *backwards* is not a bool.
    :Raises ValueError: If *longitude* or *tjd_ut* is non-finite, the date
        is outside the
        safe ephemeris range, or *flags* includes an incompatible
        coordinate, unit or center flag.
        Also raised if *body* is ``SE_ECL_NUT`` or between 9000 and 9099.
    :Raises OverflowError: If *body* or *flags* exceeds the C integer range.

    Libswe iterates without a fixed iteration limit. A forward search can
    return the starting time itself if it is already at the crossing.

    .. rubric:: Known issues

    SWE-011. Libswe uses longitude and longitudinal speed to update the
    trial date. SE_ECL_NUT supplies obliquity and nutation instead, so
    the divisor can be zero and the search can fail to converge.
    CAPI rejects this body before entering the native search. It also
    rejects SEFLG_TOPOCTR, which overrides the heliocentric center
    in libswe and can yield zero longitudinal speed for Earth.
    CAPI rejects identifiers 9000 through 9099 because libswe can
    remap them to the Sun after checking the original identifier.
    This applies even in raw planetary moon test mode.
    """
    flags = _operator.index(flags)
    if flags & constants.SEFLG_EQUATORIAL:
        raise ValueError("flags must request heliocentric ecliptic longitude in degrees")
    if not isinstance(backwards, bool):
        raise TypeError("backwards must be a bool")
    code, crossing, message = _capi.swe_helio_cross_ut(
        body, longitude, tjd_ut, flags, -1 if backwards else 1
    )
    if code < 0:
        raise SwissEphemerisError("helio_cross_ut", code, (crossing,), message)
    return types.HeliocentricCrossingResult(code, crossing, message)


def mooncross(
    longitude: FloatLike,
    tjd_et: FloatLike,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.LongitudeCrossingResult:
    """Find the next lunar longitude crossing in Terrestrial Time.

    :Args: float longitude, float tjd_et, int flags=SEFLG_SWIEPH

    :Param float longitude: Finite target ecliptic longitude in degrees, or
        right ascension in degrees with ``SEFLG_EQUATORIAL``. Angular
        differences are normalized to a full revolution.
    :Param float tjd_et: Finite starting Julian day in Terrestrial Time
        (TT), historically called Ephemeris Time (ET). The search is
        forward.
    :Param int flags: Keyword-only calculation flags, default
        ``SEFLG_SWIEPH``. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT``,
        ``SEFLG_SIDEREAL`` and ``SEFLG_EQUATORIAL`` affect the position.
        Sidereal calculations use the configured sidereal mode. Libswe adds
        ``SEFLG_SPEED``; Cartesian and radian flags are rejected because the
        search uses angular coordinates and speed in degrees.
        Heliocentric and barycentric flags are incompatible with this
        search.
    :Return: ``(jd_cross, message)``: the crossing Julian day in TT and the
        original libswe diagnostic or an empty string. Libswe documents a
        precision of one milliarcsecond in the returned angular position.
    :Rtype: swisseph.types.LongitudeCrossingResult
    :Raises SwissEphemerisError: If libswe returns a date before tjd_et. The
        exception preserves that date in ``xx`` and the message in ``serr``;
        its ``return_code`` is the synthetic value -1 because libswe does
        not return a separate status code.
    :Raises TypeError: If an argument cannot be converted to its C type.
    :Raises ValueError: If an angle or date is non-finite, the date is
        outside the safe ephemeris range, or the flags are incompatible.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe iterates without a fixed iteration limit.
    """
    # Convert the date once, as CAPI would: the native call and the
    # check below use the same value. The longitude is converted first to
    # keep CAPI's order of argument errors.
    longitude = _c_double(longitude)
    tjd_et = _c_double(tjd_et)
    crossing, message = _capi.swe_mooncross(longitude, tjd_et, flags)
    if crossing < tjd_et:
        raise SwissEphemerisError("mooncross", -1, (crossing,), message)
    return types.LongitudeCrossingResult(crossing, message)


def mooncross_node(
    tjd_et: FloatLike, *, flags: SupportsIndex = constants.SEFLG_SWIEPH
) -> types.LunarNodeCrossingResult:
    """Find the next lunar crossing of the ecliptic in Terrestrial Time.

    :Args: float tjd_et, int flags=SEFLG_SWIEPH

    :Param float tjd_et: Finite starting Julian day in Terrestrial Time
        (TT), historically called Ephemeris Time (ET). The search is
        forward.
    :Param int flags: Keyword-only calculation flags, default
        ``SEFLG_SWIEPH``. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT`` and
        ``SEFLG_SIDEREAL`` affect the position; sidereal calculations use
        the configured sidereal mode. Libswe adds ``SEFLG_SPEED``.
        Equatorial, Cartesian and radian flags are rejected: the search uses
        ecliptic longitude, latitude and speed in degrees.
        Heliocentric and barycentric flags are incompatible with this
        search.
    :Return: ``(jd_cross, longitude, latitude, message)``. The crossing is a
        Julian day in TT. Longitude and latitude give the Moon's ecliptic
        position in degrees, with latitude within one milliarcsecond of
        zero. Message is the original libswe diagnostic or an empty string.
    :Rtype: swisseph.types.LunarNodeCrossingResult
    :Raises SwissEphemerisError: If libswe returns a date before tjd_et. The
        exception preserves the date and coordinates in ``xx`` and the
        message in ``serr``. Its ``return_code`` is the synthetic value -1:
        libswe does not return a separate status code.
    :Raises TypeError: If an argument cannot be converted to its C type.
    :Raises ValueError: If tjd_et is non-finite, or flags request
        equatorial, Cartesian or radian
        coordinates.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe compares the starting latitude with daily samples beginning one
    day later, then refines a sign change. Its loops have no fixed iteration
    limit.
    """
    flags = _operator.index(flags)
    if flags & constants.SEFLG_EQUATORIAL:
        raise ValueError("flags must request ecliptic coordinates in degrees")
    # Convert the date once, as CAPI would: the native call and the
    # check below use the same value.
    tjd_et = _c_double(tjd_et)
    crossing, longitude, latitude, message = _capi.swe_mooncross_node(tjd_et, flags)
    if crossing < tjd_et:
        raise SwissEphemerisError(
            "mooncross_node", -1, (crossing, longitude, latitude), message
        )
    return types.LunarNodeCrossingResult(crossing, longitude, latitude, message)


def mooncross_node_ut(
    tjd_ut: FloatLike, *, flags: SupportsIndex = constants.SEFLG_SWIEPH
) -> types.LunarNodeCrossingResult:
    """Find the next lunar crossing of the ecliptic in Universal Time.

    :Args: float tjd_ut, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite starting Julian day in Universal Time (UT).
        The search is forward.
    :Param int flags: Keyword-only calculation flags, default
        ``SEFLG_SWIEPH``. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT`` and
        ``SEFLG_SIDEREAL`` affect the position; sidereal calculations use
        the configured sidereal mode. Libswe adds ``SEFLG_SPEED``.
        Equatorial, Cartesian and radian flags are rejected: the search uses
        ecliptic longitude, latitude and speed in degrees.
        Heliocentric and barycentric flags are incompatible with this
        search.
    :Return: ``(jd_cross, longitude, latitude, message)``. The crossing is a
        Julian day in UT. Longitude and latitude give the Moon's ecliptic
        position in degrees, with latitude within one milliarcsecond of
        zero. Message is the original libswe diagnostic or an empty string.
    :Rtype: swisseph.types.LunarNodeCrossingResult
    :Raises SwissEphemerisError: If libswe returns a date before tjd_ut. The
        exception preserves the date and coordinates in ``xx`` and the
        message in ``serr``. Its ``return_code`` is the synthetic value -1:
        libswe does not return a separate status code.
    :Raises TypeError: If an argument cannot be converted to its C type.
    :Raises ValueError: If tjd_ut is non-finite, or flags request
        equatorial, Cartesian or radian
        coordinates.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe compares the starting latitude with daily samples beginning one
    day later, then refines a sign change. Its loops have no fixed iteration
    limit.
    """
    flags = _operator.index(flags)
    if flags & constants.SEFLG_EQUATORIAL:
        raise ValueError("flags must request ecliptic coordinates in degrees")
    # Convert the date once, as CAPI would: the native call and the
    # check below use the same value.
    tjd_ut = _c_double(tjd_ut)
    crossing, longitude, latitude, message = _capi.swe_mooncross_node_ut(tjd_ut, flags)
    if crossing < tjd_ut:
        raise SwissEphemerisError(
            "mooncross_node_ut", -1, (crossing, longitude, latitude), message
        )
    return types.LunarNodeCrossingResult(crossing, longitude, latitude, message)


def mooncross_ut(
    longitude: FloatLike,
    tjd_ut: FloatLike,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.LongitudeCrossingResult:
    """Find the next lunar longitude crossing in Universal Time.

    :Args: float longitude, float tjd_ut, int flags=SEFLG_SWIEPH

    :Param float longitude: Finite target ecliptic longitude in degrees, or
        right ascension in degrees with ``SEFLG_EQUATORIAL``. Angular
        differences are normalized to a full revolution.
    :Param float tjd_ut: Finite starting Julian day in Universal Time (UT).
        The search is forward.
    :Param int flags: Keyword-only calculation flags, default
        ``SEFLG_SWIEPH``. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT``,
        ``SEFLG_SIDEREAL`` and ``SEFLG_EQUATORIAL`` affect the position.
        Sidereal calculations use the configured sidereal mode. Libswe adds
        ``SEFLG_SPEED``; Cartesian and radian flags are rejected because the
        search uses angular coordinates and speed in degrees.
        Heliocentric and barycentric flags are incompatible with this
        search.
    :Return: ``(jd_cross, message)``: the crossing Julian day in UT and the
        original libswe diagnostic or an empty string. Libswe documents a
        precision of one milliarcsecond in the returned angular position.
    :Rtype: swisseph.types.LongitudeCrossingResult
    :Raises SwissEphemerisError: If libswe returns a date before tjd_ut. The
        exception preserves that date in ``xx`` and the message in ``serr``;
        its ``return_code`` is the synthetic value -1 because libswe does
        not return a separate status code.
    :Raises TypeError: If an argument cannot be converted to its C type.
    :Raises ValueError: If an angle or date is non-finite, the date is
        outside the safe ephemeris range, or the flags are incompatible.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe iterates without a fixed iteration limit.
    """
    # Convert the date once, as CAPI would: the native call and the
    # check below use the same value. The longitude is converted first to
    # keep CAPI's order of argument errors.
    longitude = _c_double(longitude)
    tjd_ut = _c_double(tjd_ut)
    crossing, message = _capi.swe_mooncross_ut(longitude, tjd_ut, flags)
    if crossing < tjd_ut:
        raise SwissEphemerisError("mooncross_ut", -1, (crossing,), message)
    return types.LongitudeCrossingResult(crossing, message)


def solcross(
    longitude: FloatLike,
    tjd_et: FloatLike,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.LongitudeCrossingResult:
    """Find the next solar longitude crossing in Terrestrial Time.

    :Args: float longitude, float tjd_et, int flags=SEFLG_SWIEPH

    :Param float longitude: Finite target ecliptic longitude in degrees, or
        right ascension in degrees with ``SEFLG_EQUATORIAL``. Angular
        differences are normalized to a full revolution.
    :Param float tjd_et: Finite starting Julian day in Terrestrial Time
        (TT), historically called Ephemeris Time (ET). The search is
        forward.
    :Param int flags: Keyword-only calculation flags, default
        ``SEFLG_SWIEPH``. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT``,
        ``SEFLG_SIDEREAL`` and ``SEFLG_EQUATORIAL`` affect the position.
        Sidereal calculations use the configured sidereal mode. Libswe adds
        ``SEFLG_SPEED``. Cartesian, radian, heliocentric and barycentric
        flags are rejected because the search requires geocentric or
        topocentric angular coordinates and speed in degrees.
    :Return: ``(jd_cross, message)``: the crossing Julian day in TT and the
        original libswe diagnostic or an empty string. Libswe documents a
        precision of one milliarcsecond in the returned angular position.
    :Rtype: swisseph.types.LongitudeCrossingResult
    :Raises SwissEphemerisError: If libswe returns a date before tjd_et. The
        exception preserves that date in ``xx`` and the message in ``serr``;
        its ``return_code`` is the synthetic value -1 because libswe does
        not return a separate status code.
    :Raises TypeError: If an argument cannot be converted to its C type.
    :Raises ValueError: If longitude or tjd_et is non-finite, or flags
        request Cartesian, radian,
        heliocentric or barycentric coordinates.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe iterates without a fixed iteration limit.
    """
    # Convert the date once, as CAPI would: the native call and the
    # check below use the same value. The longitude is converted first to
    # keep CAPI's order of argument errors.
    longitude = _c_double(longitude)
    tjd_et = _c_double(tjd_et)
    crossing, message = _capi.swe_solcross(longitude, tjd_et, flags)
    if crossing < tjd_et:
        raise SwissEphemerisError("solcross", -1, (crossing,), message)
    return types.LongitudeCrossingResult(crossing, message)


def solcross_ut(
    longitude: FloatLike,
    tjd_ut: FloatLike,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.LongitudeCrossingResult:
    """Find the next solar longitude crossing in Universal Time.

    :Args: float longitude, float tjd_ut, int flags=SEFLG_SWIEPH

    :Param float longitude: Finite target ecliptic longitude in degrees, or
        right ascension in degrees with ``SEFLG_EQUATORIAL``. Angular
        differences are normalized to a full revolution.
    :Param float tjd_ut: Finite starting Julian day in Universal Time (UT).
        The search is forward.
    :Param int flags: Keyword-only calculation flags, default
        ``SEFLG_SWIEPH``. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT``,
        ``SEFLG_SIDEREAL`` and ``SEFLG_EQUATORIAL`` affect the position.
        Sidereal calculations use the configured sidereal mode. Libswe adds
        ``SEFLG_SPEED``. Cartesian, radian, heliocentric and barycentric
        flags are rejected because the search requires geocentric or
        topocentric angular coordinates and speed in degrees.
    :Return: ``(jd_cross, message)``: the crossing Julian day in UT and the
        original libswe diagnostic or an empty string. Libswe documents a
        precision of one milliarcsecond in the returned angular position.
    :Rtype: swisseph.types.LongitudeCrossingResult
    :Raises SwissEphemerisError: If libswe returns a date before tjd_ut. The
        exception preserves that date in ``xx`` and the message in ``serr``;
        its ``return_code`` is the synthetic value -1 because libswe does
        not return a separate status code.
    :Raises TypeError: If an argument cannot be converted to its C type.
    :Raises ValueError: If longitude or tjd_ut is non-finite, or flags
        request Cartesian, radian,
        heliocentric or barycentric coordinates.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe iterates without a fixed iteration limit.
    """
    # Convert the date once, as CAPI would: the native call and the
    # check below use the same value. The longitude is converted first to
    # keep CAPI's order of argument errors.
    longitude = _c_double(longitude)
    tjd_ut = _c_double(tjd_ut)
    crossing, message = _capi.swe_solcross_ut(longitude, tjd_ut, flags)
    if crossing < tjd_ut:
        raise SwissEphemerisError("solcross_ut", -1, (crossing,), message)
    return types.LongitudeCrossingResult(crossing, message)
