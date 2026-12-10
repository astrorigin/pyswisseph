# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Angle and centisecond arithmetic, formatting and coordinate transforms."""

from __future__ import annotations

from collections.abc import Iterable
from typing import SupportsIndex
import math as _math
import operator as _operator

from . import capi as _capi
from . import types
from .types import FloatLike
from ._validation import (
    _finite_float,
    _float_items,
    _integer,
    _latin1_char,
    _leading_items,
    _real_float,
)


def cotrans(
    coordinates: Iterable[FloatLike],
    obliquity: FloatLike,
) -> types.CoordinateTransformResult:
    """Transform polar coordinates between equatorial and ecliptic systems.

    :Args: sequence coordinates, float obliquity

    :Param coordinates: Sequence or other iterable of at least three numeric
        values. Only the first three items are read; additional items, such
        as the speeds of a calculation result, are ignored:

        * ``coordinates[0]`` is right ascension for an equatorial input, or
          ecliptic longitude for an ecliptic input, in degrees. Right
          ascension is expressed in degrees, not hours.
        * ``coordinates[1]`` is declination for an equatorial input, or
          ecliptic latitude for an ecliptic input, in degrees.
        * ``coordinates[2]`` is distance. Libswe does not use it in the
          angular transformation and returns it unchanged. It may be set to
          ``1.0`` when no physical distance is required.

    :Type coordinates: iterable of float
    :Param float obliquity: Obliquity of the ecliptic in degrees. A positive
        value transforms equatorial coordinates to ecliptic coordinates. A
        negative value transforms ecliptic coordinates to equatorial
        coordinates. The value is passed to libswe without angular
        normalization or range validation.
    :Return: A three-item tuple containing transformed longitude and
        latitude in degrees, followed by the original distance unchanged.
        For an equatorial-to-ecliptic transformation the first two items are
        ecliptic longitude and latitude. For an ecliptic-to-equatorial
        transformation they are right ascension and declination; right
        ascension is returned in degrees, not hours.
    :Rtype: swisseph.types.CoordinateTransformResult
    :Raises TypeError: If *coordinates* has an incompatible type or fewer
        than three items, or a coordinate or *obliquity* cannot be converted
        to a C double.
    """
    # Values pass to libswe unchanged: no finiteness or range check.
    coordinates = _float_items(
        _leading_items(coordinates, "coordinates", 3), "coordinates", finite=False
    )

    return types.CoordinateTransformResult(*_capi.swe_cotrans(coordinates, obliquity))


def cotrans_sp(
    coordinates: Iterable[FloatLike], obliquity: FloatLike
) -> types.CoordinateTransformWithSpeedsResult:
    """Transform polar position and speed between coordinate systems.

    :Args: sequence coordinates, float obliquity

    :Param coordinates: Sequence or other iterable of at least six numeric
        values. Only the first six items are read; additional items are
        ignored:

        * ``coordinates[0]`` is right ascension for an equatorial input, or
          ecliptic longitude for an ecliptic input, in degrees. Right
          ascension is expressed in degrees, not hours.
        * ``coordinates[1]`` is declination for an equatorial input, or
          ecliptic latitude for an ecliptic input, in degrees.
        * ``coordinates[2]`` is distance. Libswe returns it unchanged.
        * ``coordinates[3]`` is speed in right ascension or ecliptic
          longitude, in degrees per the time unit used by the caller.
        * ``coordinates[4]`` is speed in declination or ecliptic latitude,
          in degrees per the same time unit.
        * ``coordinates[5]`` is radial speed. Libswe returns it unchanged.

    :Type coordinates: iterable of float
    :Param float obliquity: Obliquity of the ecliptic in degrees. A positive
        value transforms equatorial position and speed to ecliptic values. A
        negative value performs the inverse transformation. The value is
        passed to libswe without angular normalization or range validation.
        Zero leaves the frame unchanged.
    :Return: A six-item tuple containing transformed longitude, latitude,
        distance, longitudinal speed, latitudinal speed, and radial speed.
        Angular values are in degrees and degrees per the caller's time
        unit. Distance and radial speed are returned unchanged. For an
        ecliptic-to-equatorial transformation, longitude and latitude mean
        right ascension and declination, and right ascension is in degrees.
    :Rtype: swisseph.types.CoordinateTransformWithSpeedsResult
    :Raises TypeError: If *coordinates* has an incompatible type or fewer
        than six items, or a coordinate or *obliquity* cannot be converted to
        a C double.
    """
    # Values pass to libswe unchanged: no finiteness or range check.
    coordinates = _float_items(
        _leading_items(coordinates, "coordinates", 6), "coordinates", finite=False
    )

    return types.CoordinateTransformWithSpeedsResult(
        *_capi.swe_cotrans_sp(coordinates, obliquity)
    )


