# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Calendar dates, Julian days, UTC, delta T, local and sidereal time."""

from __future__ import annotations

from typing import SupportsIndex
import math as _math
import operator as _operator

from . import capi as _capi
from . import constants
from . import types
from .types import FloatLike
from ._errors import SwissEphemerisError
from ._validation import (
    _finite_float,
    _integer,
    _real_float,
)


def date_conversion(
    year: SupportsIndex,
    month: SupportsIndex,
    day: SupportsIndex,
    hour: FloatLike = 12.0,
    cal: SupportsIndex = constants.SE_GREG_CAL,
) -> types.DateConversionResult:
    """Convert a calendar date to a Julian day and check its validity.

    :Args: int year, int month, int day, float hour=12.0, int
        cal=SE_GREG_CAL

    :Param int year: Calendar year using astronomical year numbering. Year
        zero corresponds to 1 BCE, year -1 to 2 BCE, and so on.
    :Param int month: Calendar month. Values outside the legal range are not
        rejected before calling libswe because checking and normalizing the
        supplied date is the purpose of this function.
    :Param int day: Calendar day of month. Invalid day numbers are likewise
        passed to libswe so their normalized Julian day remains available.
    :Param float hour: Finite Universal Time as decimal hours, including any
        fractional hour. The default is noon, or ``12.0``.
    :Param int cal: Calendar system, either
        :data:`swisseph.constants.SE_GREG_CAL` for the Gregorian calendar or
        :data:`swisseph.constants.SE_JUL_CAL` for the Julian calendar. The
        default is ``SE_GREG_CAL``.
    :Return: A named tuple ``(is_valid, julian_day)``. ``is_valid`` is a
        bool indicating whether reverse conversion by libswe reproduced the
        supplied year, month, and day. ``julian_day`` is the corresponding
        Julian day number as a float and is returned even when the date is
        invalid, in which case it represents libswe's normalized date.
    :Rtype: swisseph.types.DateConversionResult
    :Raises TypeError: If *hour* is not a real number, if *cal* is not an
        integer, or if a date component cannot be converted to a C ``int``.
    :Raises ValueError: If *hour* is not finite or *cal* is not one of the
        two supported calendar constants.
    :Raises OverflowError: If a date component does not fit in a C ``int``.
    """
    hour = _finite_float(hour, "hour")

    cal = _integer(cal, "cal")
    if cal not in (constants.SE_JUL_CAL, constants.SE_GREG_CAL):
        raise ValueError(
            "cal must be constants.SE_JUL_CAL or constants.SE_GREG_CAL"
        )

    calendar_byte = b"g" if cal == constants.SE_GREG_CAL else b"j"
    return_code, julian_day = _capi.swe_date_conversion(
        year,
        month,
        day,
        hour,
        calendar_byte,
    )
    return types.DateConversionResult(return_code == 0, julian_day)


def day_of_week(julian_day: FloatLike) -> int:
    """Return the weekday for a Julian day number.

    :Args: float julian_day

    :Param float julian_day: Finite Julian day number in the range
        -2145050364.5 inclusive through 2149916931.5 exclusive. Julian days
        begin at noon, while the civil weekday changes at midnight, which
        has a fractional Julian-day part of 0.5. The supported range ensures
        that libswe's floored intermediate value remains representable by a
        signed C ``int``.
    :Return: Weekday number as an integer compatible with
        ``datetime.date.weekday()``: 0 for Monday, 1 for Tuesday, 2 for
        Wednesday, 3 for Thursday, 4 for Friday, 5 for Saturday, or 6 for
        Sunday.
    :Rtype: int
    :Raises TypeError: If *julian_day* is textual or cannot be converted to
        a real C ``double``.
    :Raises ValueError: If *julian_day* is not finite or lies outside the
        range that libswe can process without undefined integer conversion.
    """
    julian_day = _real_float(julian_day, "julian_day must be a real number")

    if (
        not _math.isfinite(julian_day)
        or not -2145050364.5 <= julian_day < 2149916931.5
    ):
        raise ValueError(
            "julian_day must be finite and between -2145050364.5 inclusive "
            "and 2149916931.5 exclusive"
        )

    return _capi.swe_day_of_week(julian_day)


