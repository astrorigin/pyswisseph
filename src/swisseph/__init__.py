# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Python interface to the Swiss Ephemeris.

This package provides a Python-oriented interface built on
:mod:`swisseph.capi`. Constants defined by the Swiss Ephemeris C API are
available from :mod:`swisseph.constants`. When a result tuple includes a
native status or return flags, that value comes first. Native diagnostic
messages come last.

Use :mod:`swisseph.capi` when direct access to the underlying C API is
required.

Project links
-------------

* `Pyswisseph on PyPI <https://pypi.org/project/pyswisseph/>`_
* `Swiss Ephemeris documentation <https://www.astro.com/swisseph/>`_
"""

import math as _math
import operator as _operator
import os as _os
import re as _re

from . import capi as _capi
from . import constants as constants


__version__ = 20261129

__all__ = (
    "SwissEphemerisError",
    "azalt",
    "azalt_rev",
    "calc",
    "calc_pctr",
    "calc_ut",
    "close",
    "constants",
    "cotrans",
    "cotrans_sp",
    "cs2degstr",
    "cs2lonlatstr",
    "cs2timestr",
    "csnorm",
    "csroundsec",
    "d2l",
    "date_conversion",
    "day_of_week",
    "deg_midp",
    "degnorm",
    "deltat",
    "deltat_ex",
    "difcs2n",
    "difcsn",
    "difdeg2n",
    "difdegn",
    "difrad2n",
    "fixstar",
    "fixstar2",
    "fixstar2_mag",
    "fixstar2_ut",
    "fixstar_mag",
    "fixstar_ut",
    "gauquelin_sector",
    "get_astro_models",
    "get_ayanamsa",
    "get_ayanamsa_ex",
    "get_ayanamsa_ex_ut",
    "get_ayanamsa_name",
    "get_ayanamsa_ut",
    "get_current_file_data",
    "get_denum",
    "get_library_path",
    "get_orbital_elements",
    "get_planet_name",
    "get_tid_acc",
    "heliacal_angle",
    "heliacal_pheno_ut",
    "heliacal_ut",
    "helio_cross",
    "helio_cross_ut",
    "house_name",
    "house_pos",
    "houses",
    "houses_armc",
    "houses_armc_ex2",
    "houses_ex",
    "houses_ex2",
    "jdet_to_utc",
    "jdut1_to_utc",
    "julday",
    "lat_to_lmt",
    "lmt_to_lat",
    "lun_eclipse_how",
    "lun_eclipse_when",
    "lun_eclipse_when_loc",
    "lun_occult_when_glob",
    "lun_occult_when_loc",
    "lun_occult_where",
    "mooncross",
    "mooncross_node",
    "mooncross_node_ut",
    "mooncross_ut",
    "nod_aps",
    "nod_aps_ut",
    "orbit_max_min_true_distance",
    "pheno",
    "pheno_ut",
    "rad_midp",
    "radnorm",
    "refrac",
    "refrac_extended",
    "revjul",
    "rise_trans",
    "rise_trans_true_hor",
    "set_astro_models",
    "set_delta_t_userdef",
    "set_ephe_path",
    "set_interpolate_nut",
    "set_jpl_file",
    "set_lapse_rate",
    "set_sid_mode",
    "set_tid_acc",
    "set_topo",
    "sidtime",
    "sidtime0",
    "sol_eclipse_how",
    "sol_eclipse_when_glob",
    "sol_eclipse_when_loc",
    "sol_eclipse_where",
    "solcross",
    "solcross_ut",
    "split_deg",
    "time_equ",
    "topo_arcus_visionis",
    "utc_time_zone",
    "utc_to_jd",
    "version",
    "vis_limit_mag",
)


class SwissEphemerisError(RuntimeError):
    """Fatal error reported by a Swiss Ephemeris calculation.

    The primary output is available in :attr:`xx`. Functions document
    any additional output attributes. The exception text includes the
    public function name, and :attr:`serr` preserves the original libswe
    message. Longitude and node crossings use a synthetic status of -1
    when libswe signals a failure by returning a date earlier than the
    search start.

    :Param str function: Name of the public Python function that failed.
    :Param int return_code: Negative status from libswe or the wrapper.
    :Param tuple xx: Output values produced by libswe before the failure
        was reported.
    :Param str serr: Original libswe error message.
    """

    def __init__(self, function: str, return_code: int, xx: tuple, serr: str):
        """Initialize a Swiss Ephemeris error.

        :Args: str function, int return_code, tuple xx, str serr

        :Param str function: Name of the public Python function that failed.
        :Param int return_code: Negative status from libswe or the wrapper.
        :Param tuple xx: Output values produced by libswe.
        :Param str serr: Original libswe error message.
        """
        self.function = function
        self.return_code = return_code
        self.xx = xx
        self.serr = serr
        super().__init__("swisseph.%s: %s" % (function, serr))

    def __reduce__(self):
        return type(self), (self.function, self.return_code, self.xx, self.serr), self.__dict__


def _finite_horizon_input(value, name):
    if isinstance(value, (str, bytes, bytearray)):
        raise TypeError(f"{name} must be a real number")
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise TypeError(f"{name} must be a real number") from None
    except OverflowError:
        raise ValueError(f"{name} must be finite") from None
    if not _math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


def _validate_astro_models(models: str, *, allow_listing: bool = False) -> None:
    if not isinstance(models, str):
        raise TypeError("models must be a string")
    if len(models.encode("ascii")) > 255:
        raise ValueError("models must contain at most 255 ASCII bytes")
    if models == "":
        return

    selection = models.removesuffix("+") if allow_listing else models
    if len(selection) <= 20 and _re.fullmatch(
        r"SE[0-9]\.(?:[0-9]{1,2}|[0-9]{2}\.[0-9]{2}(?:b[0-9]+)?)",
        selection,
    ):
        return
    if _re.fullmatch(r"[0-9]+(?:,[0-9]+){0,7}", selection):
        return
    raise ValueError(
        "models must be empty, a Swiss Ephemeris version such as SE2.06, "
        "or one to eight comma-separated model numbers"
    )


def azalt(
    tjd_ut: float,
    calc_flag: int,
    geopos,
    xin,
    *,
    atpress: float = 0.0,
    attemp: float = 15.0,
) -> tuple:
    """Compute horizontal coordinates from ecliptic or equatorial coordinates.

    :Args: float tjd_ut, int calc_flag, seq geopos, seq xin, float
        atpress=0.0, float attemp=15.0

    :Param float tjd_ut: Finite Julian day in Universal Time. The date and
        time are used to determine the local sidereal time at the observer's
        longitude.
    :Param int calc_flag: Input coordinate system, either
        :data:`swisseph.constants.SE_ECL2HOR` for ecliptic coordinates or
        :data:`swisseph.constants.SE_EQU2HOR` for equatorial coordinates.
    :Param geopos: Sequence of exactly three numbers describing the
        observer's geographic position:

        * ``geopos[0]`` is geographic longitude in degrees, positive east
          and negative west;
        * ``geopos[1]`` is geographic (geodetic) latitude in degrees,
          positive north and negative south, in the range -90 to +90;
        * ``geopos[2]`` is altitude in meters relative to sea level.

        Longitude is used to determine local sidereal time, latitude to
        transform the coordinates to the local horizon, and altitude to
        estimate atmospheric pressure when *atpress* is zero.
    :Type geopos: sequence of float
    :Param xin: Sequence containing the input coordinates. Its meaning
        depends on *calc_flag*:

        For ``SE_ECL2HOR``:

        * ``xin[0]`` is ecliptic longitude in degrees;
        * ``xin[1]`` is ecliptic latitude in degrees, in the range -90 to
          +90;
        * optional ``xin[2]`` is distance and is ignored by libswe.

        For ``SE_EQU2HOR``:

        * ``xin[0]`` is right ascension in degrees;
        * ``xin[1]`` is declination in degrees, in the range -90 to +90;
        * optional ``xin[2]`` is distance and is ignored by libswe.
    :Type xin: sequence of float
    :Param float atpress: Atmospheric pressure in mbar (hPa). The default
        zero makes libswe estimate pressure from ``geopos[2]``. Pressure
        affects only the apparent altitude. This parameter is keyword-only.
    :Param float attemp: Atmospheric temperature in degrees Celsius. The
        default is 15 degrees Celsius. Temperature affects only the apparent
        altitude. This parameter is keyword-only.
    :Return: A tuple containing:

        * item 0: azimuth in degrees, measured from south towards west;
        * item 1: true altitude above the horizon in degrees;
        * item 2: apparent altitude above the horizon in degrees, corrected
          for atmospheric refraction.

    :Rtype: tuple[float, float, float]
    :Raises TypeError: If *geopos* or *xin* is not a sequence, or a value
        required for validation is not numeric.
    :Raises ValueError: If a numeric input is non-finite or exceeds the
        C double range, or if *calc_flag*, a sequence length, a latitude, a
        declination, or *atpress* is invalid.
    """
    calc_flag = _operator.index(calc_flag)
    if calc_flag not in (
        constants.SE_ECL2HOR,
        constants.SE_EQU2HOR,
    ):
        raise ValueError(
            "calc_flag must be constants.SE_ECL2HOR or constants.SE_EQU2HOR"
        )

    try:
        geopos = tuple(geopos)
    except TypeError:
        raise TypeError("geopos must be a sequence") from None
    if len(geopos) != 3:
        raise ValueError("geopos must contain exactly 3 items")
    geopos = tuple(_finite_horizon_input(value, f"geopos[{index}]")
                   for index, value in enumerate(geopos))
    if not -90 <= geopos[1] <= 90:
        raise ValueError("geopos[1] must be between -90 and 90 degrees")

    try:
        xin = tuple(xin)
    except TypeError:
        raise TypeError("xin must be a sequence") from None
    if len(xin) not in (2, 3):
        raise ValueError("xin must contain 2 or 3 items")
    xin = tuple(_finite_horizon_input(value, f"xin[{index}]")
                for index, value in enumerate(xin))
    if not -90 <= xin[1] <= 90:
        raise ValueError("xin[1] must be between -90 and 90 degrees")
    if len(xin) == 2:
        xin += (0.0,)

    tjd_ut = _finite_horizon_input(tjd_ut, "tjd_ut")
    atpress = _finite_horizon_input(atpress, "atpress")
    attemp = _finite_horizon_input(attemp, "attemp")
    if atpress < 0:
        raise ValueError("atpress must be greater than or equal to zero")

    return _capi.swe_azalt(
        tjd_ut,
        calc_flag,
        geopos,
        atpress,
        attemp,
        xin,
    )


def azalt_rev(
    tjd_ut: float,
    calc_flag: int,
    geopos,
    azimuth: float,
    true_altitude: float,
) -> tuple:
    """Compute ecliptic or equatorial coordinates from horizontal coordinates.

    :Args: float tjd_ut, int calc_flag, seq geopos, float azimuth, float
        true_altitude

    :Param float tjd_ut: Finite Julian day in Universal Time. The date and
        time are used to determine the local sidereal time at the observer's
        longitude and, for an ecliptic result, the true obliquity of the
        ecliptic.
    :Param int calc_flag: Output coordinate system, either
        :data:`swisseph.constants.SE_HOR2ECL` for ecliptic coordinates or
        :data:`swisseph.constants.SE_HOR2EQU` for equatorial coordinates.
    :Param geopos: Sequence of exactly three numbers describing the
        observer's geographic position:

        * ``geopos[0]`` is geographic longitude in degrees. Eastern
          longitudes are positive and western longitudes are negative. The
          longitude is used with *tjd_ut* to determine local sidereal time.
        * ``geopos[1]`` is geographic (geodetic) latitude in degrees.
          Northern latitudes are positive and southern latitudes are
          negative. It must be in the range -90 to +90 degrees.
        * ``geopos[2]`` is altitude in meters relative to sea level. It is
          retained for consistency with the geographic position accepted by
          other Swiss Ephemeris functions, but ``azalt_rev`` does not use
          it.

    :Type geopos: sequence of float
    :Param float azimuth: Azimuth in degrees, measured from the south point
        towards the west. Because azimuth is periodic, values outside the
        range 0 to 360 degrees are accepted and normalized by libswe.
    :Param float true_altitude: True geometric altitude above the horizon in
        degrees, in the range -90 to +90. This must not be an apparent
        altitude corrected for atmospheric refraction.
    :Return: A tuple containing:

        * item 0: ecliptic longitude for ``SE_HOR2ECL``, or right ascension
          for ``SE_HOR2EQU``, in degrees;
        * item 1: ecliptic latitude for ``SE_HOR2ECL``, or declination for
          ``SE_HOR2EQU``, in degrees.

    :Rtype: tuple[float, float]
    :Raises TypeError: If *geopos* is not a sequence, or a value required
        for validation is not numeric.
    :Raises ValueError: If a numeric input is non-finite or exceeds the C
        double range, or if *calc_flag*, the length or latitude of *geopos*,
        or *true_altitude* is invalid.

    This function is not the exact inverse of :func:`swisseph.azalt` when an
    apparent altitude is used. Convert an apparent altitude to a true
    altitude before calling this function.
    """
    calc_flag = _operator.index(calc_flag)
    if calc_flag not in (
        constants.SE_HOR2ECL,
        constants.SE_HOR2EQU,
    ):
        raise ValueError(
            "calc_flag must be constants.SE_HOR2ECL or constants.SE_HOR2EQU"
        )

    try:
        geopos = tuple(geopos)
    except TypeError:
        raise TypeError("geopos must be a sequence") from None
    if len(geopos) != 3:
        raise ValueError("geopos must contain exactly 3 items")
    geopos = tuple(_finite_horizon_input(value, f"geopos[{index}]")
                   for index, value in enumerate(geopos))
    if not -90 <= geopos[1] <= 90:
        raise ValueError("geopos[1] must be between -90 and 90 degrees")

    tjd_ut = _finite_horizon_input(tjd_ut, "tjd_ut")
    azimuth = _finite_horizon_input(azimuth, "azimuth")
    true_altitude = _finite_horizon_input(true_altitude, "true_altitude")
    if not -90 <= true_altitude <= 90:
        raise ValueError("true_altitude must be between -90 and 90 degrees")

    return _capi.swe_azalt_rev(
        tjd_ut,
        calc_flag,
        geopos,
        (azimuth, true_altitude),
    )


def calc(
    tjd_et: float,
    body: int,
    flags: int = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> tuple:
    """Compute the position and speed of a celestial body.

    :Args: float tjd_et, int body, int flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param float tjd_et: Julian day in Terrestrial Time (TT), historically
        called Ephemeris Time (ET). This is not a Julian day in Universal
        Time. Use ``swisseph.calc_ut`` when that function becomes available,
        or add Delta T before calling ``calc``.
    :Param int body: Swiss Ephemeris body number. Constants in
        :mod:`swisseph.constants` identify planets, the Moon, lunar nodes,
        apsides, and other predefined bodies. Numbered asteroids use
        ``SE_AST_OFFSET + minor_planet_number``. ``SE_ECL_NUT`` requests
        obliquity and nutation rather than a body position.
    :Param int flags: Bit mask composed from ``SEFLG_*`` constants. It
        selects the ephemeris, reference center, coordinate system, equinox,
        apparent or true position, angular unit, and whether speed is
        calculated. The default explicitly requests the Swiss Ephemeris and
        high-precision speed. The mask is passed to libswe without
        Python-side validation; consult the returned flags to determine what
        was actually applied.
    :Return: A tuple ``(return_flags, coordinates, message)`` containing:

        * ``coordinates``: six floats. For polar ecliptic coordinates these
          are longitude, latitude, distance, speed in longitude, speed in
          latitude, and speed in distance. Angular positions are in degrees
          and angular speeds in degrees per day unless ``SEFLG_RADIANS`` is
          active. Distances are in astronomical units and radial speeds in
          astronomical units per day. Without a speed flag, the final three
          values are zero.
        * ``return_flags``: the non-negative flag mask returned by libswe.
          It describes the calculation actually performed and can differ
          from *flags*, for example after an ephemeris fallback or
          correction of incompatible options.
        * ``message``: the exact warning returned by libswe, or an empty
          string. A warning does not cause an exception because the
          calculation succeeded.

        With ``SEFLG_EQUATORIAL``, the first two coordinates are right
        ascension and declination and the corresponding angular speeds
        replace the ecliptic speeds. With ``SEFLG_XYZ``, the six values are
        ``x, y, z, dx, dy, dz`` in astronomical units and astronomical units
        per day.

        For ``body == SE_ECL_NUT``, the values are true obliquity, mean
        obliquity, nutation in longitude, nutation in obliquity, zero, and
        zero. These angular values also follow ``SEFLG_RADIANS``.

    :Rtype: tuple[int, tuple[float, float, float, float, float, float], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, all six output values, and the exact
        error message.
    """
    return_code, xx, serr = _capi.swe_calc(tjd_et, body, flags)
    if return_code < 0:
        raise SwissEphemerisError("calc", return_code, xx, serr)
    return return_code, xx, serr


def calc_pctr(
    tjd_et: float,
    body: int,
    center: int,
    flags: int = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> tuple:
    """Compute the position and speed of a body relative to another body.

    :Args: float tjd_et, int body, int center, int
        flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param float tjd_et: Julian day in Terrestrial Time (TT), historically
        called Ephemeris Time (ET). This is not a Julian day in Universal
        Time. Unlike :func:`swisseph.calc_ut`, libswe provides no
        ``swe_calc_pctr_ut`` variant that converts UT to TT internally.
    :Param int body: Swiss Ephemeris body number of the target object whose
        position is requested. Constants in :mod:`swisseph.constants`
        identify planets, the Moon, planetary moons, lunar factors, and
        other predefined bodies. Numbered asteroids use ``SE_AST_OFFSET +
        minor_planet_number``.
    :Param int center: Swiss Ephemeris body number of the object from which
        *body* is observed. It may be a planet, planetary moon, asteroid, or
        another object supported by libswe, but it must differ from *body*.
    :Param int flags: Bit mask composed from ``SEFLG_*`` constants. It
        selects the ephemeris, coordinate system, equinox, apparent or true
        position, angular unit, and whether speed is calculated. The default
        explicitly requests the Swiss Ephemeris and high-precision speed.
        Because *center* explicitly defines the origin, libswe removes
        ``SEFLG_HELCTR`` and ``SEFLG_BARYCTR``. The remaining mask is passed
        without Python-side validation; consult both the returned flags and
        message to determine what was actually applied.
    :Return: A tuple ``(return_flags, coordinates, message)`` containing:

        * ``coordinates``: six floats describing *body* relative to
          *center*. For polar ecliptic coordinates these are longitude,
          latitude, distance, speed in longitude, speed in latitude, and
          speed in distance. Angular positions are in degrees and angular
          speeds in degrees per day unless ``SEFLG_RADIANS`` is active.
          Distances are in astronomical units and radial speeds in
          astronomical units per day. Without ``SEFLG_SPEED``, the final
          three values are zero.
        * ``return_flags``: the non-negative flag mask returned by libswe.
          It can differ from *flags* when libswe removes incompatible
          options. For this function it can retain the requested ephemeris
          flag even after an internal fallback, so it must not be examined
          in isolation.
        * ``message``: the exact warning returned by libswe, or an empty
          string. A warning does not cause an exception because the
          calculation succeeded. In particular, inspect this value for an
          ephemeris fallback even when *return_flags* still contains the
          requested ephemeris flag.

        With ``SEFLG_EQUATORIAL``, the first two coordinates are right
        ascension and declination and the corresponding angular speeds
        replace the ecliptic speeds. With ``SEFLG_XYZ``, the six values are
        ``x, y, z, dx, dy, dz`` in astronomical units and astronomical units
        per day.

        The current libswe implementation cannot perform this calculation
        when ``SEFLG_MOSEPH`` is explicitly requested because it requires
        barycentric positions, which the Moshier ephemeris does not provide.

    :Rtype: tuple[int, tuple[float, float, float, float, float, float], str]
    :Raises SwissEphemerisError: If libswe returns a negative code,
        including when *body* and *center* are identical or the requested
        ephemeris cannot provide the required barycentric positions. The
        exception preserves the code, all six output values, and the exact
        error message.
    """
    return_code, xx, serr = _capi.swe_calc_pctr(
        tjd_et,
        body,
        center,
        flags,
    )
    if return_code < 0:
        raise SwissEphemerisError("calc_pctr", return_code, xx, serr)
    return return_code, xx, serr


def calc_ut(
    tjd_ut: float,
    body: int,
    flags: int = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> tuple:
    """Compute the position and speed of a celestial body from Universal Time.

    :Args: float tjd_ut, int body, int flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param float tjd_ut: Julian day in Universal Time (UT). Libswe computes
        Delta T internally and evaluates the ephemeris in Terrestrial Time.
        Use :func:`swisseph.calc` instead when the input is already
        expressed in Terrestrial Time (TT), historically called Ephemeris
        Time (ET).
    :Param int body: Swiss Ephemeris body number. Constants in
        :mod:`swisseph.constants` identify planets, the Moon, lunar nodes,
        apsides, and other predefined bodies. Numbered asteroids use
        ``SE_AST_OFFSET + minor_planet_number``. ``SE_ECL_NUT`` requests
        obliquity and nutation rather than a body position.
    :Param int flags: Bit mask composed from ``SEFLG_*`` constants. It
        selects the ephemeris, reference center, coordinate system, equinox,
        apparent or true position, angular unit, and whether speed is
        calculated. The default explicitly requests the Swiss Ephemeris and
        high-precision speed. The mask is passed to libswe without
        Python-side validation; consult the returned flags to determine what
        was actually applied.
    :Return: A tuple ``(return_flags, coordinates, message)`` containing:

        * ``coordinates``: six floats. For polar ecliptic coordinates these
          are longitude, latitude, distance, speed in longitude, speed in
          latitude, and speed in distance. Angular positions are in degrees
          and angular speeds in degrees per day unless ``SEFLG_RADIANS`` is
          active. Distances are in astronomical units and radial speeds in
          astronomical units per day. Without a speed flag, the final three
          values are zero.
        * ``return_flags``: the non-negative flag mask returned by libswe.
          It describes the calculation actually performed and can differ
          from *flags*, for example after an ephemeris fallback or
          correction of incompatible options.
        * ``message``: the exact warning returned by libswe, or an empty
          string. A warning does not cause an exception because the
          calculation succeeded.

        With ``SEFLG_EQUATORIAL``, the first two coordinates are right
        ascension and declination and the corresponding angular speeds
        replace the ecliptic speeds. With ``SEFLG_XYZ``, the six values are
        ``x, y, z, dx, dy, dz`` in astronomical units and astronomical units
        per day.

        For ``body == SE_ECL_NUT``, the values are true obliquity, mean
        obliquity, nutation in longitude, nutation in obliquity, zero, and
        zero. These angular values also follow ``SEFLG_RADIANS``.

    :Rtype: tuple[int, tuple[float, float, float, float, float, float], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, all six output values, and the exact
        error message.
    """
    return_code, xx, serr = _capi.swe_calc_ut(tjd_ut, body, flags)
    if return_code < 0:
        raise SwissEphemerisError("calc_ut", return_code, xx, serr)
    return return_code, xx, serr


def close() -> None:
    """Release resources and reset internal Swiss Ephemeris state.

    :Args: None

    :Return: ``None``.
    :Rtype: None

    This function closes open Swiss Ephemeris, JPL, and fixed-star files;
    frees cached planetary, fixed-star, and Earth orientation data; and
    clears cached positions, obliquity, nutation, topocentric, and sidereal
    state. It also restores automatic tidal acceleration.

    The official libswe documentation instructs callers to configure the
    ephemeris path again and, when required, the JPL file before resuming
    Swiss Ephemeris calculations after this call. Calling :func:`close` more
    than once is safe with the current libswe implementation.
    """
    return _capi.swe_close()


def cotrans(coordinates, obliquity: float) -> tuple:
    """Transform polar coordinates between equatorial and ecliptic systems.

    :Args: sequence coordinates, float obliquity

    :Param coordinates: Sequence of exactly three numeric values:

        * ``coordinates[0]`` is right ascension for an equatorial input, or
          ecliptic longitude for an ecliptic input, in degrees. Right
          ascension is expressed in degrees, not hours.
        * ``coordinates[1]`` is declination for an equatorial input, or
          ecliptic latitude for an ecliptic input, in degrees.
        * ``coordinates[2]`` is distance. Libswe does not use it in the
          angular transformation and returns it unchanged. It may be set to
          ``1.0`` when no physical distance is required.

    :Type coordinates: sequence of float
    :Param float obliquity: Obliquity of the ecliptic in degrees. A positive
        value transforms equatorial coordinates to ecliptic coordinates. A
        negative value transforms ecliptic coordinates to equatorial
        coordinates. The value is passed to libswe without angular
        normalization or range validation.
    :Return: A three-item tuple containing transformed longitude and
        latitude in degrees, followed by the original distance unchanged.
        For an equatorial-to-ecliptic transformation the first two items are
        ecliptic longitude and latitude. For an ecliptic-to-equatorial
        transformation they are right ascension and declination; right
        ascension is returned in degrees, not hours.
    :Rtype: tuple[float, float, float]
    :Raises TypeError: If *coordinates* is not iterable, or a coordinate or
        *obliquity* cannot be converted to a C double.
    :Raises ValueError: If *coordinates* does not contain exactly three
        items.
    """
    try:
        coordinates = tuple(coordinates)
    except TypeError:
        raise TypeError("coordinates must be a sequence") from None
    if len(coordinates) != 3:
        raise ValueError("coordinates must contain exactly 3 items")

    return _capi.swe_cotrans(coordinates, obliquity)


def cotrans_sp(coordinates, obliquity: float) -> tuple:
    """Transform polar position and speed between coordinate systems.

    :Args: sequence coordinates, float obliquity

    :Param coordinates: Sequence of exactly six numeric values:

        * ``coordinates[0]`` is right ascension for an equatorial input, or
          ecliptic longitude for an ecliptic input, in degrees. Right
          ascension is expressed in degrees, not hours.
        * ``coordinates[1]`` is declination for an equatorial input, or
          ecliptic latitude for an ecliptic input, in degrees.
        * ``coordinates[2]`` is distance. Libswe returns it unchanged.
        * ``coordinates[3]`` is speed in right ascension or ecliptic
          longitude, in degrees per the time unit used by the caller.
        * ``coordinates[4]`` is speed in declination or ecliptic latitude,
          in degrees per the same time unit.
        * ``coordinates[5]`` is radial speed. Libswe returns it unchanged.

    :Type coordinates: sequence of float
    :Param float obliquity: Obliquity of the ecliptic in degrees. A positive
        value transforms equatorial position and speed to ecliptic values. A
        negative value performs the inverse transformation. The value is
        passed to libswe without angular normalization or range validation.
    :Return: A six-item tuple containing transformed longitude, latitude,
        distance, longitudinal speed, latitudinal speed, and radial speed.
        Angular values are in degrees and degrees per the caller's time
        unit. Distance and radial speed are returned unchanged. For an
        ecliptic-to-equatorial transformation, longitude and latitude mean
        right ascension and declination, and right ascension is in degrees.
    :Rtype: tuple[float, float, float, float, float, float]
    :Raises TypeError: If *coordinates* is not iterable, or a coordinate or
        *obliquity* cannot be converted to a C double.
    :Raises ValueError: If *coordinates* does not contain exactly six items.
    """
    try:
        coordinates = tuple(coordinates)
    except TypeError:
        raise TypeError("coordinates must be a sequence") from None
    if len(coordinates) != 6:
        raise ValueError("coordinates must contain exactly 6 items")

    return _capi.swe_cotrans_sp(coordinates, obliquity)


def cs2degstr(centiseconds: int) -> str:
    """Format centiseconds of arc as degrees, minutes, and seconds.

    :Args: int centiseconds

    :Param int centiseconds: Non-negative angle in centiseconds of arc, in
        the range 0 through 2147483647. Libswe truncates the value towards
        zero to a whole number of arcseconds and reduces it to a position
        within a 30-degree cycle.
    :Return: A string formatted as two character positions for degrees, the
        degree sign, two digits for minutes, an apostrophe, and two digits
        for seconds. A single-digit degree value has a leading space, for
        example ``" 4°47'17"``. The string has no trailing arcsecond symbol.
    :Rtype: str
    :Raises TypeError: If *centiseconds* is not an integer or does not
        provide Python's integer index protocol.
    :Raises ValueError: If *centiseconds* is negative or greater than the
        largest signed 32-bit integer accepted by libswe.
    """
    try:
        centiseconds = _operator.index(centiseconds)
    except TypeError:
        raise TypeError("centiseconds must be an integer") from None
    if not 0 <= centiseconds <= 2**31 - 1:
        raise ValueError("centiseconds must be between 0 and 2147483647")

    return _capi.swe_cs2degstr(centiseconds)


def cs2lonlatstr(
    centiseconds: int,
    positive_marker: str = "+",
    negative_marker: str = "-",
) -> str:
    """Format longitude or latitude centiseconds with a directional marker.

    :Args: int centiseconds, str positive_marker="+", str
        negative_marker="-"

    :Param int centiseconds: Signed longitude or latitude in centiseconds of
        arc, in the range -2147483647 through 2147483647. Libswe formats the
        absolute magnitude, rounded to the nearest whole arcsecond, and uses
        the sign only to select a marker. Degrees are reduced to the range 0
        through 999. The value -2147483648 is excluded because its absolute
        magnitude is not representable by libswe's signed 32-bit type.
    :Param str positive_marker: One character placed between degrees and
        minutes when *centiseconds* is positive or zero. The default is
        ``"+"``. Values such as ``"E"`` or ``"N"`` may be used for longitude
        or latitude. The character must be encodable as one Latin-1 byte.
    :Param str negative_marker: One character placed between degrees and
        minutes when *centiseconds* is negative. The default is ``"-"``.
        Values such as ``"W"`` or ``"S"`` may be used for longitude or
        latitude. The character must be encodable as one Latin-1 byte.
    :Return: The absolute angle as ``degrees<marker>minutes'seconds``.
        Leading spaces before degrees are removed. When the rounded seconds
        equal zero, the apostrophe and seconds are omitted.
    :Rtype: str
    :Raises TypeError: If *centiseconds* is not an integer or does not
        provide Python's integer index protocol, or if a marker is not a
        string.
    :Raises ValueError: If *centiseconds* is outside the supported range, or
        if a marker is not exactly one Latin-1 character.
    """
    try:
        centiseconds = _operator.index(centiseconds)
    except TypeError:
        raise TypeError("centiseconds must be an integer") from None
    if not -(2**31) + 1 <= centiseconds <= 2**31 - 1:
        raise ValueError(
            "centiseconds must be between -2147483647 and 2147483647"
        )

    if not isinstance(positive_marker, str):
        raise TypeError("positive_marker must be a string")
    if len(positive_marker) != 1:
        raise ValueError("positive_marker must contain exactly one character")
    try:
        positive_marker_bytes = positive_marker.encode("latin-1")
    except UnicodeEncodeError:
        raise ValueError("positive_marker must be a Latin-1 character") from None

    if not isinstance(negative_marker, str):
        raise TypeError("negative_marker must be a string")
    if len(negative_marker) != 1:
        raise ValueError("negative_marker must contain exactly one character")
    try:
        negative_marker_bytes = negative_marker.encode("latin-1")
    except UnicodeEncodeError:
        raise ValueError("negative_marker must be a Latin-1 character") from None

    return _capi.swe_cs2lonlatstr(
        centiseconds,
        positive_marker_bytes,
        negative_marker_bytes,
    )


def cs2timestr(
    centiseconds: int,
    separator: str = ":",
    suppress_zero: bool = False,
) -> str:
    """Format time centiseconds as hours, minutes, and seconds.

    :Args: int centiseconds, str separator=":", bool suppress_zero=False

    :Param int centiseconds: Non-negative time in centiseconds, in the range
        0 through 2147483597. Libswe rounds the value to the nearest whole
        second and reduces it to a position within a 24-hour cycle. The
        upper bound leaves room for the 50 centiseconds added internally by
        libswe before rounding, avoiding signed 32-bit overflow.
    :Param str separator: One character placed between hours and minutes
        and, unless zero seconds are suppressed, between minutes and
        seconds. The default is ``":"``. The character must be encodable as
        one Latin-1 byte.
    :Param bool suppress_zero: If ``True``, omit the second separator and
        the seconds when the rounded seconds value is zero. Hours and
        minutes are never suppressed. The default is ``False``.
    :Return: The rounded time as
        ``hours<separator>minutes<separator>seconds``. Hours, minutes, and
        included seconds each occupy two digits. When *suppress_zero* is
        true and the rounded seconds are zero, only hours and minutes are
        returned.
    :Rtype: str
    :Raises TypeError: If *centiseconds* is not an integer or does not
        provide Python's integer index protocol, if *separator* is not a
        string, or if *suppress_zero* is not a bool.
    :Raises ValueError: If *centiseconds* is outside the supported range, or
        if *separator* is not exactly one Latin-1 character.
    """
    try:
        centiseconds = _operator.index(centiseconds)
    except TypeError:
        raise TypeError("centiseconds must be an integer") from None
    if not 0 <= centiseconds <= 2**31 - 51:
        raise ValueError("centiseconds must be between 0 and 2147483597")

    if not isinstance(separator, str):
        raise TypeError("separator must be a string")
    if len(separator) != 1:
        raise ValueError("separator must contain exactly one character")
    try:
        separator_value = separator.encode("latin-1")[0]
    except UnicodeEncodeError:
        raise ValueError("separator must be a Latin-1 character") from None

    if not isinstance(suppress_zero, bool):
        raise TypeError("suppress_zero must be a bool")

    return _capi.swe_cs2timestr(
        centiseconds,
        separator_value,
        suppress_zero,
    )


def csnorm(centiseconds: int) -> int:
    """Normalize angular centiseconds to one 360-degree cycle.

    :Args: int centiseconds

    :Param int centiseconds: Signed angle in centiseconds of arc, in the
        range -2147483648 through 2147483647. One centisecond of arc is
        1/100 of an arcsecond, and one degree is 360000 centiseconds.
        Positive and negative values are accepted.
    :Return: The equivalent angle in the half-open interval from 0 degrees
        inclusive to 360 degrees exclusive, represented as an integer from 0
        through 129599999 centiseconds of arc. Multiples of 360 degrees
        return zero.
    :Rtype: int
    :Raises TypeError: If *centiseconds* is not an integer or does not
        provide Python's integer index protocol.
    :Raises ValueError: If *centiseconds* is outside the signed 32-bit range
        accepted by libswe.
    """
    try:
        centiseconds = _operator.index(centiseconds)
    except TypeError:
        raise TypeError("centiseconds must be an integer") from None
    if not -(2**31) <= centiseconds <= 2**31 - 1:
        raise ValueError(
            "centiseconds must be between -2147483648 and 2147483647"
        )

    return _capi.swe_csnorm(centiseconds)


def csroundsec(centiseconds: int) -> int:
    """Round angular centiseconds to a whole arcsecond.

    :Args: int centiseconds

    :Param int centiseconds: Non-negative angle in centiseconds of arc, in
        the range 0 through 2147483549. One centisecond of arc is 1/100 of
        an arcsecond. The upper bound ensures that both libswe's addition of
        50 centiseconds and its rounded result remain representable as
        signed 32-bit integers.
    :Return: The angle rounded to a multiple of 100 centiseconds,
        representing a whole arcsecond. A fractional arcsecond below 0.50 is
        rounded down, and a fraction of 0.50 or greater is normally rounded
        up. If rounding up would reach an exact multiple of 30 degrees,
        libswe instead rounds down to the preceding whole arcsecond so that
        the result remains in the preceding zodiacal sign.
    :Rtype: int
    :Raises TypeError: If *centiseconds* is not an integer or does not
        provide Python's integer index protocol.
    :Raises ValueError: If *centiseconds* is negative or exceeds the largest
        value that libswe can round without signed 32-bit overflow.
    """
    try:
        centiseconds = _operator.index(centiseconds)
    except TypeError:
        raise TypeError("centiseconds must be an integer") from None
    if not 0 <= centiseconds <= 2147483549:
        raise ValueError("centiseconds must be between 0 and 2147483549")

    return _capi.swe_csroundsec(centiseconds)


def d2l(value: float) -> int:
    """Round a real value to a signed 32-bit integer.

    :Args: float value

    :Param float value: Finite real value strictly between -2147483647.5 and
        2147483647.5. Values may be supplied as Python integers, floats, or
        objects implementing numeric conversion to ``float``. Exact
        half-integers are rounded away from zero.
    :Return: The nearest integer, with an exact fractional magnitude of 0.5
        rounded away from zero. The result is representable as a signed
        32-bit integer.
    :Rtype: int
    :Raises TypeError: If *value* is textual or cannot be converted to a
        real C ``double``.
    :Raises ValueError: If *value* is NaN, infinite, or outside the range
        that libswe can convert safely to a signed 32-bit integer.
    """
    if isinstance(value, (str, bytes, bytearray)):
        raise TypeError("value must be a real number")
    try:
        value = float(value)
    except TypeError:
        raise TypeError("value must be a real number") from None
    except (OverflowError, ValueError):
        raise ValueError(
            "value must be finite and strictly between "
            "-2147483647.5 and 2147483647.5"
        ) from None

    if not _math.isfinite(value) or not -2147483647.5 < value < 2147483647.5:
        raise ValueError(
            "value must be finite and strictly between "
            "-2147483647.5 and 2147483647.5"
        )

    return _capi.swe_d2l(value)


def date_conversion(
    year: int,
    month: int,
    day: int,
    hour: float = 12.0,
    cal: int = constants.SE_GREG_CAL,
) -> tuple:
    """Convert a calendar date to a Julian day and check its validity.

    :Args: int year, int month, int day, float hour=12.0, int
        cal=SE_GREG_CAL

    :Param int year: Calendar year using astronomical year numbering. Year
        zero corresponds to 1 BCE, year -1 to 2 BCE, and so on.
    :Param int month: Calendar month. Values outside the legal range are not
        rejected before calling libswe because checking and normalizing the
        supplied date is the purpose of this function.
    :Param int day: Calendar day of month. Invalid day numbers are likewise
        passed to libswe so their normalized Julian day remains available.
    :Param float hour: Finite Universal Time as decimal hours, including any
        fractional hour. The default is noon, or ``12.0``.
    :Param int cal: Calendar system, either
        :data:`swisseph.constants.SE_GREG_CAL` for the Gregorian calendar or
        :data:`swisseph.constants.SE_JUL_CAL` for the Julian calendar. The
        default is ``SE_GREG_CAL``.
    :Return: A two-item tuple ``(is_valid, julian_day)``. ``is_valid`` is a
        bool indicating whether reverse conversion by libswe reproduced the
        supplied year, month, and day. ``julian_day`` is the corresponding
        Julian day number as a float and is returned even when the date is
        invalid, in which case it represents libswe's normalized date.
    :Rtype: tuple[bool, float]
    :Raises TypeError: If *hour* is not a real number, if *cal* is not an
        integer, or if a date component cannot be converted to a C ``int``.
    :Raises ValueError: If *hour* is not finite or *cal* is not one of the
        two supported calendar constants.
    :Raises OverflowError: If a date component does not fit in a C ``int``.
    """
    if isinstance(hour, (str, bytes, bytearray)):
        raise TypeError("hour must be a real number")
    try:
        hour = float(hour)
    except (TypeError, ValueError):
        raise TypeError("hour must be a real number") from None
    except OverflowError:
        raise ValueError("hour must be finite") from None
    if not _math.isfinite(hour):
        raise ValueError("hour must be finite")

    try:
        cal = _operator.index(cal)
    except TypeError:
        raise TypeError("cal must be an integer") from None
    if cal not in (constants.SE_JUL_CAL, constants.SE_GREG_CAL):
        raise ValueError(
            "cal must be constants.SE_JUL_CAL or constants.SE_GREG_CAL"
        )

    calendar_byte = b"g" if cal == constants.SE_GREG_CAL else b"j"
    return_code, julian_day = _capi.swe_date_conversion(
        year,
        month,
        day,
        hour,
        calendar_byte,
    )
    return return_code == 0, julian_day


def day_of_week(julian_day: float) -> int:
    """Return the weekday for a Julian day number.

    :Args: float julian_day

    :Param float julian_day: Finite Julian day number in the range
        -2145050364.5 inclusive through 2149916931.5 exclusive. Julian days
        begin at noon, while the civil weekday changes at midnight, which
        has a fractional Julian-day part of 0.5. The supported range ensures
        that libswe's floored intermediate value remains representable by a
        signed C ``int``.
    :Return: Weekday number as an integer compatible with
        ``datetime.date.weekday()``: 0 for Monday, 1 for Tuesday, 2 for
        Wednesday, 3 for Thursday, 4 for Friday, 5 for Saturday, or 6 for
        Sunday.
    :Rtype: int
    :Raises TypeError: If *julian_day* is textual or cannot be converted to
        a real C ``double``.
    :Raises ValueError: If *julian_day* is not finite or lies outside the
        range that libswe can process without undefined integer conversion.
    """
    if isinstance(julian_day, (str, bytes, bytearray)):
        raise TypeError("julian_day must be a real number")
    try:
        julian_day = float(julian_day)
    except (TypeError, ValueError):
        raise TypeError("julian_day must be a real number") from None
    except OverflowError:
        raise ValueError(
            "julian_day must be finite and between -2145050364.5 inclusive "
            "and 2149916931.5 exclusive"
        ) from None

    if (
        not _math.isfinite(julian_day)
        or not -2145050364.5 <= julian_day < 2149916931.5
    ):
        raise ValueError(
            "julian_day must be finite and between -2145050364.5 inclusive "
            "and 2149916931.5 exclusive"
        )

    return _capi.swe_day_of_week(julian_day)


def deg_midp(start: float, end: float) -> float:
    """Return the midpoint of the shortest directed arc between two angles.

    :Args: float start, float end

    :Param float start: Finite starting position in degrees. The angle need
        not already be normalized to one revolution.
    :Param float end: Finite ending position in degrees. Libswe selects the
        signed difference from *start* to *end* in the half-open interval
        [-180, 180) and places the midpoint halfway along that directed arc.
    :Return: Midpoint in degrees as a float normalized to the half-open
        interval [0, 360). At an exact separation of 180 degrees, libswe
        selects a difference of -180 degrees; consequently
        ``deg_midp(0, 180)`` returns 270 while ``deg_midp(180, 0)`` returns
        90. During normalization, a remainder whose absolute value is below
        1e-13 degrees is replaced with zero.
    :Rtype: float
    :Raises TypeError: If *start* or *end* is textual or cannot be converted
        to a real C ``double``.
    :Raises ValueError: If *start* or *end* is NaN or infinite.
    """
    values = []
    for name, value in (("start", start), ("end", end)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)

    start, end = values
    return _capi.swe_deg_midp(end, start)


def degnorm(angle: float) -> float:
    """Normalize an angle in degrees to one complete revolution.

    :Args: float angle

    :Param float angle: Finite angle in degrees. Positive and negative
        values and values spanning any number of revolutions are accepted.
    :Return: Equivalent angle as a float in the half-open interval [0, 360).
        Libswe replaces a remainder whose absolute value is strictly below
        1e-13 degrees with positive zero before correcting a negative
        result.
    :Rtype: float
    :Raises TypeError: If *angle* is textual or cannot be converted to a
        real C ``double``.
    :Raises ValueError: If *angle* is NaN or infinite.
    """
    if isinstance(angle, (str, bytes, bytearray)):
        raise TypeError("angle must be a real number")
    try:
        angle = float(angle)
    except (TypeError, ValueError):
        raise TypeError("angle must be a real number") from None
    except OverflowError:
        raise ValueError("angle must be finite") from None
    if not _math.isfinite(angle):
        raise ValueError("angle must be finite")

    return _capi.swe_degnorm(angle)


def deltat(julian_day_ut: float) -> float:
    """Calculate Delta T for a Julian day in Universal Time.

    :Args: float julian_day_ut

    :Param float julian_day_ut: Finite Julian day number in Universal Time
        (UT).
    :Return: Delta T, or Terrestrial Time minus Universal Time, expressed in
        days as a float. Multiply the result by 86400 to obtain seconds. The
        corresponding Terrestrial Time is ``julian_day_ut +
        deltat(julian_day_ut)``.
    :Rtype: float
    :Raises TypeError: If *julian_day_ut* is textual or cannot be converted
        to a real C ``double``.
    :Raises ValueError: If *julian_day_ut* is NaN or infinite.

    This is the older, state-dependent Delta T interface. Libswe guesses the
    ephemeris from its current state: SWIEPH is assumed unless a JPL file is
    open. The result also depends on the lunar tidal acceleration selected
    by earlier ephemeris or configuration calls. The current libswe default
    is the DE441 value :data:`swisseph.constants.SE_TIDAL_DEFAULT`.

    Consistent results require using the same ephemeris flags and a coherent
    set of ephemeris files throughout an application. For SWIEPH, configure
    a single ephemeris path before the first relevant libswe call, for
    example with the ``SE_EPHE_PATH`` environment variable. For JPL
    ephemerides, configure one JPL file consistently.

    Mixing older files based on ephemerides such as DE406 with current files
    based on DE441 can select different inherent lunar tidal accelerations
    and produce inconsistent Delta T and UT-based ephemeris results. Calling
    an older or fallback ephemeris can likewise change the automatically
    selected tidal acceleration. For explicit control of the ephemeris flag
    and access to libswe's warning or error message, prefer
    :func:`swisseph.deltat_ex` once that interface is available.
    """
    if isinstance(julian_day_ut, (str, bytes, bytearray)):
        raise TypeError("julian_day_ut must be a real number")
    try:
        julian_day_ut = float(julian_day_ut)
    except (TypeError, ValueError):
        raise TypeError("julian_day_ut must be a real number") from None
    except OverflowError:
        raise ValueError("julian_day_ut must be finite") from None
    if not _math.isfinite(julian_day_ut):
        raise ValueError("julian_day_ut must be finite")

    return _capi.swe_deltat(julian_day_ut)


def deltat_ex(julian_day_ut: float, ephemeris_flag: int) -> tuple:
    """Calculate Delta T for an explicitly selected ephemeris.

    :Args: float julian_day_ut, int ephemeris_flag

    :Param float julian_day_ut: Finite Julian day number in Universal Time
        (UT).
    :Param int ephemeris_flag: Exactly one ephemeris selector:
        :data:`swisseph.constants.SEFLG_SWIEPH` for Swiss Ephemeris files,
        :data:`swisseph.constants.SEFLG_JPLEPH` for a configured JPL file,
        or :data:`swisseph.constants.SEFLG_MOSEPH` for the analytical
        Moshier ephemeris. No default is provided because the purpose of this
        function is to make the ephemeris choice explicit.
    :Return: A two-item tuple ``(delta_t, message)``. ``delta_t`` is
        Terrestrial Time minus Universal Time in days; multiply it by 86400
        to obtain seconds and add it to *julian_day_ut* to obtain
        Terrestrial Time. ``message`` is the exact warning or error text
        supplied by libswe, or an empty string. A non-empty message does not
        discard the computed value or automatically raise an exception
        because the C API supplies no separate status code with which to
        classify the message.
    :Rtype: tuple[float, str]
    :Raises TypeError: If *julian_day_ut* is textual or cannot be converted
        to a real C ``double``, or if *ephemeris_flag* is not an integer.
    :Raises ValueError: If *julian_day_ut* is NaN or infinite, or if
        *ephemeris_flag* is not one of the three supported selectors.

    Delta T used by UT-based ephemeris calculations depends on the lunar
    tidal acceleration inherent in the selected ephemeris. The current
    libswe default is based on DE441. Mixing older files based on
    ephemerides such as DE406 with current DE441-based files can select
    inconsistent tidal accelerations and produce inconsistent results.

    Configure the SWIEPH path before the first relevant libswe call, for
    example with ``SE_EPHE_PATH``. Configure the intended JPL file before
    selecting JPLEPH. A request without the required initialization can
    still return a Delta T value together with a diagnostic message. Moshier
    does not require external ephemeris files for this calculation.
    """
    if isinstance(julian_day_ut, (str, bytes, bytearray)):
        raise TypeError("julian_day_ut must be a real number")
    try:
        julian_day_ut = float(julian_day_ut)
    except (TypeError, ValueError):
        raise TypeError("julian_day_ut must be a real number") from None
    except OverflowError:
        raise ValueError("julian_day_ut must be finite") from None
    if not _math.isfinite(julian_day_ut):
        raise ValueError("julian_day_ut must be finite")

    try:
        ephemeris_flag = _operator.index(ephemeris_flag)
    except TypeError:
        raise TypeError("ephemeris_flag must be an integer") from None
    if ephemeris_flag not in (
        constants.SEFLG_JPLEPH,
        constants.SEFLG_SWIEPH,
        constants.SEFLG_MOSEPH,
    ):
        raise ValueError(
            "ephemeris_flag must be constants.SEFLG_JPLEPH, "
            "constants.SEFLG_SWIEPH, or constants.SEFLG_MOSEPH"
        )

    return _capi.swe_deltat_ex(julian_day_ut, ephemeris_flag)


def difcs2n(first: int, second: int) -> int:
    """Calculate a signed angular difference in centiseconds.

    :Args: int first, int second

    :Param int first: First angular value in centiseconds of arc, in the
        signed 32-bit range -2147483648 through 2147483647. One centisecond
        of arc is 1/100 of an arcsecond; one degree is 360000 centiseconds.
    :Param int second: Second angular value in centiseconds of arc, in the
        same signed 32-bit range and unit as *first*.
    :Return: ``first - second`` normalized to the half-open interval from
        -180 degrees inclusive to +180 degrees exclusive, as an integer from
        -64800000 through 64799999 centiseconds of arc. Consequently, an
        exact difference of positive 180 degrees is represented by -180
        degrees.
    :Rtype: int
    :Raises TypeError: If *first* or *second* is not an integer or does not
        provide Python's integer index protocol.
    :Raises ValueError: If either input is outside the signed 32-bit range,
        or if their difference is outside that range. The latter validation
        prevents overflow in the current libswe C implementation before it
        normalizes the difference.
    """
    try:
        first = _operator.index(first)
    except TypeError:
        raise TypeError("first must be an integer") from None
    try:
        second = _operator.index(second)
    except TypeError:
        raise TypeError("second must be an integer") from None

    lower_bound = -(2**31)
    upper_bound = 2**31 - 1
    if not lower_bound <= first <= upper_bound:
        raise ValueError("first must be between -2147483648 and 2147483647")
    if not lower_bound <= second <= upper_bound:
        raise ValueError("second must be between -2147483648 and 2147483647")
    if not lower_bound <= first - second <= upper_bound:
        raise ValueError(
            "first - second must be between -2147483648 and 2147483647"
        )

    return _capi.swe_difcs2n(first, second)


def difcsn(first: int, second: int) -> int:
    """Calculate a positive angular difference in centiseconds.

    :Args: int first, int second

    :Param int first: First angular value in centiseconds of arc, in the
        signed 32-bit range -2147483648 through 2147483647. One centisecond
        of arc is 1/100 of an arcsecond; one degree is 360000 centiseconds.
    :Param int second: Second angular value in centiseconds of arc, in the
        same signed 32-bit range and unit as *first*.
    :Return: ``first - second`` normalized to the half-open interval from 0
        degrees inclusive to 360 degrees exclusive, as an integer from 0
        through 129599999 centiseconds of arc. An exact multiple of 360
        degrees is represented by zero.
    :Rtype: int
    :Raises TypeError: If *first* or *second* is not an integer or does not
        provide Python's integer index protocol.
    :Raises ValueError: If either input is outside the signed 32-bit range,
        or if their difference is outside that range. The latter validation
        prevents overflow in the current libswe C implementation before it
        normalizes the difference.
    """
    try:
        first = _operator.index(first)
    except TypeError:
        raise TypeError("first must be an integer") from None
    try:
        second = _operator.index(second)
    except TypeError:
        raise TypeError("second must be an integer") from None

    lower_bound = -(2**31)
    upper_bound = 2**31 - 1
    if not lower_bound <= first <= upper_bound:
        raise ValueError("first must be between -2147483648 and 2147483647")
    if not lower_bound <= second <= upper_bound:
        raise ValueError("second must be between -2147483648 and 2147483647")
    if not lower_bound <= first - second <= upper_bound:
        raise ValueError(
            "first - second must be between -2147483648 and 2147483647"
        )

    return _capi.swe_difcsn(first, second)


def difdeg2n(first: float, second: float) -> float:
    """Calculate the shortest signed angular difference in degrees.

    :Args: float first, float second

    :Param float first: Finite first angular value in degrees. Values
        outside one revolution are reduced by libswe.
    :Param float second: Finite second angular value in degrees, in the same
        unit as *first*. Values outside one revolution are reduced by
        libswe.
    :Return: ``first - second`` normalized to the half-open interval from
        -180 degrees inclusive to +180 degrees exclusive. An exact positive
        180-degree difference is represented by -180 degrees.
    :Rtype: float
    :Raises TypeError: If *first* or *second* is textual or cannot be
        converted to a real C ``double``.
    :Raises ValueError: If either input is NaN or infinite, or if their
        difference cannot be represented as a finite C ``double``.
    """
    if isinstance(first, (str, bytes, bytearray)):
        raise TypeError("first must be a real number")
    try:
        first = float(first)
    except (TypeError, ValueError):
        raise TypeError("first must be a real number") from None
    except OverflowError:
        raise ValueError("first must be finite") from None
    if not _math.isfinite(first):
        raise ValueError("first must be finite")

    if isinstance(second, (str, bytes, bytearray)):
        raise TypeError("second must be a real number")
    try:
        second = float(second)
    except (TypeError, ValueError):
        raise TypeError("second must be a real number") from None
    except OverflowError:
        raise ValueError("second must be finite") from None
    if not _math.isfinite(second):
        raise ValueError("second must be finite")

    if not _math.isfinite(first - second):
        raise ValueError("first - second must be finite")

    return _capi.swe_difdeg2n(first, second)


def difdegn(first: float, second: float) -> float:
    """Calculate an angular difference normalized to one revolution.

    :Args: float first, float second

    :Param float first: Finite first angular value in degrees.
    :Param float second: Finite second angular value in degrees, subtracted
        from *first*.
    :Return: ``first - second`` in degrees, normalized to the half-open
        interval from 0 inclusive to 360 exclusive. Libswe sets a remainder
        whose absolute value is less than 1e-13 degrees to positive zero
        before adjusting negative remainders.
    :Rtype: float
    :Raises TypeError: If either argument is textual or cannot be converted
        to a real C ``double``.
    :Raises ValueError: If either argument is not finite or their difference
        cannot be represented as a finite C ``double``.
    """
    if isinstance(first, (str, bytes, bytearray)):
        raise TypeError("first must be a real number")
    try:
        first = float(first)
    except (TypeError, ValueError):
        raise TypeError("first must be a real number") from None
    except OverflowError:
        raise ValueError("first must be finite") from None
    if not _math.isfinite(first):
        raise ValueError("first must be finite")

    if isinstance(second, (str, bytes, bytearray)):
        raise TypeError("second must be a real number")
    try:
        second = float(second)
    except (TypeError, ValueError):
        raise TypeError("second must be a real number") from None
    except OverflowError:
        raise ValueError("second must be finite") from None
    if not _math.isfinite(second):
        raise ValueError("second must be finite")

    if not _math.isfinite(first - second):
        raise ValueError("first - second must be finite")

    return _capi.swe_difdegn(first, second)


def difrad2n(first: float, second: float) -> float:
    """Calculate a signed angular difference in radians.

    :Args: float first, float second

    :Param float first: Finite first angular value in radians.
    :Param float second: Finite second angular value in radians, subtracted
        from *first*.
    :Return: ``first - second`` normalized to the half-open interval from
        -pi inclusive to +pi exclusive, in radians. An exact positive pi
        difference is represented by -pi. Libswe sets a remainder whose
        absolute value is less than 1e-13 radians to positive zero before
        adjusting negative remainders.
    :Rtype: float
    :Raises TypeError: If either argument is textual or cannot be converted
        to a real C ``double``.
    :Raises ValueError: If either argument is not finite or their difference
        cannot be represented as a finite C ``double``.
    """
    if isinstance(first, (str, bytes, bytearray)):
        raise TypeError("first must be a real number")
    try:
        first = float(first)
    except (TypeError, ValueError):
        raise TypeError("first must be a real number") from None
    except OverflowError:
        raise ValueError("first must be finite") from None
    if not _math.isfinite(first):
        raise ValueError("first must be finite")

    if isinstance(second, (str, bytes, bytearray)):
        raise TypeError("second must be a real number")
    try:
        second = float(second)
    except (TypeError, ValueError):
        raise TypeError("second must be a real number") from None
    except OverflowError:
        raise ValueError("second must be finite") from None
    if not _math.isfinite(second):
        raise ValueError("second must be finite")

    if not _math.isfinite(first - second):
        raise ValueError("first - second must be finite")

    return _capi.swe_difrad2n(first, second)


def fixstar(
    star: str,
    tjd_et: float,
    flags: int = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> tuple:
    """Calculate the position and daily motion of a fixed star.

    :Args: str star, float tjd_et, int flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param str star: Search key for a fixed star. A traditional name is
        matched by prefix, ignoring spaces and case. A leading comma selects
        a case-sensitive nomenclature designation, for example ``,alTau``. A
        positive decimal number selects a non-comment catalogue line. The
        UTF-8 encoding must contain no NUL and fit within twice
        ``SE_MAX_STNAME`` bytes. Libswe has built-in records for some stars;
        otherwise it searches ``sefstars.txt`` in the ephemeris path,
        falling back to the older ``fixstars.cat``. Configure the ephemeris
        path before looking up a catalogue entry.
    :Param float tjd_et: Julian day in Terrestrial Time (TT), historically
        called Ephemeris Time (ET), not Universal Time.
    :Param int flags: Bit mask of ``SEFLG_*`` constants selecting the
        ephemeris, reference center, coordinates, equinox, angular units and
        speed. The default requests Swiss Ephemeris and speed. The mask is
        passed to libswe unchanged; barycentric positions are not
        implemented.
    :Return: ``(return_code, coordinates, star_name, message)``.
        ``coordinates`` contains six floats: ecliptic longitude, latitude
        and distance, followed by their daily rates. Angles and angular
        rates are in degrees and degrees per day unless ``SEFLG_RADIANS`` is
        active; distance and radial rate are in astronomical units and AU
        per day. With ``SEFLG_EQUATORIAL`` the angles are right ascension
        and declination; with ``SEFLG_XYZ`` the values are x, y, z and their
        rates in AU and AU per day. Daily motion includes proper motion and
        effects such as precession, nutation, aberration and parallax.
        ``star_name`` is the returned traditional name and designation
        separated by a comma. ``return_code`` is the non-negative value
        returned by libswe; its current implementation returns the requested
        *flags*, which does not guarantee the flags actually used.
        ``message`` is the exact warning text, or an empty string. Returned
        text uses UTF-8 with surrogateescape.
    :Rtype: tuple[int, tuple[float, float, float, float, float, float], str,
        str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, coordinates and message in
        ``return_code``, ``xx`` and ``serr``, and the returned star name in
        ``star``.
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If *star* contains NUL or exceeds the CAPI byte
        limit.
    :Raises OverflowError: If conversion to a C numeric type overflows.
    """
    return_code, star_name, xx, serr = _capi.swe_fixstar(star, tjd_et, flags)
    if return_code < 0:
        error = SwissEphemerisError("fixstar", return_code, xx, serr)
        error.star = star_name
        raise error
    return return_code, xx, star_name, serr


def fixstar2(
    star: str,
    tjd_et: float,
    flags: int = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> tuple:
    """Calculate a fixed star position using the indexed star catalogue.

    :Args: str star, float tjd_et, int flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param str star: Search key. A traditional name must match fully,
        ignoring case and spaces; append ``%`` for a prefix search, for
        example ``"aldeb%"``. A leading comma selects a case-sensitive
        nomenclature designation such as ``",alTau"``. A positive decimal
        number selects an entry in the list sorted by designation, not a
        catalogue line. Its UTF-8 encoding must contain no NUL and fit
        within twice ``SE_MAX_STNAME`` bytes. Libswe contains some built-in
        stars and otherwise searches ``sefstars.txt`` or the older
        ``fixstars.cat`` on the configured ephemeris path. It caches the
        indexed catalogue in memory; :func:`swisseph.close` releases it and
        a later call reloads it.
    :Param float tjd_et: Julian day in Terrestrial Time (TT), historically
        called Ephemeris Time (ET), not Universal Time.
    :Param int flags: Bit mask of ``SEFLG_*`` constants selecting ephemeris,
        reference center, coordinate system, equinox, angular units and
        speed. The default requests Swiss Ephemeris and speed. The mask is
        passed to libswe unchanged; barycentric positions are not
        implemented.
    :Return: ``(return_code, coordinates, star_name, message)``. The six
        ``coordinates`` are ecliptic longitude, latitude, distance and their
        daily rates. Angles and angular rates are in degrees and degrees per
        day unless ``SEFLG_RADIANS`` is active; distance and radial rate are
        in astronomical units and AU per day. ``SEFLG_EQUATORIAL`` selects
        right ascension and declination; ``SEFLG_XYZ`` selects x, y, z and
        their rates in AU and AU per day. Daily motion includes proper
        motion and effects such as precession, nutation, aberration and
        parallax. ``star_name`` is the traditional name and designation
        separated by a comma. ``return_code`` is the non-negative value
        returned by libswe; its current implementation returns the requested
        *flags*, which does not guarantee the flags actually used.
        ``message`` is the exact warning text or an empty string. Returned
        text uses UTF-8 with surrogateescape.
    :Rtype: tuple[int, tuple[float, float, float, float, float, float], str,
        str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, coordinates and message in
        ``return_code``, ``xx`` and ``serr``, and the returned star name in
        ``star``.
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If *star* contains NUL or exceeds the CAPI byte
        limit.
    :Raises OverflowError: If conversion to a C numeric type overflows.
    """
    return_code, star_name, xx, serr = _capi.swe_fixstar2(star, tjd_et, flags)
    if return_code < 0:
        error = SwissEphemerisError("fixstar2", return_code, xx, serr)
        error.star = star_name
        raise error
    return return_code, xx, star_name, serr


def fixstar2_mag(star: str) -> tuple:
    """Look up a fixed star's magnitude in the indexed catalogue.

    :Args: str star

    :Param str star: Star search key. A traditional name must match fully,
        ignoring case and spaces; append ``%`` to search by prefix, such as
        ``"aldeb%"``. A leading comma selects a case-sensitive designation
        such as ``",alTau"``. A positive decimal number selects an entry in
        the list sorted by designation, not a line in the catalogue. Its
        UTF-8 encoding must contain no NUL and fit within twice
        ``SE_MAX_STNAME`` bytes. Libswe loads the catalogue from the
        initialized ephemeris path and caches it until
        :func:`swisseph.close` releases it.
    :Return: ``(return_code, magnitude, star_name, message)``. ``magnitude``
        is the catalogue magnitude as a float; ``star_name`` is the returned
        traditional name and designation separated by a comma.
        ``return_code`` is the non-negative code from libswe, currently zero
        on success. ``message`` is the exact warning text or an empty
        string. Returned text uses UTF-8 with surrogateescape. Catalogue
        magnitudes are strictly valid for the year 2000: stellar variability
        and changes in distance are not accounted for. This function
        searches the indexed catalogue, even when a star has a built-in
        record for position calculations.
    :Rtype: tuple[int, float, str, str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves ``return_code``, ``serr``, the returned name in
        ``star``, and the returned value in ``magnitude`` and ``xx`` as a
        one-item tuple. Libswe currently returns zero magnitude on error.
    :Raises TypeError: If *star* is not a string.
    :Raises ValueError: If *star* contains NUL or exceeds the CAPI byte
        limit.
    """
    return_code, star_name, magnitude, serr = _capi.swe_fixstar2_mag(star)
    if return_code < 0:
        error = SwissEphemerisError("fixstar2_mag", return_code, (magnitude,), serr)
        error.star = star_name
        error.magnitude = magnitude
        raise error
    return return_code, magnitude, star_name, serr


def fixstar2_ut(
    star: str,
    tjd_ut: float,
    flags: int = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> tuple:
    """Calculate a fixed star position from Universal Time.

    :Args: str star, float tjd_ut, int flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param str star: Star search key. A traditional name must match fully,
        ignoring case and spaces; append ``%`` for a prefix search such as
        ``"aldeb%"``. A leading comma selects a case-sensitive designation,
        for example ``",alTau"``. A positive decimal number selects an entry
        in the list sorted by designation, not a catalogue line. Its UTF-8
        encoding must contain no NUL and fit within twice ``SE_MAX_STNAME``
        bytes. Libswe contains some built-in stars; otherwise it searches
        the indexed catalogue on the configured ephemeris path. The
        catalogue is cached until :func:`swisseph.close` releases it.
    :Param float tjd_ut: Julian day in Universal Time (UT). Libswe
        calculates Delta T and adds it to this value to obtain Terrestrial
        Time for the position calculation.
    :Param int flags: Bit mask of ``SEFLG_*`` constants selecting ephemeris,
        reference center, coordinates, equinox, angular units and speed. The
        default requests Swiss Ephemeris and speed. Libswe can adjust the
        mask or select a default ephemeris; barycentric positions are not
        implemented.
    :Return: ``(return_code, coordinates, star_name, message)``. The six
        ``coordinates`` are ecliptic longitude, latitude, distance and their
        daily rates. Angles and angular rates are in degrees and degrees per
        day unless ``SEFLG_RADIANS`` is active; distance and radial rate are
        in astronomical units and AU per day. ``SEFLG_EQUATORIAL`` selects
        right ascension and declination; ``SEFLG_XYZ`` selects x, y, z and
        their rates in AU and AU per day. Daily motion includes proper
        motion and effects such as precession, nutation, aberration and
        parallax. ``star_name`` is the traditional name and designation
        separated by a comma. ``return_code`` is the non-negative value
        returned by libswe; it can reflect adjusted flags and does not
        necessarily identify the ephemeris actually used. ``message`` is the
        exact warning text or an empty string. Returned text uses UTF-8 with
        surrogateescape.
    :Rtype: tuple[int, tuple[float, float, float, float, float, float], str,
        str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, coordinates and message in
        ``return_code``, ``xx`` and ``serr``, and the returned star name in
        ``star``.
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If *star* contains NUL or exceeds the CAPI byte
        limit.
    :Raises OverflowError: If conversion to a C numeric type overflows.
    """
    return_code, star_name, xx, serr = _capi.swe_fixstar2_ut(star, tjd_ut, flags)
    if return_code < 0:
        error = SwissEphemerisError("fixstar2_ut", return_code, xx, serr)
        error.star = star_name
        raise error
    return return_code, xx, star_name, serr


def fixstar_mag(star: str) -> tuple:
    """Look up a fixed star's magnitude in the catalogue.

    :Args: str star

    :Param str star: Star search key. A traditional name matches by prefix,
        ignoring case and spaces; for example,
        ``"aldeb"``. A leading comma selects a case-sensitive designation
        such as ``",alTau"``. A positive decimal number selects an entry in
        the non-comment lines in the catalogue. Its UTF-8
        encoding must contain no NUL and fit within twice ``SE_MAX_STNAME``
        bytes. Libswe searches the catalogue on the initialized ephemeris
        path.
    :Return: ``(return_code, magnitude, star_name, message)``. ``magnitude``
        is the catalogue magnitude as a float; ``star_name`` is the returned
        traditional name and designation separated by a comma.
        ``return_code`` is the non-negative code from libswe, currently zero
        on success. ``message`` is the exact warning text or an empty
        string. Returned text uses UTF-8 with surrogateescape. Catalogue
        magnitudes are strictly valid for the year 2000: stellar variability
        and changes in distance are not accounted for. This function
        searches the catalogue, even when a star has a built-in record for
        position calculations.
    :Rtype: tuple[int, float, str, str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves ``return_code``, ``serr``, the returned name in
        ``star``, and the returned value in ``magnitude`` and ``xx`` as a
        one-item tuple. Libswe currently returns zero magnitude on error.
    :Raises TypeError: If *star* is not a string.
    :Raises ValueError: If *star* contains NUL or exceeds the CAPI byte
        limit.
    """
    return_code, star_name, magnitude, serr = _capi.swe_fixstar_mag(star)
    if return_code < 0:
        error = SwissEphemerisError("fixstar_mag", return_code, (magnitude,), serr)
        error.star = star_name
        error.magnitude = magnitude
        raise error
    return return_code, magnitude, star_name, serr


def fixstar_ut(
    star: str,
    tjd_ut: float,
    flags: int = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> tuple:
    """Calculate a fixed star position from Universal Time.

    :Args: str star, float tjd_ut, int flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param str star: Star search key. A traditional name matches by prefix,
        ignoring case and spaces; for example, ``"aldeb"``. A leading comma
        selects a case-sensitive designation, for example ``",alTau"``. A
        positive decimal number selects an entry in the non-comment lines in
        the catalogue. Its UTF-8 encoding must contain no NUL and fit within
        twice ``SE_MAX_STNAME`` bytes. Libswe contains some built-in stars;
        otherwise it searches the catalogue on the configured ephemeris
        path.
    :Param float tjd_ut: Julian day in Universal Time (UT). Libswe
        calculates Delta T and adds it to this value to obtain Terrestrial
        Time for the position calculation.
    :Param int flags: Bit mask of ``SEFLG_*`` constants selecting ephemeris,
        reference center, coordinates, equinox, angular units and speed. The
        default requests Swiss Ephemeris and speed. Libswe can adjust the
        mask or select a default ephemeris; barycentric positions are not
        implemented.
    :Return: ``(return_code, coordinates, star_name, message)``. The six
        ``coordinates`` are ecliptic longitude, latitude, distance and their
        daily rates. Angles and angular rates are in degrees and degrees per
        day unless ``SEFLG_RADIANS`` is active; distance and radial rate are
        in astronomical units and AU per day. ``SEFLG_EQUATORIAL`` selects
        right ascension and declination; ``SEFLG_XYZ`` selects x, y, z and
        their rates in AU and AU per day. Daily motion includes proper
        motion and effects such as precession, nutation, aberration and
        parallax. ``star_name`` is the traditional name and designation
        separated by a comma. ``return_code`` is the non-negative value
        returned by libswe; it can reflect adjusted flags and does not
        necessarily identify the ephemeris actually used. ``message`` is the
        exact warning text or an empty string. Returned text uses UTF-8 with
        surrogateescape.
    :Rtype: tuple[int, tuple[float, float, float, float, float, float], str,
        str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, coordinates and message in
        ``return_code``, ``xx`` and ``serr``, and the returned star name in
        ``star``.
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If *star* contains NUL or exceeds the CAPI byte
        limit.
    :Raises OverflowError: If conversion to a C numeric type overflows.
    """
    return_code, star_name, xx, serr = _capi.swe_fixstar_ut(star, tjd_ut, flags)
    if return_code < 0:
        error = SwissEphemerisError("fixstar_ut", return_code, xx, serr)
        error.star = star_name
        raise error
    return return_code, xx, star_name, serr


def gauquelin_sector(
    tjd_ut: float,
    body,
    method: int,
    geopos,
    *,
    atpress: float = 0.0,
    attemp: float = 15.0,
    flags: int = constants.SEFLG_SWIEPH,
) -> tuple:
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
    :Param geopos: Observer position as a sequence containing longitude in
        degrees (east positive), geodetic latitude in degrees (north
        positive), and altitude in meters above sea level. Extra items are
        ignored. Libswe checks altitude from -500 through 25000 meters for
        methods 2 through 5.
    :Type geopos: sequence of float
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
        sector is numbered clockwise from 1 inclusive to 37 exclusive.
        ``star_name`` is the name returned by libswe or None for a numbered
        body. ``return_code`` is libswe's non-negative code, currently zero,
        and ``message`` is its warning text or an empty string.
    :Rtype: tuple[int, float, str | None, str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves ``return_code``, ``serr``, the returned name in
        ``star``, and the sector output in ``sector`` and ``xx`` as a
        one-item tuple. A zero sector after an error does not indicate a
        valid result.
    :Raises TypeError: If an argument has an incompatible type or *geopos*
        has fewer than three items.
    :Raises ValueError: If the star name is empty, contains NUL or exceeds
        the CAPI UTF-8 byte limit.
    :Raises OverflowError: If a numeric conversion overflows.
    """
    if isinstance(body, str):
        if not body:
            raise ValueError("body must not be an empty star name")
        ipl, starname = 0, body
    else:
        try:
            ipl = _operator.index(body)
        except TypeError:
            raise TypeError("body must be an integer or star name") from None
        starname = None

    return_code, starname, sector, serr = _capi.swe_gauquelin_sector(
        tjd_ut, ipl, starname, flags, method, geopos, atpress, attemp
    )
    if return_code < 0:
        error = SwissEphemerisError("gauquelin_sector", return_code, (sector,), serr)
        error.star = starname
        error.sector = sector
        raise error
    return return_code, sector, starname, serr



def get_astro_models(
    models: str | None = None, *, flags: int = constants.SEFLG_SWIEPH
) -> tuple[str | None, str]:
    """Describe the current astronomical models or apply an explicit selection.

    :Args: str or None models=None, int flags=SEFLG_SWIEPH

    :Param models: None, the default, reports the current settings without
        changing them. An explicit ASCII selection allows at most 255 bytes
        and no NUL. An empty string selects the models associated with the
        current libswe version. Use a version selector such as ``SE2.06``,
        ``SE2.10.04`` or ``SE2.05.02b04`` (at most 20 bytes before any
        listing suffix). A list of one to eight unsigned decimal numbers
        separated by commas, with no whitespace, selects models for Delta T,
        long-term precession, short-term precession, nutation, frame bias,
        JPL Horizons, JPL Horizons approximation and sidereal time, in that
        order. Zero selects the default for a model. Numeric fields must be
        known model numbers. Append ``+`` to a version or numeric list
        to request the list of all available models.
    :Type models: str or None
    :Param int flags: Keyword-only ephemeris and JPL Horizons flag mask,
        default ``SEFLG_SWIEPH``. It affects the description and may affect
        the tidal acceleration selected for old models.
    :Return: ``(models_out, details)``. The first string is the model
        selection after the call, or None for a read-only query. The
        second is a multiline description, optionally including all models.
        Text is decoded as UTF-8 with surrogateescape.
    :Rtype: tuple[str or None, str]
    :Raises TypeError: If models is neither a string nor None, or flags is
        not an integer.
    :Raises UnicodeEncodeError: If models contains non-ASCII characters.
    :Raises ValueError: If models is malformed, is too long or specifies
        a numeric model outside the known range.
    :Raises OverflowError: If flags exceeds the C integer range.

    The call can initialize libswe on first use. An explicit selection can
    change the models and tidal acceleration for later calculations.
    """
    if models is None:
        # This non-null selector reports the current models without changing them.
        _, details = _capi.swe_get_astro_models("?", flags)
        return None, details
    _validate_astro_models(models, allow_listing=True)
    return _capi.swe_get_astro_models(models, flags)


def get_ayanamsa(tjd_et: float) -> float:
    """Calculate the ayanamsha without nutation.

    :Args: float tjd_et

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET), not Universal Time.
    :Return: Ayanamsha without nutation, in degrees. It is the angular
        distance of the tropical vernal point from the sidereal zero point.
        The selected sidereal mode affects the result; if none has been
        selected, libswe uses Fagan/Bradley.
    :Rtype: float
    :Raises TypeError: If *tjd_et* is textual or cannot be converted to a
        real C double.
    :Raises ValueError: If *tjd_et* is NaN, infinite, or too large to
        convert to a finite C double.

    This older function guesses the ephemeris from libswe state and provides
    no status code or warning message. The extended ayanamsha functions
    allow an explicit ephemeris choice and report errors. For sidereal
    planetary positions, libswe recommends using :func:`swisseph.calc` or
    :func:`swisseph.calc_ut` with the sidereal flag directly.
    """
    if isinstance(tjd_et, (str, bytes, bytearray)):
        raise TypeError("tjd_et must be a real number")
    try:
        tjd_et = float(tjd_et)
    except (TypeError, ValueError):
        raise TypeError("tjd_et must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_et must be finite") from None
    if not _math.isfinite(tjd_et):
        raise ValueError("tjd_et must be finite")
    return _capi.swe_get_ayanamsa(tjd_et)


def get_ayanamsa_ex(tjd_et: float, flags: int = constants.SEFLG_SWIEPH) -> tuple:
    """Calculate the ayanamsha with an explicit ephemeris flag.

    :Args: float tjd_et, int flags=SEFLG_SWIEPH

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET), not Universal Time.
    :Param int flags: Signed 32-bit mask, default ``SEFLG_SWIEPH``. Select
        an ephemeris with ``SEFLG_SWIEPH``, ``SEFLG_JPLEPH`` or
        ``SEFLG_MOSEPH``. Include ``SEFLG_NONUT`` to omit nutation;
        otherwise nutation in longitude is added. For true star-based modes,
        ``SEFLG_TRUEPOS``, ``SEFLG_NOABERR`` and ``SEFLG_NOGDEFL`` can
        affect the reference star calculation.
    :Return: ``(return_flags, ayanamsa, message)``. ``ayanamsa`` is the
        angle in degrees from the sidereal zero point to the tropical vernal
        point. ``return_flags`` is the non-negative code supplied by libswe;
        ``message`` is its exact warning text or an empty string.
    :Rtype: tuple[int, float, str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code in ``return_code``, the angle in
        ``xx`` as a one-item tuple, and the exact message in ``serr``.
    :Raises TypeError: If *tjd_et* is textual or cannot be converted to a
        real C double, or *flags* is not an integer.
    :Raises ValueError: If *tjd_et* is NaN, infinite or too large to convert
        to a finite C double.
    :Raises OverflowError: If *flags* does not fit in a signed 32-bit
        integer.

    Libswe uses the configured sidereal mode, or Fagan/Bradley by default.
    This TT function does not itself require Delta T. For true star-based
    modes the selected solar ephemeris can affect the reference star
    position. Configure the appropriate ephemeris path or JPL file before
    calculations requiring external files. For sidereal planetary positions,
    libswe recommends using calc or calc_ut with the sidereal flag directly.
    """
    if isinstance(tjd_et, (str, bytes, bytearray)):
        raise TypeError("tjd_et must be a real number")
    try:
        tjd_et = float(tjd_et)
    except (TypeError, ValueError):
        raise TypeError("tjd_et must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_et must be finite") from None
    if not _math.isfinite(tjd_et):
        raise ValueError("tjd_et must be finite")
    return_code, ayanamsa, serr = _capi.swe_get_ayanamsa_ex(tjd_et, flags)
    if return_code < 0:
        raise SwissEphemerisError("get_ayanamsa_ex", return_code, (ayanamsa,), serr)
    return return_code, ayanamsa, serr


def get_ayanamsa_ex_ut(tjd_ut: float, flags: int = constants.SEFLG_SWIEPH) -> tuple:
    """Calculate the ayanamsha from Universal Time with ephemeris flags.

    :Args: float tjd_ut, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT). Libswe
        calculates Delta T and adds it to obtain Terrestrial Time (TT).
    :Param int flags: Signed 32-bit mask, default ``SEFLG_SWIEPH``. Select
        an ephemeris with ``SEFLG_SWIEPH``, ``SEFLG_JPLEPH`` or
        ``SEFLG_MOSEPH``; if none is selected, libswe chooses SWIEPH. Set
        ``SEFLG_NONUT`` to omit nutation; otherwise nutation in longitude is
        added. For true star-based modes, ``SEFLG_TRUEPOS``,
        ``SEFLG_NOABERR`` and ``SEFLG_NOGDEFL`` can affect the reference
        star calculation.
    :Return: ``(return_flags, ayanamsa, message)``. ``ayanamsa`` is the
        angle in degrees from the sidereal zero point to the tropical vernal
        point. ``return_flags`` is the non-negative code supplied by libswe;
        ``message`` is its exact warning text or an empty string.
    :Rtype: tuple[int, float, str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code in ``return_code``, the angle in ``xx``
        as a one-item tuple, and the exact message in ``serr``.
    :Raises TypeError: If *tjd_ut* is textual or cannot be converted to a
        real C double, or *flags* is not an integer.
    :Raises ValueError: If *tjd_ut* is NaN, infinite or too large to convert
        to a finite C double.
    :Raises OverflowError: If *flags* does not fit in a signed 32-bit
        integer.

    Libswe uses the configured sidereal mode, or Fagan/Bradley by default.
    It calculates Delta T for the selected ephemeris and can recalculate it
    when the returned ephemeris differs. Configure the appropriate ephemeris
    path or JPL file before calculations requiring external files. For
    sidereal planetary positions, libswe recommends calc_ut with the
    sidereal flag.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_ut must be finite") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")
    return_code, ayanamsa, serr = _capi.swe_get_ayanamsa_ex_ut(tjd_ut, flags)
    if return_code < 0:
        raise SwissEphemerisError("get_ayanamsa_ex_ut", return_code, (ayanamsa,), serr)
    return return_code, ayanamsa, serr


def get_ayanamsa_name(sidmode: int) -> str | None:
    """Get the name of a predefined sidereal mode.

    :Args: int sidmode

    :Param int sidmode: Signed 32-bit sidereal mode, optionally including
        sidereal option bits. Libswe reduces the value using C remainder
        modulo ``SE_SIDBITS`` before looking up the predefined mode.
    :Return: The mode name, or None for an undefined or user-defined mode.
    :Rtype: str or None
    :Raises TypeError: If *sidmode* is not an integer.
    :Raises ValueError: If its C remainder modulo ``SE_SIDBITS`` is
        negative, which would cause an invalid array access in the current
        libswe.
    :Raises OverflowError: If *sidmode* does not fit in a signed 32-bit
        integer.
    """
    return _capi.swe_get_ayanamsa_name(sidmode)


def get_ayanamsa_ut(tjd_ut: float) -> float:
    """Calculate the ayanamsha without nutation from Universal Time.

    :Args: float tjd_ut

    :Param float tjd_ut: Finite Julian day in Universal Time (UT). Libswe
        adds Delta T to obtain Terrestrial Time (TT).
    :Return: Ayanamsha without nutation in degrees, the angular distance of
        the tropical vernal point from the sidereal zero point. The result
        depends on the selected sidereal mode, which defaults to
        Fagan/Bradley.
    :Rtype: float
    :Raises TypeError: If *tjd_ut* is textual or cannot be converted to a
        real C double.
    :Raises ValueError: If *tjd_ut* is NaN, infinite, or too large to
        convert to a finite C double.

    This older function guesses the ephemeris from libswe state for Delta T
    and provides no return code or warning message. The extended UT function
    allows explicit ephemeris selection and reports errors. For sidereal
    planetary positions, libswe recommends calc_ut with the sidereal flag.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_ut must be finite") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")
    return _capi.swe_get_ayanamsa_ut(tjd_ut)


def get_current_file_data(ifno: int) -> tuple[str | None, float, float, int]:
    """Get metadata for an ephemeris file used by a previous calculation.

    :Args: int ifno

    :Param int ifno: File slot number, from 0 to 4. The slots identify
        the following kinds of file:

        * 0: planetary file (``sepl_*.se1``) for the Sun through Pluto, or a
          JPL ephemeris file.
        * 1: lunar file (``semo_*.se1``).
        * 2: main asteroid file (``seas_*.se1``).
        * 3: another asteroid or planetary moon file.
        * 4: fixed-star catalog.

    :Return: A tuple containing the file path, coverage start and end in
        Julian days of ephemeris time, and the number of the JPL ephemeris
        from which the Swiss Ephemeris file was derived. For a JPL file or
        fixed-star catalog, libswe documents zero for the dates and number.
        If the slot is empty, the tuple is (None, 0.0, 0.0, 0).
    :Rtype: tuple[str or None, float, float, int]
    :Raises TypeError: If *ifno* is not an integer.
    :Raises ValueError: If *ifno* is outside the range 0 through 4.

    The data reflects the files used by calls such as :func:`calc` and
    :func:`fixstar`. Calling :func:`close` clears the file slots. The path
    is decoded using Python's filesystem encoding.
    """
    ifno = _operator.index(ifno)
    if not 0 <= ifno <= 4:
        raise ValueError("ifno must be between 0 and 4")
    return _capi.swe_get_current_file_data(ifno)



def get_denum() -> int:
    """Return the JPL DE number underlying the current Swiss planetary file.

    :Args: None

    :Return: Integer DE number from the open Swiss Ephemeris planetary file,
        such as 441 for DE441. If no planetary file is open, libswe returns
        its default ``SE_DE_NUMBER``; that value alone does not establish
        that a file is open. The result reflects the current libswe file
        state.
    :Rtype: int

    This does not report the DE number of a JPL file configured with
    :func:`set_jpl_file`. For information about open Swiss Ephemeris files,
    see :func:`get_current_file_data`.
    """
    return _capi.swe_get_denum()


def get_library_path() -> str:
    """Get the path of the Swiss Ephemeris library or executable in use.

    :Args: None

    :Return: The path provided by libswe, decoded using Python's filesystem
        encoding. It may be empty when libswe cannot provide a path, and may
        be truncated to fit its buffer.
    :Rtype: str

    On supported Unix systems libswe resolves symbolic links where possible.
    If resolution fails, it returns the original path. On Windows it may
    return the executable path instead of the DLL path. The current libswe
    implementation returns an empty string on macOS.
    """
    return _capi.swe_get_library_path()


def get_orbital_elements(
    tjd_et: float,
    body: int,
    flags: int = constants.SEFLG_SWIEPH,
) -> tuple:
    """Calculate osculating Kepler elements and orbital periods.

    :Args: float tjd_et, int body, int flags=SEFLG_SWIEPH

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET), rather than Universal Time.
    :Param int body: Swiss Ephemeris object identifier, such as
        ``constants.SE_MARS`` or ``constants.SE_MOON``. For numbered
        asteroids add the catalog number to ``constants.SE_AST_OFFSET``.
        Libswe rejects the Sun, lunar nodes and apsides. For Earth it
        calculates the Earth-Moon barycentre.
    :Param int flags: Bit mask selecting ``SEFLG_SWIEPH`` (the default),
        ``SEFLG_JPLEPH`` or ``SEFLG_MOSEPH``. The center is the Sun by
        default, also selectable with ``SEFLG_HELCTR``. ``SEFLG_BARYCTR``
        selects the solar-system barycentre when the initial geocentric
        distance exceeds 6 AU. The Moon is geocentric. ``SEFLG_ORBEL_AA``
        includes masses inside the orbit by the Astronomical Almanac method.
        The reference ecliptic is mean J2000. Libswe does not implement the
        documented alternative of the mean ecliptic of date.
    :Return: ``(return_code, elements, message)``. The status code is
        normally zero on success. The message contains any libswe warning,
        including a possible ephemeris fallback, or an empty string.
        ``elements`` contains 50 floats, of which the first 17 are:

        * 0: semimajor axis in astronomical units (AU).
        * 1: dimensionless eccentricity.
        * 2: inclination in degrees.
        * 3: longitude of the ascending node in degrees.
        * 4: argument of periapsis in degrees.
        * 5: longitude of periapsis in degrees.
        * 6: mean anomaly at the input epoch in degrees.
        * 7: true anomaly at the input epoch in degrees.
        * 8: eccentric anomaly at the input epoch in degrees.
        * 9: mean longitude at the input epoch in degrees.
        * 10: sidereal orbital period in tropical years.
        * 11: mean daily motion in degrees per day.
        * 12: tropical orbital period in tropical years.
        * 13: synodic period in days, negative for inner planets and the
          Moon, and zero for Earth.
        * 14: time of perihelion passage as a Julian day in TT.
        * 15: perihelion distance in AU.
        * 16: aphelion distance in AU.

        Libswe currently writes indices 0 through 16. The remaining entries
        are initialized to zero by CAPI.
    :Rtype: tuple[int, tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves it in ``return_code``, all 50 output values in
        ``xx`` and the exact message in ``serr``.
    :Raises TypeError: If *tjd_et* is textual or cannot be converted to a
        real C double, or *body* or *flags* is not an integer.
    :Raises ValueError: If *tjd_et* is not finite or exceeds the range of a
        finite C double.
    :Raises OverflowError: If *body* or *flags* does not fit in a C int.

    The elements assume an unperturbed two-body orbit. The Moon is strongly
    perturbed and particularly poorly described. Libswe advises against
    using these elements to calculate ephemerides. Periapsis and apoapsis
    positions lie on the orbit, which need not be the ecliptic. Nodes refer
    to mean J2000 and are not precessed to the ecliptic or equator of date.
    Libswe provides swe_nod_aps and swe_nod_aps_ut for ecliptic positions
    of nodes and apsides.
    """
    if isinstance(tjd_et, (str, bytes, bytearray)):
        raise TypeError("tjd_et must be a real number")
    try:
        tjd_et = float(tjd_et)
    except (TypeError, ValueError):
        raise TypeError("tjd_et must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_et must be finite") from None
    if not _math.isfinite(tjd_et):
        raise ValueError("tjd_et must be finite")

    return_code, elements, message = _capi.swe_get_orbital_elements(
        tjd_et, body, flags
    )
    if return_code < 0:
        raise SwissEphemerisError(
            "get_orbital_elements", return_code, elements, message
        )
    return return_code, elements, message


def get_planet_name(planet: int) -> str:
    """Get the name of a planet, asteroid, or other object.

    :Args: int planet

    :Param int planet: Object identifier. Use constants such as
        ``constants.SE_SUN``, ``constants.SE_MOON``, or
        ``constants.SE_NEPTUNE`` for predefined objects. For a numbered
        asteroid, add its catalog number to ``constants.SE_AST_OFFSET``.
        Planetary moon identifiers use ``constants.SE_PLMOON_OFFSET``.
        Libswe also recognizes predefined asteroid aliases and fictitious
        planet identifiers.
    :Return: The name or other text returned by libswe, decoded as UTF-8.
        For some unknown identifiers libswe returns the decimal identifier.
        If an asteroid or planetary moon file cannot be found, it can return
        a message containing ``not found``.
    :Rtype: str
    :Raises TypeError: If *planet* is not an integer.
    :Raises OverflowError: If *planet* does not fit in a C int.
    :Raises UnicodeDecodeError: If the result is not valid UTF-8.

    Libswe first looks for an asteroid's name in its ephemeris file.
    Asteroids can have a provisional designation there, such as 1968 HB,
    even after receiving a name. In such cases libswe may search
    ``seasnam.txt`` in the ephemeris path for a more recent name. The file
    can be updated from the Minor Planet Center's named asteroid list.
    Each entry contains the catalog number followed by the name. The number
    may be bracketed and the file need not be sorted. Results depend on the
    available files, the ephemeris path and libswe's cached state.
    """
    return _capi.swe_get_planet_name(planet)


def get_tid_acc() -> float:
    """Get the current lunar tidal acceleration used for Delta T.

    :Args: None

    :Return: The value stored by libswe, in arcseconds per century squared.
        The current libswe implementation initially stores 0.0 before
        initialization. This function reads the state without initializing
        it.
    :Rtype: float

    Libswe normally selects the value automatically according to the
    ephemeris. A manual setting disables automatic selection until it is
    restored, including by :func:`close`. The returned value alone does not
    indicate whether automatic or manual selection is active.
    """
    return _capi.swe_get_tid_acc()



def heliacal_angle(
    tjd_ut: float, geopos, magnitude: float, object_azimuth: float,
    sun_azimuth: float, moon_azimuth: float, moon_altitude: float, *,
    atmosphere=(0.0, 0.0, 0.0, 0.0),
    observer=(0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    flags: int = constants.SEFLG_SWIEPH,
) -> tuple:
    """Calculate the minimum topocentric arcus visionis and associated
    altitudes.

    :Args: float tjd_ut, seq geopos, float magnitude, float object_azimuth,
        float sun_azimuth, float moon_azimuth, float moon_altitude, seq
        atmosphere=(0.0, 0.0, 0.0, 0.0), seq observer=(0.0, 0.0, 0.0, 0.0,
        0.0, 0.0), int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param geopos: At least three finite numbers: geographic longitude in
        degrees east positive, latitude in degrees north positive from -90
        to 90, and altitude in meters above sea level from -500 to 25000.
        Additional items are ignored.
    :Type geopos: sequence of float
    :Param float magnitude: Finite visual magnitude of the object.
    :Param float object_azimuth: Finite object azimuth in degrees from north
        toward east.
    :Param float sun_azimuth: Finite Sun azimuth in degrees from north
        toward east.
    :Param float moon_azimuth: Finite Moon azimuth in degrees from north
        toward east.
    :Param float moon_altitude: Finite Moon altitude above the horizon in
        degrees.
    :Param atmosphere: Keyword-only sequence of at least four finite
        numbers: pressure in mbar (hPa), temperature in degrees Celsius,
        relative humidity in percent and visibility. Visibility >= 1 is
        meteorological range in km; between 0 and 1 it is extinction
        coefficient; zero lets libswe derive it. Nonpositive pressure
        requests an altitude estimate; then zero temperature and humidity
        request defaults. Extra items are ignored; default is four zeros.
    :Type atmosphere: sequence of float
    :Param observer: Keyword-only sequence of at least six finite numbers:
        observer age in years, Snellen acuity, binocular flag (0 monocular,
        1 binocular), optical magnification, aperture in mm and optical
        transmission. Zero age and acuity default to 36 and 1; zero
        magnification selects binocular naked eye. The last four are
        relevant with ``SE_HELFLAG_OPTICAL_PARAMS``. Extra items are
        ignored; default is six zeros.
    :Type observer: sequence of float
    :Param int flags: Keyword-only ephemeris and heliacal options; default
        ``SEFLG_SWIEPH``. Options include ``SE_HELFLAG_OPTICAL_PARAMS`` and
        the photopic and scotopic vision flags.
    :Return: ``(code, angles, atmosphere_out, observer_out, message)``. Code
        is the nonnegative libswe status; message is its warning or an empty
        string. Angles contains three floats in degrees: optimum object
        altitude, minimum topocentric arcus visionis (object altitude minus
        Sun altitude), and corresponding Sun altitude. The search may use 99
        degrees as a no-solution sentinel. Atmosphere and observer contain
        their post-call values, including defaults applied by libswe.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...], tuple[float,
        ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        exception preserves angles in ``xx``, post-call arrays in
        ``atmosphere`` and ``observer``, and status and message in
        ``return_code`` and ``serr``.
    :Raises TypeError: If an argument has an incompatible type or a sequence
        is too short.
    :Raises ValueError: If a number is non-finite, latitude is outside
        [-90, 90] or altitude is outside [-500, 25000] meters.
    :Raises OverflowError: If an argument exceeds its C type range.

    Libswe may change tidal acceleration; the change persists after the
    call.
    """
    values = []
    for name, value in (("tjd_ut", tjd_ut), ("magnitude", magnitude),
                        ("object_azimuth", object_azimuth), ("sun_azimuth", sun_azimuth),
                        ("moon_azimuth", moon_azimuth), ("moon_altitude", moon_altitude)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    arrays = []
    for name, sequence, length in (("geopos", geopos, 3),
                                   ("atmosphere", atmosphere, 4),
                                   ("observer", observer, 6)):
        try:
            if len(sequence) < length:
                raise TypeError
            items = tuple(sequence[i] for i in range(length))
        except (TypeError, KeyError, IndexError):
            raise TypeError("%s must be a sequence of at least %d items" % (name, length)) from None
        converted = []
        for value in items:
            if isinstance(value, (str, bytes, bytearray)):
                raise TypeError("%s items must be real numbers" % name)
            try:
                value = float(value)
            except (TypeError, ValueError):
                raise TypeError("%s items must be real numbers" % name) from None
            except OverflowError:
                raise ValueError("%s items must be finite" % name) from None
            if not _math.isfinite(value):
                raise ValueError("%s items must be finite" % name)
            converted.append(value)
        arrays.append(tuple(converted))
    geo, atm, obs = arrays
    if not -90 <= geo[1] <= 90:
        raise ValueError("latitude must be between -90 and 90 degrees")
    if not -500 <= geo[2] <= 25000:
        raise ValueError("altitude must be between -500 and 25000 meters")
    code, angles, atm_out, obs_out, message = _capi.swe_heliacal_angle(
        values[0], geo, atm, obs, flags, *values[1:]
    )
    if code < 0:
        error = SwissEphemerisError("heliacal_angle", code, angles, message)
        error.atmosphere = atm_out
        error.observer = obs_out
        raise error
    return code, angles, atm_out, obs_out, message


def heliacal_pheno_ut(
    tjd_ut: float,
    geopos,
    objectname: str,
    event_type: int,
    *,
    atmosphere=(0.0, 0.0, 0.0, 0.0),
    observer=(0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    flags: int = constants.SEFLG_SWIEPH,
) -> tuple:
    """Calculate visibility details for a body at a given Universal Time.

    :Args: float tjd_ut, seq geopos, str objectname, int event_type, seq
        atmosphere=(0.0, 0.0, 0.0, 0.0), seq observer=(0.0, 0.0, 0.0, 0.0,
        0.0, 0.0), int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param geopos: At least three numbers giving geographic longitude in
        degrees east positive, latitude in degrees north positive, and
        altitude above sea level in meters. Libswe accepts altitudes from
        -500 through 25000 meters. Extra items are ignored.
    :Type geopos: sequence of float
    :Param str objectname: ASCII name of a planet or fixed star, without
        NUL. Libswe uses at most 30 initial characters and stops at a
        character other than a letter, digit, space, hyphen or comma.
    :Param int event_type: ``SE_HELIACAL_RISING`` for morning first,
        ``SE_HELIACAL_SETTING`` for evening last, ``SE_EVENING_FIRST`` or
        ``SE_MORNING_LAST``. The last two apply to Mercury, Venus and Moon.
    :Param atmosphere: Keyword-only sequence of at least four numbers.
        Pressure in mbar (hPa), temperature in degrees Celsius, relative
        humidity in percent, and atmospheric visibility. Visibility at least
        1 is the meteorological range in km, a value between 0 and 1 is the
        extinction coefficient, and 0 lets libswe derive it. Nonpositive
        pressure requests an altitude-based estimate; in that case zero
        temperature and humidity request default estimates. Extra items are
        ignored. The default is four zeros.
    :Type atmosphere: sequence of float
    :Param observer: Keyword-only sequence of at least six numbers. Observer
        age in years, Snellen visual acuity, binocular flag (0 monocular,
        1 binocular), optical magnification, aperture in mm, and optical
        transmission. Zero age and acuity default to 36 and 1. Zero
        magnification selects binocular naked-eye observation. The last four
        values are relevant with ``SE_HELFLAG_OPTICAL_PARAMS``. Extra items
        are ignored. The default is six zeros.
    :Type observer: sequence of float
    :Param int flags: Keyword-only ephemeris and heliacal bit mask. The
        default is ``SEFLG_SWIEPH``. Options include
        ``SE_HELFLAG_OPTICAL_PARAMS``, ``SE_HELFLAG_NO_DETAILS``,
        ``SE_HELFLAG_VISLIM_DARK`` and ``SE_HELFLAG_VISLIM_NOMOON``.
    :Return: ``(return_code, details, atmosphere, observer, message)``.
        The atmosphere and observer tuples contain the values after libswe
        applies defaults and adjustments. The status is normally zero and
        the message contains any warning or an empty string. Details is a
        tuple of 50 floats with the following entries:

        * 0, 1, 2: object topocentric unrefracted, apparent refracted and
          geocentric altitude in degrees.
        * 3: object azimuth in degrees.
        * 4, 5: Sun topocentric altitude and azimuth in degrees.
        * 6, 7: actual topocentric and geocentric arcus visionis in degrees.
        * 8, 9: Sun-object azimuth difference and arcus separation in
          degrees.
        * 10: atmospheric extinction coefficient.
        * 11: minimum topocentric arcus visionis in degrees.
        * 12, 13, 14: first, optimum and last visibility times according to
          the VR method, in Julian days UT.
        * 15: Yallop best visibility time in Julian days UT.
        * 16: lunar crescent width in degrees.
        * 17, 18: Yallop q-test value and category.
        * 19: object parallax in degrees.
        * 20: object visual magnitude.
        * 21, 22: object and Sun rise or set times in Julian days UT.
        * 23, 24: rise/set lag and visibility duration in days.
        * 25: lunar crescent length in degrees.
        * 26, 27: elongation in degrees and illumination in percent.
        * 28 through 49: currently unwritten and initialized to zero by
          CAPI.

        Libswe uses an invalid-time sentinel for unavailable times.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...], tuple[float,
        ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception retains the status, details in ``xx``, message in
        ``serr``, and post-call values in ``atmosphere`` and ``observer``.
    :Raises TypeError: If an argument has an incompatible type or a sequence
        is too short.
    :Raises ValueError: If *tjd_ut* is non-finite or too large for a finite
        C double, or *objectname* contains NUL.
    :Raises OverflowError: If an integer or sequence item exceeds its C
        range.
    :Raises UnicodeEncodeError: If *objectname* contains non-ASCII
        characters.

    This gives details at a specified time rather than finding the next
    heliacal event. After checking altitude, libswe sets its topocentric
    position to *geopos* and may change its tidal acceleration. Those
    changes persist, including if a later calculation fails.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_ut must be finite") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")

    code, details, atmosphere_out, observer_out, message = (
        _capi.swe_heliacal_pheno_ut(
            tjd_ut, geopos, atmosphere, observer, objectname, event_type, flags
        )
    )
    if code < 0:
        error = SwissEphemerisError("heliacal_pheno_ut", code, details, message)
        error.atmosphere = atmosphere_out
        error.observer = observer_out
        raise error
    return code, details, atmosphere_out, observer_out, message


def heliacal_ut(
    tjd_start: float,
    geopos,
    objectname: str,
    event_type: int,
    *,
    atmosphere=(0.0, 0.0, 0.0, 0.0),
    observer=(0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    flags: int = constants.SEFLG_SWIEPH,
) -> tuple:
    """Find the next heliacal event after a given Universal Time.

    :Args: float tjd_start, seq geopos, str objectname, int event_type, seq
        atmosphere=(0.0, 0.0, 0.0, 0.0), seq observer=(0.0, 0.0, 0.0, 0.0,
        0.0, 0.0), int flags=SEFLG_SWIEPH

    :Param float tjd_start: Finite Julian day in Universal Time (UT) from
        which to search for the next event.
    :Param geopos: At least three numbers giving geographic longitude in
        degrees east positive, latitude in degrees north positive, and
        altitude above sea level in meters. Libswe accepts altitudes from
        -500 through 25000 meters. Extra items are ignored.
    :Type geopos: sequence of float
    :Param str objectname: ASCII name of a planet or fixed star, without
        NUL. Libswe uses at most 30 initial characters and stops at a
        character other than a letter, digit, space, hyphen or comma.
    :Param int event_type: ``SE_HELIACAL_RISING`` for morning first,
        ``SE_HELIACAL_SETTING`` for evening last, ``SE_EVENING_FIRST`` or
        ``SE_MORNING_LAST``. The last two ordinarily apply to Mercury, Venus
        and the Moon. Acronychal events are available with arcus visionis
        methods. Libswe checks object and event combinations.
    :Param atmosphere: Keyword-only sequence of at least four numbers.
        Pressure in mbar (hPa), temperature in degrees Celsius, relative
        humidity in percent, and atmospheric visibility. Visibility at least
        1 is the meteorological range in km, a value between 0 and 1 is the
        extinction coefficient, and 0 lets libswe derive it. Nonpositive
        pressure requests an altitude-based estimate; in that case zero
        temperature and humidity request default estimates. Extra items are
        ignored. The default is four zeros.
    :Type atmosphere: sequence of float
    :Param observer: Keyword-only sequence of at least six numbers. Observer
        age in years, Snellen visual acuity, binocular flag (0 monocular,
        1 binocular), optical magnification, aperture in mm, and optical
        transmission. Zero age and acuity default to 36 and 1. Zero
        magnification selects binocular naked-eye observation. The last four
        values are relevant with ``SE_HELFLAG_OPTICAL_PARAMS``. Extra items
        are ignored. The default is six zeros.
    :Type observer: sequence of float
    :Param int flags: Keyword-only ephemeris and heliacal bit mask. The
        default is ``SEFLG_SWIEPH``. Options include
        ``SE_HELFLAG_OPTICAL_PARAMS``, ``SE_HELFLAG_NO_DETAILS``,
        ``SE_HELFLAG_VISLIM_DARK``, ``SE_HELFLAG_VISLIM_NOMOON`` and
        ``SE_HELFLAG_SEARCH_1_PERIOD``.
    :Return: ``(return_code, dates, atmosphere, observer, message)``.
        The 50-value dates tuple contains the start, optimum and end of
        visibility in Julian days UT in its first three positions. Some
        methods leave optimum and end as zero. CAPI initializes all values
        to zero before the call. The atmosphere and observer tuples contain
        values after libswe's adjustments. The status is normally zero and
        the message contains any warning or an empty string. Status -2
        indicates an unsuccessful limited search. The output dates may be
        partial or contain a sentinel in that case.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...], tuple[float,
        ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code other
        than -2. The exception retains the status, dates in ``xx``, message
        in ``serr``, and post-call values in ``atmosphere`` and
        ``observer``.
    :Raises TypeError: If an argument has an incompatible type or a sequence
        is too short.
    :Raises ValueError: If *tjd_start* is non-finite or too large for a
        finite C double, or *objectname* contains NUL.
    :Raises OverflowError: If an integer or sequence item exceeds its C
        range.
    :Raises UnicodeEncodeError: If *objectname* contains non-ASCII
        characters.

    Libswe documents a search range of approximately 60 degrees south to 60
    degrees north. Events may be missed at high latitudes or for circumpolar
    stars. After checking altitude, libswe sets its topocentric position to
    *geopos* and may change its tidal acceleration. Those changes persist,
    including if a later calculation fails.
    """
    if isinstance(tjd_start, (str, bytes, bytearray)):
        raise TypeError("tjd_start must be a real number")
    try:
        tjd_start = float(tjd_start)
    except (TypeError, ValueError):
        raise TypeError("tjd_start must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_start must be finite") from None
    if not _math.isfinite(tjd_start):
        raise ValueError("tjd_start must be finite")

    code, dates, atmosphere_out, observer_out, message = _capi.swe_heliacal_ut(
        tjd_start, geopos, atmosphere, observer, objectname, event_type, flags
    )
    if code < 0 and code != -2:
        error = SwissEphemerisError("heliacal_ut", code, dates, message)
        error.atmosphere = atmosphere_out
        error.observer = observer_out
        raise error
    return code, dates, atmosphere_out, observer_out, message


def helio_cross(
    body: int,
    longitude: float,
    tjd_et: float,
    *,
    flags: int = constants.SEFLG_SWIEPH,
    backwards: bool = False,
) -> tuple:
    """Find a heliocentric longitude crossing in Terrestrial Time.

    :Args: int body, float longitude, float tjd_et, int flags=SEFLG_SWIEPH,
        bool backwards=False

    :Param int body: Swiss Ephemeris identifier of an object with a
        heliocentric orbit, such as ``SE_MARS``. Libswe rejects the Sun,
        Moon, lunar nodes and apsides. Numbered asteroids use
        ``SE_AST_OFFSET`` plus their catalog number.
    :Param float longitude: Finite target heliocentric ecliptic longitude in
        degrees. Libswe normalizes angular differences to a full revolution.
    :Param float tjd_et: Finite starting Julian day in Terrestrial Time
        (TT), historically called Ephemeris Time (ET).
    :Param int flags: Keyword-only calculation mask, defaulting to
        ``SEFLG_SWIEPH``. Libswe adds ``SEFLG_HELCTR`` and ``SEFLG_SPEED``.
        Cartesian, equatorial and radian output flags are rejected because
        the search uses ecliptic longitude and its speed in degrees.
    :Param bool backwards: Keyword-only search direction. False searches
        forward and True searches backward. The default is False.
    :Return: ``(return_code, jd_cross, message)``. The crossing is a Julian
        day in TT. The code is the nonnegative libswe status, normally zero;
        the message is its warning text or an empty string. A successful
        calculation can report an ephemeris fallback in the message.
    :Rtype: tuple[int, float, str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the status, the crossing output in ``xx`` as a
        one-item tuple, and the original message in ``serr``.
    :Raises TypeError: If a number cannot be converted to its C type, or
        *backwards* is not a bool.
    :Raises ValueError: If *longitude* or *tjd_et* is non-finite or too
        large for a finite C double, or *flags* includes an incompatible
        coordinate, unit or barycentric flag.
    :Raises OverflowError: If *body* or *flags* exceeds the C integer range.

    Libswe iterates without a fixed iteration limit. A forward search can
    return the starting time itself if it is already at the crossing.
    """
    for name, value in (("longitude", longitude), ("tjd_et", tjd_et)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        if name == "longitude":
            longitude = value
        else:
            tjd_et = value
    flags = _operator.index(flags)
    if flags & (constants.SEFLG_XYZ | constants.SEFLG_EQUATORIAL |
                constants.SEFLG_RADIANS | constants.SEFLG_BARYCTR):
        raise ValueError("flags must request heliocentric ecliptic longitude in degrees")
    if not isinstance(backwards, bool):
        raise TypeError("backwards must be a bool")
    code, crossing, message = _capi.swe_helio_cross(
        body, longitude, tjd_et, flags, -1 if backwards else 1
    )
    if code < 0:
        raise SwissEphemerisError("helio_cross", code, (crossing,), message)
    return code, crossing, message


def helio_cross_ut(
    body: int,
    longitude: float,
    tjd_ut: float,
    *,
    flags: int = constants.SEFLG_SWIEPH,
    backwards: bool = False,
) -> tuple:
    """Find a heliocentric longitude crossing in Universal Time.

    :Args: int body, float longitude, float tjd_ut, int flags=SEFLG_SWIEPH,
        bool backwards=False

    :Param int body: Swiss Ephemeris identifier of an object with a
        heliocentric orbit, such as ``SE_MARS``. Libswe rejects the Sun,
        Moon, lunar nodes and apsides. Numbered asteroids use
        ``SE_AST_OFFSET`` plus their catalog number.
    :Param float longitude: Finite target heliocentric ecliptic longitude in
        degrees. Libswe normalizes angular differences to a full revolution.
    :Param float tjd_ut: Finite starting Julian day in Universal Time (UT).
    :Param int flags: Keyword-only calculation mask, defaulting to
        ``SEFLG_SWIEPH``. Libswe adds ``SEFLG_HELCTR`` and ``SEFLG_SPEED``.
        Cartesian, equatorial and radian output flags are rejected because
        the search uses ecliptic longitude and its speed in degrees.
    :Param bool backwards: Keyword-only search direction. False searches
        forward and True searches backward. The default is False.
    :Return: ``(return_code, jd_cross, message)``. The crossing is a Julian
        day in UT. The code is the nonnegative libswe status, normally zero;
        the message is its warning text or an empty string. A successful
        calculation can report an ephemeris fallback in the message.
    :Rtype: tuple[int, float, str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the status, the crossing output in ``xx`` as a
        one-item tuple, and the original message in ``serr``.
    :Raises TypeError: If a number cannot be converted to its C type, or
        *backwards* is not a bool.
    :Raises ValueError: If *longitude* or *tjd_ut* is non-finite or too
        large for a finite C double, or *flags* includes an incompatible
        coordinate, unit or barycentric flag.
    :Raises OverflowError: If *body* or *flags* exceeds the C integer range.

    Libswe iterates without a fixed iteration limit. A forward search can
    return the starting time itself if it is already at the crossing.
    """
    for name, value in (("longitude", longitude), ("tjd_ut", tjd_ut)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        if name == "longitude":
            longitude = value
        else:
            tjd_ut = value
    flags = _operator.index(flags)
    if flags & (constants.SEFLG_XYZ | constants.SEFLG_EQUATORIAL |
                constants.SEFLG_RADIANS | constants.SEFLG_BARYCTR):
        raise ValueError("flags must request heliocentric ecliptic longitude in degrees")
    if not isinstance(backwards, bool):
        raise TypeError("backwards must be a bool")
    code, crossing, message = _capi.swe_helio_cross_ut(
        body, longitude, tjd_ut, flags, -1 if backwards else 1
    )
    if code < 0:
        raise SwissEphemerisError("helio_cross_ut", code, (crossing,), message)
    return code, crossing, message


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


def house_pos(armc: float, geolat: float, eps: float, objcoord, hsys: str = "P") -> tuple:
    """Calculate the house position of an object.

    :Args: float armc, float geolat, float eps, seq objcoord, str hsys='P'

    :Param float armc: Right ascension of the midheaven in degrees.
    :Param float geolat: Geographic latitude in degrees, north positive,
        from -90 to 90 inclusive.
    :Param float eps: Obliquity of the ecliptic in degrees.
    :Param objcoord: Sequence of at least two finite numeric values giving
        the object's tropical ecliptic longitude and latitude in degrees.
        Extra items are ignored. A zero latitude can approximate the Huber
        hand-calculation method.
    :Type objcoord: sequence of float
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
    :Rtype: tuple[float, str]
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
    try:
        if len(objcoord) < 2:
            raise TypeError("objcoord must contain at least two items")
        coordinates = (objcoord[0], objcoord[1])
    except (TypeError, KeyError, IndexError):
        raise TypeError("objcoord must be a sequence of at least two items") from None
    values = []
    for value in (armc, geolat, eps, *coordinates):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("angles and coordinates must be real numbers")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("angles and coordinates must be real numbers") from None
        if not _math.isfinite(value):
            raise ValueError("angles and coordinates must be finite")
        values.append(value)
    armc, geolat, eps, longitude, latitude = values
    if not -90 <= geolat <= 90:
        raise ValueError("geolat must be between -90 and 90 degrees")
    return _capi.swe_house_pos(armc, geolat, eps, ord(hsys), (longitude, latitude))


def houses(
    tjd_ut: float, geolat: float, geolon: float, hsys: str = "P"
) -> tuple:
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
        counterclockwise. Ascmc contains ten values in degrees:

        * 0: ascendant.
        * 1: midheaven (MC).
        * 2: right ascension of the MC (ARMC).
        * 3: vertex.
        * 4: equatorial ascendant.
        * 5: Walter Koch co-ascendant.
        * 6: Michael Munkasey co-ascendant.
        * 7: Munkasey polar ascendant.
        * 8: reserved, currently zero.
        * 9: Sun declination for Sunshine houses, otherwise currently zero.

        The libswe return code is 0 on success and negative on failure.
        At polar latitudes Placidus, Koch and Gauquelin may fail; libswe
        supplies Porphyry cusps with a negative code. For Gauquelin, the
        remaining entries after the first 12 are zero in that case. Sunshine
        can also fall back to Porphyry if the solar position is unavailable.
        This function has no message output.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...]]
    :Raises TypeError: If a numeric argument or *hsys* has an incompatible
        type.
    :Raises ValueError: If a numeric argument is non-finite, *geolat* is
        outside [-90, 90], or *hsys* is not a recognized ASCII letter.
    :Raises OverflowError: If a numeric argument exceeds the C double range.
    """
    house_name(hsys)
    values = []
    for value in (tjd_ut, geolat, geolon):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("time and geographic coordinates must be real numbers")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("time and geographic coordinates must be real numbers") from None
        if not _math.isfinite(value):
            raise ValueError("time and geographic coordinates must be finite")
        values.append(value)
    tjd_ut, geolat, geolon = values
    if not -90 <= geolat <= 90:
        raise ValueError("geolat must be between -90 and 90 degrees")
    code, cusps, ascmc = _capi.swe_houses(tjd_ut, geolat, geolon, ord(hsys))
    return code, cusps[1:], ascmc


def houses_armc(
    armc: float,
    geolat: float,
    eps: float,
    hsys: str = "P",
    *,
    sun_declination: float | None = None,
) -> tuple:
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
        sectors numbered clockwise; other houses are counterclockwise.
        Ascmc contains ten values:

        * 0: ascendant in degrees.
        * 1: midheaven (MC) in degrees.
        * 2: ARMC in degrees.
        * 3: vertex in degrees.
        * 4: equatorial ascendant in degrees.
        * 5: Walter Koch co-ascendant in degrees.
        * 6: Michael Munkasey co-ascendant in degrees.
        * 7: Munkasey polar ascendant in degrees.
        * 8: reserved, currently zero.
        * 9: Sun declination in degrees for Sunshine, otherwise zero.

        Libswe returns 0 on success and a negative status on failure.
        At polar latitudes Placidus, Koch and Gauquelin may fail and return
        Porphyry cusps. For Gauquelin the remaining entries after the first
        12 are then zero. This function has no message output.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...]]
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
    values = []
    for value in (armc, geolat, eps, sun_declination):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("angles must be real numbers")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("angles must be real numbers") from None
        if not _math.isfinite(value):
            raise ValueError("angles must be finite")
        values.append(value)
    armc, geolat, eps, sun_declination = values
    if not -90 <= geolat <= 90:
        raise ValueError("geolat must be between -90 and 90 degrees")
    if hsys in ("I", "i") and not (-24 <= sun_declination <= 24 or sun_declination == 99):
        raise ValueError("sun_declination must be between -24 and 24 degrees or 99")
    initial = (0.0,) * 9 + (sun_declination,)
    code, cusps, ascmc = _capi.swe_houses_armc(armc, geolat, eps, ord(hsys), initial)
    return code, cusps[1:], ascmc


def houses_armc_ex2(
    armc: float,
    geolat: float,
    eps: float,
    hsys: str = "P",
    *,
    sun_declination: float | None = None,
) -> tuple:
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
    :Return: ``(return_code, cusps, ascmc, cusp_speed, ascmc_speed,
        message)``. Cusps contains 12 longitudes in degrees, starting at
        index 0 with house 1, or 36 for Gauquelin, whose sectors are
        numbered clockwise. Cusp_speed contains corresponding speeds in
        degrees per day. Ascmc contains ten values in degrees:

        * 0: ascendant.
        * 1: midheaven (MC).
        * 2: right ascension of the MC (ARMC).
        * 3: vertex.
        * 4: equatorial ascendant.
        * 5: Walter Koch co-ascendant.
        * 6: Michael Munkasey co-ascendant.
        * 7: Munkasey polar ascendant.
        * 8: reserved, currently zero.
        * 9: Sun declination for Sunshine, otherwise zero.

        Ascmc_speed contains ten corresponding speeds in degrees per day,
        with indices 8 and 9 currently zero. Libswe holds solar declination
        fixed for these speeds. The return code is zero on success and
        negative on failure; message contains libswe's warning or error
        text, or an empty string. Polar failures for Placidus, Koch or
        Gauquelin can return Porphyry cusps and speeds with a negative code.
        For Gauquelin, entries after the first 12 are zero on such a
        failure.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...], tuple[float,
        ...], tuple[float, ...], str]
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
    values = []
    for value in (armc, geolat, eps, sun_declination):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("angles must be real numbers")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("angles must be real numbers") from None
        if not _math.isfinite(value):
            raise ValueError("angles must be finite")
        values.append(value)
    armc, geolat, eps, sun_declination = values
    if not -90 <= geolat <= 90:
        raise ValueError("geolat must be between -90 and 90 degrees")
    if hsys in ("I", "i") and not (-24 <= sun_declination <= 24 or sun_declination == 99):
        raise ValueError("sun_declination must be between -24 and 24 degrees or 99")
    initial = (0.0,) * 9 + (sun_declination,)
    code, cusps, ascmc, cusp_speed, ascmc_speed, message = (
        _capi.swe_houses_armc_ex2(armc, geolat, eps, ord(hsys), initial)
    )
    return code, cusps[1:], ascmc, cusp_speed[1:], ascmc_speed, message


def houses_ex(
    tjd_ut: float, geolat: float, geolon: float, hsys: str = "P", flags: int = 0
) -> tuple:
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
    :Param int flags: Libswe flags, default 0. ``SEFLG_SIDEREAL`` selects
        sidereal houses, ``SEFLG_NONUT`` uses the mean equator and equinox
        of date, and ``SEFLG_RADIANS`` requests radians. When no sidereal
        mode has been configured, libswe initializes Fagan/Bradley.
    :Return: ``(return_code, cusps, ascmc)``. Cusps contains 12 longitudes,
        starting with house 1, or 36 clockwise Gauquelin sectors. Ascmc
        contains ascendant, MC, ARMC, vertex, equatorial ascendant, Koch
        co-ascendant, Munkasey co-ascendant, Munkasey polar ascendant,
        reserved zero, and Sunshine solar declination, in that order.
        Angles are degrees unless radians are requested, in which case the
        first eight ascmc values and cusps are radians. Sunshine solar
        declination at index 9 remains degrees. Libswe returns zero on
        success and a negative status on failure; polar failures can return
        Porphyry cusps. This function has no message output.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...]]
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If a numeric argument is non-finite, latitude is
        outside [-90, 90], or the house method is unrecognized.
    :Raises OverflowError: If a numeric argument exceeds its C type range.
    """
    house_name(hsys)
    values = []
    for value in (tjd_ut, geolat, geolon):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("time and geographic coordinates must be real numbers")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("time and geographic coordinates must be real numbers") from None
        if not _math.isfinite(value):
            raise ValueError("time and geographic coordinates must be finite")
        values.append(value)
    tjd_ut, geolat, geolon = values
    if not -90 <= geolat <= 90:
        raise ValueError("geolat must be between -90 and 90 degrees")
    code, cusps, ascmc = _capi.swe_houses_ex(tjd_ut, flags, geolat, geolon, ord(hsys))
    return code, cusps[1:], ascmc


def houses_ex2(
    tjd_ut: float, geolat: float, geolon: float, hsys: str = "P", flags: int = 0
) -> tuple:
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
    :Param int flags: Libswe flags, default 0. ``SEFLG_SIDEREAL`` selects
        sidereal houses, ``SEFLG_NONUT`` uses the mean equator and equinox
        of date, and ``SEFLG_RADIANS`` requests radians. When no sidereal
        mode has been configured, libswe initializes Fagan/Bradley.
    :Return: ``(return_code, cusps, ascmc, cusp_speed, ascmc_speed,
        message)``. Cusps contains 12 longitudes, starting with house 1, or
        36 clockwise Gauquelin sectors. Cusp_speed contains the
        corresponding daily motions. Ascmc contains ascendant, MC, ARMC,
        vertex, equatorial ascendant, Koch co-ascendant, Munkasey
        co-ascendant, Munkasey polar ascendant, reserved zero, and Sunshine
        solar declination, in that order. Ascmc_speed has ten corresponding
        daily motions. Angles and speeds are in degrees and degrees per day
        unless radians are requested, when cusps and the first eight ascmc
        values and their speeds use radians and radians per day. Sunshine
        declination at index 9 remains degrees. Libswe returns zero on
        success and a negative status on failure; polar failures can return
        Porphyry cusps and speeds. Message contains libswe's warning or
        error text, or an empty string.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...], tuple[float,
        ...], tuple[float, ...], str]
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If a numeric argument is non-finite, latitude is
        outside [-90, 90], or the house method is unrecognized.
    :Raises OverflowError: If a numeric argument exceeds its C type range.
    """
    house_name(hsys)
    values = []
    for value in (tjd_ut, geolat, geolon):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("time and geographic coordinates must be real numbers")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("time and geographic coordinates must be real numbers") from None
        if not _math.isfinite(value):
            raise ValueError("time and geographic coordinates must be finite")
        values.append(value)
    tjd_ut, geolat, geolon = values
    if not -90 <= geolat <= 90:
        raise ValueError("geolat must be between -90 and 90 degrees")
    code, cusps, ascmc, cusp_speed, ascmc_speed, message = _capi.swe_houses_ex2(
        tjd_ut, flags, geolat, geolon, ord(hsys)
    )
    return code, cusps[1:], ascmc, cusp_speed[1:], ascmc_speed, message


def jdet_to_utc(tjd_et: float, cal: int = constants.SE_GREG_CAL) -> tuple:
    """Convert a Julian day in Terrestrial Time to UTC calendar fields.

    :Args: float tjd_et, int cal=SE_GREG_CAL

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET).
    :Param int cal: Calendar selector, ``SE_GREG_CAL`` (default) for the
        Gregorian calendar or ``SE_JUL_CAL`` for the Julian calendar.
    :Return: ``(year, month, day, hour, minute, second)``. The first five
        values are integers, and second is a float with fractional seconds.
        During a positive leap second, second can be at least 60 and below
        61. Years use astronomical numbering, with year 0 representing 1
        BCE.
    :Rtype: tuple[int, int, int, int, int, float]
    :Raises TypeError: If the date is not a real number or cal is not an
        integer.
    :Raises ValueError: If the date is non-finite or cal is not a calendar
        code.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe returns UT1 before 1972 and may return UT1 when its leap-second
    table is insufficient. Known leap seconds are built in; additional
    entries can be supplied through seleapsec.txt in the ephemeris path.
    """
    if isinstance(tjd_et, (str, bytes, bytearray)):
        raise TypeError("tjd_et must be a real number")
    try:
        tjd_et = float(tjd_et)
    except (TypeError, ValueError):
        raise TypeError("tjd_et must be a real number") from None
    if not _math.isfinite(tjd_et):
        raise ValueError("tjd_et must be finite")
    cal = _operator.index(cal)
    if cal not in (constants.SE_GREG_CAL, constants.SE_JUL_CAL):
        raise ValueError("cal must be SE_GREG_CAL or SE_JUL_CAL")
    return _capi.swe_jdet_to_utc(tjd_et, cal)


def jdut1_to_utc(tjd_ut: float, cal: int = constants.SE_GREG_CAL) -> tuple:
    """Convert a Julian day in UT1 to UTC calendar fields.

    :Args: float tjd_ut, int cal=SE_GREG_CAL

    :Param float tjd_ut: Finite Julian day in Universal Time (UT1).
    :Param int cal: Calendar selector, ``SE_GREG_CAL`` (default) for the
        Gregorian calendar or ``SE_JUL_CAL`` for the Julian calendar.
    :Return: ``(year, month, day, hour, minute, second)``. The first five
        values are integers, and second is a float with fractional seconds.
        During a positive leap second, second can be at least 60 and below
        61. Years use astronomical numbering, with year 0 representing 1
        BCE.
    :Rtype: tuple[int, int, int, int, int, float]
    :Raises TypeError: If the date is not a real number or cal is not an
        integer.
    :Raises ValueError: If the date is non-finite or cal is not a calendar
        code.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe returns UT1 before 1972 and may return UT1 when its leap-second
    table is insufficient. Known leap seconds are built in; additional
    entries can be supplied through seleapsec.txt in the ephemeris path.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")
    cal = _operator.index(cal)
    if cal not in (constants.SE_GREG_CAL, constants.SE_JUL_CAL):
        raise ValueError("cal must be SE_GREG_CAL or SE_JUL_CAL")
    return _capi.swe_jdut1_to_utc(tjd_ut, cal)


def julday(
    year: int,
    month: int,
    day: int,
    hour: float = 12.0,
    cal: int = constants.SE_GREG_CAL,
) -> float:
    """Calculate the Julian day number for a calendar date.

    :Args: int year, int month, int day, float hour=12.0, int
        cal=SE_GREG_CAL

    :Param int year: Calendar year.
    :Param int month: Calendar month.
    :Param int day: Calendar day.
    :Param float hour: Time of day expressed as decimal hours.
    :Param int cal: Calendar system, either
        :data:`swisseph.constants.SE_GREG_CAL` for the Gregorian calendar or
        :data:`swisseph.constants.SE_JUL_CAL` for the Julian calendar.
    :Return: The Julian day number.
    :Rtype: float
    :Raises ValueError: If *cal* is neither ``SE_GREG_CAL`` nor
        ``SE_JUL_CAL``.
    """
    if cal not in (constants.SE_JUL_CAL, constants.SE_GREG_CAL):
        raise ValueError(
            "cal must be constants.SE_JUL_CAL or constants.SE_GREG_CAL"
        )

    return _capi.swe_julday(year, month, day, hour, cal)


def lat_to_lmt(tjd_lat: float, geolon: float) -> tuple:
    """Convert Local Apparent Time (LAT) to Local Mean Time (LMT).

    :Args: float tjd_lat, float geolon

    :Param float tjd_lat: Finite Julian day in Local Apparent Time (LAT).
    :Param float geolon: Finite geographic longitude in degrees, east
        positive and west negative. Libswe uses it to determine Universal
        Time for evaluating the equation of time.
    :Return: ``(return_code, julian_day, message)``. The Julian day is in
        Local Mean Time (LMT). The nonnegative status and any warning text
        from libswe are preserved; the message is empty if none was
        produced.
    :Rtype: tuple[int, float, str]
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        output is preserved in ``xx`` as a one-item tuple, and the original
        message and status are preserved in ``serr`` and ``return_code``.
    :Raises TypeError: If an argument cannot be converted to a real number.
    :Raises ValueError: If an argument is non-finite.
    :Raises OverflowError: If a numeric argument exceeds the C double range.

    LAT is apparent solar time and LMT is mean solar time. Their difference,
    LAT minus LMT, is the equation of time. Libswe evaluates solar
    positions, so warnings can depend on initialization and the available
    ephemeris. Libswe iterates the calculation and returns the last
    evaluation's status.
    """
    values = []
    for value in (tjd_lat, geolon):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("time and longitude must be real numbers")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("time and longitude must be real numbers") from None
        if not _math.isfinite(value):
            raise ValueError("time and longitude must be finite")
        values.append(value)
    code, result, message = _capi.swe_lat_to_lmt(*values)
    if code < 0:
        raise SwissEphemerisError("lat_to_lmt", code, (result,), message)
    return code, result, message


def lmt_to_lat(tjd_lmt: float, geolon: float) -> tuple:
    """Convert Local Mean Time (LMT) to Local Apparent Time (LAT).

    :Args: float tjd_lmt, float geolon

    :Param float tjd_lmt: Finite Julian day in Local Mean Time (LMT).
    :Param float geolon: Finite geographic longitude in degrees, east
        positive and west negative. Libswe uses it to determine Universal
        Time for evaluating the equation of time.
    :Return: ``(return_code, julian_day, message)``. The Julian day is in
        Local Apparent Time (LAT). The nonnegative status and any warning
        text from libswe are preserved; the message is empty if none was
        produced.
    :Rtype: tuple[int, float, str]
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        output is preserved in ``xx`` as a one-item tuple, and the original
        message and status are preserved in ``serr`` and ``return_code``.
    :Raises TypeError: If an argument cannot be converted to a real number.
    :Raises ValueError: If an argument is non-finite.
    :Raises OverflowError: If a numeric argument exceeds the C double range.

    LAT is apparent solar time and LMT is mean solar time. Their difference,
    LAT minus LMT, is the equation of time. Libswe evaluates solar
    positions, so warnings can depend on initialization and the available
    ephemeris. Libswe evaluates the equation of time at the corresponding
    UT.
    """
    values = []
    for value in (tjd_lmt, geolon):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("time and longitude must be real numbers")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("time and longitude must be real numbers") from None
        if not _math.isfinite(value):
            raise ValueError("time and longitude must be finite")
        values.append(value)
    code, result, message = _capi.swe_lmt_to_lat(*values)
    if code < 0:
        raise SwissEphemerisError("lmt_to_lat", code, (result,), message)
    return code, result, message


def lun_eclipse_how(
    tjd_ut: float,
    geopos=None,
    *,
    flags: int = constants.SEFLG_SWIEPH,
) -> tuple:
    """Calculate lunar eclipse attributes at a given Universal Time.

    :Args: float tjd_ut, sequence or None geopos=None, int
        flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param geopos: None, the default, for geocentric attributes, or a
        sequence of at least three finite numbers: geographic longitude in
        degrees east positive, latitude in degrees north positive from -90
        through 90, and altitude in meters above sea level from -500 through
        25000. Extra items are ignored. A supplied position also gives the
        Moon's azimuth and altitudes.
    :Type geopos: sequence of float or None
    :Param int flags: Keyword-only ephemeris flag mask, defaulting to
        ``SEFLG_SWIEPH``. Libswe removes ``SEFLG_TOPOCTR`` and the JPL
        Horizons approximation flags when calculating eclipse attributes.
    :Return: ``(return_flags, attributes, message)``. The flag mask can
        contain ``SE_ECL_TOTAL``, ``SE_ECL_PARTIAL`` or
        ``SE_ECL_PENUMBRAL``. Zero indicates no eclipse or, for a supplied
        site, that the Moon's apparent altitude is at or below the horizon.
        The message is libswe's warning text or an empty string. Attributes
        contains 20 floats, including:

        * 0: umbral eclipse magnitude.
        * 1: penumbral eclipse magnitude.
        * 4: Moon azimuth in degrees from south toward west.
        * 5: true Moon altitude above the horizon in degrees.
        * 6: apparent refracted Moon altitude in degrees.
        * 7: Moon's angular distance from opposition in degrees.
        * 8: eclipse magnitude, equal to attribute 0.
        * 9 and 10: Saros series and member numbers, or -99999999 if
          unknown.

        Indices 4 through 6 require a position; currently undefined indices
        remain zero. The values and warning text are retained even if the
        return flag is zero.
    :Rtype: tuple[int, tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        exception preserves the status, all attributes in ``xx``, and the
        original message in ``serr``.
    :Raises TypeError: If an argument has an incompatible type or geopos is
        not a sequence containing at least three numbers.
    :Raises ValueError: If time or a geographic coordinate is non-finite,
        latitude is outside [-90, 90], or altitude is outside [-500, 25000].
    :Raises OverflowError: If an argument exceeds its C type range.

    Libswe may change the current tidal acceleration. When a position is
    supplied, libswe sets the current topocentric position and does not
    restore it, including if a later calculation fails.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")
    if geopos is not None:
        try:
            if len(geopos) < 3:
                raise TypeError
            coordinates = (geopos[0], geopos[1], geopos[2])
        except (TypeError, KeyError, IndexError):
            raise TypeError("geopos must be a sequence of at least three items") from None
        values = []
        for value in coordinates:
            if isinstance(value, (str, bytes, bytearray)):
                raise TypeError("geopos coordinates must be real numbers")
            try:
                value = float(value)
            except (TypeError, ValueError):
                raise TypeError("geopos coordinates must be real numbers") from None
            if not _math.isfinite(value):
                raise ValueError("geopos coordinates must be finite")
            values.append(value)
        if not -90 <= values[1] <= 90:
            raise ValueError("geographic latitude must be between -90 and 90 degrees")
        if not -500 <= values[2] <= 25000:
            raise ValueError("altitude must be between -500 and 25000 meters")
        geopos = tuple(values)
    code, attributes, message = _capi.swe_lun_eclipse_how(tjd_ut, flags, geopos)
    if code < 0:
        raise SwissEphemerisError("lun_eclipse_how", code, attributes, message)
    return code, attributes, message


def lun_eclipse_when(
    tjd_start: float,
    *,
    flags: int = constants.SEFLG_SWIEPH,
    eclipse_type: int = 0,
    backwards: bool = False,
) -> tuple:
    """Search globally for a lunar eclipse.

    :Args: float tjd_start, int flags=SEFLG_SWIEPH, int eclipse_type=0, bool
        backwards=False

    :Param float tjd_start: Finite starting Julian day in Universal Time
        (UT).
    :Param int flags: Keyword-only ephemeris flag mask, default
        ``SEFLG_SWIEPH``. Libswe retains the ephemeris selection bits.
    :Param int eclipse_type: Keyword-only mask selecting ``SE_ECL_TOTAL``,
        ``SE_ECL_PARTIAL`` and/or ``SE_ECL_PENUMBRAL``. Zero, the default,
        searches all three types. Annular lunar eclipses do not exist.
    :Param bool backwards: Keyword-only search direction. False, the
        default, searches forward; True searches backward.
    :Return: ``(return_flags, times, message)``. Return_flags identifies the
        eclipse type, and message is libswe's warning text or an empty
        string. Times contains ten Julian days UT:

        * 0: maximum eclipse.
        * 1: unused.
        * 2 and 3: beginning and end of the partial phase.
        * 4 and 5: beginning and end of totality.
        * 6 and 7: beginning and end of the penumbral phase.
        * 8 and 9: unused for this global search.

        Phases that do not occur and unused indices remain zero.
    :Rtype: tuple[int, tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. Its
        status, ten output values and message remain in ``return_code``,
        ``xx`` and ``serr`` respectively.
    :Raises TypeError: If an argument has an incompatible type or
        *backwards* is not a bool.
    :Raises ValueError: If *tjd_start* is non-finite or *eclipse_type* is
        not zero or a combination of the three lunar eclipse type flags.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe can update its tidal acceleration and report ephemeris fallback
    warnings. This search is global and does not test visibility at a site.
    """
    if isinstance(tjd_start, (str, bytes, bytearray)):
        raise TypeError("tjd_start must be a real number")
    try:
        tjd_start = float(tjd_start)
    except (TypeError, ValueError):
        raise TypeError("tjd_start must be a real number") from None
    if not _math.isfinite(tjd_start):
        raise ValueError("tjd_start must be finite")
    eclipse_type = _operator.index(eclipse_type)
    allowed = constants.SE_ECL_TOTAL | constants.SE_ECL_PARTIAL | constants.SE_ECL_PENUMBRAL
    if eclipse_type < 0 or eclipse_type & ~allowed:
        raise ValueError("eclipse_type must contain only lunar eclipse type flags")
    if not isinstance(backwards, bool):
        raise TypeError("backwards must be a bool")
    code, times, message = _capi.swe_lun_eclipse_when(
        tjd_start, flags, eclipse_type, int(backwards)
    )
    if code < 0:
        raise SwissEphemerisError("lun_eclipse_when", code, times, message)
    return code, times, message


def lun_eclipse_when_loc(
    tjd_start: float,
    geopos,
    *,
    flags: int = constants.SEFLG_SWIEPH,
    backwards: bool = False,
) -> tuple:
    """Search for a lunar eclipse visible at a geographic location.

    :Args: float tjd_start, sequence geopos, int flags=SEFLG_SWIEPH, bool
        backwards=False

    :Param float tjd_start: Finite starting Julian day in Universal Time
        (UT).
    :Param geopos: Sequence of at least three finite values: geographic
        longitude in degrees east positive, latitude in degrees north
        positive from -90 through 90, and altitude in meters above sea level
        from -500 through 25000. Additional items are ignored.
    :Type geopos: sequence of float
    :Param int flags: Keyword-only ephemeris flag mask, default
        ``SEFLG_SWIEPH``. Libswe removes JPL Horizons approximation flags.
    :Param bool backwards: Keyword-only search direction. False, the
        default, searches forward; True searches backward.
    :Return: ``(return_flags, times, attributes, message)``. The nonnegative
        flag mask contains eclipse type and visibility bits, including
        ``SE_ECL_VISIBLE`` and flags for maximum, partial, total and
        penumbral phases. The message contains the libswe warning text or an
        empty string. Times has ten Julian days UT:

        * 0: maximum observable eclipse, possibly at moonrise or moonset.
        * 1: unused.
        * 2 and 3: partial phase beginning and end.
        * 4 and 5: total phase beginning and end.
        * 6 and 7: penumbral phase beginning and end.
        * 8 and 9: moonrise and moonset when they occur during the eclipse.

        Unavailable or unobservable phase times are zero. Attributes has 20
        floats describing the local observable maximum:

        * 0 and 1: umbral and penumbral magnitude.
        * 4: Moon azimuth in degrees from south toward west.
        * 5 and 6: true and apparent Moon altitude in degrees.
        * 7: angular distance from opposition in degrees.
        * 8: umbral magnitude, equal to attribute 0.
        * 9 and 10: Saros series and member, or -99999999 if unknown.

        Other attribute indices are currently unused.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the status, times in ``xx``, attributes in
        ``attributes``, and the original message in ``serr``.
    :Raises TypeError: If an argument has an incompatible type, geopos is
        too short, or backwards is not a bool.
    :Raises ValueError: If time or a geographic coordinate is non-finite,
        latitude is outside [-90, 90], or altitude is outside [-500, 25000].
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe sets its topocentric position during the search and may change
    tidal acceleration. These changes persist, including on a later error.
    """
    if isinstance(tjd_start, (str, bytes, bytearray)):
        raise TypeError("tjd_start must be a real number")
    try:
        tjd_start = float(tjd_start)
    except (TypeError, ValueError):
        raise TypeError("tjd_start must be a real number") from None
    if not _math.isfinite(tjd_start):
        raise ValueError("tjd_start must be finite")
    try:
        if len(geopos) < 3:
            raise TypeError
        coordinates = (geopos[0], geopos[1], geopos[2])
    except (TypeError, KeyError, IndexError):
        raise TypeError("geopos must be a sequence of at least three items") from None
    values = []
    for value in coordinates:
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("geopos coordinates must be real numbers")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("geopos coordinates must be real numbers") from None
        if not _math.isfinite(value):
            raise ValueError("geopos coordinates must be finite")
        values.append(value)
    if not -90 <= values[1] <= 90:
        raise ValueError("geographic latitude must be between -90 and 90 degrees")
    if not -500 <= values[2] <= 25000:
        raise ValueError("altitude must be between -500 and 25000 meters")
    if not isinstance(backwards, bool):
        raise TypeError("backwards must be a bool")
    code, times, attributes, message = _capi.swe_lun_eclipse_when_loc(
        tjd_start, flags, tuple(values), int(backwards)
    )
    if code < 0:
        error = SwissEphemerisError("lun_eclipse_when_loc", code, times, message)
        error.attributes = attributes
        raise error
    return code, times, attributes, message


def lun_occult_when_glob(
    tjd_start: float,
    body,
    *,
    flags: int = constants.SEFLG_SWIEPH,
    eclipse_type: int = 0,
    backwards: bool = False,
    one_try: bool = False,
) -> tuple:
    """Search globally for a lunar occultation or solar eclipse.

    :Args: float tjd_start, int or str body, int flags=SEFLG_SWIEPH, int
        eclipse_type=0, bool backwards=False, bool one_try=False

    :Param float tjd_start: Finite starting Julian day in Universal Time
        (UT).
    :Param body: Swiss Ephemeris object identifier, or a nonempty fixed-star
        search string. Use ``SE_SUN`` for a solar eclipse. Star names follow
        swe_fixstar conventions, must not contain NUL and must fit within
        twice ``SE_MAX_STNAME`` UTF-8 bytes.
    :Type body: int or str
    :Param int flags: Keyword-only ephemeris flag mask, default
        ``SEFLG_SWIEPH``. Libswe retains its ephemeris bits.
    :Param int eclipse_type: Keyword-only combination of ``SE_ECL_TOTAL``,
        ``SE_ECL_PARTIAL``, ``SE_ECL_ANNULAR``, ``SE_ECL_ANNULAR_TOTAL``,
        ``SE_ECL_CENTRAL`` and ``SE_ECL_NONCENTRAL``. Zero searches any
        type. Libswe reports incompatible combinations.
    :Param bool backwards: Keyword-only direction, False forward by default.
    :Param bool one_try: Keyword-only choice to examine a single
        conjunction, default False. Libswe receives ``SE_ECL_ONE_TRY`` in
        its direction argument, not in the ephemeris flags.
    :Return: ``(return_flags, times, star_name, message)``. Times has ten
        Julian days UT; star_name is the post-call name or None for a
        numbered object; return_flags describes the type and centrality;
        message is the warning text or an empty string. In one-try mode a
        zero code can mean no occultation, with times[0] suitable for the
        next search.

        * 0: maximum occultation; 1: local apparent noon.
        * 2 and 3: occultation beginning and end.
        * 4 and 5: totality beginning and end.
        * 6 and 7: central line beginning and end.
        * 8 and 9: annular-total transition times, currently not
          implemented.

        Dates not written by libswe are initialized to zero.
    :Rtype: tuple[int, tuple[float, ...], str or None, str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the status, dates in ``xx``, returned name in
        ``star``, and message in ``serr``.
    :Raises TypeError: If an argument has an incompatible type, or backwards
        or one_try is not a bool.
    :Raises ValueError: If tjd_start is non-finite, body is an empty star
        name, or eclipse_type contains unrecognized bits.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    A search without one_try may be long or reach the end of available
    ephemerides. Libswe may update its tidal acceleration and other state.
    """
    if isinstance(tjd_start, (str, bytes, bytearray)):
        raise TypeError("tjd_start must be a real number")
    try:
        tjd_start = float(tjd_start)
    except (TypeError, ValueError):
        raise TypeError("tjd_start must be a real number") from None
    if not _math.isfinite(tjd_start):
        raise ValueError("tjd_start must be finite")
    if isinstance(body, str):
        if not body:
            raise ValueError("body must not be an empty star name")
        ipl, star = 0, body
    else:
        ipl, star = _operator.index(body), ""
    eclipse_type = _operator.index(eclipse_type)
    allowed = (constants.SE_ECL_TOTAL | constants.SE_ECL_PARTIAL |
               constants.SE_ECL_ANNULAR | constants.SE_ECL_ANNULAR_TOTAL |
               constants.SE_ECL_CENTRAL | constants.SE_ECL_NONCENTRAL)
    if eclipse_type < 0 or eclipse_type & ~allowed:
        raise ValueError("eclipse_type contains unrecognized bits")
    if not isinstance(backwards, bool) or not isinstance(one_try, bool):
        raise TypeError("backwards and one_try must be bools")
    direction = int(backwards) | (constants.SE_ECL_ONE_TRY if one_try else 0)
    code, star_out, times, message = _capi.swe_lun_occult_when_glob(
        tjd_start, ipl, star, flags, eclipse_type, direction
    )
    star_out = star_out if star else None
    if code < 0:
        error = SwissEphemerisError("lun_occult_when_glob", code, times, message)
        error.star = star_out
        raise error
    return code, times, star_out, message


def lun_occult_when_loc(
    tjd_start: float,
    body,
    geopos,
    *,
    flags: int = constants.SEFLG_SWIEPH,
    backwards: bool = False,
    one_try: bool = False,
) -> tuple:
    """Search for a lunar occultation visible at a geographic location.

    :Args: float tjd_start, int or str body, sequence geopos, int
        flags=SEFLG_SWIEPH, bool backwards=False, bool one_try=False

    :Param float tjd_start: Finite starting Julian day in Universal Time
        (UT).
    :Param body: Swiss Ephemeris object identifier or nonempty fixed-star
        search string. Use ``SE_SUN`` for a solar eclipse. Star names follow
        swe_fixstar conventions, must not contain NUL and must fit within
        twice ``SE_MAX_STNAME`` UTF-8 bytes.
    :Type body: int or str
    :Param geopos: Sequence of at least three finite values: geographic
        longitude in degrees east positive, latitude in degrees north
        positive from -90 through 90, and altitude in meters above sea level
        from -500 through 25000. Additional items are ignored.
    :Type geopos: sequence of float
    :Param int flags: Keyword-only ephemeris flag mask, default
        ``SEFLG_SWIEPH``. Libswe retains its ephemeris bits.
    :Param bool backwards: Keyword-only direction, False forward by default.
    :Param bool one_try: Keyword-only choice to examine one conjunction,
        default False. Libswe receives ``SE_ECL_ONE_TRY`` in its direction
        argument, not in the ephemeris flags.
    :Return: ``(return_flags, times, attributes, star_name, message)``.
        Star_name is the post-call name or None for a numbered object. The
        flags describe eclipse type and visibility; message is the original
        warning text or an empty string. In one-try mode a zero code can
        mean no occultation, with times[0] suitable for a subsequent search.
        Times has ten Julian days UT for an event:

        * 0: maximum occultation; 1 through 4: first through fourth
          contacts.
        * 5 and 6: sunrise and sunset if during the occultation.
        * 7 through 9: currently unused.

        Attributes has 20 floats describing the event at maximum:

        * 0: magnitude, fraction of object diameter covered by the Moon.
        * 1: ratio of lunar diameter to object diameter.
        * 2: obscuration, fraction of the object disc covered.
        * 3: core shadow diameter in km.
        * 4: object azimuth in degrees from south toward west.
        * 5 and 6: true and apparent object altitude in degrees.
        * 7: angular separation of Moon and object in degrees.

        Unwritten values are initialized to zero by CAPI.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...], str or None,
        str]
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        exception preserves the status, dates in ``xx``, attributes in
        ``attributes``, returned name in ``star``, and message in ``serr``.
    :Raises TypeError: If an argument has an incompatible type, geopos is
        too short, or backwards or one_try is not a bool.
    :Raises ValueError: If an input is non-finite, body is an empty star
        name, latitude is outside [-90, 90], or altitude is outside [-500,
        25000].
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Searches without one_try may be long or reach the end of the ephemeris.
    Libswe sets its topocentric position and may change tidal acceleration;
    these changes persist, including after a later error.
    """
    if isinstance(tjd_start, (str, bytes, bytearray)):
        raise TypeError("tjd_start must be a real number")
    try:
        tjd_start = float(tjd_start)
    except (TypeError, ValueError):
        raise TypeError("tjd_start must be a real number") from None
    if not _math.isfinite(tjd_start):
        raise ValueError("tjd_start must be finite")
    if isinstance(body, str):
        if not body:
            raise ValueError("body must not be an empty star name")
        ipl, star = 0, body
    else:
        ipl, star = _operator.index(body), ""
    try:
        if len(geopos) < 3:
            raise TypeError
        coordinates = (geopos[0], geopos[1], geopos[2])
    except (TypeError, KeyError, IndexError):
        raise TypeError("geopos must be a sequence of at least three items") from None
    values = []
    for value in coordinates:
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("geopos coordinates must be real numbers")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("geopos coordinates must be real numbers") from None
        if not _math.isfinite(value):
            raise ValueError("geopos coordinates must be finite")
        values.append(value)
    if not -90 <= values[1] <= 90:
        raise ValueError("geographic latitude must be between -90 and 90 degrees")
    if not -500 <= values[2] <= 25000:
        raise ValueError("altitude must be between -500 and 25000 meters")
    if not isinstance(backwards, bool) or not isinstance(one_try, bool):
        raise TypeError("backwards and one_try must be bools")
    direction = int(backwards) | (constants.SE_ECL_ONE_TRY if one_try else 0)
    code, star_out, times, attributes, message = _capi.swe_lun_occult_when_loc(
        tjd_start, ipl, star, flags, tuple(values), direction
    )
    star_out = star_out if star else None
    if code < 0:
        error = SwissEphemerisError("lun_occult_when_loc", code, times, message)
        error.attributes = attributes
        error.star = star_out
        raise error
    return code, times, attributes, star_out, message



def lun_occult_where(
    tjd_ut: float, body, *, flags: int = constants.SEFLG_SWIEPH
) -> tuple:
    """Find where a lunar occultation is central or maximal at a given time.

    :Args: float tjd_ut, int or str body, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param body: Swiss Ephemeris object identifier or nonempty fixed-star
        search string. Use ``SE_SUN`` for a solar eclipse. Star names follow
        swe_fixstar conventions, must contain no NUL and fit within twice
        ``SE_MAX_STNAME`` UTF-8 bytes.
    :Type body: int or str
    :Param int flags: Keyword-only ephemeris flags, default
        ``SEFLG_SWIEPH``. Libswe retains only ephemeris bits.
    :Return: ``(return_flags, geopos, attributes, star_name, message)``.
        Star_name is the post-call name or None for a numbered object;
        message is the libswe warning or empty string. Return flags describe
        eclipse type (``SE_ECL_TOTAL``, ``SE_ECL_ANNULAR`` or
        ``SE_ECL_PARTIAL``) and centrality (``SE_ECL_CENTRAL`` or
        ``SE_ECL_NONCENTRAL``). Zero means there is no occultation at this
        time.

        Geopos contains ten floats: 0 and 1 are geographic longitude (east
        positive) and latitude (north positive), in degrees, of the central
        or maximum point when an occultation occurs. When the return code is
        zero, these coordinates need not describe an occultation. Indices 2
        through 9 are currently not calculated.

        Attributes contains 20 floats at the computed location and time:

        * 0: magnitude, fraction of object diameter covered by the Moon.
        * 1: ratio of lunar diameter to object diameter.
        * 2: obscuration, fraction of object disc covered by the Moon.
        * 3: core shadow diameter in km.
        * 4: object azimuth in degrees from south toward west.
        * 5 and 6: true and apparent object altitude in degrees.
        * 7: angular separation of Moon and object in degrees.
        * 8: NASA magnitude for a solar eclipse.
        * 9 and 10: solar eclipse Saros series and member, or -99999999
          when unavailable.
        * 11 through 19: currently unused.

        Values not written by libswe are initialized to zero.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...], str or None,
        str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the position in ``xx``, attributes in
        ``attributes``, returned name in ``star``, status and message.
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If tjd_ut is non-finite or body is an empty star
        name, contains NUL, or exceeds the UTF-8 byte limit.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe sets its topocentric position and may change tidal acceleration;
    these changes persist, including after a later error.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")
    if isinstance(body, str):
        if not body:
            raise ValueError("body must not be an empty star name")
        ipl, star = 0, body
    else:
        ipl, star = _operator.index(body), ""
    code, star_out, geopos, attributes, message = _capi.swe_lun_occult_where(
        tjd_ut, ipl, star, flags
    )
    star_out = star_out if star else None
    if code < 0:
        error = SwissEphemerisError("lun_occult_where", code, geopos, message)
        error.attributes = attributes
        error.star = star_out
        raise error
    return code, geopos, attributes, star_out, message


def mooncross(
    longitude: float, tjd_et: float, *, flags: int = constants.SEFLG_SWIEPH
) -> tuple:
    """Find the next lunar longitude crossing in Terrestrial Time.

    :Args: float longitude, float tjd_et, int flags=SEFLG_SWIEPH

    :Param float longitude: Finite target ecliptic longitude in degrees, or
        right ascension in degrees with ``SEFLG_EQUATORIAL``. Angular
        differences are normalized to a full revolution.
    :Param float tjd_et: Finite starting Julian day in Terrestrial Time
        (TT), historically called Ephemeris Time (ET). The search is
        forward.
    :Param int flags: Keyword-only calculation flags, default
        ``SEFLG_SWIEPH``. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT``,
        ``SEFLG_SIDEREAL`` and ``SEFLG_EQUATORIAL`` affect the position.
        Sidereal calculations use the configured sidereal mode. Libswe adds
        ``SEFLG_SPEED``; Cartesian and radian flags are rejected because the
        search uses angular coordinates and speed in degrees.
    :Return: ``(jd_cross, message)``: the crossing Julian day in TT and the
        original libswe warning or an empty string. Libswe documents a
        precision of one milliarcsecond in the returned angular position.
    :Rtype: tuple[float, str]
    :Raises SwissEphemerisError: If libswe returns a date before tjd_et. The
        exception preserves that date in ``xx`` and the message in ``serr``;
        its ``return_code`` is the synthetic value -1 because libswe does
        not return a separate status code.
    :Raises TypeError: If an argument cannot be converted to its C type.
    :Raises ValueError: If longitude or tjd_et is non-finite or too large
        for a finite C double, or flags request Cartesian or radian
        coordinates.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe iterates without a fixed iteration limit.
    """
    values = []
    for name, value in (("longitude", longitude), ("tjd_et", tjd_et)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    longitude, tjd_et = values
    flags = _operator.index(flags)
    if flags & (constants.SEFLG_XYZ | constants.SEFLG_RADIANS):
        raise ValueError("flags must request angular coordinates in degrees")
    crossing, message = _capi.swe_mooncross(longitude, tjd_et, flags)
    if crossing < tjd_et:
        raise SwissEphemerisError("mooncross", -1, (crossing,), message)
    return crossing, message


def mooncross_node(tjd_et: float, *, flags: int = constants.SEFLG_SWIEPH) -> tuple:
    """Find the next lunar crossing of the ecliptic in Terrestrial Time.

    :Args: float tjd_et, int flags=SEFLG_SWIEPH

    :Param float tjd_et: Finite starting Julian day in Terrestrial Time
        (TT), historically called Ephemeris Time (ET). The search is
        forward.
    :Param int flags: Keyword-only calculation flags, default
        ``SEFLG_SWIEPH``. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT`` and
        ``SEFLG_SIDEREAL`` affect the position; sidereal calculations use
        the configured sidereal mode. Libswe adds ``SEFLG_SPEED``.
        Equatorial, Cartesian and radian flags are rejected: the search uses
        ecliptic longitude, latitude and speed in degrees.
    :Return: ``(jd_cross, longitude, latitude, message)``. The crossing is a
        Julian day in TT. Longitude and latitude give the Moon's ecliptic
        position in degrees, with latitude within one milliarcsecond of
        zero. Message is the original libswe warning or an empty string.
    :Rtype: tuple[float, float, float, str]
    :Raises SwissEphemerisError: If libswe returns a date before tjd_et. The
        exception preserves the date and coordinates in ``xx`` and the
        message in ``serr``. Its ``return_code`` is the synthetic value -1:
        libswe does not return a separate status code.
    :Raises TypeError: If an argument cannot be converted to its C type.
    :Raises ValueError: If tjd_et is non-finite or too large for a finite C
        double, or flags request equatorial, Cartesian or radian
        coordinates.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe compares the starting latitude with daily samples beginning one
    day later, then refines a sign change. Its loops have no fixed iteration
    limit.
    """
    if isinstance(tjd_et, (str, bytes, bytearray)):
        raise TypeError("tjd_et must be a real number")
    try:
        tjd_et = float(tjd_et)
    except (TypeError, ValueError):
        raise TypeError("tjd_et must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_et must be finite") from None
    if not _math.isfinite(tjd_et):
        raise ValueError("tjd_et must be finite")
    flags = _operator.index(flags)
    if flags & (constants.SEFLG_EQUATORIAL | constants.SEFLG_XYZ |
                constants.SEFLG_RADIANS):
        raise ValueError("flags must request ecliptic coordinates in degrees")
    crossing, longitude, latitude, message = _capi.swe_mooncross_node(tjd_et, flags)
    if crossing < tjd_et:
        raise SwissEphemerisError(
            "mooncross_node", -1, (crossing, longitude, latitude), message
        )
    return crossing, longitude, latitude, message


def mooncross_node_ut(tjd_ut: float, *, flags: int = constants.SEFLG_SWIEPH) -> tuple:
    """Find the next lunar crossing of the ecliptic in Universal Time.

    :Args: float tjd_ut, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite starting Julian day in Universal Time (UT).
        The search is forward.
    :Param int flags: Keyword-only calculation flags, default
        ``SEFLG_SWIEPH``. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT`` and
        ``SEFLG_SIDEREAL`` affect the position; sidereal calculations use
        the configured sidereal mode. Libswe adds ``SEFLG_SPEED``.
        Equatorial, Cartesian and radian flags are rejected: the search uses
        ecliptic longitude, latitude and speed in degrees.
    :Return: ``(jd_cross, longitude, latitude, message)``. The crossing is a
        Julian day in UT. Longitude and latitude give the Moon's ecliptic
        position in degrees, with latitude within one milliarcsecond of
        zero. Message is the original libswe warning or an empty string.
    :Rtype: tuple[float, float, float, str]
    :Raises SwissEphemerisError: If libswe returns a date before tjd_ut. The
        exception preserves the date and coordinates in ``xx`` and the
        message in ``serr``. Its ``return_code`` is the synthetic value -1:
        libswe does not return a separate status code.
    :Raises TypeError: If an argument cannot be converted to its C type.
    :Raises ValueError: If tjd_ut is non-finite or too large for a finite C
        double, or flags request equatorial, Cartesian or radian
        coordinates.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe compares the starting latitude with daily samples beginning one
    day later, then refines a sign change. Its loops have no fixed iteration
    limit.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_ut must be finite") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")
    flags = _operator.index(flags)
    if flags & (constants.SEFLG_EQUATORIAL | constants.SEFLG_XYZ |
                constants.SEFLG_RADIANS):
        raise ValueError("flags must request ecliptic coordinates in degrees")
    crossing, longitude, latitude, message = _capi.swe_mooncross_node_ut(tjd_ut, flags)
    if crossing < tjd_ut:
        raise SwissEphemerisError(
            "mooncross_node_ut", -1, (crossing, longitude, latitude), message
        )
    return crossing, longitude, latitude, message


def mooncross_ut(
    longitude: float, tjd_ut: float, *, flags: int = constants.SEFLG_SWIEPH
) -> tuple:
    """Find the next lunar longitude crossing in Universal Time.

    :Args: float longitude, float tjd_ut, int flags=SEFLG_SWIEPH

    :Param float longitude: Finite target ecliptic longitude in degrees, or
        right ascension in degrees with ``SEFLG_EQUATORIAL``. Angular
        differences are normalized to a full revolution.
    :Param float tjd_ut: Finite starting Julian day in Universal Time (UT).
        The search is forward.
    :Param int flags: Keyword-only calculation flags, default
        ``SEFLG_SWIEPH``. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT``,
        ``SEFLG_SIDEREAL`` and ``SEFLG_EQUATORIAL`` affect the position.
        Sidereal calculations use the configured sidereal mode. Libswe adds
        ``SEFLG_SPEED``; Cartesian and radian flags are rejected because the
        search uses angular coordinates and speed in degrees.
    :Return: ``(jd_cross, message)``: the crossing Julian day in UT and the
        original libswe warning or an empty string. Libswe documents a
        precision of one milliarcsecond in the returned angular position.
    :Rtype: tuple[float, str]
    :Raises SwissEphemerisError: If libswe returns a date before tjd_ut. The
        exception preserves that date in ``xx`` and the message in ``serr``;
        its ``return_code`` is the synthetic value -1 because libswe does
        not return a separate status code.
    :Raises TypeError: If an argument cannot be converted to its C type.
    :Raises ValueError: If longitude or tjd_ut is non-finite or too large
        for a finite C double, or flags request Cartesian or radian
        coordinates.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe iterates without a fixed iteration limit.
    """
    values = []
    for name, value in (("longitude", longitude), ("tjd_ut", tjd_ut)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    longitude, tjd_ut = values
    flags = _operator.index(flags)
    if flags & (constants.SEFLG_XYZ | constants.SEFLG_RADIANS):
        raise ValueError("flags must request angular coordinates in degrees")
    crossing, message = _capi.swe_mooncross_ut(longitude, tjd_ut, flags)
    if crossing < tjd_ut:
        raise SwissEphemerisError("mooncross_ut", -1, (crossing,), message)
    return crossing, message


def nod_aps(
    tjd_et: float,
    body: int,
    *,
    method: int = constants.SE_NODBIT_MEAN,
    flags: int = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> tuple:
    """Calculate orbital nodes and apsides for a body.

    :Args: float tjd_et, int body, int method=SE_NODBIT_MEAN, int
        flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET).
    :Param int body: Swiss Ephemeris identifier of a planet or the Moon, or
        ``SE_AST_OFFSET`` plus an asteroid catalog number. Libswe rejects
        lunar nodes and apsides and other unsupported identifiers; for the
        Sun it computes points associated with the Earth orbit.
    :Param int method: Keyword-only method bits, default ``SE_NODBIT_MEAN``.
        Zero or MEAN selects mean points for the Moon and Mercury through
        Neptune and osculating points for other supported bodies.
        ``SE_NODBIT_OSCU`` selects osculating points; ``SE_NODBIT_OSCU_BAR``
        uses barycentric osculating orbits for planets beyond Jupiter. MEAN
        combined with OSCU_BAR retains mean
        points where available. Combine ``SE_NODBIT_FOPOINT`` with a method
        to return the second orbital focus instead of the aphelion.
    :Param int flags: Keyword-only calculation flags, default ``SEFLG_SWIEPH
        | SEFLG_SPEED``. As with calc, flags select ephemeris, observer,
        reference frame, coordinate representation and speeds. Results are
        geocentric by default; heliocentric and topocentric flags change the
        observer. ``SEFLG_SPEED`` requests velocity components.
    :Return: ``(code, ascending, descending, periapsis, apoapsis,
        message)``. Each position is a six-float tuple. The fourth position
        is the second focus when FOPOINT is set. Code is 0 on success, not a
        mask of flags; message is the original libswe warning or an empty
        string.

        Each tuple normally contains longitude and latitude in degrees,
        distance in astronomical units (AU), followed by their speeds in
        degrees/day, degrees/day and AU/day. Speeds are zero unless SPEED is
        set. EQUATORIAL replaces longitude and latitude with right ascension
        and declination; RADIANS uses radians and radians/day for angles and
        their rates; XYZ yields Cartesian x, y, z in AU and speeds in
        AU/day. With J2000, points on the ecliptic of date are expressed in
        J2000 coordinates; the flag does not change the plane defining the
        nodes.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...], tuple[float,
        ...], tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the four six-float tuples in ``xx``, the code in
        ``return_code``, and the original message in ``serr``.
    :Raises TypeError: If the date is textual or cannot be converted to a
        real number, or body, flags or method is not an integer.
    :Raises ValueError: If the date is non-finite or too large for a C
        double.
    :Raises OverflowError: If body, flags or method exceeds the C integer
        range.
    """
    if isinstance(tjd_et, (str, bytes, bytearray)):
        raise TypeError("tjd_et must be a real number")
    try:
        tjd_et = float(tjd_et)
    except (TypeError, ValueError):
        raise TypeError("tjd_et must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_et must be finite") from None
    if not _math.isfinite(tjd_et):
        raise ValueError("tjd_et must be finite")
    code, asc, desc, peri, aphe, message = _capi.swe_nod_aps(
        tjd_et, body, flags, method
    )
    positions = (asc, desc, peri, aphe)
    if code < 0:
        raise SwissEphemerisError("nod_aps", code, positions, message)
    return code, asc, desc, peri, aphe, message


def nod_aps_ut(
    tjd_ut: float,
    body: int,
    *,
    method: int = constants.SE_NODBIT_MEAN,
    flags: int = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> tuple:
    """Calculate orbital nodes and apsides for a body.

    :Args: float tjd_ut, int body, int method=SE_NODBIT_MEAN, int
        flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param int body: Swiss Ephemeris identifier of a planet or the Moon, or
        ``SE_AST_OFFSET`` plus an asteroid catalog number. Libswe rejects
        lunar nodes and apsides and other unsupported identifiers; for the
        Sun it computes points associated with the Earth orbit.
    :Param int method: Keyword-only method bits, default ``SE_NODBIT_MEAN``.
        Zero or MEAN selects mean points for the Moon and Mercury through
        Neptune and osculating points for other supported bodies.
        ``SE_NODBIT_OSCU`` selects osculating points; ``SE_NODBIT_OSCU_BAR``
        uses barycentric osculating orbits for planets beyond Jupiter. MEAN
        combined with OSCU_BAR retains mean
        points where available. Combine ``SE_NODBIT_FOPOINT`` with a method
        to return the second orbital focus instead of the aphelion.
    :Param int flags: Keyword-only calculation flags, default ``SEFLG_SWIEPH
        | SEFLG_SPEED``. As with calc, flags select ephemeris, observer,
        reference frame, coordinate representation and speeds. Results are
        geocentric by default; heliocentric and topocentric flags change the
        observer. ``SEFLG_SPEED`` requests velocity components.
    :Return: ``(code, ascending, descending, periapsis, apoapsis,
        message)``. Each position is a six-float tuple. The fourth position
        is the second focus when FOPOINT is set. Code is 0 on success, not a
        mask of flags; message is the original libswe warning or an empty
        string.

        Each tuple normally contains longitude and latitude in degrees,
        distance in astronomical units (AU), followed by their speeds in
        degrees/day, degrees/day and AU/day. Speeds are zero unless SPEED is
        set. EQUATORIAL replaces longitude and latitude with right ascension
        and declination; RADIANS uses radians and radians/day for angles and
        their rates; XYZ yields Cartesian x, y, z in AU and speeds in
        AU/day. With J2000, points on the ecliptic of date are expressed in
        J2000 coordinates; the flag does not change the plane defining the
        nodes.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...], tuple[float,
        ...], tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the four six-float tuples in ``xx``, the code in
        ``return_code``, and the original message in ``serr``.
    :Raises TypeError: If the date is textual or cannot be converted to a
        real number, or body, flags or method is not an integer.
    :Raises ValueError: If the date is non-finite or too large for a C
        double.
    :Raises OverflowError: If body, flags or method exceeds the C integer
        range.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_ut must be finite") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")
    code, asc, desc, peri, aphe, message = _capi.swe_nod_aps_ut(
        tjd_ut, body, flags, method
    )
    positions = (asc, desc, peri, aphe)
    if code < 0:
        raise SwissEphemerisError("nod_aps_ut", code, positions, message)
    return code, asc, desc, peri, aphe, message


def orbit_max_min_true_distance(
    tjd_et: float, body: int, *, flags: int = constants.SEFLG_SWIEPH
) -> tuple:
    """Calculate maximum, minimum and current orbital distances.

    :Args: float tjd_et, int body, int flags=SEFLG_SWIEPH

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET), at which the osculating
        orbits are calculated.
    :Param int body: Swiss Ephemeris identifier of a planet, the Sun or
        Moon, or ``SE_AST_OFFSET`` plus an asteroid catalog number.
        Unsupported identifiers produce a libswe error. For the Sun, libswe
        uses the Earth-Moon barycentre's orbit; the Moon is handled
        separately using its geocentric orbital elements.
    :Param int flags: Keyword-only ephemeris selection, default
        ``SEFLG_SWIEPH``, optionally combined with ``SEFLG_HELCTR`` or
        ``SEFLG_BARYCTR``. Libswe retains those bits and ignores others.
        With neither center flag, planetary calculations compare the body's
        orbit with that of the Earth-Moon barycentre.
    :Return: ``(code, dmax, dmin, dtrue, message)``. The first two floats
        are estimated maximum and minimum distances, and the third is the
        current distance derived from the osculating elements. All are in
        astronomical units (AU). Code is the libswe status, normally zero on
        success, not a mask of effective flags; message is the original
        warning or an empty string.
    :Rtype: tuple[int, float, float, float, str]
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        exception preserves the three distances in ``xx``, the status in
        ``return_code`` and the original message in ``serr``.
    :Raises TypeError: If the date is textual or cannot be converted to a
        real number, or body or flags is not an integer.
    :Raises ValueError: If the date is non-finite or too large for a C
        double.
    :Raises OverflowError: If body or flags exceeds the C integer range.

    These extrema describe instantaneous osculating ellipses, not all future
    distances. The geocentric calculation compares all positions on the body
    and Earth-Moon barycentre ellipses. It is relatively expensive, and the
    search can rarely miss the global minimum.
    """
    if isinstance(tjd_et, (str, bytes, bytearray)):
        raise TypeError("tjd_et must be a real number")
    try:
        tjd_et = float(tjd_et)
    except (TypeError, ValueError):
        raise TypeError("tjd_et must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_et must be finite") from None
    if not _math.isfinite(tjd_et):
        raise ValueError("tjd_et must be finite")
    code, dmax, dmin, dtrue, message = _capi.swe_orbit_max_min_true_distance(
        tjd_et, body, flags
    )
    if code < 0:
        raise SwissEphemerisError(
            "orbit_max_min_true_distance", code, (dmax, dmin, dtrue), message
        )
    return code, dmax, dmin, dtrue, message


def pheno(
    tjd_et: float, body: int, *, flags: int = constants.SEFLG_SWIEPH
) -> tuple:
    """Calculate planetary phenomena.

    :Args: float tjd_et, int body, int flags=SEFLG_SWIEPH

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET).
    :Param int body: Swiss Ephemeris identifier of the Sun, Moon, a planet
        or an asteroid (``SE_AST_OFFSET`` plus its catalog number). Libswe
        may reject unsupported bodies or report unavailable ephemeris data.
    :Param int flags: Keyword-only calculation mask, default
        ``SEFLG_SWIEPH``. In addition to ephemeris bits, libswe retains
        ``SEFLG_TRUEPOS``, ``SEFLG_J2000``, ``SEFLG_NONUT``,
        ``SEFLG_NOGDEFL``, ``SEFLG_NOABERR`` and ``SEFLG_TOPOCTR``.
        Topocentric calculations require an observer set with ``set_topo``.
        Although older documentation mentions ``SEFLG_HELCTR``, the current
        implementation masks it out.
    :Return: ``(return_flags, attributes, message)``. The nonnegative flags
        include the effective ephemeris selection after any fallback;
        message is the original libswe warning or an empty string.
        Attributes is a 20-float tuple:

        * 0: phase angle, observer-body-Sun, in degrees.
        * 1: illuminated fraction of the disc, dimensionless.
        * 2: angular elongation from the Sun in degrees.
        * 3: apparent disc diameter in degrees.
        * 4: apparent visual magnitude.
        * 5: lunar horizontal parallax in degrees; with ``SEFLG_TOPOCTR``,
          the topocentric parallax calculated for the configured observer.
        * 6 through 19: currently unused.

        The lunar magnitude is an approximation based on phase and distance.
    :Rtype: tuple[int, tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves all 20 attributes in ``xx``, the code in
        ``return_code`` and the original message in ``serr``.
    :Raises TypeError: If the date is textual or cannot be converted to a
        real number, or body or flags is not an integer.
    :Raises ValueError: If the date is non-finite or too large for a C
        double.
    :Raises OverflowError: If body or flags exceeds the C integer range.
    """
    if isinstance(tjd_et, (str, bytes, bytearray)):
        raise TypeError("tjd_et must be a real number")
    try:
        tjd_et = float(tjd_et)
    except (TypeError, ValueError):
        raise TypeError("tjd_et must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_et must be finite") from None
    if not _math.isfinite(tjd_et):
        raise ValueError("tjd_et must be finite")
    code, attributes, message = _capi.swe_pheno(tjd_et, body, flags)
    if code < 0:
        raise SwissEphemerisError("pheno", code, attributes, message)
    return code, attributes, message


def pheno_ut(
    tjd_ut: float, body: int, *, flags: int = constants.SEFLG_SWIEPH
) -> tuple:
    """Calculate planetary phenomena.

    :Args: float tjd_ut, int body, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param int body: Swiss Ephemeris identifier of the Sun, Moon, a planet
        or an asteroid (``SE_AST_OFFSET`` plus its catalog number). Libswe
        may reject unsupported bodies or report unavailable ephemeris data.
    :Param int flags: Keyword-only calculation mask, default
        ``SEFLG_SWIEPH``. In addition to ephemeris bits, libswe retains
        ``SEFLG_TRUEPOS``, ``SEFLG_J2000``, ``SEFLG_NONUT``,
        ``SEFLG_NOGDEFL``, ``SEFLG_NOABERR`` and ``SEFLG_TOPOCTR``.
        Topocentric calculations require an observer set with ``set_topo``.
        Although older documentation mentions ``SEFLG_HELCTR``, the current
        implementation masks it out.
    :Return: ``(return_flags, attributes, message)``. The nonnegative flags
        include the effective ephemeris selection after any fallback;
        message is the original libswe warning or an empty string.
        Attributes is a 20-float tuple:

        * 0: phase angle, observer-body-Sun, in degrees.
        * 1: illuminated fraction of the disc, dimensionless.
        * 2: angular elongation from the Sun in degrees.
        * 3: apparent disc diameter in degrees.
        * 4: apparent visual magnitude.
        * 5: lunar horizontal parallax in degrees; with ``SEFLG_TOPOCTR``,
          the topocentric parallax calculated for the configured observer.
        * 6 through 19: currently unused.

        The lunar magnitude is an approximation based on phase and distance.
    :Rtype: tuple[int, tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves all 20 attributes in ``xx``, the code in
        ``return_code`` and the original message in ``serr``.
    :Raises TypeError: If the date is textual or cannot be converted to a
        real number, or body or flags is not an integer.
    :Raises ValueError: If the date is non-finite or too large for a C
        double.
    :Raises OverflowError: If body or flags exceeds the C integer range.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_ut must be finite") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")
    code, attributes, message = _capi.swe_pheno_ut(tjd_ut, body, flags)
    if code < 0:
        raise SwissEphemerisError("pheno_ut", code, attributes, message)
    return code, attributes, message


def rad_midp(start: float, end: float) -> float:
    """Return the midpoint of the shortest directed arc between two angles.

    :Args: float start, float end

    :Param float start: Finite starting position in radians; it need not be
        normalized to one revolution.
    :Param float end: Finite ending position in radians; it need not be
        normalized. Libswe selects the shortest directed arc from start to
        end.
    :Return: Midpoint in radians, normalized to one revolution. Libswe first
        converts the positions to degrees and chooses the signed difference
        in [-180, 180), then converts the normalized midpoint back to
        radians. At exact opposition the difference is -180 degrees:
        consequently ``rad_midp(0, pi)`` is 3*pi/2 and ``rad_midp(pi, 0)``
        is pi/2. Degree normalization replaces a remainder whose absolute
        value is below 1e-13 degrees with zero.
    :Rtype: float
    :Raises TypeError: If start or end is textual or not a real number.
    :Raises ValueError: If start or end is non-finite or too large for a C
        double.
    """
    values = []
    for name, value in (("start", start), ("end", end)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    start, end = values
    return _capi.swe_rad_midp(end, start)


def radnorm(angle: float) -> float:
    """Normalize an angle in radians to one complete revolution.

    :Args: float angle

    :Param float angle: Finite angle in radians; negative values and
        multiple revolutions are accepted.
    :Return: Equivalent angle in radians, normally in [0, 2*pi). Libswe
        replaces a remainder strictly smaller than 1e-13 radians in absolute
        value with positive zero before correcting a negative remainder.
    :Rtype: float
    :Raises TypeError: If angle is textual or cannot be converted to a real
        number.
    :Raises ValueError: If angle is non-finite or too large for a C double.
    """
    if isinstance(angle, (str, bytes, bytearray)):
        raise TypeError("angle must be a real number")
    try:
        angle = float(angle)
    except (TypeError, ValueError):
        raise TypeError("angle must be a real number") from None
    except OverflowError:
        raise ValueError("angle must be finite") from None
    if not _math.isfinite(angle):
        raise ValueError("angle must be finite")
    return _capi.swe_radnorm(angle)


def refrac(altitude: float, pressure: float, temperature: float, direction: int) -> float:
    """Convert between true and apparent altitude using atmospheric refraction.

    :Args: float altitude, float pressure, float temperature, int direction

    :Param float altitude: Finite input altitude between -90 and 90 degrees
        above the geometric horizon, the plane perpendicular to gravity. It
        is true or apparent according to direction.
    :Param float pressure: Finite atmospheric pressure at the observer in
        millibars (hPa), at least zero. Zero makes the pressure factor zero;
        this function does not estimate pressure from observer height.
    :Param float temperature: Finite atmospheric temperature at the observer
        in degrees Celsius, strictly greater than -273. Libswe's formula
        divides by 273 + temperature.
    :Param int direction: ``SE_TRUE_TO_APP`` converts true to apparent
        altitude; ``SE_APP_TO_TRUE`` converts apparent to true altitude.
        These constants are available from :mod:`swisseph.constants`.
    :Return: Converted altitude in degrees. Libswe leaves the input
        unchanged when its horizon conditions do not permit applying the
        correction. The simplified formula does not model an elevated
        observer seeing below the geometric horizon.
    :Rtype: float
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If a numeric argument is non-finite or outside its
        stated range, or direction is not a supported conversion constant.
    :Raises OverflowError: If a numeric argument exceeds its C type range.
    """
    values = []
    for name, value in (("altitude", altitude), ("pressure", pressure),
                        ("temperature", temperature)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    altitude, pressure, temperature = values
    if not -90 <= altitude <= 90:
        raise ValueError("altitude must be between -90 and 90 degrees")
    if pressure < 0:
        raise ValueError("pressure must not be negative")
    if temperature <= -273:
        raise ValueError("temperature must be greater than -273 degrees Celsius")
    direction = _operator.index(direction)
    if direction not in (constants.SE_TRUE_TO_APP, constants.SE_APP_TO_TRUE):
        raise ValueError("direction must be SE_TRUE_TO_APP or SE_APP_TO_TRUE")
    return _capi.swe_refrac(altitude, pressure, temperature, direction)


def refrac_extended(
    altitude: float,
    observer_altitude: float,
    pressure: float,
    temperature: float,
    lapse_rate: float,
    direction: int,
) -> tuple:
    """Convert true and apparent altitude, accounting for horizon dip.

    :Args: float altitude, float observer_altitude, float pressure, float
        temperature, float lapse_rate, int direction

    :Param float altitude: Finite input altitude from -90 to 90 degrees
        above the geometric horizon, the plane perpendicular to gravity. It
        is true or apparent according to direction.
    :Param float observer_altitude: Finite observer altitude above sea level
        in meters, at least zero. The current dip formula does not calculate
        a real horizon dip for a negative observer altitude.
    :Param float pressure: Finite atmospheric pressure at the observer in
        millibars (hPa), at least zero. Unlike ``refrac``, zero pressure
        does not necessarily eliminate the correction. It does not trigger a
        pressure estimate from observer altitude.
    :Param float temperature: Finite atmospheric temperature at the observer
        in degrees Celsius, strictly greater than -273.
    :Param float lapse_rate: Finite atmospheric temperature gradient in
        kelvin per meter, used to calculate horizon dip.
    :Param int direction: ``SE_TRUE_TO_APP`` converts true to apparent
        altitude; ``SE_APP_TO_TRUE`` converts apparent to true altitude.
        These constants are available from :mod:`swisseph.constants`.
    :Return: ``(converted_altitude, details)``, in degrees. Details contains
        20 floats, of which libswe currently writes:

        * 0: true altitude, or input when conversion is not applied.
        * 1: apparent altitude, or input when conversion is not applied.
        * 2: refraction correction, or zero when conversion is not applied.
        * 3: horizon dip, normally nonpositive.
        * 4 through 19: currently unwritten and initialized to zero by CAPI.

        Libswe generally returns the input below the observable horizon. At
        apparent altitude exactly equal to dip, the returned value is the
        true altitude but the first three details report unchanged input and
        zero correction. Some atmospheric combinations make the dip
        undefined and produce NaN.
    :Rtype: tuple[float, tuple[float, ...]]
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If a number is non-finite or outside its stated
        range, or direction is not a supported conversion constant.
    :Raises OverflowError: If a numeric argument exceeds its C type range.
    """
    values = []
    for name, value in (("altitude", altitude), ("observer_altitude", observer_altitude),
                        ("pressure", pressure), ("temperature", temperature),
                        ("lapse_rate", lapse_rate)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    altitude, observer_altitude, pressure, temperature, lapse_rate = values
    if not -90 <= altitude <= 90:
        raise ValueError("altitude must be between -90 and 90 degrees")
    if observer_altitude < 0:
        raise ValueError("observer_altitude must not be negative")
    if pressure < 0:
        raise ValueError("pressure must not be negative")
    if temperature <= -273:
        raise ValueError("temperature must be greater than -273 degrees Celsius")
    direction = _operator.index(direction)
    if direction not in (constants.SE_TRUE_TO_APP, constants.SE_APP_TO_TRUE):
        raise ValueError("direction must be SE_TRUE_TO_APP or SE_APP_TO_TRUE")
    return _capi.swe_refrac_extended(
        altitude, observer_altitude, pressure, temperature, lapse_rate, direction
    )


def revjul(jd: float, cal: int = constants.SE_GREG_CAL) -> tuple:
    """Convert a Julian day number to a calendar date and decimal hour.

    :Args: float jd, int cal=SE_GREG_CAL

    :Param float jd: Finite Julian day number, between
        ``-365 * (2**31 - 10000)`` and ``365 * (2**31 - 10000)`` inclusive.
        Julian days begin at noon, so midnight has a fractional part of 0.5.
    :Param int cal: Calendar selector, ``SE_GREG_CAL`` (default) or
        ``SE_JUL_CAL``. The chosen calendar is applied proleptically; there
        is no automatic transition between calendars.
    :Return: ``(year, month, day, hour)``. Year uses astronomical numbering:
        year 0 is 1 BCE, year -1 is 2 BCE. Hour is a decimal value normally
        in [0, 24) and has the same time scale as jd: it is UT only if jd is
        supplied in UT. The fractional hour reflects floating-point
        precision.
    :Rtype: tuple[int, int, int, float]
    :Raises TypeError: If jd is textual or not a real number, or cal is not
        an integer.
    :Raises ValueError: If jd is non-finite or outside the supported range,
        or cal is not one of the two calendar constants.
    :Raises OverflowError: If cal exceeds its C integer range.
    """
    if isinstance(jd, (str, bytes, bytearray)):
        raise TypeError("jd must be a real number")
    try:
        jd = float(jd)
    except (TypeError, ValueError):
        raise TypeError("jd must be a real number") from None
    except OverflowError:
        raise ValueError("jd must be finite and within the supported range") from None
    limit = 365 * (2**31 - 10000)
    if not _math.isfinite(jd) or not -limit <= jd <= limit:
        raise ValueError("jd must be finite and within the supported range")
    cal = _operator.index(cal)
    if not -(2**31) <= cal < 2**31:
        raise OverflowError("calendar does not fit in a signed 32-bit integer")
    if cal not in (constants.SE_JUL_CAL, constants.SE_GREG_CAL):
        raise ValueError("cal must be constants.SE_JUL_CAL or constants.SE_GREG_CAL")
    return _capi.swe_revjul(jd, cal)


def rise_trans(
    tjd_ut: float, body, event: int, geopos, *, pressure: float = 0.0,
    temperature: float = 0.0, flags: int = constants.SEFLG_SWIEPH,
) -> tuple:
    """Find a rise, set or meridian transit after a given time.

    :Args: float tjd_ut, int or str body, int event, sequence geopos, float
        pressure=0.0, float temperature=0.0, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite starting Julian day in Universal Time (UT).
    :Param body: Swiss Ephemeris body identifier or nonempty fixed-star
        search string. Star names follow swe_fixstar conventions, cannot
        contain NUL and must fit within twice SE_MAX_STNAME UTF-8 bytes.
    :Type body: int or str
    :Param int event: Event and option mask. ``SE_CALC_RISE`` and
        ``SE_CALC_SET`` select rise and set; ``SE_CALC_MTRANSIT`` and
        ``SE_CALC_ITRANSIT`` select upper and lower meridian transit. Zero
        defaults to rise. For rise or set, ``SE_BIT_DISC_CENTER`` or
        ``SE_BIT_DISC_BOTTOM`` selects the disc point; the default is upper
        limb. ``SE_BIT_NO_REFRACTION`` disables refraction and
        ``SE_BIT_FIXED_DISC_SIZE`` fixes disc size.
        ``SE_BIT_CIVIL_TWILIGHT``, ``SE_BIT_NAUTIC_TWILIGHT`` and
        ``SE_BIT_ASTRO_TWILIGHT`` select solar twilight.
        ``SE_BIT_GEOCTR_NO_ECL_LAT`` uses geocentric position with ecliptic
        latitude zero; ``SE_BIT_HINDU_RISING`` combines that option with
        disc center and no refraction. Constants are in ``constants``.
    :Param geopos: Sequence of at least three finite numbers: geographic
        longitude in degrees east positive, latitude in degrees north
        positive from -90 to 90, and altitude in meters above sea level from
        -500 to
        25000. Extra items are ignored.
    :Type geopos: sequence of float
    :Param float pressure: Keyword-only finite pressure in mbar/hPa, default
        0. Zero requests an estimate from observer altitude and temperature.
    :Param float temperature: Keyword-only finite atmospheric temperature in
        degrees Celsius, default 0.
    :Param int flags: Keyword-only ephemeris and calculation flags, default
        ``SEFLG_SWIEPH``.
    :Return: ``(code, time, star_name, message)``. Time is a Julian day UT,
        initialized to zero before the call. Star_name is the post-call name
        or None for a numbered body; message is the original libswe text.
        Code is 0 for an event or -2 when no rise/set is found because the
        body is circumpolar. Meridian transit is not generally culmination.
    :Rtype: tuple[int, float, str or None, str]
    :Raises SwissEphemerisError: If libswe returns a negative code other
        than -2. The exception preserves time in ``xx``, name in ``star``,
        code in ``return_code`` and the original text in ``serr``.
    :Raises TypeError: If an argument is incompatible or geopos is too
        short.
    :Raises ValueError: If a number is non-finite, latitude or observer
        altitude is outside the stated range, or a star name is empty,
        contains NUL or exceeds its byte limit.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe may set its topocentric observer to geopos and leave it changed.
    ``SE_BIT_GEOCTR_NO_ECL_LAT`` selects a geocentric path; fast and slow
    paths can have different effects on internal state.
    """
    if isinstance(body, str):
        if not body:
            raise ValueError("body must not be an empty star name")
        planet, star = 0, body
    else:
        planet, star = _operator.index(body), None
    try:
        if len(geopos) < 3:
            raise TypeError
        coordinates = (geopos[0], geopos[1], geopos[2])
    except (TypeError, KeyError, IndexError):
        raise TypeError("geopos must be a sequence of at least three items") from None
    values = []
    for name, value in (("tjd_ut", tjd_ut), ("longitude", coordinates[0]),
                        ("latitude", coordinates[1]), ("altitude", coordinates[2]),
                        ("pressure", pressure), ("temperature", temperature)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    tjd_ut, lon, lat, altitude, pressure, temperature = values
    if not -90 <= lat <= 90:
        raise ValueError("latitude must be between -90 and 90 degrees")
    if not -500 <= altitude <= 25000:
        raise ValueError("altitude must be between -500 and 25000 meters")
    code, star_out, time, message = _capi.swe_rise_trans(
        tjd_ut, planet, star, flags, event, (lon, lat, altitude), pressure, temperature
    )
    if code < 0 and code != -2:
        error = SwissEphemerisError("rise_trans", code, (time,), message)
        error.star = star_out
        raise error
    return code, time, star_out, message


def rise_trans_true_hor(
    tjd_ut: float, body, event: int, geopos, *, pressure: float = 0.0,
    temperature: float = 0.0, horizon: float = 0.0, flags: int = constants.SEFLG_SWIEPH,
) -> tuple:
    """Find a rise, set or meridian transit after a given time.

    :Args: float tjd_ut, int or str body, int event, sequence geopos, float
        pressure=0.0, float temperature=0.0, float horizon=0.0, int
        flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite starting Julian day in Universal Time (UT).
    :Param body: Swiss Ephemeris body identifier or nonempty fixed-star
        search string. Star names follow swe_fixstar conventions, cannot
        contain NUL and must fit within twice SE_MAX_STNAME UTF-8 bytes.
    :Type body: int or str
    :Param int event: Event and option mask. ``SE_CALC_RISE`` and
        ``SE_CALC_SET`` select rise and set; ``SE_CALC_MTRANSIT`` and
        ``SE_CALC_ITRANSIT`` select upper and lower meridian transit. Zero
        defaults to rise. For rise or set, ``SE_BIT_DISC_CENTER`` or
        ``SE_BIT_DISC_BOTTOM`` selects the disc point; the default is upper
        limb. ``SE_BIT_NO_REFRACTION`` disables refraction and
        ``SE_BIT_FIXED_DISC_SIZE`` fixes disc size.
        ``SE_BIT_CIVIL_TWILIGHT``, ``SE_BIT_NAUTIC_TWILIGHT`` and
        ``SE_BIT_ASTRO_TWILIGHT`` select solar twilight.
        ``SE_BIT_GEOCTR_NO_ECL_LAT`` uses geocentric position with ecliptic
        latitude zero; ``SE_BIT_HINDU_RISING`` combines that option with
        disc center and no refraction. Constants are in ``constants``.
    :Param geopos: Sequence of at least three finite numbers: geographic
        longitude in degrees east positive, latitude in degrees north
        positive from -90 to 90, and altitude in meters above sea level from
        -500 to
        25000. Extra items are ignored.
    :Type geopos: sequence of float
    :Param float pressure: Keyword-only finite pressure in mbar/hPa, default
        0. Zero requests an estimate from observer altitude and temperature.
    :Param float temperature: Keyword-only finite atmospheric temperature in
        degrees Celsius, default 0.
    :Param float horizon: Keyword-only finite local horizon height at the
        rise or set point, in degrees, default 0. The special value -100
        selects horizon dip calculated using the supplied pressure directly.
        Solar twilight flags override this height.
    :Param int flags: Keyword-only ephemeris and calculation flags, default
        ``SEFLG_SWIEPH``.
    :Return: ``(code, time, star_name, message)``. Time is a Julian day UT,
        initialized to zero before the call. Star_name is the post-call name
        or None for a numbered body; message is the original libswe text.
        Code is 0 for an event or -2 when no rise/set is found because the
        body is circumpolar. Meridian transit is not generally culmination.
    :Rtype: tuple[int, float, str or None, str]
    :Raises SwissEphemerisError: If libswe returns a negative code other
        than -2. The exception preserves time in ``xx``, name in ``star``,
        code in ``return_code`` and the original text in ``serr``.
    :Raises TypeError: If an argument is incompatible or geopos is too
        short.
    :Raises ValueError: If a number is non-finite, latitude or observer
        altitude is outside the stated range, or a star name is empty,
        contains NUL or exceeds its byte limit.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe may set its topocentric observer to geopos and leave it changed.
    ``SE_BIT_GEOCTR_NO_ECL_LAT`` selects a geocentric path.
    """
    if isinstance(body, str):
        if not body:
            raise ValueError("body must not be an empty star name")
        planet, star = 0, body
    else:
        planet, star = _operator.index(body), None
    try:
        if len(geopos) < 3:
            raise TypeError
        coordinates = (geopos[0], geopos[1], geopos[2])
    except (TypeError, KeyError, IndexError):
        raise TypeError("geopos must be a sequence of at least three items") from None
    values = []
    for name, value in (("tjd_ut", tjd_ut), ("longitude", coordinates[0]),
                        ("latitude", coordinates[1]), ("altitude", coordinates[2]),
                        ("pressure", pressure), ("temperature", temperature),
                        ("horizon", horizon)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    tjd_ut, lon, lat, altitude, pressure, temperature, horizon = values
    if not -90 <= lat <= 90:
        raise ValueError("latitude must be between -90 and 90 degrees")
    if not -500 <= altitude <= 25000:
        raise ValueError("altitude must be between -500 and 25000 meters")
    code, star_out, time, message = _capi.swe_rise_trans_true_hor(
        tjd_ut, planet, star, flags, event, (lon, lat, altitude), pressure, temperature, horizon
    )
    if code < 0 and code != -2:
        error = SwissEphemerisError("rise_trans_true_hor", code, (time,), message)
        error.star = star_out
        raise error
    return code, time, star_out, message




def set_astro_models(models: str, *, flags: int = constants.SEFLG_SWIEPH) -> None:
    """Select the astronomical models used by libswe.

    :Args: str models, int flags=SEFLG_SWIEPH

    :Param str models: ASCII selection without NUL, at most 255 bytes. An
        empty string selects the models associated with the current libswe
        version. Use a version selector such as ``SE2.06``, ``SE2.10.04``
        or ``SE2.05.02b04`` (at most 20 bytes). A list of one to eight
        unsigned decimal numbers separated by commas, with no whitespace,
        selects models for Delta T, long-term
        precession, short-term precession, nutation, frame bias, JPL
        Horizons, JPL Horizons approximation and sidereal time, in that
        order. Zero selects a model default; numeric fields must be known
        model numbers. Use :func:`get_astro_models` to request a model
        listing with a ``+`` suffix.
    :Param int flags: Keyword-only ephemeris and JPL Horizons flag mask,
        default ``SEFLG_SWIEPH``. Libswe may use it to select the tidal
        acceleration when loading certain historical model versions.
    :Return: None.
    :Rtype: None
    :Raises TypeError: If models is not a string or flags is not an integer.
    :Raises UnicodeEncodeError: If models contains non-ASCII characters.
    :Raises ValueError: If models is malformed, is too long or specifies
        a numeric model outside the known range.
    :Raises OverflowError: If flags exceeds the C integer range.

    Model changes affect subsequent calculations and persist. Some
    historical versions also change tidal acceleration; this setting
    persists as well.
    """
    _validate_astro_models(models)
    return _capi.swe_set_astro_models(models, flags)


def set_delta_t_userdef(delta_t: float) -> None:
    """Set a fixed Delta T or restore its automatic calculation.

    :Args: float delta_t

    :Param float delta_t: Finite Delta T, Terrestrial Time minus Universal
        Time, in days. Divide seconds by 86400 before passing them. Pass
        ``constants.SE_DELTAT_AUTOMATIC`` to restore the automatic
        calculation; other values, including zero and negative values, are
        used as supplied.
    :Return: None. Subsequent calls to ``deltat``, ``deltat_ex`` and
        UT-based calculations using Delta T use the fixed value. It stays
        active until changed; the current libswe ``close`` does not reset
        it.
    :Rtype: None
    :Raises TypeError: If delta_t is textual or cannot be converted to a
        real number.
    :Raises ValueError: If delta_t is non-finite or too large for a C
        double.
    """
    if isinstance(delta_t, (str, bytes, bytearray)):
        raise TypeError("delta_t must be a real number")
    try:
        delta_t = float(delta_t)
    except (TypeError, ValueError):
        raise TypeError("delta_t must be a real number") from None
    except OverflowError:
        raise ValueError("delta_t must be finite") from None
    if not _math.isfinite(delta_t):
        raise ValueError("delta_t must be finite")
    return _capi.swe_set_delta_t_userdef(delta_t)


def set_ephe_path(path=None) -> None:
    """Initialize Swiss Ephemeris and set its ephemeris search path.

    :Args: str or bytes or os.PathLike or None path=None

    :Param path: Directory or platform-separated list of directories: colon
        on Unix, semicolon on Windows. Strings use the filesystem encoding;
        bytes are passed directly. None or an empty path selects the
        built-in libswe path if no environment override applies. Paths must
        not contain NUL or exceed 242 encoded bytes.
    :Type path: str or bytes or os.PathLike or None
    :Return: None. Libswe closes open ephemeris files, clears calculated
        position caches and initializes the selected path. The observer
        position is preserved; tidal acceleration can change.
    :Rtype: None
    :Raises TypeError: If path is not a supported path type.
    :Raises ValueError: If path contains NUL or exceeds 242 encoded bytes.
    :Raises UnicodeError: If a string cannot be encoded for the filesystem.

    A nonempty ``SE_EPHE_PATH`` environment variable of at most 242 encoded
    bytes takes priority over the argument. Libswe recommends initializing
    its path before calculations, even when using the Moshier ephemeris.
    """
    if path is None:
        return _capi.swe_set_ephe_path(None)
    path = _os.fspath(path)
    encoded = _os.fsencode(path)
    if b"\0" in encoded:
        raise ValueError("path must not contain NUL")
    if len(encoded) > 242:
        raise ValueError("path must not exceed 242 encoded bytes")
    return _capi.swe_set_ephe_path(encoded)



def set_interpolate_nut(enabled: bool) -> None:
    """Enable or disable interpolation of nutation.

    :Args: bool enabled

    :Param bool enabled: ``True`` enables nutation interpolation; ``False``
        disables it. Changing this setting clears the interpolation cache.
    :Return: None. The setting affects subsequent nutation calculations.
    :Rtype: None
    :Raises TypeError: If enabled is not a bool.

    Libswe interpolates quadratically between three nutation values one day
    apart. Its implementation comments estimate a maximum error of about
    3 milliarcseconds. This setter does not initialize libswe; the first
    initialization can erase a setting applied before initialization. The
    setting persists across ``close()`` after initialization in current
    libswe.
    """
    if not isinstance(enabled, bool):
        raise TypeError("enabled must be a bool")
    return _capi.swe_set_interpolate_nut(int(enabled))


def set_jpl_file(name) -> None:
    """Set the name of the JPL ephemeris file.

    :Args: str or bytes or os.PathLike name

    :Param name: Nonempty file name without directory separators. Strings
        use the filesystem encoding; bytes are passed directly. The name
        cannot contain NUL or exceed 255 encoded bytes. The file must be in
        a directory configured with ``set_ephe_path``. The initialized
        default is ``constants.SE_FNAME_DFT``, currently ``de441.eph``.
    :Type name: str or bytes or os.PathLike
    :Return: None. Libswe closes open files, clears calculated position
        caches and attempts to open the file immediately, preserving the
        observer position. This function returns no status: errors or
        fallback can appear in subsequent calculations using
        ``SEFLG_JPLEPH``.
    :Rtype: None
    :Raises TypeError: If name is not a supported path type.
    :Raises ValueError: If name is empty, contains NUL or a directory
        separator, or exceeds 255 encoded bytes.
    :Raises UnicodeError: If a string cannot be encoded for the filesystem.
    """
    name = _os.fspath(name)
    encoded = _os.fsencode(name)
    if not encoded:
        raise ValueError("name must not be empty")
    if b"\0" in encoded:
        raise ValueError("name must not contain NUL")
    if len(encoded) > 255:
        raise ValueError("name must not exceed 255 encoded bytes")
    if _os.fsencode(_os.sep) in encoded or (_os.altsep and _os.fsencode(_os.altsep) in encoded):
        raise ValueError("name must not contain directory separators")
    return _capi.swe_set_jpl_file(encoded)


def set_lapse_rate(lapse_rate: float) -> None:
    """Set the atmospheric temperature gradient used by libswe.

    :Args: float lapse_rate

    :Param float lapse_rate: Finite atmospheric temperature gradient in
        kelvin per meter (K/m), used in the horizon-dip calculation. The
        initial value in current libswe is 0.0065 K/m; pass that value to
        restore it.
    :Return: None. Subsequent calculations including ``azalt`` and
        ``rise_trans_true_hor`` with horizon height -100 use this gradient.
        ``refrac_extended`` uses its own explicit argument. Current libswe
        does not reset the gradient in ``close``.
    :Rtype: None
    :Raises TypeError: If lapse_rate is textual or not a real number.
    :Raises ValueError: If lapse_rate is non-finite or too large for a C
        double.
    """
    if isinstance(lapse_rate, (str, bytes, bytearray)):
        raise TypeError("lapse_rate must be a real number")
    try:
        lapse_rate = float(lapse_rate)
    except (TypeError, ValueError):
        raise TypeError("lapse_rate must be a real number") from None
    except OverflowError:
        raise ValueError("lapse_rate must be finite") from None
    if not _math.isfinite(lapse_rate):
        raise ValueError("lapse_rate must be finite")
    return _capi.swe_set_lapse_rate(lapse_rate)


def set_sid_mode(mode: int, t0: float = 0.0, ayan_t0: float = 0.0) -> None:
    """Configure the sidereal mode and reference ayanamsha.

    :Args: int mode, float t0=0.0, float ayan_t0=0.0

    :Param int mode: A predefined ``SE_SIDM_*`` mode or ``SE_SIDM_USER``,
        optionally combined with ``SE_SIDBIT_*`` options from ``constants``.
        For example, ECL_T0 projects onto the ecliptic of t0, SSY_PLANE uses
        the solar system plane, and USER_UT makes a user epoch UT. Current
        libswe maps negative or unknown predefined modes to Fagan/Bradley
        and adjusts or discards option bits for some special modes.
    :Param float t0: Finite reference Julian day for ``SE_SIDM_USER``, in TT
        (ET), or UT when ``SE_SIDBIT_USER_UT`` is set. Ignored for
        predefined modes. Defaults to 0.0.
    :Param float ayan_t0: Finite ayanamsha for ``SE_SIDM_USER`` at t0 in
        degrees: tropical longitude minus sidereal longitude. Ignored for
        predefined modes. Defaults to 0.0.
    :Return: None. Subsequent sidereal calculations use this mode when
        ``SEFLG_SIDEREAL`` is requested. Without a configured mode,
        Fagan/Bradley is used. Some options change precession or nutation
        models. Current libswe clears the configured mode in ``close``.
    :Rtype: None
    :Raises TypeError: If mode is not an integer, or t0 or ayan_t0 is
        textual or not a real number.
    :Raises ValueError: If t0 or ayan_t0 is non-finite or too large for a C
        double.
    :Raises OverflowError: If mode exceeds its C integer range.
    """
    mode = _operator.index(mode)
    values = []
    for name, value in (("t0", t0), ("ayan_t0", ayan_t0)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    return _capi.swe_set_sid_mode(mode, *values)


def set_tid_acc(acceleration: float) -> None:
    """Set lunar tidal acceleration or restore automatic selection.

    :Args: float acceleration

    :Param float acceleration: Finite lunar tidal acceleration in arcseconds
        per century squared. Constants such as ``SE_TIDAL_DE441`` and
        ``SE_TIDAL_DE404`` identify values associated with ephemerides. Any
        value other than ``SE_TIDAL_AUTOMATIC`` is stored as a manual
        setting. These constants are available from
        :mod:`swisseph.constants`.
    :Return: None. A manual value disables automatic selection and affects
        Delta T calculations. ``SE_TIDAL_AUTOMATIC`` re-enables selection
        and initially stores ``SE_TIDAL_DEFAULT`` (currently DE441). Current
        libswe also resets automatic selection in ``close``,
        ``set_ephe_path`` and ``set_jpl_file``. The setter does not
        initialize libswe: first initialization can replace a value set
        before it.
    :Rtype: None
    :Raises TypeError: If acceleration is textual or not a real number.
    :Raises ValueError: If acceleration is non-finite or too large for a C
        double.
    """
    if isinstance(acceleration, (str, bytes, bytearray)):
        raise TypeError("acceleration must be a real number")
    try:
        acceleration = float(acceleration)
    except (TypeError, ValueError):
        raise TypeError("acceleration must be a real number") from None
    except OverflowError:
        raise ValueError("acceleration must be finite") from None
    if not _math.isfinite(acceleration):
        raise ValueError("acceleration must be finite")
    return _capi.swe_set_tid_acc(acceleration)


def set_topo(longitude: float, latitude: float, altitude: float = 0.0) -> None:
    """Set the observer location for topocentric calculations.

    :Args: float longitude, float latitude, float altitude=0.0

    :Param float longitude: Finite geographic longitude in degrees, east
        positive and west negative.
    :Param float latitude: Finite geodetic latitude in degrees, north
        positive, from -90 to 90.
    :Param float altitude: Finite observer altitude in meters above sea
        level, default 0.0.
    :Return: None. Subsequent calculations using ``SEFLG_TOPOCTR`` use this
        location. Some functions set their own observer and replace it; in
        current libswe ``close`` clears the location. Polar motion is not
        applied by libswe.
    :Rtype: None
    :Raises TypeError: If an argument is textual or not a real number.
    :Raises ValueError: If an argument is non-finite or too large for a C
        double, or latitude is outside [-90, 90].
    """
    values = []
    for name, value in (("longitude", longitude), ("latitude", latitude),
                        ("altitude", altitude)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    if not -90 <= values[1] <= 90:
        raise ValueError("latitude must be between -90 and 90 degrees")
    return _capi.swe_set_topo(*values)


def sidtime(tjd_ut: float) -> float:
    """Calculate sidereal time at the Greenwich meridian.

    :Args: float tjd_ut

    :Param float tjd_ut: Finite Julian day in Universal Time (UT). Libswe
        obtains Delta T and calculates obliquity and nutation internally.
    :Return: Greenwich sidereal time in hours; multiply by 15 to obtain
        degrees. The result depends on Delta T and the active models.
    :Rtype: float
    :Raises TypeError: If tjd_ut is textual or not a real number.
    :Raises ValueError: If tjd_ut is non-finite or too large for a C double.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_ut must be finite") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")
    return _capi.swe_sidtime(tjd_ut)


def sidtime0(tjd_ut: float, obliquity: float, nutation: float) -> float:
    """Calculate Greenwich sidereal time with supplied obliquity and nutation.

    :Args: float tjd_ut, float obliquity, float nutation

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param float obliquity: Finite true obliquity of the ecliptic, including
        nutation in obliquity, in degrees.
    :Param float nutation: Finite nutation in longitude, in degrees.
    :Return: Greenwich sidereal time in hours; multiply by 15 for degrees.
        Some sidereal-time models still use Delta T despite the supplied
        angles; the result depends on the active models.
    :Rtype: float
    :Raises TypeError: If an argument is textual or not a real number.
    :Raises ValueError: If an argument is non-finite or too large for a C
        double.
    """
    values = []
    for name, value in (("tjd_ut", tjd_ut), ("obliquity", obliquity),
                        ("nutation", nutation)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    return _capi.swe_sidtime0(*values)


def sol_eclipse_how(
    tjd_ut: float, geopos, *, flags: int = constants.SEFLG_SWIEPH
) -> tuple:
    """Calculate solar eclipse attributes at a location and time.

    :Args: float tjd_ut, sequence geopos, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param geopos: Sequence of at least three finite numbers: geographic
        longitude in degrees east positive, latitude in degrees north
        positive from -90 to 90, and altitude in meters above sea level from
        -500 to
        25000. Extra items are ignored.
    :Type geopos: sequence of float
    :Param int flags: Keyword-only ephemeris flag mask, default
        ``SEFLG_SWIEPH``. Libswe retains only the ephemeris bits.
    :Return: ``(return_flags, attributes, message)``. The flags describe
        total, annular or partial eclipse and centrality; zero means no
        eclipse is visible at the site and time, including when the Sun's
        apparent altitude is at or below the horizon. Message is the
        original libswe warning or empty string. Attributes contains 20
        floats:

        * 0: fraction of solar diameter covered, magnitude (IMCCE for total
          and annular eclipses).
        * 1: ratio of lunar diameter to solar diameter.
        * 2: fraction of solar disc covered, obscuration.
        * 3: diameter of core shadow in km.
        * 4: Sun azimuth in degrees from south toward west.
        * 5 and 6: true and apparent Sun altitude in degrees.
        * 7: angular separation of Moon and Sun in degrees.
        * 8: NASA magnitude: attr[0] for partial, attr[1] for total or
          annular.
        * 9 and 10: Saros series and member, or -99999999 if unavailable.
        * 11 through 19: currently unused.

        With zero flags, libswe zeros indices 0 through 3 and 8 through 10,
        retaining horizontal coordinates and separation. Unwritten values
        are initialized to zero by CAPI.
    :Rtype: tuple[int, tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves all attributes in ``xx``, the code in
        ``return_code`` and the original message in ``serr``.
    :Raises TypeError: If an argument is incompatible or geopos is too
        short.
    :Raises ValueError: If a number is non-finite, latitude is outside
        [-90, 90], or altitude is outside [-500, 25000].
    :Raises OverflowError: If an argument exceeds its C type range.

    After checking altitude, libswe may change tidal acceleration and sets
    the topocentric observer to geopos, even if a later calculation fails.
    """
    try:
        if len(geopos) < 3:
            raise TypeError
        coordinates = (geopos[0], geopos[1], geopos[2])
    except (TypeError, KeyError, IndexError):
        raise TypeError("geopos must be a sequence of at least three items") from None
    values = []
    for name, value in (("tjd_ut", tjd_ut), ("longitude", coordinates[0]),
                        ("latitude", coordinates[1]), ("altitude", coordinates[2])):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    tjd_ut, lon, lat, altitude = values
    if not -90 <= lat <= 90:
        raise ValueError("latitude must be between -90 and 90 degrees")
    if not -500 <= altitude <= 25000:
        raise ValueError("altitude must be between -500 and 25000 meters")
    code, attributes, message = _capi.swe_sol_eclipse_how(
        tjd_ut, flags, (lon, lat, altitude)
    )
    if code < 0:
        raise SwissEphemerisError("sol_eclipse_how", code, attributes, message)
    return code, attributes, message


def sol_eclipse_when_glob(
    tjd_start: float, *, flags: int = constants.SEFLG_SWIEPH,
    eclipse_type: int = 0, backwards: bool = False,
) -> tuple:
    """Search globally for a solar eclipse.

    :Args: float tjd_start, int flags=SEFLG_SWIEPH, int eclipse_type=0, bool
        backwards=False

    :Param float tjd_start: Finite starting Julian day in Universal Time
        (UT). The derived lunation index must fit in a signed 32-bit C
        integer.
    :Param int flags: Keyword-only ephemeris mask, default ``SEFLG_SWIEPH``.
        Libswe retains only the ephemeris bits.
    :Param int eclipse_type: Keyword-only eclipse type and centrality mask,
        default zero for all types. Combine ``SE_ECL_TOTAL``,
        ``SE_ECL_ANNULAR``, ``SE_ECL_PARTIAL`` or ``SE_ECL_ANNULAR_TOTAL``
        with ``SE_ECL_CENTRAL`` and/or ``SE_ECL_NONCENTRAL``. With
        centrality omitted, the search includes both for total and annular
        eclipses, noncentral for partial eclipses, and central for hybrid
        eclipses. Partial central and noncentral hybrid eclipses do not
        exist; libswe reports these exact combinations as errors.
    :Param bool backwards: Keyword-only direction. False searches forward;
        True searches backward. The default is False.
    :Return: ``(return_flags, times, message)``. Return flags identify
        eclipse type and centrality; message is the original libswe text.
        Times has ten Julian days UT:

        * 0: maximum eclipse.
        * 1: eclipse at local apparent noon, or zero if none.
        * 2 and 3: global eclipse beginning and end.
        * 4 and 5: total or annular phase beginning and end.
        * 6 and 7: central line beginning and end.
        * 8 and 9: hybrid transition times, currently not implemented.

        Unwritten values are initialized to zero by CAPI.
    :Rtype: tuple[int, tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, ten dates in ``xx`` and message in
        ``serr``.
    :Raises TypeError: If an argument is incompatible or backwards is not
        bool.
    :Raises ValueError: If tjd_start is non-finite or its lunation index is
        outside the supported range, or eclipse_type is an unsupported mask.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe may change tidal acceleration and the current topocentric
    observer while searching; these effects persist, including on error.
    """
    if isinstance(tjd_start, (str, bytes, bytearray)):
        raise TypeError("tjd_start must be a real number")
    try:
        tjd_start = float(tjd_start)
    except (TypeError, ValueError):
        raise TypeError("tjd_start must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_start must be finite and within the supported range") from None
    if not _math.isfinite(tjd_start) or abs((tjd_start - 2451545.0) / 365.2425 * 12.3685) > 2**31 - 1024:
        raise ValueError("tjd_start must be finite and within the supported range")
    eclipse_type = _operator.index(eclipse_type)
    types = (constants.SE_ECL_TOTAL | constants.SE_ECL_ANNULAR |
             constants.SE_ECL_PARTIAL | constants.SE_ECL_ANNULAR_TOTAL)
    centrality = constants.SE_ECL_CENTRAL | constants.SE_ECL_NONCENTRAL
    selected = eclipse_type & types
    if (eclipse_type < 0 or eclipse_type & ~(types | centrality) or
            (eclipse_type and not selected)):
        raise ValueError("eclipse_type must specify valid solar types and centrality")
    if selected and not eclipse_type & centrality:
        if selected & (constants.SE_ECL_TOTAL | constants.SE_ECL_ANNULAR |
                       constants.SE_ECL_ANNULAR_TOTAL):
            eclipse_type |= constants.SE_ECL_CENTRAL
        if selected & (constants.SE_ECL_TOTAL | constants.SE_ECL_ANNULAR |
                       constants.SE_ECL_PARTIAL):
            eclipse_type |= constants.SE_ECL_NONCENTRAL
    if not isinstance(backwards, bool):
        raise TypeError("backwards must be a bool")
    code, times, message = _capi.swe_sol_eclipse_when_glob(
        tjd_start, flags, eclipse_type, int(backwards)
    )
    if code < 0:
        raise SwissEphemerisError("sol_eclipse_when_glob", code, times, message)
    return code, times, message



def sol_eclipse_when_loc(
    tjd_start: float,
    geopos,
    *,
    flags: int = constants.SEFLG_SWIEPH,
    backwards: bool = False,
) -> tuple:
    """Search for a solar eclipse visible at a geographic location.

    :Args: float tjd_start, sequence geopos, int flags=SEFLG_SWIEPH, bool
        backwards=False

    :Param float tjd_start: Finite starting Julian day in Universal Time
        (UT). The derived lunation index must fit in a signed 32-bit C
        integer.
    :Param geopos: At least three finite numbers: geographic longitude in
        degrees east positive, latitude in degrees north positive from -90
        to 90, and altitude in meters above sea level from -500 to 25000.
        Extra items are ignored.
    :Type geopos: sequence of float
    :Param int flags: Keyword-only ephemeris mask, default ``SEFLG_SWIEPH``.
        Libswe retains only the ephemeris bits.
    :Param bool backwards: Keyword-only direction; False searches forward,
        True backward. The default is False.
    :Return: ``(return_flags, times, attributes, message)``. The nonnegative
        flag mask identifies total, annular or partial eclipse and
        visibility of the eclipse, maximum, and individual contacts. The
        message is the original libswe warning or an empty string. Times has
        ten Julian days UT:

        * 0: maximum observable eclipse, possibly at sunrise or sunset.
        * 1 to 4: first, second, third and fourth contacts.
        * 5 and 6: sunrise and sunset between first and fourth contact.
        * 7 to 9: unused. Unavailable times are zero.

        Attributes has twenty floats at maximum eclipse:

        * 0: fraction of solar diameter covered; IMCCE magnitude for a
          total or annular eclipse.
        * 1: ratio of lunar to solar diameter.
        * 2: fraction of the solar disc covered (obscuration).
        * 3: core shadow diameter in kilometers.
        * 4: Sun azimuth in degrees from south toward west.
        * 5 and 6: true and apparent Sun altitude in degrees.
        * 7: angular separation of Moon and Sun in degrees.
        * 8: NASA magnitude, equal to attribute 0 for a partial eclipse and
          attribute 1 for a total or annular eclipse.
        * 9 and 10: Saros series and member, or -99999999 if unknown.
        * 11 to 19: unused.

    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception retains the code, times in ``xx``, attributes in
        ``attributes``, and the original message in ``serr``.
    :Raises TypeError: If an argument has an incompatible type, geopos is
        too short, or backwards is not a bool.
    :Raises ValueError: If the date is non-finite or outside the supported
        lunation range, a coordinate is non-finite, latitude is outside
        [-90, 90], or altitude is outside [-500, 25000].
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe changes the topocentric position and may change tidal
    acceleration. These changes persist, including on a later error.
    """
    if isinstance(tjd_start, (str, bytes, bytearray)):
        raise TypeError("tjd_start must be a real number")
    try:
        tjd_start = float(tjd_start)
    except (TypeError, ValueError):
        raise TypeError("tjd_start must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_start must be finite and within the supported range") from None
    if not _math.isfinite(tjd_start) or abs((tjd_start - 2451545.0) / 365.2425 * 12.3685) > 2**31 - 1024:
        raise ValueError("tjd_start must be finite and within the supported range")
    try:
        if len(geopos) < 3:
            raise TypeError
        coordinates = (geopos[0], geopos[1], geopos[2])
    except (TypeError, KeyError, IndexError):
        raise TypeError("geopos must be a sequence of at least three items") from None
    values = []
    for value in coordinates:
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("geopos coordinates must be real numbers")
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("geopos coordinates must be real numbers") from None
        if not _math.isfinite(value):
            raise ValueError("geopos coordinates must be finite")
        values.append(value)
    if not -90 <= values[1] <= 90:
        raise ValueError("geographic latitude must be between -90 and 90 degrees")
    if not -500 <= values[2] <= 25000:
        raise ValueError("altitude must be between -500 and 25000 meters")
    if not isinstance(backwards, bool):
        raise TypeError("backwards must be a bool")
    code, times, attributes, message = _capi.swe_sol_eclipse_when_loc(
        tjd_start, flags, tuple(values), int(backwards)
    )
    if code < 0:
        error = SwissEphemerisError("sol_eclipse_when_loc", code, times, message)
        error.attributes = attributes
        raise error
    return code, times, attributes, message



def sol_eclipse_where(tjd_ut: float, *, flags: int = constants.SEFLG_SWIEPH) -> tuple:
    """Find where a solar eclipse is central or maximal at a given time.

    :Args: float tjd_ut, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param int flags: Keyword-only ephemeris flag mask, default
        ``SEFLG_SWIEPH``. Libswe retains only the ephemeris bits.
    :Return: ``(return_flags, geopos, attributes, message)``. The flags
        identify a total, annular or partial eclipse and its centrality;
        zero means no solar eclipse occurs at this time. The message is
        the original libswe warning or an empty string.

        Geopos contains ten floats. Indices 0 and 1 are geographic longitude
        (degrees east positive) and latitude (degrees north positive) of the
        central or maximum point. When flags are zero, these coordinates
        need not describe an eclipse. Indices 2 and 3 are reserved for the
        northern umbral limit, 4 and 5 for the southern umbral limit, 6 and
        7 for the northern penumbral limit, and 8 and 9 for the southern
        penumbral limit; each pair is longitude and latitude. These limits
        are not implemented.

        Attributes contains 20 floats at the computed location and time:

        * 0: fraction of solar diameter covered, IMCCE magnitude for a total
          or annular eclipse.
        * 1: ratio of lunar to solar diameter.
        * 2: fraction of solar disc covered, obscuration.
        * 3: core shadow diameter in kilometers.
        * 4: Sun azimuth in degrees from south toward west.
        * 5 and 6: true and apparent Sun altitude in degrees.
        * 7: angular separation of Moon and Sun in degrees.
        * 8: NASA magnitude: attribute 0 for partial eclipses, attribute 1
          for total or annular eclipses.
        * 9 and 10: Saros series and member, or -99999999 when unavailable.
        * 11 through 19: currently unused.

        Values not written by libswe are initialized to zero.
    :Rtype: tuple[int, tuple[float, ...], tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the position in ``xx``, attributes in
        ``attributes``, the code in ``return_code`` and message in ``serr``.
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If tjd_ut is non-finite or too large for a C double.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe sets its topocentric position and may change tidal acceleration;
    these changes persist, including after a later error.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_ut must be finite") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")
    code, geopos, attributes, message = _capi.swe_sol_eclipse_where(tjd_ut, flags)
    if code < 0:
        error = SwissEphemerisError("sol_eclipse_where", code, geopos, message)
        error.attributes = attributes
        raise error
    return code, geopos, attributes, message



def solcross(
    longitude: float, tjd_et: float, *, flags: int = constants.SEFLG_SWIEPH
) -> tuple:
    """Find the next solar longitude crossing in Terrestrial Time.

    :Args: float longitude, float tjd_et, int flags=SEFLG_SWIEPH

    :Param float longitude: Finite target ecliptic longitude in degrees, or
        right ascension in degrees with ``SEFLG_EQUATORIAL``. Angular
        differences are normalized to a full revolution.
    :Param float tjd_et: Finite starting Julian day in Terrestrial Time
        (TT), historically called Ephemeris Time (ET). The search is
        forward.
    :Param int flags: Keyword-only calculation flags, default
        ``SEFLG_SWIEPH``. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT``,
        ``SEFLG_SIDEREAL`` and ``SEFLG_EQUATORIAL`` affect the position.
        Sidereal calculations use the configured sidereal mode. Libswe adds
        ``SEFLG_SPEED``. Cartesian, radian, heliocentric and barycentric
        flags are rejected because the search requires geocentric or
        topocentric angular coordinates and speed in degrees.
    :Return: ``(jd_cross, message)``: the crossing Julian day in TT and the
        original libswe warning or an empty string. Libswe documents a
        precision of one milliarcsecond in the returned angular position.
    :Rtype: tuple[float, str]
    :Raises SwissEphemerisError: If libswe returns a date before tjd_et. The
        exception preserves that date in ``xx`` and the message in ``serr``;
        its ``return_code`` is the synthetic value -1 because libswe does
        not return a separate status code.
    :Raises TypeError: If an argument cannot be converted to its C type.
    :Raises ValueError: If longitude or tjd_et is non-finite or too large
        for a finite C double, or flags request Cartesian, radian,
        heliocentric or barycentric coordinates.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe iterates without a fixed iteration limit.
    """
    values = []
    for name, value in (("longitude", longitude), ("tjd_et", tjd_et)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    longitude, tjd_et = values
    flags = _operator.index(flags)
    if flags & (constants.SEFLG_XYZ | constants.SEFLG_RADIANS |
                constants.SEFLG_HELCTR | constants.SEFLG_BARYCTR):
        raise ValueError("flags must request geocentric or topocentric angular coordinates in degrees")
    crossing, message = _capi.swe_solcross(longitude, tjd_et, flags)
    if crossing < tjd_et:
        raise SwissEphemerisError("solcross", -1, (crossing,), message)
    return crossing, message


def solcross_ut(
    longitude: float, tjd_ut: float, *, flags: int = constants.SEFLG_SWIEPH
) -> tuple:
    """Find the next solar longitude crossing in Universal Time.

    :Args: float longitude, float tjd_ut, int flags=SEFLG_SWIEPH

    :Param float longitude: Finite target ecliptic longitude in degrees, or
        right ascension in degrees with ``SEFLG_EQUATORIAL``. Angular
        differences are normalized to a full revolution.
    :Param float tjd_ut: Finite starting Julian day in Universal Time (UT).
        The search is forward.
    :Param int flags: Keyword-only calculation flags, default
        ``SEFLG_SWIEPH``. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT``,
        ``SEFLG_SIDEREAL`` and ``SEFLG_EQUATORIAL`` affect the position.
        Sidereal calculations use the configured sidereal mode. Libswe adds
        ``SEFLG_SPEED``. Cartesian, radian, heliocentric and barycentric
        flags are rejected because the search requires geocentric or
        topocentric angular coordinates and speed in degrees.
    :Return: ``(jd_cross, message)``: the crossing Julian day in UT and the
        original libswe warning or an empty string. Libswe documents a
        precision of one milliarcsecond in the returned angular position.
    :Rtype: tuple[float, str]
    :Raises SwissEphemerisError: If libswe returns a date before tjd_ut. The
        exception preserves that date in ``xx`` and the message in ``serr``;
        its ``return_code`` is the synthetic value -1 because libswe does
        not return a separate status code.
    :Raises TypeError: If an argument cannot be converted to its C type.
    :Raises ValueError: If longitude or tjd_ut is non-finite or too large
        for a finite C double, or flags request Cartesian, radian,
        heliocentric or barycentric coordinates.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe iterates without a fixed iteration limit.
    """
    values = []
    for name, value in (("longitude", longitude), ("tjd_ut", tjd_ut)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    longitude, tjd_ut = values
    flags = _operator.index(flags)
    if flags & (constants.SEFLG_XYZ | constants.SEFLG_RADIANS |
                constants.SEFLG_HELCTR | constants.SEFLG_BARYCTR):
        raise ValueError("flags must request geocentric or topocentric angular coordinates in degrees")
    crossing, message = _capi.swe_solcross_ut(longitude, tjd_ut, flags)
    if crossing < tjd_ut:
        raise SwissEphemerisError("solcross_ut", -1, (crossing,), message)
    return crossing, message



def split_deg(degree: float, *, flags: int = 0) -> tuple:
    """Split decimal degrees into degrees, arcminutes and arcseconds.

    :Args: float degree, int flags=0

    :Param float degree: Finite angle in decimal degrees, with absolute
        value strictly below 2147483647. The sign is handled as described
        below; arbitrary angles are not generally normalized to one
        revolution.
    :Param int flags: Keyword-only bit mask, default zero for no rounding.
        ``SE_SPLIT_DEG_ROUND_SEC``, ``SE_SPLIT_DEG_ROUND_MIN`` and
        ``SE_SPLIT_DEG_ROUND_DEG`` round to whole seconds, minutes and
        degrees respectively. If combined, degree takes precedence over
        minute and second, and minute over second. ``SE_SPLIT_DEG_ZODIACAL``
        selects zodiac signs; ``SE_SPLIT_DEG_NAKSHATRA`` selects nakshatras
        for nonnegative angles and takes precedence over zodiacal mode.
        ``SE_SPLIT_DEG_KEEP_SIGN`` suppresses rounding across a sign or
        nakshatra boundary; ``SE_SPLIT_DEG_KEEP_DEG`` suppresses rounding
        across a degree boundary and takes precedence over KEEP_SIGN.
    :Return: ``(degrees, minutes, seconds, second_fraction, sign)``. The
        first three items are integers, and second_fraction is a float from
        the unrounded seconds or zero when rounding is requested. Rounding
        to minutes zeros seconds; rounding to degrees also zeros minutes.
        The integer sign is +1 or -1 in ordinary mode. In zodiacal or
        nakshatra mode it is the zero-based sector index; a rounded boundary
        of 360 degrees wraps index 12 or 27 to zero. Libswe does not
        generally wrap indices for angles beyond one revolution.

        For a negative angle libswe uses its absolute value and skips the
        nakshatra branch; zodiacal mode replaces the negative sign with its
        sector index. The configured sidereal mode affects nakshatras:
        Sheoran mode adds 3 degrees 20 minutes and normalizes the angle.
    :Rtype: tuple[int, int, int, float, int]
    :Raises TypeError: If degree is not a real number or flags is not an
        integer.
    :Raises ValueError: If degree is non-finite or its absolute value is at
        least 2147483647.
    :Raises OverflowError: If flags exceeds the signed C integer range.
    """
    if isinstance(degree, (str, bytes, bytearray)):
        raise TypeError("degree must be a real number")
    try:
        degree = float(degree)
    except (TypeError, ValueError):
        raise TypeError("degree must be a real number") from None
    except OverflowError:
        raise ValueError("degree must be finite and within the supported range") from None
    if not _math.isfinite(degree) or abs(degree) >= 2**31 - 1:
        raise ValueError("degree must be finite and within the supported range")
    flags = _operator.index(flags)
    return _capi.swe_split_deg(degree, flags)



def time_equ(tjd_ut: float) -> tuple:
    """Calculate the equation of time at a Julian day in Universal Time.

    :Args: float tjd_ut

    :Param float tjd_ut: Finite Julian day in Universal Time (UT), within
        the range supported by the ephemeris used by libswe.
    :Return: ``(return_code, equation, message)``. Equation is local
        apparent solar time (LAT) minus local mean solar time (LMT),
        expressed in days; multiply by 1440 for minutes. A positive value
        means apparent solar time is ahead of mean solar time. The
        nonnegative status and the original libswe warning are preserved;
        message is empty when no text is produced.
    :Rtype: tuple[int, float, str]
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        output is preserved in ``xx`` as a one-item tuple and the original
        status and message in ``return_code`` and ``serr``.
    :Raises TypeError: If tjd_ut cannot be converted to a real number.
    :Raises ValueError: If tjd_ut is non-finite or exceeds the C double
        range.

    Libswe calculates solar positions without an ephemeris flag argument.
    The selected ephemeris and messages can depend on initialization, an
    open JPL file and available ephemeris files. Use :func:`lmt_to_lat` and
    :func:`lat_to_lmt` for conversions between local mean and apparent time.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_ut must be finite") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")
    code, equation, message = _capi.swe_time_equ(tjd_ut)
    if code < 0:
        raise SwissEphemerisError("time_equ", code, (equation,), message)
    return code, equation, message




def topo_arcus_visionis(
    tjd_ut: float, geopos, magnitude: float, object_azimuth: float,
    object_altitude: float, sun_azimuth: float, moon_azimuth: float, moon_altitude: float, *,
    atmosphere=(0.0, 0.0, 0.0, 0.0),
    observer=(0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    flags: int = constants.SEFLG_SWIEPH,
) -> tuple:
    """Calculate topocentric arcus visionis at a given object altitude.

    :Args: float tjd_ut, seq geopos, float magnitude, float object_azimuth,
        float object_altitude, float sun_azimuth, float moon_azimuth, float
        moon_altitude, seq atmosphere=(0.0, 0.0, 0.0, 0.0), seq
        observer=(0.0, 0.0, 0.0, 0.0, 0.0, 0.0), int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param geopos: At least three finite numbers: geographic longitude in
        degrees east positive, latitude in degrees north positive from -90
        to 90, and altitude in meters above sea level from -500 to 25000.
        Additional items are ignored.
    :Type geopos: sequence of float
    :Param float magnitude: Finite visual magnitude of the object.
    :Param float object_azimuth: Finite object azimuth in degrees from north
        toward east.
    :Param float object_altitude: Finite object altitude above the horizon
        in degrees.
    :Param float sun_azimuth: Finite Sun azimuth in degrees from north
        toward east.
    :Param float moon_azimuth: Finite Moon azimuth in degrees from north
        toward east.
    :Param float moon_altitude: Finite Moon altitude above the horizon in
        degrees.
    :Param atmosphere: Keyword-only sequence of at least four finite
        numbers: pressure in mbar (hPa), temperature in degrees Celsius,
        relative humidity in percent and visibility. Visibility >= 1 is
        meteorological range in km; between 0 and 1 it is extinction
        coefficient; zero lets libswe derive it. Nonpositive pressure
        requests an altitude estimate; then zero temperature and humidity
        request defaults. Extra items are ignored; default is four zeros.
    :Type atmosphere: sequence of float
    :Param observer: Keyword-only sequence of at least six finite numbers:
        observer age in years, Snellen acuity, binocular flag (0 monocular,
        1 binocular), optical magnification, aperture in mm and optical
        transmission. Zero age and acuity default to 36 and 1; zero
        magnification selects binocular naked eye. The last four are
        relevant with ``SE_HELFLAG_OPTICAL_PARAMS``. Extra items are
        ignored; default is six zeros.
    :Type observer: sequence of float
    :Param int flags: Keyword-only ephemeris and heliacal options; default
        ``SEFLG_SWIEPH``. Options include ``SE_HELFLAG_OPTICAL_PARAMS`` and
        the photopic and scotopic vision flags.
    :Return: ``(code, arcus, atmosphere_out, observer_out, message)``. Code
        is the nonnegative libswe status; message is its warning or an empty
        string. Arcus is the topocentric arcus visionis in degrees, the
        object altitude minus the limiting Sun altitude. Libswe returns at
        least the object altitude; if no solution exists in its search
        interval it uses 99 degrees before applying that minimum. Atmosphere
        and observer contain post-call values, including defaults applied by
        libswe.
    :Rtype: tuple[int, float, tuple[float, ...], tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        exception preserves arcus in ``xx`` as a one-item tuple, post-call
        arrays in ``atmosphere`` and ``observer``, status and message in
        ``return_code`` and ``serr``.
    :Raises TypeError: If an argument has an incompatible type or a sequence
        is too short.
    :Raises ValueError: If a number is non-finite, latitude is outside
        [-90, 90] or altitude is outside [-500, 25000] meters.
    :Raises OverflowError: If an argument exceeds its C type range.

    Libswe may change tidal acceleration; the change persists after the
    call. An initial solar calculation message, even a fallback warning,
    causes an error before atmospheric and observer defaults are applied.
    """
    values = []
    for name, value in (("tjd_ut", tjd_ut), ("magnitude", magnitude),
                        ("object_azimuth", object_azimuth), ("object_altitude", object_altitude),
                        ("sun_azimuth", sun_azimuth),
                        ("moon_azimuth", moon_azimuth), ("moon_altitude", moon_altitude)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    arrays = []
    for name, sequence, length in (("geopos", geopos, 3),
                                   ("atmosphere", atmosphere, 4),
                                   ("observer", observer, 6)):
        try:
            if len(sequence) < length:
                raise TypeError
            items = tuple(sequence[i] for i in range(length))
        except (TypeError, KeyError, IndexError):
            raise TypeError("%s must be a sequence of at least %d items" % (name, length)) from None
        converted = []
        for value in items:
            if isinstance(value, (str, bytes, bytearray)):
                raise TypeError("%s items must be real numbers" % name)
            try:
                value = float(value)
            except (TypeError, ValueError):
                raise TypeError("%s items must be real numbers" % name) from None
            except OverflowError:
                raise ValueError("%s items must be finite" % name) from None
            if not _math.isfinite(value):
                raise ValueError("%s items must be finite" % name)
            converted.append(value)
        arrays.append(tuple(converted))
    geo, atm, obs = arrays
    if not -90 <= geo[1] <= 90:
        raise ValueError("latitude must be between -90 and 90 degrees")
    if not -500 <= geo[2] <= 25000:
        raise ValueError("altitude must be between -500 and 25000 meters")
    code, arcus, atm_out, obs_out, message = _capi.swe_topo_arcus_visionis(
        values[0], geo, atm, obs, flags, *values[1:]
    )
    if code < 0:
        error = SwissEphemerisError("topo_arcus_visionis", code, (arcus,), message)
        error.atmosphere = atm_out
        error.observer = obs_out
        raise error
    return code, arcus, atm_out, obs_out, message


def utc_time_zone(
    year: int, month: int, day: int, hour: int, minute: int,
    second: float, offset: float,
) -> tuple:
    """Convert a Gregorian date and time by subtracting an hour offset.

    :Args: int year, int month, int day, int hour, int minute, float second,
        float offset

    :Param int year: Gregorian year in astronomical numbering, from -1000000
        through 1000000. Year 0 represents 1 BCE.
    :Param int month: Calendar month, 1 through 12.
    :Param int day: Day of month, from 1 through the last day of the month,
        accounting for Gregorian leap years even before its historical
        adoption.
    :Param int hour: Hour of day, 0 through 23.
    :Param int minute: Minute of hour, 0 through 59.
    :Param float second: Finite seconds, from 0 inclusive to 61 exclusive.
        Values of 60 or more indicate a positive leap second, whose actual
        occurrence is not checked. Fractional seconds are accepted.
    :Param float offset: Finite offset in decimal hours from -24 through 24,
        which libswe subtracts from the input time. For local time to UTC,
        use the local offset east of Greenwich as positive and west as
        negative. For UTC to local time use its opposite. Fractional hours
        allow offsets such as 5.5 or 5.75.
    :Return: ``(year, month, day, hour, minute, second)``. The first five
        fields are integers and second is a float, potentially with
        fractional or leap seconds. Subtracting the offset may change the
        date.
    :Rtype: tuple[int, int, int, int, int, float]
    :Raises TypeError: If a calendar field is not an integer or second or
        offset is not a real number.
    :Raises ValueError: If a date or time field is outside its allowed
        range, or second or offset is non-finite or outside its allowed
        range.
    :Raises OverflowError: If a calendar field exceeds its C integer range.

    Offsets that are whole minutes preserve seconds exactly. Fractional
    minutes can introduce floating-point rounding. The Gregorian calendar
    applies throughout. Libswe does not determine the offset for a location
    or date. It does not know daylight-saving rules and
    does not check whether a leap second occurred on the given date.
    """
    year, month, day, hour, minute = (
        _operator.index(value) for value in (year, month, day, hour, minute)
    )
    if any(not -(2**31) <= value < 2**31 for value in (year, month, day, hour, minute)):
        raise OverflowError("calendar field does not fit in a signed 32-bit integer")
    if not -1000000 <= year <= 1000000:
        raise ValueError("year must be between -1000000 and 1000000")
    if not 1 <= month <= 12:
        raise ValueError("month must be between 1 and 12")
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    month_lengths = (31, 29 if leap else 28, 31, 30, 31, 30,
                     31, 31, 30, 31, 30, 31)
    if not 1 <= day <= month_lengths[month - 1]:
        raise ValueError("day is outside the Gregorian month")
    if not 0 <= hour <= 23 or not 0 <= minute <= 59:
        raise ValueError("hour or minute is outside its allowed range")
    values = []
    for name, value in (("second", second), ("offset", offset)):
        if isinstance(value, (str, bytes, bytearray)):
            raise TypeError("%s must be a real number" % name)
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise TypeError("%s must be a real number" % name) from None
        except OverflowError:
            raise ValueError("%s must be finite" % name) from None
        if not _math.isfinite(value):
            raise ValueError("%s must be finite" % name)
        values.append(value)
    second, offset = values
    if not 0 <= second < 61:
        raise ValueError("second must be at least 0 and less than 61")
    if not -24 <= offset <= 24:
        raise ValueError("offset must be between -24 and 24 hours")
    offset_minutes = offset * 60.0
    if offset_minutes.is_integer():
        # Keep seconds separate so that a minute boundary and a leap second
        # survive the shift exactly. Let libswe handle Gregorian rollover.
        day_shift, minute_of_day = divmod(hour * 60 + minute - int(offset_minutes), 1440)
        if day_shift:
            year, month, day, _, _, _ = _capi.swe_utc_time_zone(
                year, month, day, 0, 0, 0.0, -24.0 * day_shift
            )
        hour, minute = divmod(minute_of_day, 60)
        return year, month, day, hour, minute, second
    return _capi.swe_utc_time_zone(year, month, day, hour, minute, second, offset)



def utc_to_jd(
    year: int, month: int, day: int, hour: int, minute: int,
    second: float, cal: int = constants.SE_GREG_CAL,
) -> tuple:
    """Convert a UTC calendar date and time to Julian days in TT and UT1.

    :Args: int year, int month, int day, int hour, int minute, float second,
        int cal=SE_GREG_CAL

    :Param int year: Astronomical calendar year from -100000 to 100000;
        year 0 represents 1 BCE. The bound protects libswe integer
        arithmetic.
    :Param int month: Calendar month, 1 through 12.
    :Param int day: Day of the selected calendar month.
    :Param int hour: UTC hour, 0 through 23.
    :Param int minute: UTC minute, 0 through 59.
    :Param float second: Finite UTC second, including fractions. Libswe
        accepts 0 through values below 61; seconds of 60 or more require
        23:59 on a valid positive leap-second date when input is treated as
        UTC.
    :Param int cal: ``SE_GREG_CAL`` (default) for the Gregorian calendar or
        ``SE_JUL_CAL`` for the Julian calendar.
    :Return: ``(return_code, dates, message)``. The nonnegative status and
        original warning are preserved. Dates is ``(jd_tt, jd_ut1)``: Julian
        days in Terrestrial Time (TT, historically ET) and Universal Time
        (UT1). Message is empty when libswe provides no text.
    :Rtype: tuple[int, tuple[float, float], str]
    :Raises SwissEphemerisError: If libswe returns a negative status,
        including for invalid dates, times or leap seconds. The exception
        preserves both Julian days in ``xx``, the status in ``return_code``
        and message in ``serr``.
    :Raises TypeError: If calendar fields are not integers or second is not
        a real number.
    :Raises ValueError: If year is outside the supported range, second is
        non-finite, or cal is not a supported calendar.
    :Raises OverflowError: If an integer argument exceeds the C integer
        range.

    Before 1972 libswe treats the input as UT1 rather than UTC. It can also
    use UT1 later when its leap-second table is insufficient. Known leap
    seconds are built in; additional entries may be supplied in
    seleapsec.txt in the configured ephemeris path.
    """
    year, month, day, hour, minute, cal = (
        _operator.index(value) for value in (year, month, day, hour, minute, cal)
    )
    if any(not -(2**31) <= value < 2**31 for value in (year, month, day, hour, minute, cal)):
        raise OverflowError("calendar field does not fit in a signed 32-bit integer")
    if not -100000 <= year <= 100000:
        raise ValueError("year must be between -100000 and 100000")
    if cal not in (constants.SE_GREG_CAL, constants.SE_JUL_CAL):
        raise ValueError("cal must be SE_GREG_CAL or SE_JUL_CAL")
    if isinstance(second, (str, bytes, bytearray)):
        raise TypeError("second must be a real number")
    try:
        second = float(second)
    except (TypeError, ValueError):
        raise TypeError("second must be a real number") from None
    except OverflowError:
        raise ValueError("second must be finite") from None
    if not _math.isfinite(second):
        raise ValueError("second must be finite")
    code, dates, message = _capi.swe_utc_to_jd(year, month, day, hour, minute, second, cal)
    if code < 0:
        raise SwissEphemerisError("utc_to_jd", code, dates, message)
    return code, dates, message



def version() -> str:
    """Return the Swiss Ephemeris version.

    :Args: None

    :Return: The Swiss Ephemeris version string.
    :Rtype: str
    """
    return _capi.swe_version()

def vis_limit_mag(
    tjd_ut: float, geopos, objectname: str, *,
    atmosphere=(0.0, 0.0, 0.0, 0.0),
    observer=(0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    flags: int = constants.SEFLG_SWIEPH,
) -> tuple:
    """Calculate an object's limiting visual magnitude at a given time.

    :Args: float tjd_ut, seq geopos, str objectname, seq atmosphere=(0.0,
        0.0, 0.0, 0.0), seq observer=(0.0, 0.0, 0.0, 0.0, 0.0, 0.0), int
        flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param geopos: At least three numbers: geographic longitude in degrees
        east positive, latitude in degrees north positive and altitude above
        sea level in meters. Additional items are ignored.
    :Type geopos: sequence of float
    :Param str objectname: ASCII planet, asteroid-number or fixed-star name,
        without NUL and shorter than the libswe AS_MAXCH buffer. Numeric
        prefixes must fit the safe asteroid identifier range. The Sun is not
        a valid target. Libswe lowercases the name before the first comma.
    :Param atmosphere: Keyword-only sequence of at least four numbers:
        pressure in mbar (hPa), temperature in degrees Celsius, relative
        humidity in percent and atmospheric visibility. Visibility >= 1 is
        meteorological range in km; between 0 and 1 it is the extinction
        coefficient; zero lets libswe derive it. Nonpositive pressure asks
        for an altitude estimate, with zero temperature and humidity also
        requesting defaults. Extra items are ignored; default is four zeros.
    :Type atmosphere: sequence of float
    :Param observer: Keyword-only sequence of at least six numbers: age in
        years, Snellen visual acuity, binocular flag (0 monocular, 1
        binocular), optical magnification, aperture in mm and optical
        transmission. Zero age and acuity default to 36 and 1; zero
        magnification selects binocular naked-eye observation. The last four
        values are relevant with ``SE_HELFLAG_OPTICAL_PARAMS``. Extra items
        are ignored; default is six zeros.
    :Type observer: sequence of float
    :Param int flags: Keyword-only ephemeris and heliacal options, default
        ``SEFLG_SWIEPH``. Options include ``SE_HELFLAG_OPTICAL_PARAMS``,
        ``SE_HELFLAG_VISLIM_DARK`` (Sun at nadir), and
        ``SE_HELFLAG_VISLIM_NOMOON`` (Moon at nadir).
    :Return: ``(code, details, objectname_out, atmosphere_out, observer_out,
        message)``. Code -2 means the object is below the horizon; 0
        indicates photopic vision, bit 1 scotopic vision, and bit 2 near the
        transition. The name, atmospheric and observer parameters reflect
        changes made by libswe. Message is its warning or an empty string.
        Details contains ten floats:

        * 0: limiting visual magnitude; -100 if the object is below the
          horizon. If this limit exceeds the object's magnitude, the object
          is visible.
        * 1 and 2: unrefracted object altitude and azimuth in degrees.
        * 3 and 4: Sun altitude and azimuth in degrees.
        * 5 and 6: Moon altitude and azimuth in degrees.
        * 7: object's visual magnitude.
        * 8 and 9: currently unused and initialized to zero.

        Azimuths are measured from north toward east. Values may be partial
        when the object is below the horizon.
    :Rtype: tuple[int, tuple[float, ...], str, tuple[float, ...],
        tuple[float, ...], str]
    :Raises SwissEphemerisError: If libswe returns -1. The exception retains
        details in ``xx``, the post-call name in ``objectname``, atmospheric
        and observer arrays in ``atmosphere`` and ``observer``, and the
        original status and message in ``return_code`` and ``serr``.
    :Raises TypeError: If an argument has an incompatible type or a sequence
        is too short.
    :Raises ValueError: If tjd_ut is non-finite, objectname contains NUL or
        exceeds the safe name or numeric-prefix limit.
    :Raises UnicodeEncodeError: If objectname contains non-ASCII characters.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe may change tidal acceleration and sets its topocentric observer;
    these changes persist, including if a later calculation fails.
    """
    if isinstance(tjd_ut, (str, bytes, bytearray)):
        raise TypeError("tjd_ut must be a real number")
    try:
        tjd_ut = float(tjd_ut)
    except (TypeError, ValueError):
        raise TypeError("tjd_ut must be a real number") from None
    except OverflowError:
        raise ValueError("tjd_ut must be finite") from None
    if not _math.isfinite(tjd_ut):
        raise ValueError("tjd_ut must be finite")
    code, details, name, atmosphere_out, observer_out, message = _capi.swe_vis_limit_mag(
        tjd_ut, geopos, atmosphere, observer, objectname, flags
    )
    if code == -1:
        error = SwissEphemerisError("vis_limit_mag", code, details, message)
        error.objectname = name
        error.atmosphere = atmosphere_out
        error.observer = observer_out
        raise error
    return code, details, name, atmosphere_out, observer_out, message

