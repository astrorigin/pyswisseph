/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_sol_eclipse_where_doc,
    "swe_sol_eclipse_where(tjd_ut, ifl, /)\n\n"
    "Find where a solar eclipse is central or maximal at a given time.\n\n"
    ":Args: float tjd_ut, int ifl\n\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT).\n"
    ":Param int ifl: Ephemeris flag mask; libswe retains only ephemeris bits.\n"
    ":Return: ``(return_flags, geopos, attr, serr)``. A negative\n"
    "    return code indicates an error; zero indicates no eclipse; positive\n"
    "    bits describe eclipse type (``SE_ECL_TOTAL``, ``SE_ECL_ANNULAR``,\n"
    "    ``SE_ECL_PARTIAL``) and centrality (``SE_ECL_CENTRAL`` or\n"
    "    ``SE_ECL_NONCENTRAL``). Arrays and the error or warning message\n"
    "    are preserved even on error.\n\n"
    "    Geopos contains ten floats. Indices 0 and 1 are geographic longitude\n"
    "    (east positive) and latitude (north positive), in degrees, at the\n"
    "    central or maximum point when an eclipse occurs. When the code is\n"
    "    zero, these coordinates need not describe an eclipse. The reserved\n"
    "    longitude and latitude pairs at indices 2-3, 4-5, 6-7 and 8-9 are\n"
    "    the northern and southern umbral limits and northern and southern\n"
    "    penumbral limits, respectively. They are not currently calculated\n"
    "    and are initialized to zero by this wrapper.\n\n"
    "    Attr contains 20 floats at the computed location and time:\n\n"
    "    * 0: linear magnitude (IMCCE for total or annular eclipses).\n"
    "      It can exceed 1 in totality.\n"
    "    * 1: ratio of lunar diameter to solar diameter.\n"
    "    * 2: native obscuration, normally the fraction covered for partial\n"
    "      overlap and the disc area ratio for an annular eclipse.\n"
    "    * 3: core shadow diameter in km.\n"
    "    * 4: Sun azimuth in degrees from south toward west.\n"
    "    * 5 and 6: true and apparent Sun altitude in degrees.\n"
    "    * 7: angular separation of Moon and Sun in degrees.\n"
    "    * 8: NASA magnitude, equal to attr[0] for partial eclipses and\n"
    "      attr[1] for total or annular eclipses.\n"
    "    * 9 and 10: solar eclipse Saros series and member, or -99999999\n"
    "      when unavailable.\n"
    "    * 11 through 19: currently unused.\n\n"
    "    Unwritten values are initialized to zero.\n"
    ":Rtype: tuple[int, tuple[float, ...], tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument has an incompatible type.\n"
    ":Raises OverflowError: If a numeric argument exceeds its C type range.\n\n"
    "Libswe sets its topocentric position and may change tidal acceleration;\n"
    "these changes persist, including after a later error.\n\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-016. In totality, attr[2] is the ratio of apparent disc areas\n"
    "(Moon to Sun), which exceeds 1 for a finite target.\n"
    "With zero flags, attr[2] can be 1 even without overlap.\n"
    "See :ref:`occultation-magnitude` for the formulas and special cases.\n"
);

static PyObject *
capi_swe_sol_eclipse_where(PyObject *self, PyObject *args)
{
    double tjd_ut, geopos[10] = {0}, attr[20] = {0};
    double *values[2] = {geopos, attr};
    int lengths[2] = {10, 20};
    int ifl;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *arrays[2] = {NULL, NULL}, *message;

    if (!PyArg_ParseTuple(args, "di:swe_sol_eclipse_where", &tjd_ut, &ifl))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_ut) < 0)
        return NULL;
    code = swe_sol_eclipse_where(tjd_ut, (int32) ifl, geopos, attr, serr);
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
    message = capi_decode_serr(serr);
    if (message == NULL)
        goto error;
    return Py_BuildValue("iNNN", (int) code, arrays[0], arrays[1], message);

error:
    Py_XDECREF(arrays[0]);
    Py_XDECREF(arrays[1]);
    return NULL;
}
