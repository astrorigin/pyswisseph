# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import operator as _operator
import os as _os
from collections.abc import Mapping as _Mapping
from numbers import Number as _Number

from . import capi as _capi


__all__ = []

for _name in dir(_capi):
    if not _name.isupper():
        continue
    if _name.startswith("SEFLG_"):
        _legacy_name = "FLG_" + _name[6:]
    elif _name.startswith("SEMOD_"):
        _legacy_name = "MOD_" + _name[6:]
    elif _name.startswith("SE_"):
        _legacy_name = _name[3:]
    else:
        _legacy_name = _name
    globals()[_legacy_name] = getattr(_capi, _name)
    __all__.append(_legacy_name)

FNAME_DFT2 = _capi.SE_FNAME_DFT3
__all__.append("FNAME_DFT2")


class Error(Exception):
    pass


__all__.append("Error")


def _sequence_to_legacy_doubles(sequence, function, argument, length=3):
    if isinstance(sequence, _Mapping) or not hasattr(type(sequence), "__getitem__"):
        raise TypeError(
            "swisseph.%s: %s: is not a sequence object" % (function, argument)
        )

    try:
        sequence_length = len(sequence)
    except TypeError:
        raise TypeError(
            "swisseph.%s: %s: is not a sequence object" % (function, argument)
        ) from None

    if sequence_length < length:
        raise TypeError(
            "swisseph.%s: %s: is not a sequence of length >= %d"
            % (function, argument, length)
        )

    result = []
    for index in range(length):
        item = sequence[index]
        if not isinstance(item, (int, float)):
            if not isinstance(item, _Number):
                raise TypeError(
                    "swisseph.%s: %s: item %d is not a number"
                    % (function, argument, index)
                )
            raise TypeError(
                "swisseph.%s: %s: item %d must be a float or int"
                % (function, argument, index)
            )
        result.append(float(item))

    return tuple(result)


def azalt(tjdut, flag, geopos, atpress, attemp, xin):
    geopos = _sequence_to_legacy_doubles(geopos, "azalt", "geopos")
    xin = _sequence_to_legacy_doubles(xin, "azalt", "xin")
    return _capi.swe_azalt(tjdut, flag, geopos, atpress, attemp, xin)


__all__.append("azalt")


def azalt_rev(tjdut, flag, geopos, azimuth, true_altitude):
    geopos = _sequence_to_legacy_doubles(geopos, "azalt_rev", "geopos")
    return _capi.swe_azalt_rev(
        tjdut,
        flag,
        geopos,
        (azimuth, true_altitude),
    )


__all__.append("azalt_rev")


def calc(tjdet, planet, flags=FLG_SWIEPH | FLG_SPEED):
    return_code, xx, serr = _capi.swe_calc(tjdet, planet, flags)
    if return_code < 0:
        raise Error("swisseph.calc: %s" % serr)
    return xx, return_code


__all__.append("calc")


def calc_pctr(tjdet, planet, center, flags=FLG_SWIEPH | FLG_SPEED):
    return_code, xx, serr = _capi.swe_calc_pctr(
        tjdet,
        planet,
        center,
        flags,
    )
    if return_code < 0:
        raise Error("swisseph.calc_pctr: %s" % serr)
    return xx, return_code


__all__.append("calc_pctr")


def calc_ut(tjdut, planet, flags=FLG_SWIEPH | FLG_SPEED):
    return_code, xx, serr = _capi.swe_calc_ut(tjdut, planet, flags)
    if return_code < 0:
        raise Error("swisseph.calc_ut: %s" % serr)
    return xx, return_code


__all__.append("calc_ut")


def close():
    return _capi.swe_close()


__all__.append("close")


def cotrans(coord, eps):
    coord = _sequence_to_legacy_doubles(coord, "cotrans", "coord")
    return _capi.swe_cotrans(coord, eps)


__all__.append("cotrans")


def cotrans_sp(coord, eps):
    coord = _sequence_to_legacy_doubles(
        coord,
        "cotrans_sp",
        "coord",
        length=6,
    )
    return _capi.swe_cotrans_sp(coord, eps)


