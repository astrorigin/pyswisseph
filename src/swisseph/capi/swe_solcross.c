/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_solcross_doc,
    "swe_solcross(x2cross, jd_et, flag, /)\n"
    "\n"
    "Find the next solar longitude crossing in Terrestrial Time.\n"
    "\n"
    ":Args: float x2cross, float jd_et, int flag\n"
    "\n"
    ":Param float x2cross: Target ecliptic longitude in degrees, or right\n"
    "    ascension in degrees when ``SEFLG_EQUATORIAL`` is set. Angular\n"
    "    differences are normalized to a full revolution.\n"
    ":Param float jd_et: Starting Julian day in Terrestrial Time (TT),\n"
    "    historically called Ephemeris Time (ET). The search is forward.\n"
    ":Param int flag: Calculation flags passed to ``swe_calc``, including\n"
    "    the ephemeris selection. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT``,\n"
    "    ``SEFLG_SIDEREAL`` and ``SEFLG_EQUATORIAL`` affect the position.\n"
    "    Libswe adds ``SEFLG_SPEED``. The algorithm requires angular\n"
    "    coordinates and speed in degrees; Cartesian and radian flags are\n"
    "    incompatible. Heliocentric or barycentric solar coordinates are\n"
    "    unsuitable for this search. Sidereal calculations use the configured\n"
    "    sidereal mode.\n"
    ":Return: ``(jd_cross, serr)``. The date is the crossing Julian day in\n"
    "    TT. On error libswe returns a date earlier than jd_et, normally\n"
    "    jd_et - 1, and supplies an error message. Otherwise serr contains\n"
    "    any warning or is empty. Libswe documents precision of one\n"
    "    milliarcsecond.\n"
    ":Rtype: tuple[float, str]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If flag exceeds its C integer range.\n"
    ":Raises ValueError: If an input is non-finite or flags include XYZ,\n"
    "    RADIANS, HELCTR or BARYCTR.\n"
    "\n"
    "Libswe iterates without a fixed limit; non-finite inputs or incompatible\n"
    "flags can prevent convergence."
);

static PyObject *
capi_swe_solcross(PyObject *self, PyObject *args)
{
    double longitude, jd_et, crossing;
    int flag;
    char serr[AS_MAXCH] = {0};
    PyObject *message;

    if (!PyArg_ParseTuple(args, "ddi:swe_solcross", &longitude, &jd_et, &flag))
        return NULL;
    if (capi_check_crossing(longitude, jd_et, flag, SEFLG_HELCTR | SEFLG_BARYCTR) < 0)
        return NULL;
    crossing = swe_solcross(longitude, jd_et, (int32) flag, serr);
    message = capi_decode_serr(serr);
    if (message == NULL)
        return NULL;
    return Py_BuildValue("dN", crossing, message);
}
