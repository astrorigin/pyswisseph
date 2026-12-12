/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

#include <ctype.h>
#include <limits.h>
#include <stdio.h>

PyDoc_STRVAR(
    capi_swe_houses_ex2_doc,
    "swe_houses_ex2(tjd_ut, iflag, geolat, geolon, hsys, /)\n"
    "\n"
    "Calculate house cusps, additional points and speeds with flags.\n"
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
    "    ``ord('P')`` for Placidus or ``ord('G')`` for Gauquelin. It must fit\n"
    "    in unsigned char or equal EOF. Lowercase codes are accepted.\n"
    "    Prefer uppercase codes except for Sunshine/alt. (``i``). Use\n"
    "    ``N`` for equal houses starting at 0 Aries. In sidereal\n"
    "    projections lowercase n can give different cusps (SWE-028).\n"
    ":Return: ``(return_code, cusps, ascmc, cusp_speed, ascmc_speed, serr)``.\n"
    "    Libswe's status, outputs and warning or error text are preserved.\n"
    "    Cusps retain C indexing: index 0 is zero, indices 1 through 12 hold\n"
    "    cusps; Gauquelin has 36 sectors at 1 through 36 numbered clockwise.\n"
    "    Cusp speeds have the same indexing and length. Ascmc has ten values:\n"
    "\n"
    "    * 0: ascendant; 1: midheaven; 2: ARMC; 3: vertex.\n"
    "    * 4: equatorial ascendant; 5: Walter Koch co-ascendant.\n"
    "    * 6: Munkasey co-ascendant; 7: Munkasey polar ascendant.\n"
    "    * 8: reserved, possibly nonzero; 9: Sunshine solar declination.\n"
    "\n"
    "    Ascmc speeds have ten corresponding entries. Angles and speeds are\n"
    "    in degrees and degrees per day. With ``SEFLG_RADIANS`` cusps, their\n"
    "    speeds and ascmc indices 0 through 7 and their speeds are in radians\n"
    "    and radians per day; Sunshine's ascmc[9] remains in degrees. Arrays\n"
    "    are initialized to zero. A negative status can accompany Porphyry\n"
    "    cusps and speeds on polar failure.\n"
    ":Rtype: tuple[int, tuple[float, ...], tuple[float, ...], tuple[float,\n"
    "    ...], tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument has an incompatible type.\n"
    ":Raises OverflowError: If a numeric argument exceeds its C type range.\n"
    ":Raises ValueError: If hsys is outside the unsigned-char range and is\n"
    "    not EOF, because libswe passes it to C toupper."
);

static PyObject *
capi_swe_houses_ex2(PyObject *self, PyObject *args)
{
    double tjd_ut, geolat, geolon, cusps[37] = {0}, ascmc[10] = {0};
    double cusp_speed[37] = {0}, ascmc_speed[10] = {0};
    double *values[4] = {cusps, ascmc, cusp_speed, ascmc_speed};
    int iflag, hsys, code, count, lengths[4];
    char serr[AS_MAXCH] = {0};
    PyObject *arrays[4] = {NULL, NULL, NULL, NULL}, *message;

    if (!PyArg_ParseTuple(args, "diddi:swe_houses_ex2",
                          &tjd_ut, &iflag, &geolat, &geolon, &hsys))
        return NULL;
    if (hsys != EOF && (hsys < 0 || hsys > UCHAR_MAX)) {
        PyErr_SetString(PyExc_ValueError, "hsys must fit in unsigned char or be EOF");
        return NULL;
    }
    count = toupper(hsys) == 'G' ? 37 : 13;
    lengths[0] = count;
    lengths[1] = 10;
    lengths[2] = count;
    lengths[3] = 10;
    code = swe_houses_ex2(tjd_ut, (int32) iflag, geolat, geolon, hsys,
                          cusps, ascmc, cusp_speed, ascmc_speed, serr);
    for (int i = 0; i < 4; i++) {
        arrays[i] = PyTuple_New(lengths[i]);
        if (arrays[i] == NULL)
            goto error;
        for (int j = 0; j < lengths[i]; j++) {
            PyObject *value = PyFloat_FromDouble(values[i][j]);
            if (value == NULL)
                goto error;
            PyTuple_SET_ITEM(arrays[i], j, value);
        }
    }
    message = capi_decode_serr(serr);
    if (message == NULL)
        goto error;
    return Py_BuildValue("iNNNNN", code, arrays[0], arrays[1], arrays[2], arrays[3], message);

error:
    for (int i = 0; i < 4; i++)
        Py_XDECREF(arrays[i]);
    return NULL;
}
