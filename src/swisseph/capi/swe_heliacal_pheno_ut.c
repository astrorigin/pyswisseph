/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_heliacal_pheno_ut_doc,
    "swe_heliacal_pheno_ut(tjd_ut, dgeo, datm, dobs, objectname, event_type,\n"
    "    helflag, /)\n"
    "\n"
    "Calculate details relevant to heliacal visibility at a given time.\n"
    "\n"
    ":Args: float tjd_ut, sequence dgeo, sequence datm, sequence dobs, str\n"
    "    objectname, int event_type, int helflag\n"
    "\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT).\n"
    ":Param dgeo: At least three numbers: geographic longitude in degrees\n"
    "    east positive, latitude in degrees north positive, and altitude\n"
    "    above sea level in meters. Libswe accepts altitudes from -500 to\n"
    "    25000 meters. Additional items are ignored.\n"
    ":Type dgeo: sequence of float\n"
    ":Param datm: At least four numbers: atmospheric pressure in mbar (hPa),\n"
    "    temperature in degrees Celsius, relative humidity in percent, and\n"
    "    atmospheric visibility. A visibility of at least 1 gives\n"
    "    meteorological range in km, a value between 0 and 1 gives the\n"
    "    extinction coefficient, and zero lets libswe derive it from the\n"
    "    other values. Nonpositive pressure requests an altitude-based\n"
    "    estimate. When pressure is estimated, zero temperature and humidity\n"
    "    request default estimates. Additional items are ignored.\n"
    ":Type datm: sequence of float\n"
    ":Param dobs: At least six numbers: observer age in years (zero defaults\n"
    "    to 36), Snellen visual acuity (zero defaults to 1), binocular flag\n"
    "    (0 monocular, 1 binocular), optical magnification (0 defaults to\n"
    "    binocular naked eye, 1 is naked eye), aperture in mm, and optical\n"
    "    transmission. The last four are relevant with\n"
    "    ``SE_HELFLAG_OPTICAL_PARAMS``. Additional items are ignored.\n"
    ":Type dobs: sequence of float\n"
    ":Param str objectname: ASCII planet or fixed-star name without NUL.\n"
    "    Libswe copies at most 30 initial characters, stopping at the first\n"
    "    character other than a letter, digit, space, hyphen or comma.\n"
    ":Param int event_type: ``SE_HELIACAL_RISING`` (morning first),\n"
    "    ``SE_HELIACAL_SETTING`` (evening last), ``SE_EVENING_FIRST`` or\n"
    "    ``SE_MORNING_LAST``. The latter two apply to Mercury, Venus and\n"
    "    Moon.\n"
    ":Param int helflag: Bit mask selecting an ephemeris and heliacal\n"
    "    options, including ``SE_HELFLAG_OPTICAL_PARAMS``,\n"
    "    ``SE_HELFLAG_VISLIM_DARK`` and ``SE_HELFLAG_VISLIM_NOMOON``.\n"
    "    ``SE_HELFLAG_NO_DETAILS`` does not suppress VR estimates here.\n"
    ":Return: ``(return_code, darr, datm_out, dobs_out, serr)``. The code is\n"
    "    the libswe status, normally 0 on success and -1 on error. ``serr``\n"
    "    contains its error or warning text. ``datm_out`` and ``dobs_out``\n"
    "    contain the copied atmospheric and observer arrays after libswe's\n"
    "    modifications, including changes made before an error. ``darr``\n"
    "    contains 50 floats, initialized to zero before the call. On success:\n"
    "\n"
    "    * 0, 1, 2: object topocentric unrefracted, apparent refracted and\n"
    "      geocentric altitudes in degrees.\n"
    "    * 3: object azimuth in degrees.\n"
    "    * 4, 5: Sun topocentric altitude and azimuth in degrees.\n"
    "    * 6, 7: actual topocentric and geocentric arcus visionis in degrees.\n"
    "    * 8, 9: Sun-object azimuth difference and actual arcus separation\n"
    "      in degrees.\n"
    "    * 10: atmospheric extinction coefficient.\n"
    "    * 11: minimum topocentric arcus visionis in degrees.\n"
    "    * 12, 13, 14: first, optimum and last visibility times according to\n"
    "      the VR method, as Julian days UT.\n"
    "    * 15: Yallop best visibility time as a Julian day UT.\n"
    "    * 16: lunar crescent width in degrees.\n"
    "    * 17, 18: Yallop q-test value and category.\n"
    "    * 19: object parallax in degrees.\n"
    "    * 20: object visual magnitude.\n"
    "    * 21, 22: object and Sun rise or set times as Julian days UT.\n"
    "    * 23, 24: rise/set lag and visibility duration in days.\n"
    "    * 25: lunar crescent length in degrees.\n"
    "    * 26, 27: elongation in degrees and illuminated fraction in percent.\n"
    "    * 28 through 49: currently unwritten by libswe and therefore zero.\n"
    "\n"
    "    Unavailable VR dates and durations can be ``TJD_INVALID``. A skipped\n"
    "    VR calculation can leave the duration at zero. Even on success,\n"
    "    the native values can include a date near Julian day zero or\n"
    "    reversed endpoints with a negative duration (SWE-013).\n"
    ":Rtype: tuple[int, tuple[float, ...], tuple[float, ...], tuple[float,\n"
    "    ...], str]\n"
    ":Raises TypeError: If arguments or sequence items have incompatible\n"
    "    types or a sequence is too short.\n"
    ":Raises OverflowError: If a numeric argument exceeds its C type range.\n"
    ":Raises UnicodeEncodeError: If objectname contains non-ASCII characters.\n"
    ":Raises ValueError: If objectname contains NUL or an unsafe numeric\n"
    "    prefix.\n"
    "\n"
    "This function provides visibility details for a given time, rather than\n"
    "searching for the next heliacal event. After the altitude check it sets\n"
    "the libswe topocentric position and may change tidal acceleration; these\n"
    "state changes are not restored, including when a later calculation\n"
    "fails.\n\n"
    "Dates outside the safe native range or non-finite array items raise\n"
    "ValueError before reaching libswe.\n"
);