def deltat(julian_day_ut: FloatLike) -> float:
    """Calculate Delta T for a Julian day in Universal Time.

    :Args: float julian_day_ut

    :Param float julian_day_ut: Finite Julian day number in Universal Time
        (UT).
    :Return: Delta T, or Terrestrial Time minus Universal Time, expressed in
        days as a float. Multiply the result by 86400 to obtain seconds. The
        corresponding Terrestrial Time is ``julian_day_ut +
        deltat(julian_day_ut)``.
    :Rtype: float
    :Raises TypeError: If *julian_day_ut* is textual or cannot be converted
        to a real C ``double``.
    :Raises ValueError: If *julian_day_ut* is NaN or infinite.

    This is the older, state-dependent Delta T interface. Libswe guesses the
    ephemeris from its current state: SWIEPH is assumed unless a JPL file is
    open. The result also depends on the lunar tidal acceleration selected
    by earlier ephemeris or configuration calls. The current libswe default
    is the DE441 value :data:`swisseph.constants.SE_TIDAL_DEFAULT`.

    Consistent results require using the same ephemeris flags and a coherent
    set of ephemeris files throughout an application. For SWIEPH, configure
    a single ephemeris path before the first relevant libswe call, for
    example with the ``SE_EPHE_PATH`` environment variable. For JPL
    ephemerides, configure one JPL file consistently.

    Mixing older files based on ephemerides such as DE406 with current files
    based on DE441 can select different inherent lunar tidal accelerations
    and produce inconsistent Delta T and UT-based ephemeris results. Calling
    an older or fallback ephemeris can likewise change the automatically
    selected tidal acceleration. For explicit control of the ephemeris flag
    and access to libswe's warning or error message, prefer
    :func:`swisseph.deltat_ex`.
    """
    julian_day_ut = _finite_float(julian_day_ut, "julian_day_ut")

    return _capi.swe_deltat(julian_day_ut)


def deltat_ex(
    julian_day_ut: FloatLike, ephemeris_flag: SupportsIndex
) -> types.DeltaTResult:
    """Calculate Delta T for an explicitly selected ephemeris.

    :Args: float julian_day_ut, int ephemeris_flag

    :Param float julian_day_ut: Finite Julian day number in Universal Time
        (UT).
    :Param int ephemeris_flag: Exactly one ephemeris selector:
        :data:`swisseph.constants.SEFLG_SWIEPH` for Swiss Ephemeris files,
        :data:`swisseph.constants.SEFLG_JPLEPH` for a configured JPL file,
        or :data:`swisseph.constants.SEFLG_MOSEPH` for the analytical
        Moshier ephemeris. No default is provided because the purpose of this
        function is to make the ephemeris choice explicit.
    :Return: A named tuple ``(duration_days, message)``. ``duration_days``
        is Terrestrial
        Time minus Universal Time in days. Multiply it by 86400 for
        seconds, or add it to *julian_day_ut* to obtain the Julian day in
        Terrestrial Time. ``message`` is the exact warning or error text
        supplied by libswe, or an empty string. The computed value and
        message are returned together because the C API supplies no
        separate status code with which to classify the message.
    :Rtype: swisseph.types.DeltaTResult
    :Raises TypeError: If *julian_day_ut* is textual or cannot be converted
        to a real C ``double``, or if *ephemeris_flag* is not an integer.
    :Raises ValueError: If *julian_day_ut* is NaN or infinite, or if
        *ephemeris_flag* is not one of the three supported selectors.

    Delta T used by UT-based ephemeris calculations depends on the lunar
    tidal acceleration inherent in the selected ephemeris. The current
    libswe default is based on DE441. Mixing older files based on
    ephemerides such as DE406 with current DE441-based files can select
    inconsistent tidal accelerations and produce inconsistent results.

    Configure the SWIEPH path before the first relevant libswe call, for
    example with ``SE_EPHE_PATH``. Configure the intended JPL file before
    selecting JPLEPH. A request without the required initialization can
    still return a Delta T value together with a diagnostic message. Moshier
    does not require external ephemeris files for this calculation.
    """
    julian_day_ut = _finite_float(julian_day_ut, "julian_day_ut")

    ephemeris_flag = _integer(ephemeris_flag, "ephemeris_flag")
    if ephemeris_flag not in (
        constants.SEFLG_JPLEPH,
        constants.SEFLG_SWIEPH,
        constants.SEFLG_MOSEPH,
    ):
        raise ValueError(
            "ephemeris_flag must be constants.SEFLG_JPLEPH, "
            "constants.SEFLG_SWIEPH, or constants.SEFLG_MOSEPH"
        )

    days, message = _capi.swe_deltat_ex(julian_day_ut, ephemeris_flag)
    return types.DeltaTResult(days, message)


