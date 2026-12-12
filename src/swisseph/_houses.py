# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Houses, house positions and Gauquelin sectors."""

from __future__ import annotations

from collections.abc import Iterable
from typing import SupportsIndex
import operator as _operator

from . import capi as _capi
from . import constants
from . import types
from .types import FloatLike
from ._errors import SwissEphemerisError
from ._validation import (
    _STAR_BODY_PLACEHOLDER,
    _check_geopos_altitude,
    _check_latitude,
    _finite_float,
    _float_items,
    _geopos_items,
    _leading_items,
)


def gauquelin_sector(
    tjd_ut: FloatLike,
    body: SupportsIndex | str,
    method: SupportsIndex,
    geopos: Iterable[FloatLike],
    *,
    atpress: FloatLike = 0.0,
    attemp: FloatLike = 15.0,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.GauquelinSectorResult:
    """Calculate the Gauquelin sector of a planet or fixed star.

    :Args: float tjd_ut, int or str body, int method, seq geopos, float
        atpress=0.0, float attemp=15.0, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Julian day in Universal Time (UT).
    :Param body: Swiss Ephemeris body number or non-empty fixed-star search
        string. Traditional names can be abbreviated, a leading comma
        selects a case-sensitive designation, and a numeric string selects a
        catalogue line. Star names must fit within twice ``SE_MAX_STNAME``
        UTF-8 bytes.
    :Type body: int or str
    :Param int method: Calculation method. 0 uses ecliptic longitude and
        latitude; 1 sets ecliptic latitude to zero; 2 and 3 use disc-center
        rise and set without and with refraction respectively; 4 and 5 use
        disc-edge rise and set without and with refraction respectively.
    :Param geopos: Observer position as a sequence or other iterable of at
        least three numbers: longitude in degrees (east positive), geodetic
        latitude in degrees (north positive), and altitude in meters above
        sea level. Extra items are ignored. Methods 2 through 5 require a
        finite altitude from -500 through 25000 meters, inclusive. Methods
        0 and 1 have no such restriction.
    :Type geopos: iterable of float
    :Param float atpress: Keyword-only atmospheric pressure in mbar (hPa).
        The default zero lets libswe estimate pressure from altitude for
        refraction in methods 3 and 5.
    :Param float attemp: Keyword-only atmospheric temperature in degrees
        Celsius for refraction. The default is 15 degrees Celsius.
    :Param int flags: Keyword-only ``SEFLG_*`` mask, defaulting to
        ``SEFLG_SWIEPH``. With ``SEFLG_TOPOCTR``, methods 0 and 1 use the
        observer previously configured in libswe, which may differ from
        *geopos*. Methods 2 through 5 use the ephemeris bits and can set
        libswe's observer to *geopos* during rise and set calculations.
    :Return: ``(return_code, sector, star_name, message)``. The fractional
        sector is numbered clockwise from 1 inclusive to 37 exclusive. Its
        integer part identifies the sector and its fraction locates the
        object within it. It is not a cusp-array index: Pythonic cusps[0]
        and CAPI cusps[1] hold the sector 1 cusp.
        ``star_name`` is the name returned by libswe or None for a numbered
        body. ``return_code`` is libswe's non-negative code, currently zero,
        and ``message`` is its diagnostic text or an empty string.
    :Rtype: swisseph.types.GauquelinSectorResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves ``return_code``, ``serr``, the returned name in
        ``star``, and the sector output in ``sector`` and ``xx`` as a
        one-item tuple. A zero sector after an error does not indicate a
        valid result.
    :Raises TypeError: If an argument has an incompatible type or *geopos*
        has fewer than three items.
    :Raises ValueError: If the star name is empty, contains NUL or exceeds
        the CAPI UTF-8 byte limit. For methods 2 through 5, an invalid
        altitude raises this exception before the native call, leaving
        the observer unchanged (SWE-029).
        Also raised for unsafe three-point speed (SWE-010) and for
        ``SE_ECL_NUT`` with methods 4 and 5 (SWE-019).
    :Raises OverflowError: If a numeric conversion overflows.

    .. rubric:: Known issues

    SWE-010. Methods 0 and 1 with SE_ECL_NUT and no star name can reach
    unsafe three-point speed calculation. CAPI rejects those combinations.

    SWE-019. Methods 4 and 5 with SE_ECL_NUT and no star name reach an
    out-of-bounds diameter table read. CAPI rejects them.
    SEFLG_SPEED overrides SEFLG_SPEED3, but with SEFLG_TOPOCTR it still
    selects three-point speed unless SEFLG_NOABERR is set.
    """
    if isinstance(body, str):
        if not body:
            raise ValueError("body must not be an empty star name")
        ipl, starname = _STAR_BODY_PLACEHOLDER, body
    else:
        try:
            ipl = _operator.index(body)
        except TypeError:
            raise TypeError("body must be an integer or star name") from None
        starname = None
    geopos = _float_items(_geopos_items(geopos), "geopos", finite=False)
    method = _operator.index(method)
    if 2 <= method <= 5:
        _check_geopos_altitude(geopos[2])

    return_code, starname, sector, serr = _capi.swe_gauquelin_sector(
        tjd_ut, ipl, starname, flags, method, geopos, atpress, attemp
    )
    if return_code < 0:
        error = SwissEphemerisError("gauquelin_sector", return_code, (sector,), serr)
        error.star = starname
        error.sector = sector
        raise error
    return types.GauquelinSectorResult(return_code, sector, starname, serr)


def house_name(hsys: str) -> str:
    """Get the name of a house system.

    :Args: str hsys

    :Param str hsys: One ASCII house-system letter. Lowercase letters are
        accepted. Lowercase ``i`` selects Sunshine/alt., while uppercase
        ``I`` selects Sunshine. The recognized codes are:

        * A and E: equal houses; B: Alcabitius; C: Campanus.
        * D: equal houses from the MC; F: Carter poli-equatorial.
        * G: Gauquelin sectors; H: horizon/azimuth.
        * I: Sunshine; i: Sunshine/alt.; J: Savard-A.
        * K: Koch; L: Pullen SD; M: Morinus; N: equal, first cusp at Aries.
        * O: Porphyry; P: Placidus; Q: Pullen SR; R: Regiomontanus.
        * S: Sripati; T: Polich/Page; U: Krusinski-Pisa-Goelzer.
        * V: equal/Vehlow; W: equal/whole sign.
        * X: axial rotation or Meridian houses; Y: APC houses.

    :Return: The method name as returned by libswe.
    :Rtype: str
    :Raises TypeError: If *hsys* is not a string.
    :Raises ValueError: If *hsys* is not one recognized ASCII letter.
    """
    if not isinstance(hsys, str):
        raise TypeError("hsys must be a string")
    if len(hsys) != 1 or not hsys.isascii():
        raise ValueError("hsys must be one ASCII house-system letter")
    name = _capi.swe_house_name(ord(hsys))
    if name == "Placidus" and hsys not in ("P", "p"):
        raise ValueError("unknown house system: %s" % hsys)
    return name


def house_pos(
    armc: FloatLike,
    geolat: FloatLike,
    eps: FloatLike,
    objcoord: Iterable[FloatLike],
    hsys: str = "P",
) -> types.HousePositionResult:
    """Calculate the house position of an object.

    :Args: float armc, float geolat, float eps, seq objcoord, str hsys='P'

    :Param float armc: Right ascension of the midheaven in degrees.
    :Param float geolat: Geographic latitude in degrees, north positive,
        from -90 to 90 inclusive.
    :Param float eps: Obliquity of the ecliptic in degrees.
    :Param objcoord: Sequence or other iterable of at least two finite
        numeric values giving the object's tropical ecliptic longitude and
        latitude in degrees. Extra items are ignored. A zero latitude can
        approximate the Huber hand-calculation method.
    :Type objcoord: iterable of float
    :Param str hsys: One recognized ASCII house-system letter, default ``P``
        for Placidus. Lowercase letters are accepted. Here libswe converts
        ``i`` to ``I`` and uses Sunshine, although :func:`house_name`
        distinguishes the two names. Sunshine can depend on the Sun's
        declination stored by an earlier libswe house calculation.
    :Return: ``(position, message)``. A valid position is normally in [1,
        13), with its fractional part locating the object within a house.
        Gauquelin sectors use [1, 37) and are numbered clockwise. Koch may
        return 0.0 when calculation is impossible, including for circumpolar
        objects below the polar circle. The message is the original libswe
        warning or error text, or an empty string. Some house systems use a
        simplified algorithm and report a warning.
    :Rtype: swisseph.types.HousePositionResult
    :Raises TypeError: If an argument or coordinate has an incompatible
        type, or *objcoord* has fewer than two items.
    :Raises ValueError: If an angle or coordinate is non-finite, *geolat* is
        outside [-90, 90], or *hsys* is not a recognized ASCII letter.
    :Raises OverflowError: If a numeric value exceeds the C double range.

    Libswe requires tropical coordinates. Traditional sidereal house
    positions are identical to tropical positions. For nontraditional
    sidereal projections this equivalence depends on the house system;
    consult the Swiss Ephemeris documentation.
    """
    house_name(hsys)
    coordinates = _leading_items(objcoord, "objcoord", 2)
    armc, geolat, eps = [
        _finite_float(value, "angles", plural=True)
        for value in (armc, geolat, eps)
    ]
    longitude, latitude = _float_items(coordinates, "objcoord")
    _check_latitude(geolat, "geolat")
    return types.HousePositionResult(*_capi.swe_house_pos(
        armc, geolat, eps, ord(hsys), (longitude, latitude)
    ))


def houses(
    tjd_ut: FloatLike, geolat: FloatLike, geolon: FloatLike, hsys: str = "P"
) -> types.HousesResult:
    """Calculate house cusps and additional points for a time and location.

    :Args: float tjd_ut, float geolat, float geolon, str hsys='P'

    :Param float tjd_ut: Finite Julian day in Universal Time (UT). Libswe
        applies Delta T and uses the true equator and equinox of date.
    :Param float geolat: Finite geographic latitude in degrees, north
        positive, from -90 to 90 inclusive.
    :Param float geolon: Finite geographic longitude in degrees, east
        positive.
    :Param str hsys: One recognized ASCII house-system letter, default ``P``
        for Placidus. Lowercase letters are accepted, including ``g`` for
        Gauquelin sectors.
    :Return: ``(return_code, cusps, ascmc)``. Cusps contains 12 longitudes
        in degrees, starting at index 0 with house 1. Gauquelin returns 36
        sectors instead, numbered clockwise; other houses are numbered
        counterclockwise. CAPI retains libswe's unused cusp index 0, so
        CAPI ``cusps[1]`` corresponds to Pythonic ``cusps[0]``. The ten
        additional values are returned as :class:`swisseph.types.HouseAngles`.

        The libswe return code is 0 on success and negative on failure.
        At polar latitudes Placidus, Koch and Gauquelin may fail; libswe
        supplies Porphyry cusps with a negative code. A Gauquelin result
        still has 36 entries, with 12 Porphyry cusps followed by 24 zeros.
        Sunshine can also fall back if the solar position is unavailable.
        This function has no message output.
    :Rtype: swisseph.types.HousesResult
    :Raises TypeError: If a numeric argument or *hsys* has an incompatible
        type.
    :Raises ValueError: If a numeric argument is non-finite, *geolat* is
        outside [-90, 90], or *hsys* is not a recognized ASCII letter.
    :Raises OverflowError: If a numeric argument exceeds the C double range.
    """
    house_name(hsys)
    tjd_ut, geolat, geolon = [
        _finite_float(value, "time and geographic coordinates", plural=True)
        for value in (tjd_ut, geolat, geolon)
    ]
    _check_latitude(geolat, "geolat")
    code, cusps, ascmc = _capi.swe_houses(tjd_ut, geolat, geolon, ord(hsys))
    return types.HousesResult(code, cusps[1:], types.HouseAngles(*ascmc))


def houses_armc(
    armc: FloatLike,
    geolat: FloatLike,
    eps: FloatLike,
    hsys: str = "P",
    *,
    sun_declination: FloatLike | None = None,
) -> types.HousesResult:
    """Calculate house cusps from an ARMC and obliquity.

    :Args: float armc, float geolat, float eps, str hsys='P', float or None
        sun_declination=None

    :Param float armc: Finite right ascension of the midheaven in degrees.
    :Param float geolat: Finite geographic latitude in degrees, north
        positive, from -90 to 90 inclusive.
    :Param float eps: Finite obliquity of the ecliptic in degrees.
    :Param str hsys: One recognized ASCII house-system letter, default ``P``
        for Placidus. Lowercase letters are accepted; ``g`` selects
        Gauquelin sectors. Both ``I`` and ``i`` require solar declination.
    :Param sun_declination: Keyword-only solar declination in degrees for
        Sunshine houses, between -24 and 24 inclusive. It is required for
        ``I`` and ``i``. The special value 99 requests the declination saved
        by an earlier libswe house calculation, or zero if none was saved.
        For other systems it defaults to None, which initializes the C input
        to zero. Libswe can replace the saved declination on Sunshine calls.
    :Type sun_declination: float or None
    :Return: ``(return_code, cusps, ascmc)``. Cusps contains 12 longitudes
        in degrees, starting at index 0 with house 1. Gauquelin returns 36
        sectors numbered clockwise; other houses are counterclockwise. CAPI
        retains libswe's unused cusp index 0, so CAPI ``cusps[1]``
        corresponds to Pythonic ``cusps[0]``. The ten additional
        values are returned as :class:`swisseph.types.HouseAngles`.

        Libswe returns 0 on success and a negative status on failure.
        At polar latitudes Placidus, Koch and Gauquelin may fail and return
        Porphyry cusps. A Gauquelin result still has 36 entries, with 12
        Porphyry cusps followed by 24 zeros. This function has no message
        output.
    :Rtype: swisseph.types.HousesResult
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If an angle is non-finite, *geolat* is outside
        [-90, 90], *hsys* is unrecognized, or the Sunshine declination is
        missing or outside [-24, 24] except for 99.
    :Raises OverflowError: If a numeric argument exceeds the C double range.
    """
    house_name(hsys)
    if sun_declination is None:
        if hsys in ("I", "i"):
            raise ValueError("sun_declination is required for Sunshine houses")
        sun_declination = 0.0
    armc, geolat, eps, sun_declination = [
        _finite_float(value, "angles", plural=True)
        for value in (armc, geolat, eps, sun_declination)
    ]
    _check_latitude(geolat, "geolat")
    if hsys in ("I", "i") and not (-24 <= sun_declination <= 24 or sun_declination == 99):
        raise ValueError("sun_declination must be between -24 and 24 degrees or 99")
    initial = (0.0,) * 9 + (sun_declination,)
    code, cusps, ascmc = _capi.swe_houses_armc(armc, geolat, eps, ord(hsys), initial)
    return types.HousesResult(code, cusps[1:], types.HouseAngles(*ascmc))


def houses_armc_ex2(
    armc: FloatLike,
    geolat: FloatLike,
    eps: FloatLike,
    hsys: str = "P",
    *,
    sun_declination: FloatLike | None = None,
) -> types.HousesWithSpeedsResult:
    """Calculate house cusps, additional points and speeds from an ARMC.

    :Args: float armc, float geolat, float eps, str hsys='P', float or None
        sun_declination=None

    :Param float armc: Finite right ascension of the midheaven in degrees.
    :Param float geolat: Finite geographic latitude in degrees, north
        positive, from -90 to 90 inclusive.
    :Param float eps: Finite obliquity of the ecliptic in degrees.
    :Param str hsys: One recognized ASCII house-system letter, default ``P``
        for Placidus. Lowercase letters are accepted; ``g`` selects
        Gauquelin sectors. Both ``I`` and ``i`` require solar declination.
    :Param sun_declination: Keyword-only solar declination in degrees for
        Sunshine houses, from -24 to 24 inclusive. It is required for
        ``I`` and ``i``. The special value 99 requests the declination saved
        by an earlier libswe house calculation, or zero if none was saved.
        For other systems None initializes the C input to zero. Sunshine
        calls can change the saved declination.
    :Type sun_declination: float or None
    :Return: ``(return_code, cusps, ascmc, cusp_speeds, ascmc_speeds,
        message)``. Cusps contains 12 longitudes in degrees, starting at
        index 0 with house 1, or 36 for Gauquelin, whose sectors are
        numbered clockwise. Cusp_speed contains corresponding speeds in
        degrees per day. For both cusp arrays, Pythonic index 0 corresponds
        to CAPI index 1. Ascmc contains ten additional values as
        :class:`swisseph.types.HouseAngles`.

        Ascmc_speeds contains eight daily motions as
        :class:`swisseph.types.HouseAngleSpeeds`, in degrees per day.
        The return code is zero on success and negative on failure.
        Message contains libswe's warning or error text, or an empty
        string. Polar failures for Placidus, Koch or
        Gauquelin can return Porphyry cusps and speeds with a negative code.
        A Gauquelin result still has 36 entries per cusp array, with
        12 Porphyry values followed by 24 zeros.
    :Rtype: swisseph.types.HousesWithSpeedsResult
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If an angle is non-finite, *geolat* is outside
        [-90, 90], *hsys* is unrecognized, or the Sunshine declination is
        missing or outside [-24, 24] except for 99.
    :Raises OverflowError: If a numeric argument exceeds the C double range.
    """
    house_name(hsys)
    if sun_declination is None:
        if hsys in ("I", "i"):
            raise ValueError("sun_declination is required for Sunshine houses")
        sun_declination = 0.0
    armc, geolat, eps, sun_declination = [
        _finite_float(value, "angles", plural=True)
        for value in (armc, geolat, eps, sun_declination)
    ]
    _check_latitude(geolat, "geolat")
    if hsys in ("I", "i") and not (-24 <= sun_declination <= 24 or sun_declination == 99):
        raise ValueError("sun_declination must be between -24 and 24 degrees or 99")
    initial = (0.0,) * 9 + (sun_declination,)
    code, cusps, ascmc, cusp_speed, ascmc_speed, message = (
        _capi.swe_houses_armc_ex2(armc, geolat, eps, ord(hsys), initial)
    )
    return types.HousesWithSpeedsResult(
        code, cusps[1:], types.HouseAngles(*ascmc), cusp_speed[1:],
        types.HouseAngleSpeeds(*ascmc_speed[:8]), message,
    )


def houses_ex(
    tjd_ut: FloatLike,
    geolat: FloatLike,
    geolon: FloatLike,
    hsys: str = "P",
    flags: SupportsIndex = 0,
) -> types.HousesResult:
    """Calculate house cusps and additional points with flags.

    :Args: float tjd_ut, float geolat, float geolon, str hsys='P', int
        flags=0

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param float geolat: Finite geographic latitude in degrees, north
        positive, from -90 through 90.
    :Param float geolon: Finite geographic longitude in degrees, east
        positive.
    :Param str hsys: Recognized ASCII house-system letter, default ``P`` for
        Placidus. Lowercase is accepted; ``G`` and ``g`` select Gauquelin.
        Prefer uppercase codes except for Sunshine/alt. (``i``). Use
        ``N`` for equal houses starting at 0° Aries. In
        sidereal projections, ``n`` can give different cusps (SWE-028).
    :Param int flags: Libswe flags, default 0. ``SEFLG_SIDEREAL`` selects
        sidereal houses, ``SEFLG_NONUT`` uses the mean equator and equinox
        of date, and ``SEFLG_RADIANS`` requests radians. When no sidereal
        mode has been configured, libswe initializes Fagan/Bradley.
    :Return: ``(return_code, cusps, ascmc)``. Cusps contains 12 longitudes,
        starting with house 1, or 36 clockwise Gauquelin sectors. CAPI
        retains libswe's unused cusp index 0, so CAPI ``cusps[1]``
        corresponds to Pythonic ``cusps[0]``. Ascmc is a
        :class:`swisseph.types.HouseAngles` in native index order.
        Angles are degrees unless radians are requested, in which case the
        first eight ascmc values and cusps are radians. Sunshine solar
        declination at index 9 remains degrees. Libswe returns zero on
        success and a negative status on failure; polar failures can return
        Porphyry cusps. A Gauquelin result still has 36 entries, with 12
        Porphyry cusps followed by 24 zeros. This function has no message
        output.
    :Rtype: swisseph.types.HousesResult
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If a numeric argument is non-finite, latitude is
        outside [-90, 90], or the house method is unrecognized.
    :Raises OverflowError: If a numeric argument exceeds its C type range.
    """
    house_name(hsys)
    tjd_ut, geolat, geolon = [
        _finite_float(value, "time and geographic coordinates", plural=True)
        for value in (tjd_ut, geolat, geolon)
    ]
    _check_latitude(geolat, "geolat")
    code, cusps, ascmc = _capi.swe_houses_ex(tjd_ut, flags, geolat, geolon, ord(hsys))
    return types.HousesResult(code, cusps[1:], types.HouseAngles(*ascmc))


def houses_ex2(
    tjd_ut: FloatLike,
    geolat: FloatLike,
    geolon: FloatLike,
    hsys: str = "P",
    flags: SupportsIndex = 0,
) -> types.HousesWithSpeedsResult:
    """Calculate house cusps, additional points and speeds with flags.

    :Args: float tjd_ut, float geolat, float geolon, str hsys='P', int
        flags=0

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param float geolat: Finite geographic latitude in degrees, north
        positive, from -90 through 90.
    :Param float geolon: Finite geographic longitude in degrees, east
        positive.
    :Param str hsys: Recognized ASCII house-system letter, default ``P`` for
        Placidus. Lowercase is accepted; ``G`` and ``g`` select Gauquelin.
        Prefer uppercase codes except for Sunshine/alt. (``i``). Use
        ``N`` for equal houses starting at 0° Aries. In
        sidereal projections, ``n`` can give different cusps (SWE-028).
    :Param int flags: Libswe flags, default 0. ``SEFLG_SIDEREAL`` selects
        sidereal houses, ``SEFLG_NONUT`` uses the mean equator and equinox
        of date, and ``SEFLG_RADIANS`` requests radians. When no sidereal
        mode has been configured, libswe initializes Fagan/Bradley.
    :Return: ``(return_code, cusps, ascmc, cusp_speeds, ascmc_speeds,
        message)``. Cusps contains 12 longitudes, starting with house 1, or
        36 clockwise Gauquelin sectors. Cusp_speed contains the
        corresponding daily motions. For both cusp arrays, Pythonic index 0
        corresponds to CAPI index 1; CAPI retains libswe's unused index 0.
        Ascmc is a :class:`swisseph.types.HouseAngles`. Ascmc_speeds is a
        :class:`swisseph.types.HouseAngleSpeeds` with eight daily motions.
        Angles and speeds are in degrees and degrees per day
        unless radians are requested, when cusps and the first eight ascmc
        values and their speeds use radians and radians per day. Sunshine
        declination at index 9 remains degrees. Libswe returns zero on
        success and a negative status on failure; polar failures can return
        Porphyry cusps and speeds. A Gauquelin result still has 36 entries
        per cusp array, with 12 Porphyry values followed by 24 zeros.
        Message contains libswe's warning or error text, or an empty
        string.
    :Rtype: swisseph.types.HousesWithSpeedsResult
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If a numeric argument is non-finite, latitude is
        outside [-90, 90], or the house method is unrecognized.
    :Raises OverflowError: If a numeric argument exceeds its C type range.
    """
    house_name(hsys)
    tjd_ut, geolat, geolon = [
        _finite_float(value, "time and geographic coordinates", plural=True)
        for value in (tjd_ut, geolat, geolon)
    ]
    _check_latitude(geolat, "geolat")
    code, cusps, ascmc, cusp_speed, ascmc_speed, message = _capi.swe_houses_ex2(
        tjd_ut, flags, geolat, geolon, ord(hsys)
    )
    return types.HousesWithSpeedsResult(
        code, cusps[1:], types.HouseAngles(*ascmc), cusp_speed[1:],
        types.HouseAngleSpeeds(*ascmc_speed[:8]), message,
    )
