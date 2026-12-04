/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_lun_eclipse_how_doc,
    "swe_lun_eclipse_how(tjd_ut, ifl, geopos, /)\n\n"
    "Calculate lunar eclipse attributes at a given Universal Time.\n\n"
    ":Args: float tjd_ut, int ifl, sequence or None geopos\n\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT).\n"
    ":Param int ifl: Ephemeris flag mask, including ``SEFLG_SWIEPH``,\n"
    "    ``SEFLG_JPLEPH`` or ``SEFLG_MOSEPH``. Libswe removes\n"
    "    ``SEFLG_TOPOCTR`` and the JPL Horizons approximation flags before\n"
    "    calculating eclipse attributes.\n"
    ":Param geopos: None for a null C pointer and geocentric attributes, or\n"
    "    a sequence with geographic longitude in degrees east positive,\n"
    "    latitude in degrees north positive, and altitude in meters above sea\n"
    "    level. Libswe accepts altitude from -500 to 25000 meters. At least\n"
    "    three numeric values are required; extra items are ignored.\n"
    ":Type geopos: sequence of float or None\n"
    ":Return: ``(return_code, attr, serr)``. A negative code indicates an\n"
    "    error. A nonnegative code can contain ``SE_ECL_TOTAL``,\n"
    "    ``SE_ECL_PARTIAL`` or ``SE_ECL_PENUMBRAL``; zero can mean no eclipse\n"
    "    or that the Moon's apparent altitude is at or below the horizon at\n"
    "    the supplied site. ``serr`` is libswe's error or warning text, or an\n"
    "    empty string. ``attr`` contains 20 floats initialized to zero by the\n"
    "    wrapper before the call. Libswe currently defines:\n\n"
    "    * 0: umbral eclipse magnitude.\n"
    "    * 1: penumbral eclipse magnitude.\n"
    "    * 4: Moon azimuth in degrees, measured from south toward west.\n"
    "    * 5: true Moon altitude above the horizon in degrees.\n"
    "    * 6: apparent refracted Moon altitude in degrees.\n"
    "    * 7: Moon's angular distance from opposition in degrees.\n"
    "    * 8: eclipse magnitude, equal to attr[0].\n"
    "    * 9, 10: Saros series and member numbers, or -99999999 if unknown.\n\n"
    "    Indices 4 through 6 require a geographic position; other undefined\n"
    "    indices remain zero in the current implementation. Partial output\n"
    "    and messages are preserved on errors.\n"
    ":Rtype: tuple[int, tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument has an incompatible type or geopos\n"
    "    contains fewer than three items.\n"
    ":Raises OverflowError: If an argument exceeds its C type range.\n\n"
    "After validating altitude, libswe may change tidal acceleration. With\n"
    "a non-null position it also sets the current topocentric position; this\n"
    "state is not restored, even if a later calculation fails."
);

static PyObject *
capi_swe_lun_eclipse_how(PyObject *self, PyObject *args)
{
    double tjd_ut, geopos[3], attr[20] = {0};
    int ifl;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *position, *values, *message;
    double *geo = NULL;

    if (!PyArg_ParseTuple(args, "diO:swe_lun_eclipse_how",
                          &tjd_ut, &ifl, &position))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_ut) < 0)
        return NULL;
    if (position != Py_None) {
        if (capi_sequence_to_doubles(position, 3, geopos,
                                     "swe_lun_eclipse_how", "geopos") < 0)
            return NULL;
        geo = geopos;
    }
    code = swe_lun_eclipse_how(tjd_ut, (int32) ifl, geo, attr, serr);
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
