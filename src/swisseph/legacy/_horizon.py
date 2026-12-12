# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Legacy horizontal coordinates, refraction, risings, settings and
meridian transits."""

import operator as _operator

from .. import capi as _capi
from .._validation import _check_geopos_altitude
from ._constants import FLG_SWIEPH, FLG_TOPOCTR, MAX_STNAME, _STAR_BODY_PLACEHOLDER
from ._errors import Error
from ._sequences import _sequence_to_legacy_doubles


def _check_rise_altitude(altitude, function):
    # SWE-029: validate before FLG_TOPOCTR can replace the observer.
    try:
        _check_geopos_altitude(altitude)
    except ValueError:
        raise Error(
            f"swisseph.{function}: location for swe_rise_trans() must be "
            "between -500 and 25000 m above sea"
        ) from None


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
    """Return the converted altitude and four native details in degrees.

    With APP_TO_TRUE at the exact horizon dip, use the first return
    value for the true altitude. The details can repeat the input and
    show zero correction even after conversion (SWE-012). Zero pressure
    does not request a pressure estimate.
    """
    result, details = _capi.swe_refrac_extended(
        alt, geoalt, atpress, attemp, lapserate, flag
    )
    return result, details[:4]


def rise_trans(tjdut, body, rsmi, geopos, atpress=0.0, attemp=0.0, flags=FLG_SWIEPH):
    """Return (status, times) for a rise, set or meridian transit.

    On success (0), times[0] is the Julian day UT of the event. Status
    -2 means no requested rise or set was found within about one day
    after tjdut (SWE-025). All ten times are then zero.

    Altitude must be finite and between -500 and 25000 meters inclusive.
    Invalid heights raise Error before the observer changes (SWE-029).

    For a rise or set, libswe selects the method automatically. The fast
    method ignores FLG_TRUEPOS and FLG_NONUT. The general method applies
    them and can give a time more than a second away (SWE-026).
    """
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
        planet = _STAR_BODY_PLACEHOLDER if star else 0
        if len(star.encode("utf-8")) > 2 * MAX_STNAME:
            raise ValueError("starname exceeds 2 * SE_MAX_STNAME UTF-8 bytes")
    else:
        raise TypeError("swisseph.rise_trans: invalid body type")
    if not -(2**31) <= planet < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    geopos = _sequence_to_legacy_doubles(geopos, "rise_trans", "geopos")
    _check_rise_altitude(geopos[2], "rise_trans")
    if flags & FLG_TOPOCTR:
        _capi.swe_set_topo(*geopos)
    code, _, time, message = _capi.swe_rise_trans(
        tjdut, planet, star, flags, rsmi, geopos, atpress, attemp
    )
    if code == -1:
        raise Error("swisseph.rise_trans: %s" % message)
    return code, (time,) + (0.0,) * 9


def rise_trans_true_hor(tjdut, body, rsmi, geopos, atpress=0.0, attemp=0.0, horhgt=0.0, flags=FLG_SWIEPH):
    """Return (status, times) as in rise_trans(), with a custom horizon.

    Only status 0 gives an event time in times[0] (Julian day UT).
    Status -2 means no requested rise or set was found within about one
    day after tjdut, for example because the body never reached horhgt
    during that search (SWE-025). All ten times are then zero.

    Altitude must be finite and between -500 and 25000 meters inclusive.
    Invalid heights raise Error before the observer changes (SWE-029).

    For a rise or set this uses the general method even at horhgt=0.0,
    so FLG_TRUEPOS and FLG_NONUT are taken into account (SWE-026).
    """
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
        planet = _STAR_BODY_PLACEHOLDER if star else 0
        if len(star.encode("utf-8")) > 2 * MAX_STNAME:
            raise ValueError("starname exceeds 2 * SE_MAX_STNAME UTF-8 bytes")
    else:
        raise TypeError("swisseph.rise_trans_true_hor: invalid body type")
    if not -(2**31) <= planet < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    geopos = _sequence_to_legacy_doubles(geopos, "rise_trans_true_hor", "geopos")
    _check_rise_altitude(geopos[2], "rise_trans_true_hor")
    if flags & FLG_TOPOCTR:
        _capi.swe_set_topo(*geopos)
    code, _, time, message = _capi.swe_rise_trans_true_hor(
        tjdut, planet, star, flags, rsmi, geopos, atpress, attemp, horhgt
    )
    if code == -1:
        raise Error("swisseph.rise_trans_true_hor: %s" % message)
    return code, (time,) + (0.0,) * 9