__all__.append("cotrans_sp")


def cs2degstr(cs):
    return _capi.swe_cs2degstr(cs)


__all__.append("cs2degstr")


def cs2lonlatstr(cs, plus, minus):
    return _capi.swe_cs2lonlatstr(cs, plus, minus)


__all__.append("cs2lonlatstr")


def cs2timestr(cs, sep, suppresszero=False):
    if not isinstance(sep, bytes) or len(sep) != 1:
        raise TypeError("sep must be a bytes object of length 1")
    return _capi.swe_cs2timestr(cs, sep[0], suppresszero)


__all__.append("cs2timestr")


def csnorm(cs):
    return _capi.swe_csnorm(cs)


__all__.append("csnorm")


def csroundsec(cs):
    return _capi.swe_csroundsec(cs)


__all__.append("csroundsec")


def d2l(d):
    return _capi.swe_d2l(d)


__all__.append("d2l")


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


__all__.append("date_conversion")


def day_of_week(jd):
    return _capi.swe_day_of_week(jd)


__all__.append("day_of_week")


def deg_midp(x1, x2):
    return _capi.swe_deg_midp(x1, x2)


__all__.append("deg_midp")


def degnorm(x):
    return _capi.swe_degnorm(x)


__all__.append("degnorm")


def deltat(tjdut):
    return _capi.swe_deltat(tjdut)


__all__.append("deltat")


def deltat_ex(tjdut, flag):
    delta_t, message = _capi.swe_deltat_ex(tjdut, flag)
    if message:
        raise Error("swisseph.deltat_ex: %s" % message)
    return delta_t


__all__.append("deltat_ex")


def difcs2n(p1, p2):
    return _capi.swe_difcs2n(p1, p2)


__all__.append("difcs2n")


def difcsn(p1, p2):
    return _capi.swe_difcsn(p1, p2)


__all__.append("difcsn")


def difdeg2n(p1, p2):
    return _capi.swe_difdeg2n(p1, p2)


__all__.append("difdeg2n")


def difdegn(p1, p2):
    return _capi.swe_difdegn(p1, p2)


__all__.append("difdegn")


def difrad2n(p1, p2):
    return _capi.swe_difrad2n(p1, p2)


__all__.append("difrad2n")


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


__all__.append("fixstar")


def fixstar2(star, tjdet, flags=FLG_SWIEPH):
    _check_legacy_star_name(star)
    return_code, name, xx, serr = _capi.swe_fixstar2(star, tjdet, flags)
    if return_code < 0:
        raise Error("swisseph.fixstar2: %s" % serr)
    return xx, _decode_legacy_star_name(name), return_code


__all__.append("fixstar2")


def fixstar2_mag(star):
    _check_legacy_star_name(star)
    return_code, name, magnitude, serr = _capi.swe_fixstar2_mag(star)
    if return_code < 0:
        raise Error("swisseph.fixstar2_mag: %s" % serr)
    return magnitude, _decode_legacy_star_name(name)


__all__.append("fixstar2_mag")


def fixstar2_ut(star, tjdut, flags=FLG_SWIEPH):
    _check_legacy_star_name(star)
    return_code, name, xx, serr = _capi.swe_fixstar2_ut(star, tjdut, flags)
    if return_code < 0:
        raise Error("swisseph.fixstar2_ut: %s" % serr)
    return xx, _decode_legacy_star_name(name), return_code


__all__.append("fixstar2_ut")


def fixstar_mag(star):
    _check_legacy_star_name(star)
    return_code, name, magnitude, serr = _capi.swe_fixstar_mag(star)
    if return_code < 0:
        raise Error("swisseph.fixstar_mag: %s" % serr)
    return magnitude, _decode_legacy_star_name(name)


__all__.append("fixstar_mag")


def fixstar_ut(star, tjdut, flags=FLG_SWIEPH):
    _check_legacy_star_name(star)
    return_code, name, xx, serr = _capi.swe_fixstar_ut(star, tjdut, flags)
    if return_code < 0:
        raise Error("swisseph.fixstar_ut: %s" % serr)
    return xx, _decode_legacy_star_name(name), return_code