def jdet_to_utc(
    tjd_et: FloatLike,
    cal: SupportsIndex = constants.SE_GREG_CAL,
) -> types.CivilDateTime:
    """Convert a Julian day in Terrestrial Time to UTC calendar fields.

    :Args: float tjd_et, int cal=SE_GREG_CAL

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET).
    :Param int cal: Calendar selector, ``SE_GREG_CAL`` (default) for the
        Gregorian calendar or ``SE_JUL_CAL`` for the Julian calendar.
    :Return: Named tuple ``(year, month, day, hour, minute, second)``. The
        first five
        values are integers, and second is a float with fractional seconds.
        During a positive leap second, second can be at least 60 and below
        61. Years use astronomical numbering, with year 0 representing 1
        BCE.
    :Rtype: swisseph.types.CivilDateTime
    :Raises TypeError: If the date is not a real number or cal is not an
        integer.
    :Raises ValueError: If the date is non-finite or cal is not a calendar
        code.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe returns UT1 before 1972 and may return UT1 when its leap-second
    table is insufficient. Known leap seconds are built in; additional
    entries can be supplied through seleapsec.txt in the ephemeris path.
    """
    tjd_et = _finite_float(tjd_et, "tjd_et")
    cal = _operator.index(cal)
    if cal not in (constants.SE_GREG_CAL, constants.SE_JUL_CAL):
        raise ValueError("cal must be SE_GREG_CAL or SE_JUL_CAL")
    return types.CivilDateTime(*_capi.swe_jdet_to_utc(tjd_et, cal))


def jdut1_to_utc(
    tjd_ut: FloatLike,
    cal: SupportsIndex = constants.SE_GREG_CAL,
) -> types.CivilDateTime:
    """Convert a Julian day in UT1 to UTC calendar fields.

    :Args: float tjd_ut, int cal=SE_GREG_CAL

    :Param float tjd_ut: Finite Julian day in Universal Time (UT1).
    :Param int cal: Calendar selector, ``SE_GREG_CAL`` (default) for the
        Gregorian calendar or ``SE_JUL_CAL`` for the Julian calendar.
    :Return: Named tuple ``(year, month, day, hour, minute, second)``. The
        first five
        values are integers, and second is a float with fractional seconds.
        During a positive leap second, second can be at least 60 and below
        61. Years use astronomical numbering, with year 0 representing 1
        BCE.
    :Rtype: swisseph.types.CivilDateTime
    :Raises TypeError: If the date is not a real number or cal is not an
        integer.
    :Raises ValueError: If the date is non-finite or cal is not a calendar
        code.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe returns UT1 before 1972 and may return UT1 when its leap-second
    table is insufficient. Known leap seconds are built in; additional
    entries can be supplied through seleapsec.txt in the ephemeris path.
    """
    tjd_ut = _finite_float(tjd_ut, "tjd_ut")
    cal = _operator.index(cal)
    if cal not in (constants.SE_GREG_CAL, constants.SE_JUL_CAL):
        raise ValueError("cal must be SE_GREG_CAL or SE_JUL_CAL")
    return types.CivilDateTime(*_capi.swe_jdut1_to_utc(tjd_ut, cal))


