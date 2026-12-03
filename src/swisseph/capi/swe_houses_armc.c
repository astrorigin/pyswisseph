/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

#include <ctype.h>
#include <limits.h>
#include <stdio.h>

PyDoc_STRVAR(
    capi_swe_houses_armc_doc,
    "swe_houses_armc(armc, geolat, eps, hsys, ascmc, /)\n\n"
    "Calculate house cusps from an ARMC and obliquity.\n\n"
    ":Args: float armc, float geolat, float eps, int hsys, sequence ascmc\n\n"
    ":Param float armc: Right ascension of the midheaven in degrees.\n"
    ":Param float geolat: Geographic latitude in degrees, north positive.\n"
    ":Param float eps: Obliquity of the ecliptic in degrees.\n"
    ":Param int hsys: C integer character code of a house method, such as\n"
    "    ``ord('P')`` for Placidus or ``ord('G')`` for Gauquelin. It must fit\n"
    "    in unsigned char or equal EOF. Lowercase codes are accepted.\n"
    ":Param ascmc: Sequence of at least ten numeric values copied into the\n"
    "    C input/output array; additional items are ignored. For Sunshine\n"
    "    houses, index 9 supplies the Sun's declination in degrees, from\n"
    "    -24 to 24 inclusive. The special value 99 tells libswe to reuse the\n"
    "    saved solar declination from an earlier call, or zero if none was\n"
    "    saved. This saved state can also affect later Sunshine calculations.\n"
    ":Type ascmc: sequence of float\n"
    ":Return: ``(return_code, cusps, ascmc_out)``. The status is 0 on success\n"
    "    and negative on failure. Arrays reflect libswe's outputs even on\n"
    "    error. Cusps retain C indexing: index 0 is zero and indices 1 to 12\n"
    "    contain house cusps in degrees. Gauquelin returns 37 entries with\n"
    "    indices 1 to 36 numbered clockwise. The ten ascmc values are:\n\n"
    "    * 0: ascendant in degrees.\n"
    "    * 1: midheaven (MC) in degrees.\n"
    "    * 2: ARMC in degrees.\n"
    "    * 3: vertex in degrees.\n"
    "    * 4: equatorial ascendant in degrees.\n"
    "    * 5: Walter Koch co-ascendant in degrees.\n"
    "    * 6: Michael Munkasey co-ascendant in degrees.\n"
    "    * 7: Munkasey polar ascendant in degrees.\n"
    "    * 8: reserved; currently zero.\n"
    "    * 9: solar declination for Sunshine, otherwise currently zero.\n\n"
    "    On invalid Sunshine declination libswe returns an error, zeros the\n"
    "    cusps and indices 0 to 8, and leaves index 9 as supplied. Polar\n"
    "    failures for Placidus, Koch or Gauquelin return a negative status\n"
    "    with Porphyry cusps; Gauquelin entries 13 to 36 are then zero.\n"
    "    This function has no error-message output.\n"
    ":Rtype: tuple[int, tuple[float, ...], tuple[float, ...]]\n"
    ":Raises TypeError: If an argument has an incompatible type or ascmc\n"
    "    contains fewer than ten items.\n"
    ":Raises OverflowError: If a numeric argument exceeds its C type range.\n"
    ":Raises ValueError: If hsys is outside the unsigned-char range and is\n"
    "    not EOF, because libswe passes it to C toupper."
);

static PyObject *
capi_swe_houses_armc(PyObject *self, PyObject *args)
{
    double armc, geolat, eps, cusps[37] = {0}, ascmc[10];
    int hsys, code, count;
    PyObject *ascmc_input, *cusp_tuple = NULL, *ascmc_tuple = NULL;

    if (!PyArg_ParseTuple(args, "dddiO:swe_houses_armc",
                          &armc, &geolat, &eps, &hsys, &ascmc_input))
        return NULL;
    if (hsys != EOF && (hsys < 0 || hsys > UCHAR_MAX)) {
        PyErr_SetString(PyExc_ValueError, "hsys must fit in unsigned char or be EOF");
        return NULL;
    }
    if (capi_sequence_to_doubles(ascmc_input, 10, ascmc,
                                 "swe_houses_armc", "ascmc") < 0)
        return NULL;
    count = toupper(hsys) == 'G' ? 37 : 13;
    code = swe_houses_armc(armc, geolat, eps, hsys, cusps, ascmc);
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