def cs2degstr(centiseconds: SupportsIndex) -> str:
    """Format centiseconds of arc as degrees, minutes, and seconds.

    :Args: int centiseconds

    :Param int centiseconds: Non-negative angle in centiseconds of arc, in
        the range 0 through 2147483647. Libswe truncates the value towards
        zero to a whole number of arcseconds and reduces it to a position
        within a 30-degree cycle.
    :Return: A string formatted as two character positions for degrees, the
        degree sign, two digits for minutes, an apostrophe, and two digits
        for seconds. A single-digit degree value has a leading space, for
        example ``" 4°47'17"``. The string has no trailing arcsecond symbol.
    :Rtype: str
    :Raises TypeError: If *centiseconds* is not an integer or does not
        provide Python's integer index protocol.
    :Raises ValueError: If *centiseconds* is negative or greater than the
        largest signed 32-bit integer accepted by libswe.
    """
    centiseconds = _integer(centiseconds, "centiseconds")
    if not 0 <= centiseconds <= 2**31 - 1:
        raise ValueError("centiseconds must be between 0 and 2147483647")

    return _capi.swe_cs2degstr(centiseconds)


def cs2lonlatstr(
    centiseconds: SupportsIndex,
    positive_marker: str = "+",
    negative_marker: str = "-",
) -> str:
    """Format longitude or latitude centiseconds with a directional marker.

    :Args: int centiseconds, str positive_marker="+", str
        negative_marker="-"

    :Param int centiseconds: Signed longitude or latitude in centiseconds of
        arc, in the range -2147483597 through 2147483597. Libswe formats the
        absolute magnitude, rounded to the nearest whole arcsecond, and uses
        the sign only to select a marker. Degrees are reduced to the range 0
        through 999. The value -2147483648 is excluded because its absolute
        magnitude is not representable by libswe's signed 32-bit type.
    :Param str positive_marker: One character placed between degrees and
        minutes when *centiseconds* is positive or zero. The default is
        ``"+"``. Values such as ``"E"`` or ``"N"`` may be used for longitude
        or latitude. The character must be encodable as one Latin-1 byte.
    :Param str negative_marker: One character placed between degrees and
        minutes when *centiseconds* is negative. The default is ``"-"``.
        Values such as ``"W"`` or ``"S"`` may be used for longitude or
        latitude. The character must be encodable as one Latin-1 byte.
    :Return: The absolute angle as ``degrees<marker>minutes'seconds``.
        Leading spaces before degrees are removed. When the rounded seconds
        equal zero, the apostrophe and seconds are omitted.
    :Rtype: str
    :Raises TypeError: If *centiseconds* is not an integer or does not
        provide Python's integer index protocol, or if a marker is not a
        string.
    :Raises OverflowError: If *centiseconds* exceeds the C integer range.
    :Raises ValueError: If *centiseconds* is outside the supported range, or
        if a marker is not exactly one Latin-1 character.
    """
    centiseconds = _integer(centiseconds, "centiseconds")

    positive_marker_bytes = _latin1_char(positive_marker, "positive_marker")
    negative_marker_bytes = _latin1_char(negative_marker, "negative_marker")

    return _capi.swe_cs2lonlatstr(
        centiseconds,
        positive_marker_bytes,
        negative_marker_bytes,
    )


