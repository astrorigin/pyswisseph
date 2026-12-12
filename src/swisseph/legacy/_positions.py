# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Legacy positions of planets, fixed stars, nodes and apsides, orbital
elements and planetary phenomena."""

import operator as _operator

from .. import capi as _capi
from ._constants import FLG_SPEED, FLG_SWIEPH, NODBIT_MEAN
from ._errors import Error


def calc(tjdet, planet, flags=FLG_SWIEPH | FLG_SPEED):
    return_code, xx, serr = _capi.swe_calc(tjdet, planet, flags)
    if return_code < 0:
        raise Error("swisseph.calc: %s" % serr)
    return xx, return_code


def calc_pctr(tjdet, planet, center, flags=FLG_SWIEPH | FLG_SPEED):
    """Return (coordinates, return_flags) for planet relative to center at TT.

    A negative native return code raises Error. Unlike swisseph.calc_pctr,
    this function forwards FLG_XYZ combined with FLG_RADIANS to CAPI and
    preserves the native values. Omit FLG_RADIANS for Cartesian output to
    avoid angular scaling of x, y and their rates (SWE-018).
    """
    return_code, xx, serr = _capi.swe_calc_pctr(
        tjdet,
        planet,
        center,
        flags,
    )
    if return_code < 0:
        raise Error("swisseph.calc_pctr: %s" % serr)
    return xx, return_code


def calc_ut(tjdut, planet, flags=FLG_SWIEPH | FLG_SPEED):
    return_code, xx, serr = _capi.swe_calc_ut(tjdut, planet, flags)
    if return_code < 0:
        raise Error("swisseph.calc_ut: %s" % serr)
    return xx, return_code


def _check_legacy_star_name(star):
    if not isinstance(star, str):
        raise TypeError("star must be a string")
    if str.find(star, "\0") >= 0:
        raise ValueError("embedded null character")


def _decode_legacy_star_name(name):
    return name.encode("utf-8", "surrogateescape").decode("utf-8")


def fixstar(star, tjdet, flags=FLG_SWIEPH):
    _check_legacy_star_name(star)
    return_code, name, xx, serr = _capi.swe_fixstar(star, tjdet, flags)
    if return_code < 0:
        raise Error("swisseph.fixstar: %s" % serr)
    return xx, _decode_legacy_star_name(name), return_code


def fixstar2(star, tjdet, flags=FLG_SWIEPH):
    """Return (coordinates, name, flags) at TT.

    A native lookup failure raises Error. A star-not-found message can
    also indicate a catalogue loading failure (SWE-021).
    """
    _check_legacy_star_name(star)
    return_code, name, xx, serr = _capi.swe_fixstar2(star, tjdet, flags)
    if return_code < 0:
        raise Error("swisseph.fixstar2: %s" % serr)
    return xx, _decode_legacy_star_name(name), return_code


def fixstar2_mag(star):
    """Return (magnitude, name) from the catalogue, including for Spica.

    A native lookup failure raises Error. A star-not-found message can
    also indicate a catalogue loading failure (SWE-021).
    """
    _check_legacy_star_name(star)
    return_code, name, magnitude, serr = _capi.swe_fixstar2_mag(star)
    if return_code < 0:
        raise Error("swisseph.fixstar2_mag: %s" % serr)
    return magnitude, _decode_legacy_star_name(name)


def fixstar2_ut(star, tjdut, flags=FLG_SWIEPH):
    """Return (coordinates, name, flags) at UT.

    A native lookup failure raises Error. A star-not-found message can
    also indicate a catalogue loading failure (SWE-021).
    """
    _check_legacy_star_name(star)
    return_code, name, xx, serr = _capi.swe_fixstar2_ut(star, tjdut, flags)
    if return_code < 0:
        raise Error("swisseph.fixstar2_ut: %s" % serr)
    return xx, _decode_legacy_star_name(name), return_code


def fixstar_mag(star):
    _check_legacy_star_name(star)
    return_code, name, magnitude, serr = _capi.swe_fixstar_mag(star)
    if return_code < 0:
        raise Error("swisseph.fixstar_mag: %s" % serr)
    return magnitude, _decode_legacy_star_name(name)


def fixstar_ut(star, tjdut, flags=FLG_SWIEPH):
    _check_legacy_star_name(star)
    return_code, name, xx, serr = _capi.swe_fixstar_ut(star, tjdut, flags)
    if return_code < 0:
        raise Error("swisseph.fixstar_ut: %s" % serr)
    return xx, _decode_legacy_star_name(name), return_code


def get_orbital_elements(tjdet, planet, flags):
    return_code, elements, message = _capi.swe_get_orbital_elements(
        tjdet, planet, flags
    )
    if return_code != 0:
        raise Error("swisseph.get_orbital_elements: %s" % message)
    return elements


def get_planet_name(planet):
    planet = _operator.index(planet)
    name = _capi.swe_get_planet_name(planet)
    if name == str(planet) or "not found" in name:
        return ""
    return name


def nod_aps(tjdet, planet, method=NODBIT_MEAN, flags=FLG_SWIEPH | FLG_SPEED):
    code, asc, desc, peri, aphe, message = _capi.swe_nod_aps(
        tjdet, planet, flags, method
    )
    if code < 0:
        raise Error("swisseph.nod_aps: %s" % message)
    return asc, desc, peri, aphe


def nod_aps_ut(tjdut, planet, method=NODBIT_MEAN, flags=FLG_SWIEPH | FLG_SPEED):
    code, asc, desc, peri, aphe, message = _capi.swe_nod_aps_ut(
        tjdut, planet, flags, method
    )
    if code < 0:
        raise Error("swisseph.nod_aps_ut: %s" % message)
    return asc, desc, peri, aphe


def orbit_max_min_true_distance(tjdet, planet, flags):
    code, dmax, dmin, dtrue, message = _capi.swe_orbit_max_min_true_distance(
        tjdet, planet, flags
    )
    if code != 0:
        raise Error("swisseph.orbit_max_min_true_distance: %s" % message)
    return dmax, dmin, dtrue


def pheno(tjdet, planet, flags=FLG_SWIEPH):
    code, attributes, message = _capi.swe_pheno(tjdet, planet, flags)
    if code < 0:
        raise Error("swisseph.pheno: %s" % message)
    return attributes


def pheno_ut(tjdut, planet, flags=FLG_SWIEPH):
    code, attributes, message = _capi.swe_pheno_ut(tjdut, planet, flags)
    if code < 0:
        raise Error("swisseph.pheno_ut: %s" % message)
    return attributes
