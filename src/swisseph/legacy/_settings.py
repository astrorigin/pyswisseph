# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Legacy functions that set or read native settings."""

import os as _os

from .. import capi as _capi
from ._errors import Error


def close():
    return _capi.swe_close()


def get_ayanamsa(tjdet):
    return _capi.swe_get_ayanamsa(tjdet)


def get_ayanamsa_ex(tjdet, flags):
    return_code, ayanamsa, serr = _capi.swe_get_ayanamsa_ex(tjdet, flags)
    if return_code < 0:
        raise Error("swisseph.get_ayanamsa_ex: %s" % serr)
    return return_code, ayanamsa


def get_ayanamsa_ex_ut(tjdut, flags):
    return_code, ayanamsa, serr = _capi.swe_get_ayanamsa_ex_ut(tjdut, flags)
    if return_code < 0:
        raise Error("swisseph.get_ayanamsa_ex_ut: %s" % serr)
    return return_code, ayanamsa


def get_ayanamsa_name(sidmode):
    name = _capi.swe_get_ayanamsa_name(sidmode)
    return "" if name is None else name


def get_ayanamsa_ut(tjdut):
    return _capi.swe_get_ayanamsa_ut(tjdut)


def get_current_file_data(fno):
    path, start, end, denum = _capi.swe_get_current_file_data(fno)
    return "" if path is None else path, start, end, denum


def get_library_path():
    return _capi.swe_get_library_path()


def get_tid_acc():
    return _capi.swe_get_tid_acc()


def set_delta_t_userdef(acc):
    return _capi.swe_set_delta_t_userdef(acc)


def set_ephe_path(path=("C:\\sweph\\ephe" if _os.name == "nt" else
                        "/usr/share/swisseph:/usr/local/share/swisseph")):
    if path is None:
        return _capi.swe_set_ephe_path(None)
    if not isinstance(path, str):
        raise TypeError("path must be str or None")
    return _capi.swe_set_ephe_path(path.encode("utf-8"))


def set_jpl_file(name):
    if not isinstance(name, str):
        raise TypeError("name must be str")
    return _capi.swe_set_jpl_file(name.encode("utf-8"))


def set_lapse_rate(lrate):
    return _capi.swe_set_lapse_rate(lrate)


def set_sid_mode(mode, t0=0.0, ayan_t0=0.0):
    return _capi.swe_set_sid_mode(mode, t0, ayan_t0)


def set_tid_acc(acc):
    return _capi.swe_set_tid_acc(acc)


def set_topo(lon, lat, alt=0.0):
    return _capi.swe_set_topo(lon, lat, alt)
