# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Legacy houses, house positions and Gauquelin sectors."""

import operator as _operator

from .. import capi as _capi
from ._constants import FLG_SWIEPH, FLG_TOPOCTR, MAX_STNAME, _STAR_BODY_PLACEHOLDER
from ._errors import Error
from ._horizon import _check_rise_altitude
from ._sequences import _sequence_to_legacy_doubles


def gauquelin_sector(
    tjdut, body, method, geopos, atpress=0.0, attemp=0.0,
    flags=FLG_SWIEPH | FLG_TOPOCTR,
):
    """Return the fractional Gauquelin sector, or raise Error on native failure.

    Methods 2 through 5 require finite altitude from -500 through 25000
    meters inclusive. Invalid heights raise Error before the observer
    changes (SWE-029). Methods 0 and 1 have no such restriction.
    """
    if type(body) is int:
        planet, star = body, None
    elif type(body) is str:
        star = body.partition("\0")[0]
        planet = _STAR_BODY_PLACEHOLDER if star else 0
        if len(star.encode("utf-8")) > 2 * MAX_STNAME:
            raise ValueError("starname exceeds 2 * SE_MAX_STNAME UTF-8 bytes")
    else:
        raise TypeError("swisseph.gauquelin_sector: invalid body type")
    geopos = _sequence_to_legacy_doubles(geopos, "gauquelin_sector", "geopos")
    flags = _operator.index(flags)
    method = _operator.index(method)
    if 2 <= method <= 5:
        _check_rise_altitude(geopos[2], "gauquelin_sector")
    if flags & FLG_TOPOCTR:
        for value in (planet, flags, method):
            if not -(2**31) <= value < 2**31:
                raise OverflowError("integer does not fit in a signed 32-bit integer")
        for value in (tjdut, atpress, attemp):
            value_type = type(value)
            if not (hasattr(value_type, "__float__") or
                    hasattr(value_type, "__index__")):
                raise TypeError("a real number is required")
        tjdut, atpress, attemp = float(tjdut), float(atpress), float(attemp)
        _capi.swe_set_topo(*geopos)
    code, _, sector, serr = _capi.swe_gauquelin_sector(
        tjdut, planet, star, flags, method, geopos, atpress, attemp
    )
    if code < 0:
        raise Error("swisseph.gauquelin_sector: %s" % serr)
    return sector


def house_name(hsys):
    if not isinstance(hsys, bytes) or len(hsys) != 1:
        raise TypeError("hsys must be a byte string of length 1")
    code = hsys[0]
    name = _capi.swe_house_name(code)
    if name == "Placidus" and code not in (ord("P"), ord("p")):
        return ""
    return name


def house_pos(armc, geolat, eps, objcoord, hsys=b"P"):
    if not isinstance(hsys, bytes) or len(hsys) != 1:
        raise TypeError("hsys must be a byte string of length 1")
    objcoord = _sequence_to_legacy_doubles(objcoord, "house_pos", "objcoord", 2)
    position, message = _capi.swe_house_pos(armc, geolat, eps, hsys[0], objcoord)
    if position < 0:
        raise Error("swisseph.house_pos: %s" % message)
    return position


def houses(tjdut, lat, lon, hsys=b"P"):
    if not isinstance(hsys, bytes) or len(hsys) != 1:
        raise TypeError("hsys must be a byte string of length 1")
    code, cusps, ascmc = _capi.swe_houses(tjdut, lat, lon, hsys[0])
    if code < 0:
        raise Error("swisseph.houses: error")
    count = 36 if hsys == b"G" else 12
    return cusps[1:count + 1], ascmc[:8]


def houses_armc(armc, lat, eps, hsys=b"P", ascmc9=0.0):
    if not isinstance(hsys, bytes) or len(hsys) != 1:
        raise TypeError("hsys must be a byte string of length 1")
    code, cusps, ascmc = _capi.swe_houses_armc(
        armc, lat, eps, hsys[0], (0.0,) * 9 + (ascmc9,)
    )
    if code < 0:
        raise Error("swisseph.houses_armc: error")
    count = 36 if hsys == b"G" else 12
    return cusps[1:count + 1], ascmc[:8]


def houses_armc_ex2(armc, lat, eps, hsys=b"P", ascmc9=0.0):
    if not isinstance(hsys, bytes) or len(hsys) != 1:
        raise TypeError("hsys must be a byte string of length 1")
    code, cusps, ascmc, cusp_speed, ascmc_speed, message = (
        _capi.swe_houses_armc_ex2(
            armc, lat, eps, hsys[0], (0.0,) * 9 + (ascmc9,)
        )
    )
    if code < 0:
        raise Error("swisseph.houses_armc_ex2: %s" % message)
    count = 36 if hsys == b"G" else 12
    return cusps[1:count + 1], ascmc[:8], cusp_speed[1:count + 1], ascmc_speed[:8]


def houses_ex(tjdut, lat, lon, hsys=b"P", flags=0):
    """Return house cusps and eight additional points.

    Prefer uppercase codes except for Sunshine/alt. (b'i').
    Use b'N' for equal houses starting at 0 Aries. The house code is
    passed unchanged and b'n' can give different cusps in sidereal
    projections (SWE-028).
    """
    if not isinstance(hsys, bytes) or len(hsys) != 1:
        raise TypeError("hsys must be a byte string of length 1")
    code, cusps, ascmc = _capi.swe_houses_ex(tjdut, flags, lat, lon, hsys[0])
    if code < 0:
        raise Error("swisseph.houses_ex: error")
    count = 36 if hsys == b"G" else 12
    return cusps[1:count + 1], ascmc[:8]


def houses_ex2(tjdut, lat, lon, hsys=b"P", flags=0):
    """Return house cusps and eight additional points with their speeds.

    Prefer uppercase codes except for Sunshine/alt. (b'i').
    Use b'N' for equal houses starting at 0 Aries. The house code is
    passed unchanged and b'n' can give different cusps in sidereal
    projections (SWE-028).
    """
    if not isinstance(hsys, bytes) or len(hsys) != 1:
        raise TypeError("hsys must be a byte string of length 1")
    code, cusps, ascmc, cusp_speed, ascmc_speed, message = _capi.swe_houses_ex2(
        tjdut, flags, lat, lon, hsys[0]
    )
    if code < 0:
        raise Error("swisseph.houses_ex2: %s" % message)
    count = 36 if hsys == b"G" else 12
    return cusps[1:count + 1], ascmc[:8], cusp_speed[1:count + 1], ascmc_speed[:8]