def julday(
    year: SupportsIndex,
    month: SupportsIndex,
    day: SupportsIndex,
    hour: FloatLike = 12.0,
    cal: SupportsIndex = constants.SE_GREG_CAL,
) -> float:
    """Calculate the Julian day number for a calendar date.

    :Args: int year, int month, int day, float hour=12.0, int
        cal=SE_GREG_CAL

    :Param int year: Calendar year.
    :Param int month: Calendar month.
    :Param int day: Calendar day.
    :Param float hour: Finite time of day expressed as decimal hours.
    :Param int cal: Calendar system, either
        :data:`swisseph.constants.SE_GREG_CAL` for the Gregorian calendar or
        :data:`swisseph.constants.SE_JUL_CAL` for the Julian calendar.
    :Return: The Julian day number.
    :Rtype: float
    :Raises ValueError: If *hour* is non-finite or *cal* is not one
        of the two calendar constants.
    """
    cal = _integer(cal, "cal")
    if cal not in (constants.SE_JUL_CAL, constants.SE_GREG_CAL):
        raise ValueError(
            "cal must be constants.SE_JUL_CAL or constants.SE_GREG_CAL"
        )

    hour = _finite_float(hour, "hour")
    return _capi.swe_julday(year, month, day, hour, cal)


def lat_to_lmt(tjd_lat: FloatLike, geolon: FloatLike) -> types.SolarTimeResult:
    """Convert Local Apparent Time (LAT) to Local Mean Time (LMT).

    :Args: float tjd_lat, float geolon

    :Param float tjd_lat: Finite Julian day in Local Apparent Time (LAT).
    :Param float geolon: Finite geographic longitude in degrees, east
        positive and west negative. Libswe uses it to determine Universal
        Time for evaluating the equation of time.
    :Return: Named tuple ``(return_code, julian_day, message)``. The day is in
        Local Mean Time (LMT). The nonnegative status and any warning text
        from libswe are preserved; the message is empty if none was
        produced.
    :Rtype: swisseph.types.SolarTimeResult
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        output is preserved in ``xx`` as a one-item tuple, and the original
        message and status are preserved in ``serr`` and ``return_code``.
    :Raises TypeError: If an argument cannot be converted to a real number.
    :Raises ValueError: If an argument is non-finite.
    :Raises OverflowError: If a numeric argument exceeds the C double range.

    LAT is apparent solar time and LMT is mean solar time. Their difference,
    LAT minus LMT, is the equation of time. Libswe evaluates solar
    positions, so warnings can depend on initialization and the available
    ephemeris. Libswe iterates the calculation and returns the last
    evaluation's status.
    """
    values = [
        _finite_float(value, "time and longitude", plural=True)
        for value in (tjd_lat, geolon)
    ]
    code, result, message = _capi.swe_lat_to_lmt(*values)
    if code < 0:
        raise SwissEphemerisError("lat_to_lmt", code, (result,), message)
    return types.SolarTimeResult(code, result, message)


def lmt_to_lat(tjd_lmt: FloatLike, geolon: FloatLike) -> types.SolarTimeResult:
    """Convert Local Mean Time (LMT) to Local Apparent Time (LAT).

    :Args: float tjd_lmt, float geolon

    :Param float tjd_lmt: Finite Julian day in Local Mean Time (LMT).
    :Param float geolon: Finite geographic longitude in degrees, east
        positive and west negative. Libswe uses it to determine Universal
        Time for evaluating the equation of time.
    :Return: Named tuple ``(return_code, julian_day, message)``. The day is in
        Local Apparent Time (LAT). The nonnegative status and any warning
        text from libswe are preserved; the message is empty if none was
        produced.
    :Rtype: swisseph.types.SolarTimeResult
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        output is preserved in ``xx`` as a one-item tuple, and the original
        message and status are preserved in ``serr`` and ``return_code``.
    :Raises TypeError: If an argument cannot be converted to a real number.
    :Raises ValueError: If an argument is non-finite.
    :Raises OverflowError: If a numeric argument exceeds the C double range.

    LAT is apparent solar time and LMT is mean solar time. Their difference,
    LAT minus LMT, is the equation of time. Libswe evaluates solar
    positions, so warnings can depend on initialization and the available
    ephemeris. Libswe evaluates the equation of time at the corresponding
    UT.
    """
    values = [
        _finite_float(value, "time and longitude", plural=True)
        for value in (tjd_lmt, geolon)
    ]
    code, result, message = _capi.swe_lmt_to_lat(*values)
    if code < 0:
        raise SwissEphemerisError("lmt_to_lat", code, (result,), message)
    return types.SolarTimeResult(code, result, message)


