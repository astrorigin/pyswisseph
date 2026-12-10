# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Legacy heliacal events and visibility."""

import operator as _operator

from .. import capi as _capi
from ._constants import FLG_TOPOCTR
from ._errors import Error
from ._sequences import _sequence_to_legacy_doubles


def heliacal_pheno_ut(tjdut, geopos, atmo, observer, objname, eventtype, flags):
    value_type = type(tjdut)
    if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
        raise TypeError("a real number is required")
    tjdut = float(tjdut)
    if not isinstance(objname, str):
        raise TypeError("objname must be a string")
    objname.encode("ascii")
    if "\0" in objname:
        raise ValueError("embedded null character")
    eventtype = _operator.index(eventtype)
    flags = _operator.index(flags)
    for value in (eventtype, flags):
        if not -(2**31) <= value < 2**31:
            raise OverflowError("integer does not fit in a signed 32-bit integer")
    geopos = _sequence_to_legacy_doubles(geopos, "heliacal_pheno_ut", "geopos")
    atmo = _sequence_to_legacy_doubles(atmo, "heliacal_pheno_ut", "atmo", 4)
    observer = _sequence_to_legacy_doubles(
        observer, "heliacal_pheno_ut", "observer", 6
    )
    if flags & FLG_TOPOCTR:
        _capi.swe_set_topo(*geopos)
    code, details, _, _, message = _capi.swe_heliacal_pheno_ut(
        tjdut, geopos, atmo, observer, objname, eventtype, flags
    )
    if code != 0:
        raise Error("swisseph.heliacal_pheno_ut: %s" % message)
    return details


def heliacal_ut(tjdut, geopos, atmo, observer, objname, eventtype, flags):
    value_type = type(tjdut)
    if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
        raise TypeError("a real number is required")
    tjdut = float(tjdut)
    if not isinstance(objname, str):
        raise TypeError("objname must be a string")
    objname.encode("ascii")
    if "\0" in objname:
        raise ValueError("embedded null character")
    eventtype = _operator.index(eventtype)
    flags = _operator.index(flags)
    for value in (eventtype, flags):
        if not -(2**31) <= value < 2**31:
            raise OverflowError("integer does not fit in a signed 32-bit integer")
    geopos = _sequence_to_legacy_doubles(geopos, "heliacal_ut", "geopos")
    atmo = _sequence_to_legacy_doubles(atmo, "heliacal_ut", "atmo", 4)
    observer = _sequence_to_legacy_doubles(observer, "heliacal_ut", "observer", 6)
    if flags & FLG_TOPOCTR:
        _capi.swe_set_topo(*geopos)
    code, dates, _, _, message = _capi.swe_heliacal_ut(
        tjdut, geopos, atmo, observer, objname, eventtype, flags
    )
    if code != 0:
        raise Error("swisseph.heliacal_ut: %s" % message)
    return dates[:3]


def vis_limit_mag(tjdut, geopos, atmo, observer, objname, flags):
    value_type = type(tjdut)
    if not (hasattr(value_type, "__float__") or hasattr(value_type, "__index__")):
        raise TypeError("a real number is required")
    tjdut = float(tjdut)
    if not isinstance(objname, str):
        raise TypeError("objname must be a string")
    objname.encode("ascii")
    if "\0" in objname:
        raise ValueError("embedded null character")
    flags = _operator.index(flags)
    if not -(2**31) <= flags < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    geopos = _sequence_to_legacy_doubles(geopos, "vis_limit_mag", "geopos")
    atmo = _sequence_to_legacy_doubles(atmo, "vis_limit_mag", "atmo", 4)
    observer = _sequence_to_legacy_doubles(observer, "vis_limit_mag", "observer", 6)
    if flags & FLG_TOPOCTR:
        _capi.swe_set_topo(*geopos)
    code, details, _, _, _, message = _capi.swe_vis_limit_mag(
        tjdut, geopos, atmo, observer, objname, flags
    )
    if code == -1:
        raise Error("swisseph.vis_limit_mag: %s" % message)
    return float(code), details
