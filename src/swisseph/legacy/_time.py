# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Legacy calendar, time scale and sidereal time conversions."""

import operator as _operator

from .. import capi as _capi
from ._constants import GREG_CAL, JUL_CAL
from ._errors import Error


def date_conversion(year, month, day, hour=12.0, cal=b"g"):
    if not isinstance(cal, bytes) or len(cal) != 1:
        raise TypeError("cal must be a bytes object of length 1")

    return_code, julian_day = _capi.swe_date_conversion(
        year,
        month,
        day,
        hour,
        cal,
    )
    if cal not in (b"g", b"j"):
        raise ValueError(
            "swisseph.date_conversion: invalid calendar %r, "
            "must be b'g' or b'j'" % cal
        )

    if return_code == 0:
        converted_date = (
            _operator.index(year),
            _operator.index(month),
            _operator.index(day),
            float(hour),
        )
    else:
        gregflag = GREG_CAL if cal == b"g" else JUL_CAL
        converted_date = _capi.swe_revjul(julian_day, gregflag)

    return return_code == 0, julian_day, converted_date


def day_of_week(jd):
    return _capi.swe_day_of_week(jd)


def deltat(tjdut):
    return _capi.swe_deltat(tjdut)


def deltat_ex(tjdut, flag):
    delta_t, message = _capi.swe_deltat_ex(tjdut, flag)
    if message:
        raise Error("swisseph.deltat_ex: %s" % message)
    return delta_t


def jdet_to_utc(tjdet, cal=GREG_CAL):
    cal = _operator.index(cal)
    if not -(2**31) <= cal < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    if cal not in (GREG_CAL, JUL_CAL):
        raise ValueError("swisseph.jdet_to_utc: invalid calendar (%d)" % cal)
    return _capi.swe_jdet_to_utc(tjdet, cal)


def jdut1_to_utc(tjdut, cal=GREG_CAL):
    cal = _operator.index(cal)
    if not -(2**31) <= cal < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    if cal not in (GREG_CAL, JUL_CAL):
        raise ValueError("swisseph.jdut1_to_utc: invalid calendar (%d)" % cal)
    return _capi.swe_jdut1_to_utc(tjdut, cal)


def julday(year, month, day, hour=12.0, cal=GREG_CAL):
    result = _capi.swe_julday(year, month, day, hour, cal)
    cal = _operator.index(cal)
    if cal != GREG_CAL and cal != JUL_CAL:
        raise ValueError("swisseph.julday: invalid calendar (%d)" % cal)
    return result


def lat_to_lmt(tjdlat, geolon):
    code, result, message = _capi.swe_lat_to_lmt(tjdlat, geolon)
    if code < 0:
        raise Error("swisseph.lat_to_lmt: %s" % message)
    return result


def lmt_to_lat(tjdlmt, geolon):
    code, result, message = _capi.swe_lmt_to_lat(tjdlmt, geolon)
    if code < 0:
        raise Error("swisseph.lmt_to_lat: %s" % message)
    return result


def revjul(jd, cal=GREG_CAL):
    value_type = type(jd)
    if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
        raise TypeError("a real number is required")
    jd = float(jd)
    cal = _operator.index(cal)
    if not -(2**31) <= cal < 2**31:
        raise OverflowError("calendar does not fit in a signed 32-bit integer")
    if cal not in (JUL_CAL, GREG_CAL):
        raise ValueError("swisseph.revjul: invalid calendar (%d)" % cal)
    return _capi.swe_revjul(jd, cal)


def sidtime(tjdut):
    return _capi.swe_sidtime(tjdut)


def sidtime0(tjdut, eps, nutation):
    return _capi.swe_sidtime0(tjdut, eps, nutation)


def time_equ(tjdut):
    code, equation, message = _capi.swe_time_equ(tjdut)
    if code < 0:
        raise Error("swisseph.time_equ: %s" % message)
    return equation


def utc_time_zone(year, month, day, hour, minutes, seconds, offset):
    """Subtract an offset in hours and return six Gregorian date/time fields.

    For hours 0–23, minutes 0–59 and seconds in [0, 61), offsets equal
    to an integer minute count divided by 60 within ±24 hours preserve
    seconds exactly (SWE-006). Other inputs use the native conversion.
    Libswe handles calendar normalization in both cases.
    """
    # Convert once in CAPI argument order. Legacy accepts a wider range
    # of calendar inputs than the Python-oriented interface.
    fields = []
    for value in (year, month, day, hour, minutes):
        value = _operator.index(value)
        if not -(2**31) <= value < 2**31:
            raise OverflowError("integer does not fit in a signed 32-bit integer")
        fields.append(value)
    year, month, day, hour, minutes = fields
    seconds = _time_zone_float(seconds)
    offset = _time_zone_float(offset)
    if (0 <= hour < 24 and 0 <= minutes < 60 and 0 <= seconds < 61
            and -24 <= offset <= 24):
        shift = round(offset * 60)
        if offset == shift / 60:
            days, remainder = divmod(hour * 60 + minutes - shift, 1440)
            # Keep the native date checks and normalization even when
            # the shift does not cross midnight.
            date = _capi.swe_utc_time_zone(year, month, day, 0, 0, 0., -24. * days)
            return (*date[:3], *divmod(remainder, 60), seconds)
    return _capi.swe_utc_time_zone(year, month, day, hour, minutes, seconds, offset)


def _time_zone_float(value):
    if isinstance(value, float):
        return float.__float__(value)
    if not (hasattr(type(value), "__float__") or hasattr(type(value), "__index__")):
        raise TypeError(f"must be real number, not {type(value).__name__}")
    return float(value)


def utc_to_jd(year, month, day, hour, minutes, seconds, cal=GREG_CAL):
    cal = _operator.index(cal)
    if not -(2**31) <= cal < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    if cal not in (GREG_CAL, JUL_CAL):
        raise ValueError("swisseph.utc_to_jd: invalid calendar (%d)" % cal)
    code, dates, message = _capi.swe_utc_to_jd(
        year, month, day, hour, minutes, seconds, cal
    )
    if code != 0:
        raise Error("swisseph.utc_to_jd: %s" % message)
    return dates