def revjul(
    jd: FloatLike,
    cal: SupportsIndex = constants.SE_GREG_CAL,
) -> types.CalendarDateTime:
    """Convert a Julian day number to a calendar date and decimal hour.

    :Args: float jd, int cal=SE_GREG_CAL

    :Param float jd: Finite Julian day number, between
        ``-365 * (2**31 - 10000)`` and ``365 * (2**31 - 10000)`` inclusive.
        Julian days begin at noon, so midnight has a fractional part of 0.5.
    :Param int cal: Calendar selector, ``SE_GREG_CAL`` (default) or
        ``SE_JUL_CAL``. The chosen calendar is applied proleptically; there
        is no automatic transition between calendars.
    :Return: Named tuple ``(year, month, day, hour)``. Year uses astronomical
        numbering:
        year 0 is 1 BCE, year -1 is 2 BCE. Hour is a decimal value normally
        in [0, 24) and has the same time scale as jd: it is UT only if jd is
        supplied in UT. The fractional hour reflects floating-point
        precision.
    :Rtype: swisseph.types.CalendarDateTime
    :Raises TypeError: If jd is textual or not a real number, or cal is not
        an integer.
    :Raises ValueError: If jd is non-finite or outside the supported range,
        or cal is not one of the two calendar constants.
    :Raises OverflowError: If cal exceeds its C integer range.
    """
    jd = _real_float(jd, "jd must be a real number")
    limit = 365 * (2**31 - 10000)
    if not _math.isfinite(jd) or not -limit <= jd <= limit:
        raise ValueError("jd must be finite and within the supported range")
    cal = _operator.index(cal)
    if not -(2**31) <= cal < 2**31:
        raise OverflowError("calendar does not fit in a signed 32-bit integer")
    if cal not in (constants.SE_JUL_CAL, constants.SE_GREG_CAL):
        raise ValueError("cal must be constants.SE_JUL_CAL or constants.SE_GREG_CAL")
    return types.CalendarDateTime(*_capi.swe_revjul(jd, cal))


def sidtime(tjd_ut: FloatLike) -> float:
    """Calculate sidereal time at the Greenwich meridian.

    :Args: float tjd_ut

    :Param float tjd_ut: Finite Julian day in Universal Time (UT). Libswe
        obtains Delta T and calculates obliquity and nutation internally.
    :Return: Greenwich sidereal time in hours; multiply by 15 to obtain
        degrees. The result depends on Delta T and the active models.
    :Rtype: float
    :Raises TypeError: If tjd_ut is textual or not a real number.
    :Raises ValueError: If tjd_ut is non-finite.
    """
    tjd_ut = _finite_float(tjd_ut, "tjd_ut")
    return _capi.swe_sidtime(tjd_ut)


def sidtime0(
    tjd_ut: FloatLike,
    obliquity: FloatLike,
    nutation: FloatLike,
) -> float:
    """Calculate Greenwich sidereal time with supplied obliquity and nutation.

    :Args: float tjd_ut, float obliquity, float nutation

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param float obliquity: Finite true obliquity of the ecliptic, including
        nutation in obliquity, in degrees.
    :Param float nutation: Finite nutation in longitude, in degrees.
    :Return: Greenwich sidereal time in hours; multiply by 15 for degrees.
        Some sidereal-time models still use Delta T despite the supplied
        angles; the result depends on the active models.
    :Rtype: float
    :Raises TypeError: If an argument is textual or not a real number.
    :Raises ValueError: If an argument is non-finite.
    """
    values = [
        _finite_float(value, name)
        for name, value in (("tjd_ut", tjd_ut), ("obliquity", obliquity),
                            ("nutation", nutation))
    ]
    return _capi.swe_sidtime0(*values)


