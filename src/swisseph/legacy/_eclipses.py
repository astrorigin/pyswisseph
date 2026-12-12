# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Legacy solar and lunar eclipses and lunar occultations."""

import operator as _operator

from .. import capi as _capi
from ._constants import FLG_SWIEPH, FLG_TOPOCTR, MAX_STNAME, _STAR_BODY_PLACEHOLDER
from ._errors import Error
from ._sequences import _sequence_to_legacy_doubles


def lun_eclipse_how(tjdut, geopos, flags=FLG_SWIEPH):
    value_type = type(tjdut)
    if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
        raise TypeError("a real number is required")
    tjdut = float(tjdut)
    flags = _operator.index(flags)
    if not -(2**31) <= flags < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    geopos = _sequence_to_legacy_doubles(geopos, "lun_eclipse_how", "geopos")
    if flags & FLG_TOPOCTR:
        _capi.swe_set_topo(*geopos)
    code, attributes, message = _capi.swe_lun_eclipse_how(tjdut, flags, geopos)
    if code < 0:
        raise Error("swisseph.lun_eclipse_how: %s" % message)
    return code, attributes


def lun_eclipse_when(tjdut, flags=FLG_SWIEPH, ecltype=0, backwards=0):
    code, times, message = _capi.swe_lun_eclipse_when(tjdut, flags, ecltype, backwards)
    if code < 0:
        raise Error("swisseph.lun_eclipse_when: %s" % message)
    return code, times


def lun_eclipse_when_loc(tjdut, geopos, flags=FLG_SWIEPH, backwards=0):
    value_type = type(tjdut)
    if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
        raise TypeError("a real number is required")
    tjdut = float(tjdut)
    flags = _operator.index(flags)
    backwards = _operator.index(backwards)
    for value in (flags, backwards):
        if not -(2**31) <= value < 2**31:
            raise OverflowError("integer does not fit in a signed 32-bit integer")
    geopos = _sequence_to_legacy_doubles(geopos, "lun_eclipse_when_loc", "geopos")
    if flags & FLG_TOPOCTR:
        _capi.swe_set_topo(*geopos)
    code, times, attributes, message = _capi.swe_lun_eclipse_when_loc(
        tjdut, flags, geopos, backwards
    )
    if code < 0:
        raise Error("swisseph.lun_eclipse_when_loc: %s" % message)
    return code, times, attributes


def lun_occult_when_glob(tjdut, body, flags=FLG_SWIEPH, ecltype=0, backwards=0):
    """Return the native event flags and ten times for a global occultation.

    Libswe 2.10.04 can broaden an explicit centrality filter (SWE-005).
    Legacy passes the result through without warning or retrying.
    Check the returned flags for ECL_CENTRAL or ECL_NONCENTRAL.
    Legacy passes ecltype unchanged. In libswe 2.10.04 centrality alone
    can exhaust the ephemeris. For non-solar targets, annular or hybrid
    types alone can fail or silently select another type (SWE-020).
    """
    if type(body) is int:
        planet, star = body, ""
    elif type(body) is str:
        star = body.partition("\0")[0]
        planet = _STAR_BODY_PLACEHOLDER if star else 0
        if len(star.encode("utf-8")) > 2 * MAX_STNAME:
            raise ValueError("starname exceeds 2 * SE_MAX_STNAME UTF-8 bytes")
    else:
        raise TypeError("swisseph.lun_occult_when_glob: invalid body type")
    code, _, times, message = _capi.swe_lun_occult_when_glob(
        tjdut, planet, star, flags, ecltype, backwards
    )
    if code < 0:
        raise Error("swisseph.lun_occult_when_glob: %s" % message)
    return code, times