__all__.append("fixstar_ut")


def gauquelin_sector(
    tjdut, body, method, geopos, atpress=0.0, attemp=0.0,
    flags=FLG_SWIEPH | FLG_TOPOCTR,
):
    if type(body) is int:
        planet, star = body, None
    elif type(body) is str:
        planet, star = 0, body.partition("\0")[0]
        if len(star.encode("utf-8")) > 2 * MAX_STNAME:
            raise ValueError("starname exceeds 2 * SE_MAX_STNAME UTF-8 bytes")
    else:
        raise TypeError("swisseph.gauquelin_sector: invalid body type")
    geopos = _sequence_to_legacy_doubles(geopos, "gauquelin_sector", "geopos")
    flags = _operator.index(flags)
    if flags & FLG_TOPOCTR:
        method = _operator.index(method)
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


__all__.append("gauquelin_sector")


def get_ayanamsa(tjdet):
    return _capi.swe_get_ayanamsa(tjdet)


__all__.append("get_ayanamsa")


def get_ayanamsa_ex(tjdet, flags):
    return_code, ayanamsa, serr = _capi.swe_get_ayanamsa_ex(tjdet, flags)
    if return_code < 0:
        raise Error("swisseph.get_ayanamsa_ex: %s" % serr)
    return return_code, ayanamsa


__all__.append("get_ayanamsa_ex")


def get_ayanamsa_ex_ut(tjdut, flags):
    return_code, ayanamsa, serr = _capi.swe_get_ayanamsa_ex_ut(tjdut, flags)
    if return_code < 0:
        raise Error("swisseph.get_ayanamsa_ex_ut: %s" % serr)
    return return_code, ayanamsa


__all__.append("get_ayanamsa_ex_ut")


def get_ayanamsa_name(sidmode):
    name = _capi.swe_get_ayanamsa_name(sidmode)
    return "" if name is None else name


__all__.append("get_ayanamsa_name")


def get_ayanamsa_ut(tjdut):
    return _capi.swe_get_ayanamsa_ut(tjdut)


__all__.append("get_ayanamsa_ut")


def get_current_file_data(fno):
    path, start, end, denum = _capi.swe_get_current_file_data(fno)
    return "" if path is None else path, start, end, denum


__all__.append("get_current_file_data")


def get_library_path():
    return _capi.swe_get_library_path()


__all__.append("get_library_path")


def get_orbital_elements(tjdet, planet, flags):
    return_code, elements, message = _capi.swe_get_orbital_elements(
        tjdet, planet, flags
    )
    if return_code != 0:
        raise Error("swisseph.get_orbital_elements: %s" % message)
    return elements


__all__.append("get_orbital_elements")


def get_planet_name(planet):
    planet = _operator.index(planet)
    name = _capi.swe_get_planet_name(planet)
    if name == str(planet) or "not found" in name:
        return ""
    return name


__all__.append("get_planet_name")


def get_tid_acc():
    return _capi.swe_get_tid_acc()


__all__.append("get_tid_acc")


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


__all__.append("heliacal_pheno_ut")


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


__all__.append("heliacal_ut")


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


__all__.append("helio_cross")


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


__all__.append("helio_cross_ut")


def house_name(hsys):
    if not isinstance(hsys, bytes) or len(hsys) != 1:
        raise TypeError("hsys must be a byte string of length 1")
    code = hsys[0]
    name = _capi.swe_house_name(code)
    if name == "Placidus" and code not in (ord("P"), ord("p")):
        return ""
    return name


__all__.append("house_name")


def house_pos(armc, geolat, eps, objcoord, hsys=b"P"):
    if not isinstance(hsys, bytes) or len(hsys) != 1:
        raise TypeError("hsys must be a byte string of length 1")
    objcoord = _sequence_to_legacy_doubles(objcoord, "house_pos", "objcoord", 2)
    position, message = _capi.swe_house_pos(armc, geolat, eps, hsys[0], objcoord)
    if position < 0:
        raise Error("swisseph.house_pos: %s" % message)
    return position


__all__.append("house_pos")