static PyObject *
capi_swe_heliacal_pheno_ut(PyObject *self, PyObject *args)
{
    double tjd_ut, dgeo[3], datm[4], dobs[6], darr[50] = {0};
    int event_type, helflag;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *geo_obj, *atm_obj, *obs_obj, *name_obj, *ascii;
    PyObject *arrays[3] = {NULL, NULL, NULL};
    double *values[3] = {darr, datm, dobs};
    int lengths[3] = {50, 4, 6};
    PyObject *message, *result;
    char *name;
    Py_ssize_t name_length;

    if (!PyArg_ParseTuple(args, "dOOOOii:swe_heliacal_pheno_ut",
                          &tjd_ut, &geo_obj, &atm_obj, &obs_obj, &name_obj,
                          &event_type, &helflag))
        return NULL;
    if (capi_heliacal_arrays(geo_obj, atm_obj, obs_obj, dgeo, datm, dobs, tjd_ut,
                             "swe_heliacal_pheno_ut") < 0)
        return NULL;
    ascii = PyUnicode_AsASCIIString(name_obj);
    if (ascii == NULL)
        return NULL;
    if (PyBytes_AsStringAndSize(ascii, &name, &name_length) < 0) {
        Py_DECREF(ascii);
        return NULL;
    }
    if (memchr(name, '\0', (size_t) name_length) != NULL) {
        Py_DECREF(ascii);
        PyErr_SetString(PyExc_ValueError, "objectname must not contain NUL");
        return NULL;
    }
    size_t prefix_length = 0;
    while (prefix_length < 30 &&
           (isalnum((unsigned char) name[prefix_length]) ||
            strchr(" -,", name[prefix_length]) != NULL) &&
           name[prefix_length] != '\0')
        prefix_length++;
    if (capi_heliacal_asteroid_prefix(name, prefix_length) < 0) {
        Py_DECREF(ascii);
        return NULL;
    }
    code = swe_heliacal_pheno_ut(tjd_ut, dgeo, datm, dobs, name,
                                 (int32) event_type, (int32) helflag, darr, serr);
    Py_DECREF(ascii);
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
    message = capi_decode_serr(serr);
    if (message == NULL)
        goto error;
    result = Py_BuildValue("iNNNN", (int) code, arrays[0], arrays[1], arrays[2], message);
    return result;

error:
    for (int i = 0; i < 3; i++)
        Py_XDECREF(arrays[i]);
    return NULL;
}