def cs2timestr(
    centiseconds: SupportsIndex,
    separator: str = ":",
    suppress_zero: bool = False,
) -> str:
    """Format time centiseconds as hours, minutes, and seconds.

    :Args: int centiseconds, str separator=":", bool suppress_zero=False

    :Param int centiseconds: Non-negative time in centiseconds, in the range
        0 through 2147483597. Libswe rounds the value to the nearest whole
        second and reduces it to a position within a 24-hour cycle. The
        upper bound leaves room for the 50 centiseconds added internally by
        libswe before rounding, avoiding signed 32-bit overflow.
    :Param str separator: One character placed between hours and minutes
        and, unless zero seconds are suppressed, between minutes and
        seconds. The default is ``":"``. The character must be encodable as
        one Latin-1 byte.
    :Param bool suppress_zero: If ``True``, omit the second separator and
        the seconds when the rounded seconds value is zero. Hours and
        minutes are never suppressed. The default is ``False``.
    :Return: The rounded time as
        ``hours<separator>minutes<separator>seconds``. Hours, minutes, and
        included seconds each occupy two digits. When *suppress_zero* is
        true and the rounded seconds are zero, only hours and minutes are
        returned.
    :Rtype: str
    :Raises TypeError: If *centiseconds* is not an integer or does not
        provide Python's integer index protocol, if *separator* is not a
        string, or if *suppress_zero* is not a bool.
    :Raises ValueError: If *centiseconds* is outside the supported range, or
        if *separator* is not exactly one Latin-1 character.
    """
    centiseconds = _integer(centiseconds, "centiseconds")
    if not 0 <= centiseconds <= 2**31 - 51:
        raise ValueError("centiseconds must be between 0 and 2147483597")

    separator_bytes = _latin1_char(separator, "separator")
    try:
        separator_value = separator_bytes[0]
    except UnicodeEncodeError:
        raise ValueError("separator must be a Latin-1 character") from None

    if not isinstance(suppress_zero, bool):
        raise TypeError("suppress_zero must be a bool")

    return _capi.swe_cs2timestr(
        centiseconds,
        separator_value,
        suppress_zero,
    )


def csnorm(centiseconds: SupportsIndex) -> int:
    """Normalize angular centiseconds to one 360-degree cycle.

    :Args: int centiseconds

    :Param int centiseconds: Signed angle in centiseconds of arc, in the
        range -2147483648 through 2147483647. One centisecond of arc is
        1/100 of an arcsecond, and one degree is 360000 centiseconds.
        Positive and negative values are accepted.
    :Return: The equivalent angle in the half-open interval from 0 degrees
        inclusive to 360 degrees exclusive, represented as an integer from 0
        through 129599999 centiseconds of arc. Multiples of 360 degrees
        return zero.
    :Rtype: int
    :Raises TypeError: If *centiseconds* is not an integer or does not
        provide Python's integer index protocol.
    :Raises ValueError: If *centiseconds* is outside the signed 32-bit range
        accepted by libswe.
    """
    centiseconds = _integer(centiseconds, "centiseconds")
    if not -(2**31) <= centiseconds <= 2**31 - 1:
        raise ValueError(
            "centiseconds must be between -2147483648 and 2147483647"
        )

    return _capi.swe_csnorm(centiseconds)


def csroundsec(centiseconds: SupportsIndex) -> int:
    """Round angular centiseconds to a whole arcsecond.

    :Args: int centiseconds

    :Param int centiseconds: Non-negative angle in centiseconds of arc, in
        the range 0 through 2147483597. One centisecond of arc is 1/100 of
        an arcsecond. The upper bound ensures that both libswe's addition of
        50 centiseconds and its rounded result remain representable as
        signed 32-bit integers.
    :Return: The angle rounded to a multiple of 100 centiseconds,
        representing a whole arcsecond. A fractional arcsecond below 0.50 is
        rounded down, and a fraction of 0.50 or greater is normally rounded
        up. If rounding up would reach an exact multiple of 30 degrees,
        libswe instead rounds down to the preceding whole arcsecond so that
        the result remains in the preceding zodiacal sign.
    :Rtype: int
    :Raises TypeError: If *centiseconds* is not an integer or does not
        provide Python's integer index protocol.
    :Raises OverflowError: If *centiseconds* exceeds the C integer range.
    :Raises ValueError: If *centiseconds* is negative or exceeds the largest
        value that libswe can round without signed 32-bit overflow.
    """
    centiseconds = _integer(centiseconds, "centiseconds")
    if centiseconds < 0:
        raise ValueError("centiseconds must not be negative")

    return _capi.swe_csroundsec(centiseconds)


