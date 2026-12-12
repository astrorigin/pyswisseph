/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

#include <ctype.h>
#include <limits.h>
#include <stdio.h>

PyDoc_STRVAR(
    capi_swe_houses_ex_doc,
    "swe_houses_ex(tjd_ut, iflag, geolat, geolon, hsys, /)\n"
    "\n"
    "Calculate house cusps and additional points with flags.\n"
    "\n"
    ":Args: float tjd_ut, int iflag, float geolat, float geolon, int hsys\n"
    "\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT).\n"
    ":Param int iflag: Libswe flag mask. ``SEFLG_SIDEREAL`` selects sidereal\n"
    "    houses, ``SEFLG_NONUT`` selects the mean equator and equinox of\n"
    "    date, and ``SEFLG_RADIANS`` requests radians. If no sidereal mode\n"
    "    has been configured, libswe initializes Fagan/Bradley as the\n"
    "    default.\n"
    ":Param float geolat: Geographic latitude in degrees, north positive.\n"
    ":Param float geolon: Geographic longitude in degrees, east positive.\n"
    ":Param int hsys: Integer character code of the house method, for example\n"
    "    ``ord('P')`` for Placidus or ``ord('G')`` for Gauquelin sectors. It\n"
    "    must fit in unsigned char or equal EOF. Lowercase codes are\n"
    "    accepted.\n"
    "    Prefer uppercase codes except for Sunshine/alt. (``i``). Use\n"
    "    ``N`` for equal houses starting at 0 Aries. In sidereal\n"
    "    projections lowercase n can give different cusps (SWE-028).\n"
    ":Return: ``(return_code, cusps, ascmc)``. Libswe's status and arrays are\n"
    "    preserved on success and failure. Cusps retain C indexing: index 0\n"
    "    is zero, indices 1 through 12 hold cusps; Gauquelin has 36 sectors\n"
    "    at indices 1 through 36 numbered clockwise. Ascmc has ten values:\n"
    "\n"
    "    * 0: ascendant; 1: midheaven; 2: ARMC; 3: vertex.\n"
    "    * 4: equatorial ascendant; 5: Walter Koch co-ascendant.\n"
    "    * 6: Munkasey co-ascendant; 7: Munkasey polar ascendant.\n"
    "    * 8: reserved, possibly nonzero; 9: Sunshine solar declination.\n"
    "\n"
    "    Angles are in degrees unless ``SEFLG_RADIANS`` is set, when cusps\n"
    "    and ascmc indices 0 through 7 are in radians. Sunshine's declination\n"
    "    at index 9 remains in degrees. Arrays are initialized to zero. A\n"
    "    negative status can accompany Porphyry cusps on polar failure.\n"
    "    This function has no message output.\n"
    ":Rtype: tuple[int, tuple[float, ...], tuple[float, ...]]\n"
    ":Raises TypeError: If an argument has an incompatible type.\n"
    ":Raises OverflowError: If a numeric argument exceeds its C type range.\n"
    ":Raises ValueError: If hsys is outside the unsigned-char range and is\n"
    "    not EOF, because libswe passes it to C toupper."
);

static PyObject *
capi_swe_houses_ex(PyObject *self, PyObject *args)
{
    double tjd_ut, geolat, geolon, cusps[37] = {0}, ascmc[10] = {0};
    int iflag, hsys, code, count;
    PyObject *cusp_tuple = NULL, *ascmc_tuple = NULL;

    if (!PyArg_ParseTuple(args, "diddi:swe_houses_ex",
                          &tjd_ut, &iflag, &geolat, &geolon, &hsys))
        return NULL;
    if (hsys != EOF && (hsys < 0 || hsys > UCHAR_MAX)) {
        PyErr_SetString(PyExc_ValueError, "hsys must fit in unsigned char or be EOF");
        return NULL;
    }
    count = toupper(hsys) == 'G' ? 37 : 13;
    code = swe_houses_ex(tjd_ut, (int32) iflag, geolat, geolon, hsys, cusps, ascmc);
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