def lun_occult_when_loc(tjdut, body, geopos, flags=FLG_SWIEPH, backwards=0):
    """Return local occultation flags, times and all 20 native attributes.

    As in lun_occult_where(), magnitude (index 0) and obscuration (index 2)
    can both exceed 1. In totality, index 2 gives the apparent area of
    the lunar disc divided by that of the finite target (SWE-016).
    """
    value_type = type(tjdut)
    if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
        raise TypeError("a real number is required")
    tjdut = float(tjdut)
    flags = _operator.index(flags)
    backwards = _operator.index(backwards)
    for value in (flags, backwards):
        if not -(2**31) <= value < 2**31:
            raise OverflowError("integer does not fit in a signed 32-bit integer")
    if type(body) is int:
        planet, star = body, ""
    elif type(body) is str:
        star = body.partition("\0")[0]
        planet = _STAR_BODY_PLACEHOLDER if star else 0
        if len(star.encode("utf-8")) > 2 * MAX_STNAME:
            raise ValueError("starname exceeds 2 * SE_MAX_STNAME UTF-8 bytes")
    else:
        raise TypeError("swisseph.lun_occult_when_loc: invalid body type")
    planet = _operator.index(planet)
    if not -(2**31) <= planet < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    geopos = _sequence_to_legacy_doubles(geopos, "lun_occult_when_loc", "geopos")
    if flags & FLG_TOPOCTR:
        _capi.swe_set_topo(*geopos)
    code, _, times, attributes, message = _capi.swe_lun_occult_when_loc(
        tjdut, planet, star, flags, geopos, backwards
    )
    if code < 0:
        raise Error("swisseph.lun_occult_when_loc: %s" % message)
    return code, times, attributes


def lun_occult_where(tjdut, body, flags=FLG_SWIEPH):
    """Return occultation flags, position and all 20 native attributes.

    Check the flags first. With zero flags, obscuration can be 1 even
    without overlap. For events see lun_occult_when_loc() (SWE-016).
    """
    value_type = type(tjdut)
    if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
        raise TypeError("a real number is required")
    tjdut = float(tjdut)
    flags = _operator.index(flags)
    if not -(2**31) <= flags < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    if type(body) is int:
        planet, star = body, ""
    elif type(body) is str:
        star = body.partition("\0")[0]
        planet = _STAR_BODY_PLACEHOLDER if star else 0
        if len(star.encode("utf-8")) > 2 * MAX_STNAME:
            raise ValueError("starname exceeds 2 * SE_MAX_STNAME UTF-8 bytes")
    else:
        raise TypeError("swisseph.lun_occult_where: invalid body type")
    code, _, geopos, attributes, message = _capi.swe_lun_occult_where(
        tjdut, planet, star, flags
    )
    if code < 0:
        raise Error("swisseph.lun_occult_where: %s" % message)
    return code, geopos, attributes


def sol_eclipse_how(tjdut, geopos, flags=FLG_SWIEPH):
    value_type = type(tjdut)
    if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
        raise TypeError("a real number is required")
    tjdut = float(tjdut)
    flags = _operator.index(flags)
    if not -(2**31) <= flags < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    geopos = _sequence_to_legacy_doubles(geopos, "sol_eclipse_how", "geopos")
    if flags & FLG_TOPOCTR:
        _capi.swe_set_topo(*geopos)
    code, attributes, message = _capi.swe_sol_eclipse_how(tjdut, flags, geopos)
    if code < 0:
        raise Error("swisseph.sol_eclipse_how: %s" % message)
    return code, attributes


def sol_eclipse_when_glob(tjdut, flags=FLG_SWIEPH, ecltype=0, backwards=0):
    code, times, message = _capi.swe_sol_eclipse_when_glob(
        tjdut, flags, ecltype, backwards
    )
    if code < 0:
        raise Error("swisseph.sol_eclipse_when_glob: %s" % message)
    return code, times


def sol_eclipse_when_loc(tjdut, geopos, flags=FLG_SWIEPH, backwards=0):
    value_type = type(tjdut)
    if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
        raise TypeError("a real number is required")
    tjdut = float(tjdut)
    flags = _operator.index(flags)
    backwards = _operator.index(backwards)
    for value in (flags, backwards):
        if not -(2**31) <= value < 2**31:
            raise OverflowError("integer does not fit in a signed 32-bit integer")
    geopos = _sequence_to_legacy_doubles(geopos, "sol_eclipse_when_loc", "geopos")
    if flags & FLG_TOPOCTR:
        _capi.swe_set_topo(*geopos)
    code, times, attributes, message = _capi.swe_sol_eclipse_when_loc(
        tjdut, flags, geopos, backwards
    )
    if code < 0:
        raise Error("swisseph.sol_eclipse_when_loc: %s" % message)
    return code, times, attributes


def sol_eclipse_where(tjdut, flags=FLG_SWIEPH):
    value_type = type(tjdut)
    if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
        raise TypeError("a real number is required")
    tjdut = float(tjdut)
    flags = _operator.index(flags)
    if not -(2**31) <= flags < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    code, geopos, attributes, message = _capi.swe_sol_eclipse_where(tjdut, flags)
    if code < 0:
        raise Error("swisseph.sol_eclipse_where: %s" % message)
    return code, geopos, attributes
