/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_mooncross_node_doc,
    "swe_mooncross_node(jd_et, flag, /)\n"
    "\n"
    "Find a lunar crossing of the ecliptic in Terrestrial Time.\n"
    "\n"
    ":Args: float jd_et, int flag\n"
    "\n"
    ":Param float jd_et: Starting Julian day in Terrestrial Time (TT),\n"
    "    historically called Ephemeris Time (ET); the search is forward.\n"
    ":Param int flag: Calculation flags passed to ``swe_calc``, including\n"
    "    the ephemeris selection. ``SEFLG_TRUEPOS``, ``SEFLG_NONUT`` and\n"
    "    ``SEFLG_SIDEREAL`` affect the position; sidereal calculations use\n"
    "    the configured sidereal mode. Libswe adds ``SEFLG_SPEED``. The\n"
    "    algorithm requires ecliptic polar coordinates and speed in degrees;\n"
    "    equatorial, Cartesian and radian flags do not describe this\n"
    "    crossing.\n"
    ":Return: ``(jd_cross, xlon, xlat, serr)``. The crossing is a Julian day\n"
    "    in TT. Xlon and xlat are the Moon's ecliptic longitude and latitude\n"
    "    in degrees at the crossing; latitude is within one milliarcsecond\n"
    "    of zero. On error the returned date is earlier than jd_et, normally\n"
    "    jd_et - 1, and serr contains an error message. Coordinates not\n"
    "    written by libswe are initialized to zero. Otherwise serr contains\n"
    "    a warning or is empty.\n"
    ":Rtype: tuple[float, float, float, str]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If flag exceeds its C integer range.\n"
    ":Raises ValueError: If an input is non-finite or flags include XYZ,\n"
    "    RADIANS, HELCTR or BARYCTR.\n"
    "\n"
    "Libswe compares the starting latitude with daily samples beginning one\n"
    "day later, then refines a sign change. Its loops have no fixed limit;\n"
    "non-finite inputs or incompatible flags can prevent convergence."
);

static PyObject *
capi_swe_mooncross_node(PyObject *self, PyObject *args)
{
    double jd_et, crossing, longitude = 0.0, latitude = 0.0;
    int flag;
    char serr[AS_MAXCH] = {0};
    PyObject *message;

    if (!PyArg_ParseTuple(args, "di:swe_mooncross_node", &jd_et, &flag))
        return NULL;
    if (capi_check_crossing(0.0, jd_et, flag, SEFLG_HELCTR | SEFLG_BARYCTR) < 0)
        return NULL;
    crossing = swe_mooncross_node(jd_et, (int32) flag, &longitude, &latitude, serr);
    message = capi_decode_serr(serr);
    if (message == NULL)
        return NULL;
    return Py_BuildValue("dddN", crossing, longitude, latitude, message);
}
