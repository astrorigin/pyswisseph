# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Legacy horizontal coordinates, refraction, risings, settings and
meridian transits."""

import operator as _operator

from .. import capi as _capi
from ._constants import FLG_SWIEPH, FLG_TOPOCTR, MAX_STNAME
from ._errors import Error
from ._sequences import _sequence_to_legacy_doubles


def azalt(tjdut, flag, geopos, atpress, attemp, xin):
    geopos = _sequence_to_legacy_doubles(geopos, "azalt", "geopos")
    xin = _sequence_to_legacy_doubles(xin, "azalt", "xin")
    return _capi.swe_azalt(tjdut, flag, geopos, atpress, attemp, xin)


def azalt_rev(tjdut, flag, geopos, azimuth, true_altitude):
    geopos = _sequence_to_legacy_doubles(geopos, "azalt_rev", "geopos")
    return _capi.swe_azalt_rev(
        tjdut,
        flag,
        geopos,
        (azimuth, true_altitude),
    )


def refrac(alt, atpress, attemp, flag):
    return _capi.swe_refrac(alt, atpress, attemp, flag)


def refrac_extended(alt, geoalt, atpress, attemp, lapserate, flag):
    result, details = _capi.swe_refrac_extended(
        alt, geoalt, atpress, attemp, lapserate, flag
    )
    return result, details[:4]


def rise_trans(tjdut, body, rsmi, geopos, atpress=0.0, attemp=0.0, flags=FLG_SWIEPH):
    for value in (tjdut, atpress, attemp):
        value_type = type(value)
        if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
            raise TypeError("a real number is required")
    tjdut, atpress, attemp = float(tjdut), float(atpress), float(attemp)
    rsmi, flags = _operator.index(rsmi), _operator.index(flags)
    for value in (rsmi, flags):
        if not -(2**31) <= value < 2**31:
            raise OverflowError("integer does not fit in a signed 32-bit integer")
    if type(body) is int:
        planet, star = body, ""
    elif type(body) is str:
        star = body.partition("\0")[0]
        # SWE-022: ipl SE_SUN applies solar twilight to a star. An empty
        # name keeps the historical meaning of the Sun.
        planet = _capi.SE_ECL_NUT if star else 0
        if len(star.encode("utf-8")) > 2 * MAX_STNAME:
            raise ValueError("starname exceeds 2 * SE_MAX_STNAME UTF-8 bytes")
    else:
        raise TypeError("swisseph.rise_trans: invalid body type")
    if not -(2**31) <= planet < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    geopos = _sequence_to_legacy_doubles(geopos, "rise_trans", "geopos")
    if flags & FLG_TOPOCTR:
        _capi.swe_set_topo(*geopos)
    code, _, time, message = _capi.swe_rise_trans(
        tjdut, planet, star, flags, rsmi, geopos, atpress, attemp
    )
    if code == -1:
        raise Error("swisseph.rise_trans: %s" % message)
    return code, (time,) + (0.0,) * 9


def rise_trans_true_hor(tjdut, body, rsmi, geopos, atpress=0.0, attemp=0.0, horhgt=0.0, flags=FLG_SWIEPH):
    for value in (tjdut, atpress, attemp, horhgt):
        value_type = type(value)
        if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
            raise TypeError("a real number is required")
    tjdut, atpress, attemp, horhgt = float(tjdut), float(atpress), float(attemp), float(horhgt)
    rsmi, flags = _operator.index(rsmi), _operator.index(flags)
    for value in (rsmi, flags):
        if not -(2**31) <= value < 2**31:
            raise OverflowError("integer does not fit in a signed 32-bit integer")
    if type(body) is int:
        planet, star = body, ""
    elif type(body) is str:
        star = body.partition("\0")[0]
        # SWE-022: ipl SE_SUN applies solar twilight to a star. An empty
        # name keeps the historical meaning of the Sun.
        planet = _capi.SE_ECL_NUT if star else 0
        if len(star.encode("utf-8")) > 2 * MAX_STNAME:
            raise ValueError("starname exceeds 2 * SE_MAX_STNAME UTF-8 bytes")
    else:
        raise TypeError("swisseph.rise_trans_true_hor: invalid body type")
    if not -(2**31) <= planet < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    geopos = _sequence_to_legacy_doubles(geopos, "rise_trans_true_hor", "geopos")
    if flags & FLG_TOPOCTR:
        _capi.swe_set_topo(*geopos)
    code, _, time, message = _capi.swe_rise_trans_true_hor(
        tjdut, planet, star, flags, rsmi, geopos, atpress, attemp, horhgt
    )
    if code == -1:
        raise Error("swisseph.rise_trans_true_hor: %s" % message)
    return code, (time,) + (0.0,) * 9