def d2l(value: FloatLike) -> int:
    """Round a real value to a signed 32-bit integer.

    :Args: float value

    :Param float value: Finite real value strictly between -2147483647.5 and
        2147483647.5. Values may be supplied as Python integers, floats, or
        objects implementing numeric conversion to ``float``. Exact
        half-integers are rounded away from zero.
    :Return: The nearest integer, with an exact fractional magnitude of 0.5
        rounded away from zero. The result is representable as a signed
        32-bit integer.
    :Rtype: int
    :Raises TypeError: If *value* is textual or cannot be converted to a
        real C ``double``.
    :Raises ValueError: If *value* is NaN, infinite, or outside the range
        that libswe can convert safely to a signed 32-bit integer.
    """
    value = _real_float(value, "value must be a real number")

    if not _math.isfinite(value) or not -2147483647.5 < value < 2147483647.5:
        raise ValueError(
            "value must be finite and strictly between "
            "-2147483647.5 and 2147483647.5"
        )

    return _capi.swe_d2l(value)


def deg_midp(start: FloatLike, end: FloatLike) -> float:
    """Return the midpoint of the shortest directed arc between two angles.

    :Args: float start, float end

    :Param float start: Finite starting position in degrees. The angle need
        not already be normalized to one revolution.
    :Param float end: Finite ending position in degrees. Libswe selects the
        signed difference from *start* to *end* in the half-open interval
        [-180, 180) and places the midpoint halfway along that directed arc.
    :Return: Midpoint in degrees as a float normalized to the half-open
        interval [0, 360). At an exact separation of 180 degrees, libswe
        selects a difference of -180 degrees; consequently
        ``deg_midp(0, 180)`` returns 270 while ``deg_midp(180, 0)`` returns
        90. During normalization, a remainder whose absolute value is below
        1e-13 degrees is replaced with zero.
    :Rtype: float
    :Raises TypeError: If *start* or *end* is textual or cannot be converted
        to a real C ``double``.
    :Raises ValueError: If *start* or *end* is NaN or infinite.
    """
    start, end = [
        _finite_float(value, name)
        for name, value in (("start", start), ("end", end))
    ]
    return _capi.swe_deg_midp(end, start)


def degnorm(angle: FloatLike) -> float:
    """Normalize an angle in degrees to one complete revolution.

    :Args: float angle

    :Param float angle: Finite angle in degrees. Positive and negative
        values and values spanning any number of revolutions are accepted.
    :Return: Equivalent angle as a float in the half-open interval [0, 360).
        Libswe replaces a remainder whose absolute value is strictly below
        1e-13 degrees with positive zero before correcting a negative
        result.
    :Rtype: float
    :Raises TypeError: If *angle* is textual or cannot be converted to a
        real C ``double``.
    :Raises ValueError: If *angle* is NaN or infinite.
    """
    angle = _finite_float(angle, "angle")

    return _capi.swe_degnorm(angle)


def difcs2n(first: SupportsIndex, second: SupportsIndex) -> int:
    """Calculate a signed angular difference in centiseconds.

    :Args: int first, int second

    :Param int first: First angular value in centiseconds of arc, in the
        signed 32-bit range -2147483648 through 2147483647. One centisecond
        of arc is 1/100 of an arcsecond; one degree is 360000 centiseconds.
    :Param int second: Second angular value in centiseconds of arc, in the
        same signed 32-bit range and unit as *first*.
    :Return: ``first - second`` normalized to the half-open interval from
        -180 degrees inclusive to +180 degrees exclusive, as an integer from
        -64800000 through 64799999 centiseconds of arc. Consequently, an
        exact difference of positive 180 degrees is represented by -180
        degrees.
    :Rtype: int
    :Raises TypeError: If *first* or *second* is not an integer or does not
        provide Python's integer index protocol.
    :Raises ValueError: If either input is outside the signed 32-bit range,
        or if their difference is outside that range. The latter validation
        prevents overflow in the current libswe C implementation before it
        normalizes the difference.
    """
    first = _integer(first, "first")
    second = _integer(second, "second")

    lower_bound = -(2**31)
    upper_bound = 2**31 - 1
    if not lower_bound <= first <= upper_bound:
        raise ValueError("first must be between -2147483648 and 2147483647")
    if not lower_bound <= second <= upper_bound:
        raise ValueError("second must be between -2147483648 and 2147483647")
    if not lower_bound <= first - second <= upper_bound:
        raise ValueError(
            "first - second must be between -2147483648 and 2147483647"
        )

    return _capi.swe_difcs2n(first, second)


