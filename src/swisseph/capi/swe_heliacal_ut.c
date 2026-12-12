/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_heliacal_ut_doc,
    "swe_heliacal_ut(tjd_start, dgeo, datm, dobs, objectname, event_type,\n"
    "    helflag, /)\n"
    "\n"
    "Find the next heliacal event after a given Universal Time.\n"
    "\n"
    ":Args: float tjd_start, sequence dgeo, sequence datm, sequence dobs, str\n"
    "    objectname, int event_type, int helflag\n"
    "\n"
    ":Param float tjd_start: Search start as a Julian day in Universal Time.\n"
    ":Param dgeo: Geographic longitude in degrees east positive, latitude in\n"
    "    degrees north positive, and altitude above sea level in meters.\n"
    "    Libswe accepts altitudes from -500 through 25000 meters. The\n"
    "    documented search range is approximately 60 degrees south to 60\n"
    "    degrees north. At least three items are required; extras are\n"
    "    ignored.\n"
    ":Type dgeo: sequence of float\n"
    ":Param datm: At least four numbers: pressure in mbar (hPa), temperature\n"
    "    in degrees Celsius, relative humidity in percent, and atmospheric\n"
    "    visibility. Visibility at least 1 is meteorological range in km;\n"
    "    between 0 and 1 it is the extinction coefficient; 0 derives it from\n"
    "    the other values. Nonpositive pressure requests an altitude-based\n"
    "    estimate. In that case zero temperature and humidity request default\n"
    "    estimates. Extra items are ignored.\n"
    ":Type datm: sequence of float\n"
    ":Param dobs: At least six numbers: age in years (zero defaults to 36),\n"
    "    Snellen acuity (zero defaults to 1), binocular flag (0 monocular,\n"
    "    1 binocular), optical magnification (0 defaults to binocular naked\n"
    "    eye, 1 is naked eye), aperture in mm, and optical transmission. The\n"
    "    last four are relevant with ``SE_HELFLAG_OPTICAL_PARAMS``. Extra\n"
    "    items are ignored.\n"
    ":Type dobs: sequence of float\n"
    ":Param str objectname: ASCII planet or fixed-star name without NUL.\n"
    "    Libswe copies at most 30 initial characters, stopping at the first\n"
    "    character other than a letter, digit, space, hyphen or comma.\n"
    ":Param int event_type: ``SE_HELIACAL_RISING`` (morning first),\n"
    "    ``SE_HELIACAL_SETTING`` (evening last), ``SE_EVENING_FIRST`` or\n"
    "    ``SE_MORNING_LAST``. The last two ordinarily apply to Mercury, Venus\n"
    "    and the Moon. Acronychal events are available with arcus visionis\n"
    "    methods; object and event combinations are checked by libswe.\n"
    ":Param int helflag: Ephemeris and heliacal flag mask. Options include\n"
    "    ``SE_HELFLAG_OPTICAL_PARAMS``, ``SE_HELFLAG_NO_DETAILS``,\n"
    "    ``SE_HELFLAG_VISLIM_DARK``, ``SE_HELFLAG_VISLIM_NOMOON`` and\n"
    "    ``SE_HELFLAG_SEARCH_1_PERIOD``.\n"
    ":Return: ``(return_code, dret, datm_out, dobs_out, serr)``. The code\n"
    "    is the libswe status: 0 on success, -1 on error, and potentially\n"
    "    -2 when a limited search finds no event. ``serr`` is the error or\n"
    "    warning text. The returned atmosphere and observer tuples contain\n"
    "    values after libswe modifications, including before an error.\n"
    "    ``dret`` is initialized to 50 zeros before the call. On success its\n"
    "    first three slots hold the primary date, optimum and end in UT\n"
    "    Julian days. A detailed window starts at the primary date. Arcus\n"
    "    visionis methods return a single estimate with two trailing zeros.\n"
    "    For non-lunar visibility-limit searches, SE_HELFLAG_NO_DETAILS\n"
    "    skips refinement and can change the first date, leaving the next\n"
    "    two slots zero. The lunar visibility-limit search still computes\n"
    "    all three dates with this flag (SWE-015).\n"
    "    Libswe can write partial results on error; unwritten values retain\n"
    "    their initial zeros.\n"
    ":Rtype: tuple[int, tuple[float, ...], tuple[float, ...], tuple[float,\n"
    "    ...], str]\n"
    ":Raises TypeError: If an argument or sequence item has an incompatible\n"
    "    type, or a sequence is too short.\n"
    ":Raises OverflowError: If a numeric argument exceeds its C type range.\n"
    ":Raises UnicodeEncodeError: If objectname contains non-ASCII characters.\n"
    ":Raises ValueError: If objectname contains NUL or an unsafe numeric\n"
    "    prefix.\n"
    "\n"
    "At high latitudes or for circumpolar stars, some events may be missed.\n"
    "After the altitude check, libswe sets its topocentric position and may\n"
    "change tidal acceleration. Those changes persist after a later error.\n\n"
    "Dates outside the safe native range or non-finite array items raise\n"
    "ValueError before reaching libswe.\n"
    "Event identifiers outside 1 through 6, and numbered asteroids on the\n"
    "visibility-limit path for morning first and evening last, also raise\n"
    "ValueError.\n"
);

static PyObject *
capi_swe_heliacal_ut(PyObject *self, PyObject *args)
{
    double tjd_start, dgeo[3], datm[4], dobs[6], dret[50] = {0};
    int event_type, helflag;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *geo_obj, *atm_obj, *obs_obj, *name_obj, *ascii;
    PyObject *arrays[3] = {NULL, NULL, NULL};
    double *values[3] = {dret, datm, dobs};
    int lengths[3] = {50, 4, 6};
    PyObject *message, *result;
    char *name;
    Py_ssize_t name_length;

    if (!PyArg_ParseTuple(args, "dOOOOii:swe_heliacal_ut",
                          &tjd_start, &geo_obj, &atm_obj, &obs_obj, &name_obj,
                          &event_type, &helflag))
        return NULL;
    /* SWE-001: The visibility search derives a conjunction table index
     * from the event; bounding the body alone cannot guard that index. */
    if (capi_check_range(event_type >= SE_HELIACAL_RISING &&
                         event_type <= SE_ACRONYCHAL_SETTING,
                         "event_type must be between 1 and 6") < 0)
        return NULL;
    if (capi_heliacal_arrays(geo_obj, atm_obj, obs_obj, dgeo, datm, dobs, tjd_start,
                             "swe_heliacal_ut") < 0)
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
    /* SWE-001: find_conjunct_sun also indexes by body. Numbered asteroids
     * exceed its planet table on this visibility-limit branch; arcus
     * visionis takes a different path. */
    int asteroid = capi_heliacal_asteroid_prefix(name, prefix_length);
    if (asteroid < 0 ||
        capi_check_range(!asteroid || event_type > SE_HELIACAL_SETTING ||
                         (helflag & SE_HELFLAG_AVKIND),
                         "the visibility-limit search cannot safely "
                         "handle numbered asteroids") < 0) {
        Py_DECREF(ascii);
        return NULL;
    }
    code = swe_heliacal_ut(tjd_start, dgeo, datm, dobs, name,
                           (int32) event_type, (int32) helflag, dret, serr);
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