def houses(tjdut, lat, lon, hsys=b"P"):
    if not isinstance(hsys, bytes) or len(hsys) != 1:
        raise TypeError("hsys must be a byte string of length 1")
    code, cusps, ascmc = _capi.swe_houses(tjdut, lat, lon, hsys[0])
    if code < 0:
        raise Error("swisseph.houses: error")
    count = 36 if hsys == b"G" else 12
    return cusps[1:count + 1], ascmc[:8]


__all__.append("houses")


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


__all__.append("houses_armc")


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


__all__.append("houses_armc_ex2")


def houses_ex(tjdut, lat, lon, hsys=b"P", flags=0):
    if not isinstance(hsys, bytes) or len(hsys) != 1:
        raise TypeError("hsys must be a byte string of length 1")
    code, cusps, ascmc = _capi.swe_houses_ex(tjdut, flags, lat, lon, hsys[0])
    if code < 0:
        raise Error("swisseph.houses_ex: error")
    count = 36 if hsys == b"G" else 12
    return cusps[1:count + 1], ascmc[:8]


__all__.append("houses_ex")


def houses_ex2(tjdut, lat, lon, hsys=b"P", flags=0):
    if not isinstance(hsys, bytes) or len(hsys) != 1:
        raise TypeError("hsys must be a byte string of length 1")
    code, cusps, ascmc, cusp_speed, ascmc_speed, message = _capi.swe_houses_ex2(
        tjdut, flags, lat, lon, hsys[0]
    )
    if code < 0:
        raise Error("swisseph.houses_ex2: %s" % message)
    count = 36 if hsys == b"G" else 12
    return cusps[1:count + 1], ascmc[:8], cusp_speed[1:count + 1], ascmc_speed[:8]


__all__.append("houses_ex2")


def jdet_to_utc(tjdet, cal=GREG_CAL):
    cal = _operator.index(cal)
    if not -(2**31) <= cal < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    if cal not in (GREG_CAL, JUL_CAL):
        raise ValueError("swisseph.jdet_to_utc: invalid calendar (%d)" % cal)
    return _capi.swe_jdet_to_utc(tjdet, cal)


__all__.append("jdet_to_utc")


def jdut1_to_utc(tjdut, cal=GREG_CAL):
    cal = _operator.index(cal)
    if not -(2**31) <= cal < 2**31:
        raise OverflowError("integer does not fit in a signed 32-bit integer")
    if cal not in (GREG_CAL, JUL_CAL):
        raise ValueError("swisseph.jdut1_to_utc: invalid calendar (%d)" % cal)
    return _capi.swe_jdut1_to_utc(tjdut, cal)


__all__.append("jdut1_to_utc")


def julday(year, month, day, hour=12.0, cal=GREG_CAL):
    result = _capi.swe_julday(year, month, day, hour, cal)
    cal = _operator.index(cal)
    if cal != GREG_CAL and cal != JUL_CAL:
        raise ValueError("swisseph.julday: invalid calendar (%d)" % cal)
    return result


__all__.append("julday")


def lat_to_lmt(tjdlat, geolon):
    code, result, message = _capi.swe_lat_to_lmt(tjdlat, geolon)
    if code < 0:
        raise Error("swisseph.lat_to_lmt: %s" % message)
    return result


__all__.append("lat_to_lmt")


def lmt_to_lat(tjdlmt, geolon):
    code, result, message = _capi.swe_lmt_to_lat(tjdlmt, geolon)
    if code < 0:
        raise Error("swisseph.lmt_to_lat: %s" % message)
    return result


__all__.append("lmt_to_lat")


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


__all__.append("lun_eclipse_how")


def lun_eclipse_when(tjdut, flags=FLG_SWIEPH, ecltype=0, backwards=0):
    code, times, message = _capi.swe_lun_eclipse_when(tjdut, flags, ecltype, backwards)
    if code < 0:
        raise Error("swisseph.lun_eclipse_when: %s" % message)
    return code, times


__all__.append("lun_eclipse_when")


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


__all__.append("lun_eclipse_when_loc")


