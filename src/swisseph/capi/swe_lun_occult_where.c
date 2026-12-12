/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_lun_occult_where_doc,
    "swe_lun_occult_where(tjd_ut, ipl, starname, ifl, /)\n"
    "\n"
    "Find where a lunar occultation is central or maximal at a given time.\n"
    "\n"
    ":Args: float tjd_ut, int ipl, str starname, int ifl\n"
    "\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT).\n"
    ":Param int ipl: Swiss Ephemeris object identifier; use ``SE_SUN`` for a\n"
    "    solar eclipse. A nonempty starname selects a fixed star instead.\n"
    ":Param str starname: Fixed-star search name or empty string for a\n"
    "    numbered object. Names follow swe_fixstar conventions. UTF-8 input\n"
    "    must contain no NUL and fit within twice ``SE_MAX_STNAME`` bytes.\n"
    "    Libswe can rewrite this name, returning its canonical designation.\n"
    ":Param int ifl: Ephemeris flag mask; libswe retains only ephemeris bits.\n"
    ":Return: ``(return_flags, starname_out, geopos, attr, serr)``. A\n"
    "    negative return code indicates an error; zero indicates no\n"
    "    occultation; positive bits describe eclipse type (``SE_ECL_TOTAL``,\n"
    "    ``SE_ECL_ANNULAR``, ``SE_ECL_PARTIAL``) and centrality\n"
    "    (``SE_ECL_CENTRAL`` or ``SE_ECL_NONCENTRAL``). The post-call name,\n"
    "    arrays and error or warning message are preserved even on error.\n"
    "\n"
    "    Geopos contains ten floats. Indices 0 and 1 are geographic longitude\n"
    "    (east positive) and latitude (north positive), in degrees, at the\n"
    "    central or maximum point when an occultation occurs. When the code\n"
    "    is zero, these coordinates need not describe an occultation. Indices\n"
    "    2 through 9 are not currently calculated and are initialized to zero\n"
    "    by this wrapper.\n"
    "\n"
    "    Attr contains 20 floats at the computed location and time:\n"
    "\n"
    "    * 0: linear magnitude, which can exceed 1 in totality.\n"
    "    * 1: ratio of lunar diameter to object diameter.\n"
    "    * 2: native obscuration, normally the fraction covered for partial\n"
    "      overlap and the disc area ratio for an annular event. For a\n"
    "      point source, indices 0, 1 and 2 are 1, 0 and 1.\n"
    "    * 3: core shadow diameter in km.\n"
    "    * 4: object azimuth in degrees from south toward west.\n"
    "    * 5 and 6: true and apparent object altitude in degrees.\n"
    "    * 7: angular separation of Moon and object in degrees.\n"
    "    * 8: for the Sun, NASA magnitude, equal to attribute 0 for a\n"
    "      partial eclipse or attribute 1 for a total or annular eclipse.\n"
    "    * 9 and 10: solar eclipse Saros series and member, or -99999999\n"
    "      when unavailable.\n"
    "    * 11 through 19: currently unused.\n"
    "\n"
    "    Unwritten values are initialized to zero.\n"
    ":Rtype: tuple[int, str, tuple[float, ...], tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument has an incompatible type.\n"
    ":Raises ValueError: If starname is invalid, or an empty starname is\n"
    "    paired with SE_MOON or its remapped identifiers 9100 through 9199.\n"
    ":Raises OverflowError: If a numeric argument exceeds its C type range.\n"
    "\n"
    "Libswe sets its topocentric position and may change tidal acceleration;\n"
    "these changes persist, including after a later error.\n\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-016. In totality, attr[2] is the ratio of apparent disc areas\n"
    "(Moon to object), which exceeds 1 for a finite target.\n"
    "With zero flags, attr[2] can be 1 even without overlap.\n"
    "See :ref:`occultation-magnitude` for the formulas and special cases.\n"
);

static PyObject *
capi_swe_lun_occult_where(PyObject *self, PyObject *args)
{
    double tjd_ut, geopos[10] = {0}, attr[20] = {0};
    double *values[2] = {geopos, attr};
    int lengths[2] = {10, 20};
    int ipl, ifl;
    int32 code;
    char star[2 * SE_MAX_STNAME + 1] = {0}, serr[AS_MAXCH] = {0};
    PyObject *input_obj, *arrays[2] = {NULL, NULL}, *name, *message;
    const char *input;
    Py_ssize_t length;

    if (!PyArg_ParseTuple(args, "diUi:swe_lun_occult_where",
                          &tjd_ut, &ipl, &input_obj, &ifl))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_ut) < 0)
        return NULL;
    input = PyUnicode_AsUTF8AndSize(input_obj, &length);
    if (input == NULL)
        return NULL;
    if (memchr(input, '\0', (size_t) length) != NULL) {
        PyErr_SetString(PyExc_ValueError, "starname must not contain NUL");
        return NULL;
    }
    if (length > 2 * SE_MAX_STNAME) {
        PyErr_SetString(PyExc_ValueError, "starname exceeds 2 * SE_MAX_STNAME UTF-8 bytes");
        return NULL;
    }
    if (capi_check_star_number(input, length) < 0)
        return NULL;
    if (capi_check_occultation_body(ipl, length) < 0)
        return NULL;
    memcpy(star, input, (size_t) length);
    code = swe_lun_occult_where(tjd_ut, (int32) ipl, star, (int32) ifl,
                                geopos, attr, serr);
    for (int i = 0; i < 2; i++) {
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
    name = PyUnicode_DecodeUTF8(star, (Py_ssize_t) strlen(star), "surrogateescape");
    if (name == NULL)
        goto error;
    message = capi_decode_serr(serr);
    if (message == NULL) {
        Py_DECREF(name);
        goto error;
    }
    return Py_BuildValue("iNNNN", (int) code, name, arrays[0], arrays[1], message);

error:
    Py_XDECREF(arrays[0]);
    Py_XDECREF(arrays[1]);
    return NULL;
}
