/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

#include <ctype.h>
#include <limits.h>
#include <stdio.h>

PyDoc_STRVAR(
    capi_swe_houses_doc,
    "swe_houses(tjd_ut, geolat, geolon, hsys, /)\n\n"
    "Calculate house cusps and additional points for a location and time.\n\n"
    ":Args: float tjd_ut, float geolat, float geolon, int hsys\n\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT). Libswe uses\n"
    "    Delta T internally and computes houses for the true equator and\n"
    "    equinox of date.\n"
    ":Param float geolat: Geographic latitude in degrees, north positive.\n"
    ":Param float geolon: Geographic longitude in degrees, east positive.\n"
    ":Param int hsys: C integer character code for the house method, such as\n"
    "    ``ord('P')`` for Placidus or ``ord('G')`` for Gauquelin sectors.\n"
    "    It must fit in unsigned char or equal EOF. Libswe accepts lowercase\n"
    "    codes and treats ``g`` as Gauquelin.\n"
    ":Return: ``(return_code, cusps, ascmc)``. Libswe returns 0 on success\n"
    "    or a negative status on failure. The arrays are preserved on error.\n"
    "    ``cusps`` keeps C indexing: index 0 is zero and indices 1 through\n"
    "    12 hold house cusps in degrees. For Gauquelin the tuple instead has\n"
    "    37 values, with sectors 1 through 36 numbered clockwise. Other\n"
    "    house cusps are numbered counterclockwise. ``ascmc`` has 10 values:\n\n"
    "    * 0: ascendant in degrees.\n"
    "    * 1: midheaven (MC) in degrees.\n"
    "    * 2: right ascension of the MC (ARMC) in degrees.\n"
    "    * 3: vertex in degrees.\n"
    "    * 4: equatorial ascendant in degrees.\n"
    "    * 5: Walter Koch co-ascendant in degrees.\n"
    "    * 6: Michael Munkasey co-ascendant in degrees.\n"
    "    * 7: Munkasey polar ascendant in degrees.\n"
    "    * 8: reserved; currently zero.\n"
    "    * 9: Sun declination in degrees for Sunshine houses; otherwise\n"
    "      currently zero.\n\n"
    "    The wrapper initializes both arrays to zero before calling libswe.\n"
    "    At polar latitudes Placidus, Koch and Gauquelin may fail; libswe\n"
    "    returns a negative status with Porphyry cusps. On Gauquelin failure\n"
    "    indices 13 through 36 are zero. Sunshine can also fall back to\n"
    "    Porphyry if the solar position is unavailable. This function has no\n"
    "    error-message output.\n"
    ":Rtype: tuple[int, tuple[float, ...], tuple[float, ...]]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If an argument exceeds its C type range.\n"
    ":Raises ValueError: If hsys is outside the unsigned-char range and is\n"
    "    not EOF, because libswe passes it to C toupper."
);

static PyObject *
capi_swe_houses(PyObject *self, PyObject *args)
{
    double tjd_ut, geolat, geolon, cusps[37] = {0}, ascmc[10] = {0};
    int hsys, code, count;
    PyObject *cusp_tuple = NULL, *ascmc_tuple = NULL;

    if (!PyArg_ParseTuple(args, "dddi:swe_houses", &tjd_ut, &geolat, &geolon, &hsys))
        return NULL;
    if (hsys != EOF && (hsys < 0 || hsys > UCHAR_MAX)) {
        PyErr_SetString(PyExc_ValueError, "hsys must fit in unsigned char or be EOF");
        return NULL;
    }
    count = toupper(hsys) == 'G' ? 37 : 13;
    code = swe_houses(tjd_ut, geolat, geolon, hsys, cusps, ascmc);
    cusp_tuple = PyTuple_New(count);
    ascmc_tuple = PyTuple_New(10);
    if (cusp_tuple == NULL || ascmc_tuple == NULL)
        goto error;
    for (int i = 0; i < count; i++) {
        PyObject *value = PyFloat_FromDouble(cusps[i]);
        if (value == NULL)
            goto error;
        PyTuple_SET_ITEM(cusp_tuple, i, value);
    }
    for (int i = 0; i < 10; i++) {
        PyObject *value = PyFloat_FromDouble(ascmc[i]);
        if (value == NULL)
            goto error;
        PyTuple_SET_ITEM(ascmc_tuple, i, value);
    }
    return Py_BuildValue("iNN", code, cusp_tuple, ascmc_tuple);

error:
    Py_XDECREF(cusp_tuple);
    Py_XDECREF(ascmc_tuple);
    return NULL;
}
