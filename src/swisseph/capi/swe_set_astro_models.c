/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_set_astro_models_doc,
    "swe_set_astro_models(samod, iflag, /)\n\n"
    "Select the astronomical models used by libswe.\n\n"
    ":Args: str samod, int iflag\n\n"
    ":Param str samod: ASCII selection without NUL, at most 255 bytes. An\n"
    "    empty string selects current-version models; a string beginning\n"
    "    with ``SE`` selects a version, for example ``SE2.06``. Libswe\n"
    "    considers at most the first 20 bytes of a version selection. A\n"
    "    string starting with a digit specifies up to eight comma-separated\n"
    "    numbers in order: Delta T, long-term precession, short-term\n"
    "    precession, nutation, frame bias, JPL Horizons, JPL Horizons\n"
    "    approximation and sidereal time. Zero selects a default; numeric\n"
    "    fields must be known model numbers. Libswe ignores other formats.\n"
    "    A ``+`` produces a listing only with swe_get_astro_models.\n"
    ":Param int iflag: Ephemeris and JPL Horizons flag mask, used when\n"
    "    selecting tidal acceleration for certain historical versions.\n"
    ":Return: None.\n"
    ":Rtype: None\n"
    ":Raises TypeError: If samod is not a string or iflag is not an integer.\n"
    ":Raises UnicodeEncodeError: If samod contains non-ASCII characters.\n"
    ":Raises ValueError: If samod contains NUL, is too long or specifies a\n"
    "    numeric model outside the known range.\n"
    ":Raises OverflowError: If iflag exceeds the C integer range.\n\n"
    "Model changes persist and affect subsequent calculations. Some\n"
    "historical versions also change the persistent tidal acceleration."
);

static PyObject *
capi_swe_set_astro_models(PyObject *self, PyObject *args)
{
    PyObject *model_obj;
    char samod[AS_MAXCH];
    int flags;

    if (!PyArg_ParseTuple(args, "Oi:swe_set_astro_models", &model_obj, &flags))
        return NULL;
    if (capi_astro_models_string(model_obj, samod) < 0)
        return NULL;
    swe_set_astro_models(samod, (int32) flags);
    Py_RETURN_NONE;
}
