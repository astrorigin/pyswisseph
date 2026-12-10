# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Legacy crossings of the Sun, the Moon, the lunar node and planets."""

import operator as _operator

from .. import capi as _capi
from ._constants import FLG_SWIEPH
from ._errors import Error


def helio_cross(planet, x2cross, tjdet, flags=FLG_SWIEPH, backwards=0):
    backwards = _operator.index(backwards)
    if not -(2**31) <= backwards < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    code, crossing, message = _capi.swe_helio_cross(
        planet, x2cross, tjdet, flags, -1 if backwards else 1
    )
    if code != 0:
        raise Error("swisseph.helio_cross: %s" % message)
    return crossing


def helio_cross_ut(planet, x2cross, tjdut, flags=FLG_SWIEPH, backwards=0):
    backwards = _operator.index(backwards)
    if not -(2**31) <= backwards < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    code, crossing, message = _capi.swe_helio_cross_ut(
        planet, x2cross, tjdut, flags, -1 if backwards else 1
    )
    if code != 0:
        raise Error("swisseph.helio_cross_ut: %s" % message)
    return crossing


def mooncross(x2cross, tjdet, flags=FLG_SWIEPH):
    crossing, message = _capi.swe_mooncross(x2cross, tjdet, flags)
    if crossing < float(tjdet):
        raise Error("mooncross: %s" % message)
    return crossing


def mooncross_node(tjdet, flags=FLG_SWIEPH):
    crossing, longitude, latitude, message = _capi.swe_mooncross_node(tjdet, flags)
    if crossing < float(tjdet):
        raise Error("mooncross_node: %s" % message)
    return crossing, longitude, latitude


def mooncross_node_ut(tjdut, flags=FLG_SWIEPH):
    crossing, longitude, latitude, message = _capi.swe_mooncross_node_ut(tjdut, flags)
    if crossing < float(tjdut):
        raise Error("mooncross_node_ut: %s" % message)
    return crossing, longitude, latitude


def mooncross_ut(x2cross, tjdut, flags=FLG_SWIEPH):
    crossing, message = _capi.swe_mooncross_ut(x2cross, tjdut, flags)
    if crossing < float(tjdut):
        raise Error("mooncross_ut: %s" % message)
    return crossing


def solcross(x2cross, tjdet, flags=FLG_SWIEPH):
    crossing, message = _capi.swe_solcross(x2cross, tjdet, flags)
    if crossing < float(tjdet):
        raise Error("swisseph.solcross: %s" % message)
    return crossing


def solcross_ut(x2cross, tjdut, flags=FLG_SWIEPH):
    crossing, message = _capi.swe_solcross_ut(x2cross, tjdut, flags)
    if crossing < float(tjdut):
        raise Error("swisseph.solcross_ut: %s" % message)
    return crossing
