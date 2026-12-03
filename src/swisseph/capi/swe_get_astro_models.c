/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_get_astro_models_doc,
    "swe_get_astro_models(samod, iflag, /)\n\n"
    "Select and describe libswe's astronomical models.\n\n"
    ":Args: str samod, int iflag\n\n"
    ":Param str samod: ASCII model selection without NUL, at most 255 bytes.\n"
    "    An empty string selects the models for the current libswe version;\n"
    "    a string beginning with ``SE`` selects those of a version, such as\n"
    "    ``SE2.06``. A string starting with a digit supplies comma-separated\n"
    "    model numbers in the order Delta T, long-term precession, short-term\n"
    "    precession, nutation, frame bias, JPL Horizons, JPL Horizons\n"
    "    approximation and sidereal time. Zero selects a model default.\n"
    "    Numeric fields must fit C integers and use known model numbers.\n"
    "    Include ``+`` to request a list of all available models.\n"
    ":Param int iflag: Ephemeris and JPL Horizons flag mask passed to libswe,\n"
    "    affecting the description and possibly tidal acceleration.\n"
    ":Return: ``(samod_out, details)``: the post-call model string and the\n"
    "    multiline description. Libswe currently does not rewrite samod.\n"
    "    Text is decoded as UTF-8 with surrogateescape.\n"
    ":Rtype: tuple[str, str]\n"
    ":Raises TypeError: If samod is not a string or iflag is not an integer.\n"
    ":Raises UnicodeEncodeError: If samod contains non-ASCII text.\n"
    ":Raises ValueError: If samod contains NUL, is too long, or specifies\n"
    "    numeric models outside the known range.\n"
    ":Raises OverflowError: If iflag exceeds the C integer range.\n\n"
    "Despite its name, this function calls swe_set_astro_models and can\n"
    "change the current astronomical models and tidal acceleration. Libswe\n"
    "provides no output-buffer size argument. None is not accepted because\n"
    "the current implementation can pass a null samod to a string formatter."
);

static PyObject *
capi_swe_get_astro_models(PyObject *self, PyObject *args)
{
    PyObject *model_obj, *model_out, *details_out;
    char samod[AS_MAXCH], details[65536] = {0};
    int flags;

    if (!PyArg_ParseTuple(args, "Oi:swe_get_astro_models", &model_obj, &flags))
        return NULL;
    if (capi_astro_models_string(model_obj, samod) < 0)
        return NULL;
    swe_get_astro_models(samod, details, (int32) flags);
    model_out = PyUnicode_DecodeASCII(samod, (Py_ssize_t) strlen(samod), "strict");
    if (model_out == NULL)
        return NULL;
    details_out = PyUnicode_DecodeUTF8(details, (Py_ssize_t) strlen(details), "surrogateescape");
    if (details_out == NULL) {
        Py_DECREF(model_out);
        return NULL;
    }
    return Py_BuildValue("NN", model_out, details_out);
}
