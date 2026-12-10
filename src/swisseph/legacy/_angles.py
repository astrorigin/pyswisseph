# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Legacy centisecond and degree arithmetic, formatting and coordinate
transformation."""

from .. import capi as _capi
from ._sequences import _sequence_to_legacy_doubles


def cotrans(coord, eps):
    coord = _sequence_to_legacy_doubles(coord, "cotrans", "coord")
    return _capi.swe_cotrans(coord, eps)


def cotrans_sp(coord, eps):
    coord = _sequence_to_legacy_doubles(
        coord,
        "cotrans_sp",
        "coord",
        length=6,
    )
    return _capi.swe_cotrans_sp(coord, eps)


def cs2degstr(cs):
    return _capi.swe_cs2degstr(cs)


def cs2lonlatstr(cs, plus, minus):
    return _capi.swe_cs2lonlatstr(cs, plus, minus)


def cs2timestr(cs, sep, suppresszero=False):
    if not isinstance(sep, bytes) or len(sep) != 1:
        raise TypeError("sep must be a bytes object of length 1")
    return _capi.swe_cs2timestr(cs, sep[0], suppresszero)


def csnorm(cs):
    return _capi.swe_csnorm(cs)


def csroundsec(cs):
    return _capi.swe_csroundsec(cs)


def d2l(d):
    return _capi.swe_d2l(d)


def deg_midp(x1, x2):
    return _capi.swe_deg_midp(x1, x2)


def degnorm(x):
    return _capi.swe_degnorm(x)


def difcs2n(p1, p2):
    return _capi.swe_difcs2n(p1, p2)


def difcsn(p1, p2):
    return _capi.swe_difcsn(p1, p2)


def difdeg2n(p1, p2):
    return _capi.swe_difdeg2n(p1, p2)


def difdegn(p1, p2):
    return _capi.swe_difdegn(p1, p2)


def difrad2n(p1, p2):
    return _capi.swe_difrad2n(p1, p2)


def rad_midp(x, y):
    return _capi.swe_rad_midp(x, y)


def radnorm(x):
    return _capi.swe_radnorm(x)


def split_deg(degree, roundflag):
    return _capi.swe_split_deg(degree, roundflag)
