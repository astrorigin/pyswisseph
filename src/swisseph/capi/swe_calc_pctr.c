/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_calc_pctr_doc,
    "swe_calc_pctr(tjd_et, ipl, iplctr, iflag, /)\n"
    "\n"
    "Compute the position and speed of a target body relative to another\n"
    "body.\n"
    "\n"
    ":Args: float tjd_et, int ipl, int iplctr, int iflag\n"
    "\n"
    ":Param float tjd_et: Julian day in Terrestrial Time (TT), historically\n"
    "    called Ephemeris Time (ET).\n"
    ":Param int ipl: Swiss Ephemeris body number of the target object whose\n"
    "    position is requested. The target may be a planet, planetary moon,\n"
    "    asteroid, or another body supported by libswe. Numbered asteroids\n"
    "    use ``SE_AST_OFFSET + minor_planet_number``.\n"
    ":Param int iplctr: Swiss Ephemeris body number of the center object from\n"
    "    which the target is observed. The target and center body numbers\n"
    "    must be different.\n"
    ":Param int iflag: Bit mask composed from ``SEFLG_*`` constants. It\n"
    "    selects the ephemeris, coordinate system, equinox, apparent or true\n"
    "    position, angular unit, and whether speed is calculated. The CAPI\n"
    "    wrapper forwards the mask unchanged after the speed check below.\n"
    "    Libswe removes ``SEFLG_HELCTR`` and ``SEFLG_BARYCTR`` because the\n"
    "    reference center is explicitly specified by *iplctr*.\n"
    ":Return: A three-item tuple ``(return_code, xx, serr)`` containing:\n"
    "\n"
    "    * ``return_code``: the signed 32-bit value returned by libswe. A\n"
    "      non-negative value contains the flags returned for the calculation\n"
    "      and can differ from *iflag*. The value is ``-1`` after a fatal\n"
    "      libswe error.\n"
    "    * ``xx``: a tuple of six floats describing the target relative to\n"
    "      the center. For polar ecliptic coordinates these are longitude,\n"
    "      latitude, distance, speed in longitude, speed in latitude, and\n"
    "      speed in distance. Angular positions are in degrees and angular\n"
    "      speeds in degrees per day unless ``SEFLG_RADIANS`` is active.\n"
    "      Distances are in astronomical units and radial speeds in\n"
    "      astronomical units per day. Without ``SEFLG_SPEED``, the three\n"
    "      speed values are zero.\n"
    "    * ``serr``: the exact error or warning string returned by libswe, or\n"
    "      an empty string when no message was produced. A non-empty string\n"
    "      can accompany a successful calculation, for example when libswe\n"
    "      falls back to a different ephemeris.\n"
    "\n"
    "    The current libswe implementation does not support an explicitly\n"
    "    requested ``SEFLG_MOSEPH`` calculation because the internal\n"
    "    planetocentric calculation requires barycentric positions. However,\n"
    "    a request for the Swiss or JPL ephemeris can succeed after an\n"
    "    internal fallback involving Moshier data. In that case the return\n"
    "    code can retain the originally requested ephemeris flag; inspect\n"
    "    ``serr`` to detect the fallback.\n"
    "\n"
    "    With ``SEFLG_EQUATORIAL``, the first two position values are right\n"
    "    ascension and declination and the corresponding speeds replace the\n"
    "    ecliptic angular speeds. With XYZ but no RADIANS, ``xx`` contains\n"
    "    ``x, y, z, dx, dy, dz`` in astronomical units and astronomical units\n"
    "    per day.\n"
    "\n"
    "    Libswe calculates the target and center in a common barycentric\n"
    "    frame before deriving the requested relative position. Light-time,\n"
    "    light deflection, aberration, precession, nutation, and sidereal\n"
    "    conversion are applied according to *iflag*.\n"
    "\n"
    "    The CAPI wrapper initializes ``xx`` to six zeros before calling\n"
    "    libswe because some early fatal-error paths do not write the C\n"
    "    output array. It preserves the negative return code and ``serr``\n"
    "    instead of translating the failure into an exception.\n"
    ":Rtype: tuple[int, tuple[float, float, float, float, float, float], str]\n\n"
    "Non-finite dates or dates outside the safe ephemeris calendar range\n"
    "raise ValueError before reaching libswe.\n"
    ":Raises ValueError: If the flags select unsafe three-point speed\n"
    "    calculation for SE_ECL_NUT.\n"
    "\n"
    ".. rubric:: Known issues\n"
    "\n"
    "CAPI preserves the native result for SEFLG_XYZ with SEFLG_RADIANS.\n"
    "Libswe multiplies x and y by pi/180 and, with SEFLG_SPEED, applies\n"
    "the same factor to dx and dy. It leaves z and dz unchanged in both\n"
    "ecliptic and equatorial coordinates (SWE-018). Omit SEFLG_RADIANS\n"
    "for Cartesian output.\n"
    "\n"
    "Libswe prepares obliquity and nutation with the supplied flags, even for\n"
    "ordinary bodies. For distinct bodies CAPI rejects flags that select three-\n"
    "point speed on that path. With both speed flags, SEFLG_SPEED takes\n"
    "precedence over SEFLG_SPEED3. SPEED with TOPOCTR still selects the three-\n"
    "point path unless aberration is disabled. SEFLG_TRUEPOS also disables\n"
    "aberration here. See SWE-010 in BUGS.txt.\n"
);

static PyObject *
capi_swe_calc_pctr(PyObject *self, PyObject *args)
{
    double tjd_et;
    int ipl;
    int iplctr;
    int iflag;
    double xx[6] = {0.0};
    char serr[AS_MAXCH] = {0};
    int32 return_code;

    if (!PyArg_ParseTuple(
            args,
            "diii:swe_calc_pctr",
            &tjd_et,
            &ipl,
            &iplctr,
            &iflag)) {
        return NULL;
    }
    if (capi_check_ephemeris_jd(tjd_et) < 0)
        return NULL;

    /* SWE-010: swe_calc_pctr normalizes the flags and computes SE_ECL_NUT
     * internally even for ordinary bodies. Equal bodies fail before it. */
    if (ipl != iplctr && capi_check_ecl_nut_speed(iflag, 1) < 0)
        return NULL;
    return_code = swe_calc_pctr(
        tjd_et,
        (int32) ipl,
        (int32) iplctr,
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