def lun_occult_when_glob(tjdut, body, flags=FLG_SWIEPH, ecltype=0, backwards=0):
    if type(body) is int:
        planet, star = body, ""
    elif type(body) is str:
        planet, star = 0, body.partition("\0")[0]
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


__all__.append("lun_occult_when_glob")


def lun_occult_when_loc(tjdut, body, geopos, flags=FLG_SWIEPH, backwards=0):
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
        planet, star = 0, body.partition("\0")[0]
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
    attributes = list(attributes)
    if attributes[0] > 1:
        attributes[0] = 1.0
    if attributes[2] > 1:
        attributes[2] = 1.0
    return code, times, tuple(attributes)


__all__.append("lun_occult_when_loc")
def lun_occult_where(tjdut, body, flags=FLG_SWIEPH):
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
        planet, star = 0, body.partition("\0")[0]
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


__all__.append("lun_occult_where")


def mooncross(x2cross, tjdet, flags=FLG_SWIEPH):
    crossing, message = _capi.swe_mooncross(x2cross, tjdet, flags)
    if crossing < float(tjdet):
        raise Error("mooncross: %s" % message)
    return crossing


__all__.append("mooncross")


def mooncross_node(tjdet, flags=FLG_SWIEPH):
    crossing, longitude, latitude, message = _capi.swe_mooncross_node(tjdet, flags)
    if crossing < float(tjdet):
        raise Error("mooncross_node: %s" % message)
    return crossing, longitude, latitude


__all__.append("mooncross_node")


def mooncross_node_ut(tjdut, flags=FLG_SWIEPH):
    crossing, longitude, latitude, message = _capi.swe_mooncross_node_ut(tjdut, flags)
    if crossing < float(tjdut):
        raise Error("mooncross_node_ut: %s" % message)
    return crossing, longitude, latitude


__all__.append("mooncross_node_ut")


def mooncross_ut(x2cross, tjdut, flags=FLG_SWIEPH):
    crossing, message = _capi.swe_mooncross_ut(x2cross, tjdut, flags)
    if crossing < float(tjdut):
        raise Error("mooncross_ut: %s" % message)
    return crossing


__all__.append("mooncross_ut")


def nod_aps(tjdet, planet, method=NODBIT_MEAN, flags=FLG_SWIEPH | FLG_SPEED):
    code, asc, desc, peri, aphe, message = _capi.swe_nod_aps(
        tjdet, planet, flags, method
    )
    if code < 0:
        raise Error("swisseph.nod_aps: %s" % message)
    return asc, desc, peri, aphe


__all__.append("nod_aps")


def nod_aps_ut(tjdut, planet, method=NODBIT_MEAN, flags=FLG_SWIEPH | FLG_SPEED):
    code, asc, desc, peri, aphe, message = _capi.swe_nod_aps_ut(
        tjdut, planet, flags, method
    )
    if code < 0:
        raise Error("swisseph.nod_aps_ut: %s" % message)
    return asc, desc, peri, aphe


__all__.append("nod_aps_ut")


def orbit_max_min_true_distance(tjdet, planet, flags):
    code, dmax, dmin, dtrue, message = _capi.swe_orbit_max_min_true_distance(
        tjdet, planet, flags
    )
    if code != 0:
        raise Error("swisseph.orbit_max_min_true_distance: %s" % message)
    return dmax, dmin, dtrue


__all__.append("orbit_max_min_true_distance")


def pheno(tjdet, planet, flags=FLG_SWIEPH):
    code, attributes, message = _capi.swe_pheno(tjdet, planet, flags)
    if code < 0:
        raise Error("swisseph.pheno: %s" % message)
    return attributes


__all__.append("pheno")


def pheno_ut(tjdut, planet, flags=FLG_SWIEPH):
    code, attributes, message = _capi.swe_pheno_ut(tjdut, planet, flags)
    if code < 0:
        raise Error("swisseph.pheno_ut: %s" % message)
    return attributes


__all__.append("pheno_ut")


def rad_midp(x, y):
    return _capi.swe_rad_midp(x, y)


__all__.append("rad_midp")


def radnorm(x):
    return _capi.swe_radnorm(x)