def difcsn(first: SupportsIndex, second: SupportsIndex) -> int:
    """Calculate a positive angular difference in centiseconds.

    :Args: int first, int second

    :Param int first: First angular value in centiseconds of arc, in the
        signed 32-bit range -2147483648 through 2147483647. One centisecond
        of arc is 1/100 of an arcsecond; one degree is 360000 centiseconds.
    :Param int second: Second angular value in centiseconds of arc, in the
        same signed 32-bit range and unit as *first*.
    :Return: ``first - second`` normalized to the half-open interval from 0
        degrees inclusive to 360 degrees exclusive, as an integer from 0
        through 129599999 centiseconds of arc. An exact multiple of 360
        degrees is represented by zero.
    :Rtype: int
    :Raises TypeError: If *first* or *second* is not an integer or does not
        provide Python's integer index protocol.
    :Raises ValueError: If either input is outside the signed 32-bit range,
        or if their difference is outside that range. The latter validation
        prevents overflow in the current libswe C implementation before it
        normalizes the difference.
    """
    first = _integer(first, "first")
    second = _integer(second, "second")

    lower_bound = -(2**31)
    upper_bound = 2**31 - 1
    if not lower_bound <= first <= upper_bound:
        raise ValueError("first must be between -2147483648 and 2147483647")
    if not lower_bound <= second <= upper_bound:
        raise ValueError("second must be between -2147483648 and 2147483647")
    if not lower_bound <= first - second <= upper_bound:
        raise ValueError(
            "first - second must be between -2147483648 and 2147483647"
        )

    return _capi.swe_difcsn(first, second)


def difdeg2n(first: FloatLike, second: FloatLike) -> float:
    """Calculate the shortest signed angular difference in degrees.

    :Args: float first, float second

    :Param float first: Finite first angular value in degrees. Values
        outside one revolution are reduced by libswe.
    :Param float second: Finite second angular value in degrees, in the same
        unit as *first*. Values outside one revolution are reduced by
        libswe.
    :Return: ``first - second`` normalized to the half-open interval from
        -180 degrees inclusive to +180 degrees exclusive. An exact positive
        180-degree difference is represented by -180 degrees.
    :Rtype: float
    :Raises TypeError: If *first* or *second* is textual or cannot be
        converted to a real C ``double``.
    :Raises ValueError: If either input is NaN or infinite, or if their
        difference cannot be represented as a finite C ``double``.
    """
    first = _finite_float(first, "first")

    second = _finite_float(second, "second")

    if not _math.isfinite(first - second):
        raise ValueError("first - second must be finite")

    return _capi.swe_difdeg2n(first, second)


def difdegn(first: FloatLike, second: FloatLike) -> float:
    """Calculate an angular difference normalized to one revolution.

    :Args: float first, float second

    :Param float first: Finite first angular value in degrees.
    :Param float second: Finite second angular value in degrees, subtracted
        from *first*.
    :Return: ``first - second`` in degrees, normalized to the half-open
        interval from 0 inclusive to 360 exclusive. Libswe sets a remainder
        whose absolute value is less than 1e-13 degrees to positive zero
        before adjusting negative remainders.
    :Rtype: float
    :Raises TypeError: If either argument is textual or cannot be converted
        to a real C ``double``.
    :Raises ValueError: If either argument is not finite or their difference
        cannot be represented as a finite C ``double``.
    """
    first = _finite_float(first, "first")

    second = _finite_float(second, "second")

    if not _math.isfinite(first - second):
        raise ValueError("first - second must be finite")

    return _capi.swe_difdegn(first, second)


def difrad2n(first: FloatLike, second: FloatLike) -> float:
    """Calculate a signed angular difference in radians.

    :Args: float first, float second

    :Param float first: Finite first angular value in radians.
    :Param float second: Finite second angular value in radians, subtracted
        from *first*.
    :Return: ``first - second`` normalized to the half-open interval from
        -pi inclusive to +pi exclusive, in radians. An exact positive pi
        difference is represented by -pi. Libswe sets a remainder whose
        absolute value is less than 1e-13 radians to positive zero before
        adjusting negative remainders.
    :Rtype: float
    :Raises TypeError: If either argument is textual or cannot be converted
        to a real C ``double``.
    :Raises ValueError: If either argument is not finite or their difference
        cannot be represented as a finite C ``double``.
    """
    first = _finite_float(first, "first")

    second = _finite_float(second, "second")

    if not _math.isfinite(first - second):
        raise ValueError("first - second must be finite")

    return _capi.swe_difrad2n(first, second)


