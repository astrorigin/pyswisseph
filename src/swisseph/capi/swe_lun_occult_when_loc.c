/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_lun_occult_when_loc_doc,
    "swe_lun_occult_when_loc(tjd_start, ipl, starname, ifl, geopos, backward,\n"
    "    /)\n"
    "\n"
    "Search for a lunar occultation visible at a geographic location.\n"
    "\n"
    ":Args: float tjd_start, int ipl, str starname, int ifl, sequence geopos,\n"
    "    int backward\n"
    "\n"
    ":Param float tjd_start: Starting Julian day in Universal Time (UT).\n"
    ":Param int ipl: Swiss Ephemeris object identifier; use ``SE_SUN`` for a\n"
    "    solar eclipse. A nonempty starname selects a fixed star instead.\n"
    ":Param str starname: Fixed-star search name or an empty string for a\n"
    "    numbered object. Names follow swe_fixstar conventions. UTF-8 input\n"
    "    must contain no NUL and fit within twice ``SE_MAX_STNAME`` bytes.\n"
    "    Libswe may rewrite the name during the search.\n"
    ":Param int ifl: Ephemeris flag mask; libswe retains the ephemeris bits.\n"
    ":Param geopos: At least three numbers: geographic longitude in degrees\n"
    "    east positive, latitude in degrees north positive, and altitude in\n"
    "    meters above sea level, from -500 to 25000. Extra items are ignored.\n"
    ":Type geopos: sequence of float\n"
    ":Param int backward: Bit 0 selects backward search. Combine with\n"
    "    ``SE_ECL_ONE_TRY`` to examine a single conjunction. Libswe reads\n"
    "    this bit here rather than in ifl.\n"
    ":Return: ``(return_flags, starname_out, tret, attr, serr)``. A negative\n"
    "    status is an error; nonnegative bits describe eclipse type and\n"
    "    visibility. Zero in one-try mode can mean no occultation, with\n"
    "    tret[0] suitable for a subsequent search. The post-call name, ten\n"
    "    dates, 20 attributes and message are preserved even on error.\n"
    "    The dates are Julian days UT for an event:\n"
    "\n"
    "    * 0: maximum occultation; 1 through 4: first through fourth\n"
    "      contacts.\n"
    "    * 5 and 6: rise and set of the occulted object between the first\n"
    "      and fourth contacts, when calculated.\n"
    "    * 7 through 9: currently unused.\n"
    "\n"
    "    Attributes describe the event at maximum:\n"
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
    "    * 8: for the Sun, NASA magnitude: attribute 0 for a partial\n"
    "      eclipse, or attribute 1 for a total or annular eclipse.\n"
    "    * 9 and 10: for the Sun, Saros series and member, or -99999999 if\n"
    "      unknown. Indices 8 through 10 are not populated for other objects.\n"
    "\n"
    "    Unwritten values are initialized to zero by the wrapper.\n"
    ":Rtype: tuple[int, str, tuple[float, ...], tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument has an incompatible type or geopos\n"
    "    contains fewer than three numeric items.\n"
    ":Raises ValueError: If starname is invalid, or an empty starname is\n"
    "    paired with SE_MOON or its remapped identifiers 9100 through 9199.\n"
    ":Raises OverflowError: If a numeric argument exceeds its C type range.\n"
    "\n"
    "A search without one-try can be long or reach the end of the ephemeris.\n"
    "Libswe sets its topocentric position and may change tidal acceleration;\n"
    "these changes persist, including on a later error.\n\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-016. In totality, attr[2] is the ratio of apparent disc areas\n"
    "(Moon to object), which exceeds 1 for a finite target.\n"
    "See :ref:`occultation-magnitude` for the formulas and special cases.\n"
);

static PyObject *
capi_swe_lun_occult_when_loc(PyObject *self, PyObject *args)
{
    double start, geopos[3], tret[10] = {0}, attr[20] = {0};
    double *values[2] = {tret, attr};
    int lengths[2] = {10, 20};
    int ipl, ifl, backward;
    int32 code;
    char star[2 * SE_MAX_STNAME + 1] = {0};
    /* Libswe may include the full star name in its diagnostic. */
    char serr[AS_MAXCH + sizeof(star)] = {0};
    PyObject *input_obj, *position, *arrays[2] = {NULL, NULL}, *name, *message;
    const char *input;
    Py_ssize_t length;

    if (!PyArg_ParseTuple(args, "diUiOi:swe_lun_occult_when_loc",
                          &start, &ipl, &input_obj, &ifl, &position, &backward))
        return NULL;
    if (capi_check_ephemeris_jd(start) < 0)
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
    if (capi_sequence_to_doubles(position, 3, geopos,
                                 "swe_lun_occult_when_loc", "geopos") < 0)
        return NULL;
    if (capi_check_star_number(input, length) < 0)
        return NULL;
    if (capi_check_occultation_body(ipl, length) < 0)
        return NULL;
    memcpy(star, input, (size_t) length);
    code = swe_lun_occult_when_loc(start, (int32) ipl, star, (int32) ifl,
                                   geopos, tret, attr, (int32) backward, serr);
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
