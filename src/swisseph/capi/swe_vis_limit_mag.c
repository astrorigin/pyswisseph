/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_vis_limit_mag_doc,
    "swe_vis_limit_mag(tjdut, dgeo, datm, dobs, objectname, helflag, /)\n"
    "\n"
    "Calculate the limiting visual magnitude of an object at a given time.\n"
    "\n"
    ":Args: float tjdut, sequence dgeo, sequence datm, sequence dobs, str\n"
    "    objectname, int helflag\n"
    "\n"
    ":Param float tjdut: Julian day in Universal Time (UT).\n"
    ":Param dgeo: At least three numbers: geographic longitude in degrees\n"
    "    east positive, latitude in degrees north positive, altitude in\n"
    "    meters above sea level. Additional items are ignored.\n"
    ":Type dgeo: sequence of float\n"
    ":Param datm: At least four numbers: pressure in mbar (hPa), temperature\n"
    "    in degrees Celsius, relative humidity in percent, and visibility.\n"
    "    Visibility >= 1 is meteorological range in km; between 0 and 1 it\n"
    "    is extinction coefficient; zero derives it from other parameters.\n"
    "    Nonpositive pressure requests an altitude estimate and, then, zero\n"
    "    temperature and humidity request default estimates. Additional\n"
    "    items are ignored.\n"
    ":Type datm: sequence of float\n"
    ":Param dobs: At least six numbers: age in years, Snellen visual acuity,\n"
    "    binocular flag (0 monocular, 1 binocular), optical magnification,\n"
    "    aperture in mm, and optical transmission. Zero age and acuity\n"
    "    default to 36 and 1; zero magnification selects binocular naked eye.\n"
    "    The last four values apply with ``SE_HELFLAG_OPTICAL_PARAMS``. Extra\n"
    "    items are ignored.\n"
    ":Type dobs: sequence of float\n"
    ":Param str objectname: ASCII planet, asteroid-number or fixed-star name,\n"
    "    without NUL and shorter than AS_MAXCH bytes. Libswe lowercases the\n"
    "    part before a comma. Numeric prefixes must fit the asteroid\n"
    "    identifier range. The Sun is rejected by libswe.\n"
    ":Param int helflag: Ephemeris and heliacal option mask. Options include\n"
    "    ``SE_HELFLAG_OPTICAL_PARAMS``, ``SE_HELFLAG_VISLIM_DARK`` and\n"
    "    ``SE_HELFLAG_VISLIM_NOMOON``.\n"
    ":Return: ``(code, details, objectname_out, atmosphere_out, observer_out,\n"
    "    message)``. Code -1 is an error, -2 means below the local horizon,\n"
    "    and only nonnegative codes describe the vision model. A zero\n"
    "    code indicates photopic vision. SE_SCOTOPIC_FLAG (1) indicates\n"
    "    scotopic vision. The bundled libswe never sets the transition\n"
    "    mask SE_MIXEDOPIC_FLAG (2) on success (SWE-014). Message is\n"
    "    libswe's original text.\n"
    "    The name and atmosphere and observer arrays contain post-call\n"
    "    values, including on error. Details contains ten floats initialized\n"
    "    to zero:\n"
    "\n"
    "    * 0: limiting visual magnitude; -100 when below the horizon.\n"
    "    * 1, 2: unrefracted object altitude and azimuth in degrees.\n"
    "    * 3, 4: Sun altitude and azimuth in degrees.\n"
    "    * 5, 6: Moon altitude and azimuth in degrees.\n"
    "    * 7: object's visual magnitude.\n"
    "    * 8, 9: currently unused.\n"
    "\n"
    "    Azimuth is measured from north toward east. If the limit exceeds the\n"
    "    object's magnitude, it is visible. Details may be partial on error.\n"
    ":Rtype: tuple[int, tuple[float, ...], str, tuple[float, ...],\n"
    "    tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument or sequence item has an incompatible\n"
    "    type.\n"
    ":Raises ValueError: If the name contains NUL, is too long, or its\n"
    "    numeric prefix exceeds the safe asteroid identifier range.\n"
    ":Raises UnicodeEncodeError: If objectname is not ASCII.\n"
    ":Raises OverflowError: If a numeric argument exceeds its C type range.\n"
    "\n"
    "Libswe may change tidal acceleration and the topocentric observer; these\n"
    "changes persist, including after a later error.\n\n"
    "Dates outside the safe native range or non-finite array items raise\n"
    "ValueError before reaching libswe.\n"
);

static PyObject *
capi_swe_vis_limit_mag(PyObject *self, PyObject *args)
{
    double tjdut, geo[3], atm[4], obs[6], details[10] = {0};
    double *values[3] = {details, atm, obs};
    int lengths[3] = {10, 4, 6}, flags;
    int32 code;
    char name[AS_MAXCH], serr[AS_MAXCH] = {0};
    char *input;
    Py_ssize_t length;
    PyObject *geo_obj, *atm_obj, *obs_obj, *name_obj, *encoded;
    PyObject *arrays[3] = {NULL, NULL, NULL}, *name_out = NULL, *message = NULL;

    if (!PyArg_ParseTuple(args, "dOOOOi:swe_vis_limit_mag", &tjdut, &geo_obj,
                          &atm_obj, &obs_obj, &name_obj, &flags))
        return NULL;
    if (capi_heliacal_arrays(geo_obj, atm_obj, obs_obj, geo, atm, obs, tjdut,
                             "swe_vis_limit_mag") < 0)
        return NULL;
    encoded = PyUnicode_AsASCIIString(name_obj);
    if (encoded == NULL)
        return NULL;
    if (PyBytes_AsStringAndSize(encoded, &input, &length) < 0) {
        Py_DECREF(encoded);
        return NULL;
    }
    if (memchr(input, '\0', (size_t) length) != NULL || length >= AS_MAXCH) {
        Py_DECREF(encoded);
        PyErr_SetString(PyExc_ValueError, "objectname contains NUL or exceeds the safe length");
        return NULL;
    }
    memcpy(name, input, (size_t) length);
    name[length] = '\0';
    Py_DECREF(encoded);
    if (capi_heliacal_asteroid_prefix(name, (size_t) length) < 0)
        return NULL;
    code = swe_vis_limit_mag(tjdut, geo, atm, obs, name, (int32) flags, details, serr);
    for (int i = 0; i < 3; i++) {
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
    name_out = PyUnicode_DecodeASCII(name, (Py_ssize_t) strlen(name), "strict");
    if (name_out == NULL)
        goto error;
    message = capi_decode_serr(serr);
    if (message == NULL)
        goto error;
    return Py_BuildValue("iNNNNN", (int) code, arrays[0], name_out, arrays[1], arrays[2], message);

error:
    for (int i = 0; i < 3; i++)
        Py_XDECREF(arrays[i]);
    Py_XDECREF(name_out);
    Py_XDECREF(message);
    return NULL;
}
