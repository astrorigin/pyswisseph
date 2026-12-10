/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_calc_ut_doc,
    "swe_calc_ut(tjd_ut, ipl, iflag, /)\n"
    "\n"
    "Compute the position and speed of a celestial body for a Julian day in\n"
    "Universal Time.\n"
    "\n"
    ":Args: float tjd_ut, int ipl, int iflag\n"
    "\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT). Libswe computes\n"
    "    Delta T internally and evaluates the ephemeris in Terrestrial Time.\n"
    "    Use ``swe_calc`` instead when the input is already expressed in\n"
    "    Terrestrial Time (TT), historically called Ephemeris Time (ET).\n"
    ":Param int ipl: Swiss Ephemeris body number. The public ``SE_*`` body\n"
    "    constants identify planets, the Moon, lunar nodes, apsides, and\n"
    "    other predefined bodies. Numbered asteroids use\n"
    "    ``SE_AST_OFFSET + minor_planet_number``. ``SE_ECL_NUT`` is a special\n"
    "    value that returns obliquity and nutation instead of a body\n"
    "    position.\n"
    ":Param int iflag: Bit mask composed from ``SEFLG_*`` constants. It\n"
    "    selects the ephemeris, reference center, coordinate system, equinox,\n"
    "    apparent or true position, angular unit, and whether speed is\n"
    "    calculated. A value of zero requests the usual apparent geocentric\n"
    "    ecliptic polar position referred to the true equinox of date, using\n"
    "    the default ephemeris. The CAPI wrapper passes the mask to libswe\n"
    "    without validation or defaults.\n"
    ":Return: A three-item tuple ``(return_code, xx, serr)`` containing:\n"
    "\n"
    "    * ``return_code``: the signed 32-bit value returned by libswe. A\n"
    "      non-negative value contains the flags actually used and can differ\n"
    "      from *iflag*. The value is ``-1`` after a fatal libswe error.\n"
    "    * ``xx``: a tuple of six floats. For polar ecliptic coordinates\n"
    "      these are longitude, latitude, distance, speed in longitude, speed\n"
    "      in latitude, and speed in distance. Angular positions are in\n"
    "      degrees and angular speeds in degrees per day unless\n"
    "      ``SEFLG_RADIANS`` is active. Distances are in astronomical units\n"
    "      and radial speeds in astronomical units per day. Without\n"
    "      ``SEFLG_SPEED`` or ``SEFLG_SPEED3``, the three speed values are\n"
    "      zero.\n"
    "    * ``serr``: the exact error or warning string returned by libswe, or\n"
    "      an empty string when no message was produced. A non-empty string\n"
    "      can accompany a successful calculation, for example when libswe\n"
    "      falls back to a different ephemeris.\n"
    "\n"
    "    With ``SEFLG_EQUATORIAL``, the first two position values are right\n"
    "    ascension and declination and the corresponding speeds replace the\n"
    "    ecliptic angular speeds. With ``SEFLG_XYZ``, ``xx`` contains\n"
    "    ``x, y, z, dx, dy, dz`` in astronomical units and astronomical units\n"
    "    per day.\n"
    "\n"
    "    For ``ipl == SE_ECL_NUT``, ``xx[0]`` is the true obliquity of the\n"
    "    ecliptic, ``xx[1]`` the mean obliquity, ``xx[2]`` nutation in\n"
    "    longitude, ``xx[3]`` nutation in obliquity, and the final two values\n"
    "    are zero. The angles follow ``SEFLG_RADIANS``.\n"
    "\n"
    "    After a fatal error, libswe returns ``-1``, sets all six values in\n"
    "    ``xx`` to zero, and describes the error in ``serr``. The CAPI\n"
    "    wrapper preserves this result and does not translate it into an\n"
    "    exception.\n"
    ":Rtype: tuple[int, tuple[float, float, float, float, float, float], str]\n\n"
    "Non-finite dates or dates outside the safe ephemeris calendar range\n"
    "raise ValueError before reaching libswe.\n"
    ":Raises ValueError: If the flags select unsafe three-point speed\n"
    "    calculation for SE_ECL_NUT.\n"
    "\n"
    ".. rubric:: Known issues\n"
    "\n"
    "For SE_ECL_NUT, SEFLG_XYZ or SEFLG_EQUATORIAL can return zero or stale\n"
    "coordinates with a successful status. CAPI rejects three-point speed\n"
    "calculations for this body before libswe reads uninitialized values. With\n"
    "both speed flags, SEFLG_SPEED takes precedence over SEFLG_SPEED3. SPEED\n"
    "with TOPOCTR still selects the three-point path unless aberration is\n"
    "disabled. On this UT path, SEFLG_TRUEPOS also disables aberration. See\n"
    "SWE-010 in BUGS.txt.\n"
);

static PyObject *
capi_swe_calc_ut(PyObject *self, PyObject *args)
{
    double tjd_ut;
    int ipl;
    int iflag;
    double xx[6] = {0.0};
    char serr[AS_MAXCH] = {0};
    int32 return_code;

    if (!PyArg_ParseTuple(
            args,
            "dii:swe_calc_ut",
            &tjd_ut,
            &ipl,
            &iflag)) {
        return NULL;
    }
    if (capi_check_ephemeris_jd(tjd_ut) < 0)
        return NULL;

    /* SWE-010: swe_calc_ut normalizes flags before calling swe_calc. */
    if (ipl == SE_ECL_NUT && capi_check_ecl_nut_speed(iflag, 1) < 0)
        return NULL;
    return_code = swe_calc_ut(
        tjd_ut,
        ipl,
        (int32) iflag,
        xx,
        serr
    );

    return Py_BuildValue(
        "i(dddddd)N",
        (int) return_code,
        xx[0],
        xx[1],
        xx[2],
        xx[3],
        xx[4],
        xx[5],
        capi_decode_serr(serr)
    );
}