def rad_midp(start: FloatLike, end: FloatLike) -> float:
    """Return the midpoint of the shortest directed arc between two angles.

    :Args: float start, float end

    :Param float start: Finite starting position in radians; it need not be
        normalized to one revolution.
    :Param float end: Finite ending position in radians; it need not be
        normalized. Libswe selects the shortest directed arc from start to
        end.
    :Return: Midpoint in radians, normalized to one revolution. Libswe first
        converts the positions to degrees and chooses the signed difference
        in [-180, 180), then converts the normalized midpoint back to
        radians. At exact opposition the difference is -180 degrees:
        consequently ``rad_midp(0, pi)`` is 3*pi/2 and ``rad_midp(pi, 0)``
        is pi/2. Degree normalization replaces a remainder whose absolute
        value is below 1e-13 degrees with zero.
    :Rtype: float
    :Raises TypeError: If start or end is textual or not a real number.
    :Raises ValueError: If start or end is non-finite.
    """
    start, end = [
        _finite_float(value, name)
        for name, value in (("start", start), ("end", end))
    ]
    return _capi.swe_rad_midp(end, start)


def radnorm(angle: FloatLike) -> float:
    """Normalize an angle in radians to one complete revolution.

    :Args: float angle

    :Param float angle: Finite angle in radians; negative values and
        multiple revolutions are accepted.
    :Return: Equivalent angle in radians, normally in [0, 2*pi). Libswe
        replaces a remainder strictly smaller than 1e-13 radians in absolute
        value with positive zero before correcting a negative remainder.
    :Rtype: float
    :Raises TypeError: If angle is textual or cannot be converted to a real
        number.
    :Raises ValueError: If angle is non-finite.
    """
    angle = _finite_float(angle, "angle")
    return _capi.swe_radnorm(angle)


def split_deg(
    degree: FloatLike,
    *,
    flags: SupportsIndex = 0,
) -> types.SplitDegreesResult:
    """Split decimal degrees into degrees, arcminutes and arcseconds.

    :Args: float degree, int flags=0

    :Param float degree: Finite angle in decimal degrees. The safe
        magnitude depends on the rounding and sector flags because libswe
        converts intermediate values to signed 32-bit integers. Arbitrary
        angles are not generally normalized to one revolution.
    :Param int flags: Keyword-only bit mask, default zero for no rounding.
        ``SE_SPLIT_DEG_ROUND_SEC``, ``SE_SPLIT_DEG_ROUND_MIN`` and
        ``SE_SPLIT_DEG_ROUND_DEG`` round to whole seconds, minutes and
        degrees respectively. If combined, degree takes precedence over
        minute and second, and minute over second. ``SE_SPLIT_DEG_ZODIACAL``
        selects zodiac signs; ``SE_SPLIT_DEG_NAKSHATRA`` selects nakshatras
        for nonnegative angles and takes precedence over zodiacal mode.
        ``SE_SPLIT_DEG_KEEP_SIGN`` suppresses rounding across a sign or
        nakshatra boundary; ``SE_SPLIT_DEG_KEEP_DEG`` suppresses rounding
        across a degree boundary and takes precedence over KEEP_SIGN.
    :Return: ``(degrees, minutes, seconds, second_fraction, sign_or_sector)``.
        The first three items are integers, and second_fraction is a float from
        the unrounded seconds or zero when rounding is requested. Rounding
        to minutes zeros seconds; rounding to degrees also zeros minutes.
        The integer sign is +1 or -1 in ordinary mode. In zodiacal or
        nakshatra mode it is the zero-based sector index; a rounded boundary
        of 360 degrees wraps index 12 or 27 to zero. Libswe does not
        generally wrap indices for angles beyond one revolution.

        For a negative angle libswe uses its absolute value and skips the
        nakshatra branch; zodiacal mode replaces the negative sign with its
        sector index. The configured sidereal mode affects nakshatras:
        Sheoran mode adds 3 degrees 20 minutes and normalizes the angle.
    :Rtype: swisseph.types.SplitDegreesResult
    :Raises TypeError: If degree is not a real number or flags is not an
        integer.
    :Raises ValueError: If degree is outside the safe range for the flags.
    :Raises OverflowError: If an argument exceeds its C type range.
    """
    degree = _real_float(degree, "degree must be a real number")
    flags = _operator.index(flags)
    return types.SplitDegreesResult(*_capi.swe_split_deg(degree, flags))
