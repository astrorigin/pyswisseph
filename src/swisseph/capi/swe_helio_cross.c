/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_helio_cross_doc,
    "swe_helio_cross(ipl, x2cross, jd_et, iflag, dir, /)\n"
    "\n"
    "Find a heliocentric longitude crossing in Terrestrial Time.\n"
    "\n"
    ":Args: int ipl, float x2cross, float jd_et, int iflag, int dir\n"
    "\n"
    ":Param int ipl: Swiss Ephemeris identifier of an object with a\n"
    "    heliocentric orbit, such as ``SE_MARS``. Libswe rejects the Sun,\n"
    "    Moon, lunar nodes and apsides. Numbered asteroids use\n"
    "    ``SE_AST_OFFSET`` plus their catalog number.\n"
    ":Param float x2cross: Target heliocentric longitude in degrees.\n"
    ":Param float jd_et: Starting Julian day in Terrestrial Time (TT),\n"
    "    historically called Ephemeris Time (ET).\n"
    ":Param int iflag: Calculation flags passed to libswe, including the\n"
    "    ephemeris selection. Libswe adds ``SEFLG_HELCTR`` and\n"
    "    ``SEFLG_SPEED``. The algorithm expects ecliptic longitude in degrees\n"
    "    and its speed; incompatible coordinate or unit flags can invalidate\n"
    "    the calculation.\n"
    ":Param int dir: Search direction. A nonnegative value searches forward;\n"
    "    a negative value searches backward. Libswe recommends 1 or -1.\n"
    ":Return: ``(return_code, jd_cross, serr)``. The status is 0 on success\n"
    "    and negative on error. ``jd_cross`` is the crossing Julian day in\n"
    "    TT. It is initialized to 0.0 by the wrapper and remains so if libswe\n"
    "    returns without writing it. ``serr`` is the error or warning text,\n"
    "    or an empty string. A successful calculation can include a warning,\n"
    "    for example when an ephemeris fallback occurs.\n"
    ":Rtype: tuple[int, float, str]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If an argument exceeds its C type range.\n"
    ":Raises ValueError: If an input is non-finite or flags include XYZ,\n"
    "    RADIANS, BARYCTR or TOPOCTR.\n"
    "    Also raised if ipl is SE_ECL_NUT or between 9000 and 9099.\n"
    "\n"
    "Libswe iterates without a fixed iteration limit. Non-finite dates or\n"
    "longitudes and incompatible flags can prevent convergence.\n"
    "\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-011. Libswe divides the longitude error by x[3] to update the\n"
    "trial date. For SE_ECL_NUT, x[3] is nutation in obliquity and can be\n"
    "zero. CAPI rejects this body before the unbounded native search.\n"
    "With SEFLG_TOPOCTR, plaus_iflag clears SEFLG_HELCTR and the native\n"
    "calculation can return zero speed for Earth. CAPI rejects this flag.\n"
    "Identifiers 9000 through 9099 can be remapped to the Sun after\n"
    "the native body check. CAPI rejects this range, including raw\n"
    "planetary moon test mode.\n"
);

static PyObject *
capi_swe_helio_cross(PyObject *self, PyObject *args)
{
    int ipl, iflag, dir;
    double x2cross, jd_et, jd_cross = 0.0;
    char serr[AS_MAXCH] = {0};
    int32 code;

    if (!PyArg_ParseTuple(args, "iddii:swe_helio_cross",
                          &ipl, &x2cross, &jd_et, &iflag, &dir))
        return NULL;
    /* SWE-011: plaus_iflag clears the forced HELCTR bit for TOPOCTR.
     * The resulting Earth speed is zero and the solver divides by it. */
    if (capi_check_crossing(x2cross, jd_et, iflag,
                            SEFLG_BARYCTR | SEFLG_TOPOCTR) < 0)
        return NULL;
    if (capi_check_helio_cross_body(ipl) < 0)
        return NULL;
    code = swe_helio_cross((int32) ipl, x2cross, jd_et, (int32) iflag,
                           (int32) dir, &jd_cross, serr);
    return Py_BuildValue("idN", (int) code, jd_cross, capi_decode_serr(serr));
}