def time_equ(tjd_ut: FloatLike) -> types.TimeEquationResult:
    """Calculate the equation of time at a Julian day in Universal Time.

    :Args: float tjd_ut

    :Param float tjd_ut: Finite Julian day in Universal Time (UT), within
        the range supported by the ephemeris used by libswe.
    :Return: Named tuple ``(return_code, equation_days, message)``. The
        equation is local
        apparent solar time (LAT) minus local mean solar time (LMT),
        expressed in days; multiply by 1440 for minutes. A positive value
        means apparent solar time is ahead of mean solar time. The
        nonnegative status and the original libswe diagnostic are preserved;
        message is empty when no text is produced.
    :Rtype: swisseph.types.TimeEquationResult
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        output is preserved in ``xx`` as a one-item tuple and the original
        status and message in ``return_code`` and ``serr``.
    :Raises TypeError: If tjd_ut cannot be converted to a real number.
    :Raises ValueError: If tjd_ut is outside the safe ephemeris calendar
        range.

    Libswe calculates solar positions without an ephemeris flag argument.
    The selected ephemeris and messages can depend on initialization, an
    open JPL file and available ephemeris files. Use :func:`lmt_to_lat` and
    :func:`lat_to_lmt` for conversions between local mean and apparent time.
    """
    tjd_ut = _finite_float(tjd_ut, "tjd_ut")
    code, equation, message = _capi.swe_time_equ(tjd_ut)
    if code < 0:
        raise SwissEphemerisError("time_equ", code, (equation,), message)
    return types.TimeEquationResult(code, equation, message)


def utc_time_zone(
    year: SupportsIndex,
    month: SupportsIndex,
    day: SupportsIndex,
    hour: SupportsIndex,
    minute: SupportsIndex,
    second: FloatLike,
    offset: FloatLike,
) -> types.CivilDateTime:
    """Convert a Gregorian date and time by subtracting an hour offset.

    :Args: int year, int month, int day, int hour, int minute, float second,
        float offset

    :Param int year: Gregorian year in astronomical numbering, from -1000000
        through 1000000. Year 0 represents 1 BCE.
    :Param int month: Calendar month, 1 through 12.
    :Param int day: Day of month, from 1 through the last day of the month,
        accounting for Gregorian leap years even before its historical
        adoption.
    :Param int hour: Hour of day, 0 through 23.
    :Param int minute: Minute of hour, 0 through 59.
    :Param float second: Finite seconds, from 0 inclusive to 61 exclusive.
        Values of 60 or more indicate a positive leap second, whose actual
        occurrence is not checked. Fractional seconds are accepted.
    :Param float offset: Finite offset in decimal hours from -24 through 24,
        which libswe subtracts from the input time. For local time to UTC,
        use the local offset east of Greenwich as positive and west as
        negative. For UTC to local time use its opposite. Fractional hours
        allow offsets such as 5.5 or 5.75.
    :Return: Named tuple ``(year, month, day, hour, minute, second)``. The
        first five
        fields are integers and second is a float, potentially with
        fractional or leap seconds. Subtracting the offset may change the
        date.
    :Rtype: swisseph.types.CivilDateTime
    :Raises TypeError: If a calendar field is not an integer or second or
        offset is not a real number.
    :Raises ValueError: If a date or time field is outside its allowed
        range, or second or offset is non-finite or outside its allowed
        range.
    :Raises OverflowError: If a calendar field exceeds its C integer range.

    An offset preserves seconds exactly if its float value equals
    ``minutes / 60`` for an integer number of minutes. For example,
    ``2.05`` hours shifts the time by exactly 123 minutes. Other offsets
    can introduce floating-point rounding. The Gregorian calendar
    applies throughout. Libswe does not determine the offset for a location
    or date. It does not know daylight-saving rules and
    does not check whether a leap second occurred on the given date.

    .. rubric:: Known issues

    SWE-006. Native rounding can move an exact minute to the preceding
    minute with seconds just below 60. This interface avoids that
    rounding for whole-minute offsets, including zero. Fractional-minute
    offsets still use the native conversion.
    """
    year, month, day, hour, minute = (
        _operator.index(value) for value in (year, month, day, hour, minute)
    )
    if any(not -(2**31) <= value < 2**31 for value in (year, month, day, hour, minute)):
        raise OverflowError("calendar field does not fit in a signed 32-bit integer")
    if not -1000000 <= year <= 1000000:
        raise ValueError("year must be between -1000000 and 1000000")
    if not 1 <= month <= 12:
        raise ValueError("month must be between 1 and 12")
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    month_lengths = (31, 29 if leap else 28, 31, 30, 31, 30,
                     31, 31, 30, 31, 30, 31)
    if not 1 <= day <= month_lengths[month - 1]:
        raise ValueError("day is outside the Gregorian month")
    if not 0 <= hour <= 23 or not 0 <= minute <= 59:
        raise ValueError("hour or minute is outside its allowed range")
    second, offset = [
        _finite_float(value, name)
        for name, value in (("second", second), ("offset", offset))
    ]
    if not 0 <= second < 61:
        raise ValueError("second must be at least 0 and less than 61")
    if not -24 <= offset <= 24:
        raise ValueError("offset must be between -24 and 24 hours")
    # Multiplication alone can miss a whole minute or round a nearby
    # fractional offset to one. Check the original hours (SWE-006).
    offset_minutes = round(offset * 60)
    if offset == offset_minutes / 60:
        # Keep seconds separate so that a minute boundary and a leap second
        # survive the shift exactly. Let libswe handle Gregorian rollover.
        day_shift, minute_of_day = divmod(hour * 60 + minute - offset_minutes, 1440)
        if day_shift:
            year, month, day, _, _, _ = _capi.swe_utc_time_zone(
                year, month, day, 0, 0, 0.0, -24.0 * day_shift
            )
        hour, minute = divmod(minute_of_day, 60)
        return types.CivilDateTime(year, month, day, hour, minute, second)
    return types.CivilDateTime(*_capi.swe_utc_time_zone(
        year, month, day, hour, minute, second, offset
    ))


