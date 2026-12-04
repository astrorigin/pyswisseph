/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_lmt_to_lat_doc,
    "swe_lmt_to_lat(tjd_lmt, geolon, /)\n"
    "\n"
    "Convert Local Mean Time (LMT) to Local Apparent Time (LAT).\n"
    "\n"
    ":Args: float tjd_lmt, float geolon\n"
    "\n"
    ":Param float tjd_lmt: Julian day in Local Mean Time (LMT).\n"
    ":Param float geolon: Geographic longitude in degrees, east positive and\n"
    "    west negative. Libswe uses it to determine the Universal Time at\n"
    "    which to evaluate the equation of time.\n"
    ":Return: ``(return_code, tjd_lat, serr)``. The status is 0 on success\n"
    "    and negative on error. The output is a Julian day in Local Apparent\n"
    "    Time (LAT), initialized to 0.0 before the call. The message is\n"
    "    libswe's error or warning text, or an empty string, and can\n"
    "    accompany success.\n"
    ":Rtype: tuple[int, float, str]\n"
    ":Raises TypeError: If an argument cannot be converted to a C double.\n"
    ":Raises OverflowError: If a numeric argument exceeds the C double range.\n"
    "\n"
    "LAT is apparent solar time and LMT is mean solar time. Their difference\n"
    "LAT - LMT is the equation of time. Libswe evaluates solar positions;\n"
    "messages can reflect initialization or ephemeris fallback.\n"
    "The calculation evaluates the equation of time at the corresponding UT."
);

static PyObject *
capi_swe_lmt_to_lat(PyObject *self, PyObject *args)
{
    double input, geolon, output = 0.0;
    int32 code;
    char serr[AS_MAXCH] = {0};

    if (!PyArg_ParseTuple(args, "dd:swe_lmt_to_lat", &input, &geolon))
        return NULL;
    if (capi_check_ephemeris_jd(input - geolon / 360.0) < 0)
        return NULL;
    code = swe_lmt_to_lat(input, geolon, &output, serr);
    return Py_BuildValue("idN", (int) code, output, capi_decode_serr(serr));
}
