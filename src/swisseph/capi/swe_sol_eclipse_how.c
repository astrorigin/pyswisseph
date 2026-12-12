/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_sol_eclipse_how_doc,
    "swe_sol_eclipse_how(tjd_ut, ifl, geopos, /)\n"
    "\n"
    "Calculate solar eclipse attributes at a location and time.\n"
    "\n"
    ":Args: float tjd_ut, int ifl, sequence geopos\n"
    "\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT).\n"
    ":Param int ifl: Ephemeris flag mask; libswe retains only ephemeris bits.\n"
    ":Param geopos: At least three numbers: geographic longitude in degrees\n"
    "    east positive, latitude in degrees north positive, and altitude in\n"
    "    meters above sea level from -500 to 25000. Extra items are ignored.\n"
    ":Type geopos: sequence of float\n"
    ":Return: ``(return_code, attr, serr)``. A negative code is an error;\n"
    "    nonnegative bits describe total, annular or partial eclipse and\n"
    "    centrality. Zero means no eclipse is visible at the site and time,\n"
    "    including when the apparent Sun is at or below the horizon. Serr is\n"
    "    libswe's error or warning text. Attr contains 20 floats:\n"
    "\n"
    "    * 0: linear magnitude (IMCCE for total or annular eclipses).\n"
    "      It can exceed 1 in totality.\n"
    "    * 1: ratio of lunar diameter to solar diameter.\n"
    "    * 2: native obscuration, normally the fraction covered for partial\n"
    "      overlap and the disc area ratio for an annular eclipse.\n"
    "    * 3: diameter of the core shadow in km.\n"
    "    * 4: Sun azimuth in degrees from south toward west.\n"
    "    * 5 and 6: true and apparent Sun altitude in degrees.\n"
    "    * 7: angular separation of Moon and Sun in degrees.\n"
    "    * 8: NASA magnitude: attr[0] for partial, attr[1] for total or\n"
    "      annular.\n"
    "    * 9 and 10: Saros series and member, or -99999999 if unavailable.\n"
    "    * 11 through 19: currently unused.\n"
    "\n"
    "    When code is zero, libswe zeros indices 0 through 3 and 8 through\n"
    "    10, retaining horizontal coordinates and separation. The wrapper\n"
    "    initializes all values to zero and preserves partial output on\n"
    "    error.\n"
    ":Rtype: tuple[int, tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument is incompatible or geopos is too\n"
    "    short.\n"
    ":Raises OverflowError: If an argument exceeds its C type range.\n"
    "\n"
    "After checking altitude, libswe may change tidal acceleration and sets\n"
    "the topocentric observer to geopos, even if a later calculation fails.\n\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-016. In totality, attr[2] is the ratio of apparent disc areas\n"
    "(Moon to Sun), which exceeds 1 for a finite target.\n"
    "See :ref:`occultation-magnitude` for the formulas and special cases.\n"
);

static PyObject *
capi_swe_sol_eclipse_how(PyObject *self, PyObject *args)
{
    double tjd_ut, geopos[3], attr[20] = {0};
    int ifl;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *position, *values, *message;

    if (!PyArg_ParseTuple(args, "diO:swe_sol_eclipse_how",
                          &tjd_ut, &ifl, &position))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_ut) < 0)
        return NULL;
    if (capi_sequence_to_doubles(position, 3, geopos,
                                 "swe_sol_eclipse_how", "geopos") < 0)
        return NULL;
    code = swe_sol_eclipse_how(tjd_ut, (int32) ifl, geopos, attr, serr);
    values = PyTuple_New(20);
    if (values == NULL)
        return NULL;
    for (int i = 0; i < 20; i++) {
        PyObject *value = PyFloat_FromDouble(attr[i]);
        if (value == NULL) {
            Py_DECREF(values);
            return NULL;
        }
        PyTuple_SET_ITEM(values, i, value);
    }
    message = capi_decode_serr(serr);
    if (message == NULL) {
        Py_DECREF(values);
        return NULL;
    }
    return Py_BuildValue("iNN", (int) code, values, message);
}