__all__.append("radnorm")


def refrac(alt, atpress, attemp, flag):
    return _capi.swe_refrac(alt, atpress, attemp, flag)


__all__.append("refrac")


def refrac_extended(alt, geoalt, atpress, attemp, lapserate, flag):
    result, details = _capi.swe_refrac_extended(
        alt, geoalt, atpress, attemp, lapserate, flag
    )
    return result, details[:4]


__all__.append("refrac_extended")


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


__all__.append("revjul")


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


__all__.append("rise_trans")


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


__all__.append("rise_trans_true_hor")


def set_delta_t_userdef(acc):
    return _capi.swe_set_delta_t_userdef(acc)


__all__.append("set_delta_t_userdef")


def set_ephe_path(path=("C:\\sweph\\ephe" if _os.name == "nt" else
                        "/usr/share/swisseph:/usr/local/share/swisseph")):
    if path is None:
        return _capi.swe_set_ephe_path(None)
    if not isinstance(path, str):
        raise TypeError("path must be str or None")
    return _capi.swe_set_ephe_path(path.encode("utf-8"))


__all__.append("set_ephe_path")


def set_jpl_file(name):
    if not isinstance(name, str):
        raise TypeError("name must be str")
    return _capi.swe_set_jpl_file(name.encode("utf-8"))


__all__.append("set_jpl_file")


def set_lapse_rate(lrate):
    return _capi.swe_set_lapse_rate(lrate)


__all__.append("set_lapse_rate")


def set_sid_mode(mode, t0=0.0, ayan_t0=0.0):
    return _capi.swe_set_sid_mode(mode, t0, ayan_t0)


__all__.append("set_sid_mode")


def set_tid_acc(acc):
    return _capi.swe_set_tid_acc(acc)


__all__.append("set_tid_acc")


def set_topo(lon, lat, alt=0.0):
    return _capi.swe_set_topo(lon, lat, alt)


__all__.append("set_topo")


def sidtime(tjdut):
    return _capi.swe_sidtime(tjdut)


__all__.append("sidtime")


def sidtime0(tjdut, eps, nutation):
    return _capi.swe_sidtime0(tjdut, eps, nutation)


__all__.append("sidtime0")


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


__all__.append("sol_eclipse_how")


def sol_eclipse_when_glob(tjdut, flags=FLG_SWIEPH, ecltype=0, backwards=0):
    code, times, message = _capi.swe_sol_eclipse_when_glob(
        tjdut, flags, ecltype, backwards
    )
    if code < 0:
        raise Error("swisseph.sol_eclipse_when_glob: %s" % message)
    return code, times


__all__.append("sol_eclipse_when_glob")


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


__all__.append("sol_eclipse_when_loc")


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


__all__.append("sol_eclipse_where")


def solcross(x2cross, tjdet, flags=FLG_SWIEPH):
    crossing, message = _capi.swe_solcross(x2cross, tjdet, flags)
    if crossing < float(tjdet):
        raise Error("swisseph.solcross: %s" % message)
    return crossing


__all__.append("solcross")


def solcross_ut(x2cross, tjdut, flags=FLG_SWIEPH):
    crossing, message = _capi.swe_solcross_ut(x2cross, tjdut, flags)
    if crossing < float(tjdut):
        raise Error("swisseph.solcross_ut: %s" % message)
    return crossing


__all__.append("solcross_ut")


def split_deg(degree, roundflag):
    return _capi.swe_split_deg(degree, roundflag)


__all__.append("split_deg")


def time_equ(tjdut):
    code, equation, message = _capi.swe_time_equ(tjdut)
    if code < 0:
        raise Error("swisseph.time_equ: %s" % message)
    return equation


__all__.append("time_equ")


def utc_time_zone(year, month, day, hour, minutes, seconds, offset):
    return _capi.swe_utc_time_zone(year, month, day, hour, minutes, seconds, offset)


__all__.append("utc_time_zone")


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


__all__.append("utc_to_jd")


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


__all__.append("vis_limit_mag")










__all__ = tuple(__all__)


del _legacy_name
del _name
