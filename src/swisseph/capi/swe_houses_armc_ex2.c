/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

#include <ctype.h>
#include <limits.h>
#include <stdio.h>

PyDoc_STRVAR(
    capi_swe_houses_armc_ex2_doc,
    "swe_houses_armc_ex2(armc, geolat, eps, hsys, ascmc, /)\n"
    "\n"
    "Calculate house cusps, additional points and speeds from an ARMC.\n"
    "\n"
    ":Args: float armc, float geolat, float eps, int hsys, sequence ascmc\n"
    "\n"
    ":Param float armc: Right ascension of the midheaven in degrees.\n"
    ":Param float geolat: Geographic latitude in degrees, north positive.\n"
    ":Param float eps: Obliquity of the ecliptic in degrees.\n"
    ":Param int hsys: C integer character code of the house method, such as\n"
    "    ``ord('P')`` for Placidus or ``ord('G')`` for Gauquelin sectors. It\n"
    "    must fit in unsigned char or equal EOF. Lowercase codes are\n"
    "    accepted.\n"
    ":Param ascmc: At least ten numeric values copied into the input/output\n"
    "    array; extra items are ignored. For Sunshine houses index 9 supplies\n"
    "    the Sun's declination in degrees from -24 to 24 inclusive. The\n"
    "    special value 99 reuses libswe's saved solar declination, or zero\n"
    "    if none was saved. Sunshine calls can change that saved state.\n"
    ":Type ascmc: sequence of float\n"
    ":Return: ``(return_code, cusps, ascmc_out, cusp_speed, ascmc_speed,\n"
    "    serr)``. Libswe's status, all arrays, and error or warning text are\n"
    "    preserved on success or failure. Cusps retain C indexing, with a\n"
    "    zero at index 0 and house cusps at 1 through 12 in degrees.\n"
    "    Gauquelin has 37 values, with sectors 1 through 36 numbered\n"
    "    clockwise. Cusp speeds have the same indexing and length in degrees\n"
    "    per day. Both are initialized to zero before the call. Ascmc has ten\n"
    "    entries:\n"
    "\n"
    "    * 0: ascendant in degrees.\n"
    "    * 1: midheaven (MC) in degrees.\n"
    "    * 2: ARMC in degrees.\n"
    "    * 3: vertex in degrees.\n"
    "    * 4: equatorial ascendant in degrees.\n"
    "    * 5: Walter Koch co-ascendant in degrees.\n"
    "    * 6: Michael Munkasey co-ascendant in degrees.\n"
    "    * 7: Munkasey polar ascendant in degrees.\n"
    "    * 8: reserved, currently zero.\n"
    "    * 9: solar declination for Sunshine, otherwise currently zero.\n"
    "\n"
    "    Ascmc speeds contain ten values corresponding to these points in\n"
    "    degrees per day; indices 8 and 9 are currently zero. The wrapper\n"
    "    requests both speed arrays, with solar declination held fixed.\n"
    "    Invalid Sunshine declination gives a negative status, zeros the\n"
    "    output arrays except ascmc[9], and reports an error. Polar failures\n"
    "    can return Porphyry cusps and speeds with a negative status; for\n"
    "    Gauquelin, indices 13 through 36 are zero on such a failure.\n"
    ":Rtype: tuple[int, tuple[float, ...], tuple[float, ...], tuple[float,\n"
    "    ...], tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument has an incompatible type or ascmc\n"
    "    contains fewer than ten items.\n"
    ":Raises OverflowError: If a numeric argument exceeds its C type range.\n"
    ":Raises ValueError: If hsys is outside the unsigned-char range and is\n"
    "    not EOF, because libswe passes it to C toupper."
);

static PyObject *
capi_swe_houses_armc_ex2(PyObject *self, PyObject *args)
{
    double armc, geolat, eps, cusps[37] = {0}, ascmc[10];
    double cusp_speed[37] = {0}, ascmc_speed[10] = {0};
    double *values[4] = {cusps, ascmc, cusp_speed, ascmc_speed};
    int hsys, code, count, lengths[4];
    char serr[AS_MAXCH] = {0};
    PyObject *ascmc_input, *arrays[4] = {NULL, NULL, NULL, NULL}, *message;

    if (!PyArg_ParseTuple(args, "dddiO:swe_houses_armc_ex2",
                          &armc, &geolat, &eps, &hsys, &ascmc_input))
        return NULL;
    if (hsys != EOF && (hsys < 0 || hsys > UCHAR_MAX)) {
        PyErr_SetString(PyExc_ValueError, "hsys must fit in unsigned char or be EOF");
        return NULL;
    }
    if (capi_sequence_to_doubles(ascmc_input, 10, ascmc,
                                 "swe_houses_armc_ex2", "ascmc") < 0)
        return NULL;
    count = toupper(hsys) == 'G' ? 37 : 13;
    lengths[0] = count;
    lengths[1] = 10;
    lengths[2] = count;
    lengths[3] = 10;
    code = swe_houses_armc_ex2(armc, geolat, eps, hsys, cusps, ascmc,
                               cusp_speed, ascmc_speed, serr);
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