def utc_to_jd(
    year: SupportsIndex,
    month: SupportsIndex,
    day: SupportsIndex,
    hour: SupportsIndex,
    minute: SupportsIndex,
    second: FloatLike,
    cal: SupportsIndex = constants.SE_GREG_CAL,
) -> types.UtcToJdResult:
    """Convert a UTC calendar date and time to Julian days in TT and UT1.

    :Args: int year, int month, int day, int hour, int minute, float second,
        int cal=SE_GREG_CAL

    :Param int year: Astronomical calendar year from -100000 to 100000;
        year 0 represents 1 BCE. The bound protects libswe integer
        arithmetic.
    :Param int month: Calendar month, 1 through 12.
    :Param int day: Day of the selected calendar month.
    :Param int hour: UTC hour, 0 through 23.
    :Param int minute: UTC minute, 0 through 59.
    :Param float second: Finite UTC second, including fractions. Libswe
        accepts 0 through values below 61; seconds of 60 or more require
        23:59 on a valid positive leap-second date when input is treated as
        UTC.
    :Param int cal: ``SE_GREG_CAL`` (default) for the Gregorian calendar or
        ``SE_JUL_CAL`` for the Julian calendar.
    :Return: Named tuple ``(return_code, julian_days, message)``. The
        nonnegative status and original diagnostic are preserved.
        Julian_days is ``(jd_tt, jd_ut1)``, in Terrestrial Time (TT,
        historically ET) and Universal Time (UT1), respectively.
        Message is empty when libswe provides no text.
    :Rtype: swisseph.types.UtcToJdResult
    :Raises SwissEphemerisError: If libswe returns a negative status,
        including for invalid dates, times or leap seconds. The exception
        preserves both Julian days in ``xx``, the status in ``return_code``
        and message in ``serr``.
    :Raises TypeError: If calendar fields are not integers or second is not
        a real number.
    :Raises ValueError: If year is outside the supported range, second is
        non-finite, or cal is not a supported calendar.
    :Raises OverflowError: If an integer argument exceeds the C integer
        range.

    Before 1972 libswe treats the input as UT1 rather than UTC. It can also
    use UT1 later when its leap-second table is insufficient. Known leap
    seconds are built in; additional entries may be supplied in
    seleapsec.txt in the configured ephemeris path.
    """
    year, month, day, hour, minute, cal = (
        _operator.index(value) for value in (year, month, day, hour, minute, cal)
    )
    if any(not -(2**31) <= value < 2**31 for value in (year, month, day, hour, minute, cal)):
        raise OverflowError("calendar field does not fit in a signed 32-bit integer")
    if not -100000 <= year <= 100000:
        raise ValueError("year must be between -100000 and 100000")
    if cal not in (constants.SE_GREG_CAL, constants.SE_JUL_CAL):
        raise ValueError("cal must be SE_GREG_CAL or SE_JUL_CAL")
    second = _finite_float(second, "second")
    code, dates, message = _capi.swe_utc_to_jd(year, month, day, hour, minute, second, cal)
    if code < 0:
        raise SwissEphemerisError("utc_to_jd", code, dates, message)
    return types.UtcToJdResult(code, types.JulianDates(*dates), message)
