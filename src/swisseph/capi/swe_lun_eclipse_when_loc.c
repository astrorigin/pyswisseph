/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_lun_eclipse_when_loc_doc,
    "swe_lun_eclipse_when_loc(tjd_start, ifl, geopos, backward, /)\n"
    "\n"
    "Search for a lunar eclipse visible at a geographic location.\n"
    "\n"
    ":Args: float tjd_start, int ifl, sequence geopos, int backward\n"
    "\n"
    ":Param float tjd_start: Starting Julian day in Universal Time (UT).\n"
    ":Param int ifl: Ephemeris flag mask, such as ``SEFLG_SWIEPH``,\n"
    "    ``SEFLG_JPLEPH`` or ``SEFLG_MOSEPH``. Libswe removes the JPL\n"
    "    Horizons approximation flags.\n"
    ":Param geopos: At least three numbers: geographic longitude in degrees\n"
    "    east positive, latitude in degrees north positive, and altitude in\n"
    "    meters above sea level. Libswe accepts altitude from -500 to 25000\n"
    "    meters. Extra items are ignored. A geographic position is required.\n"
    ":Type geopos: sequence of float\n"
    ":Param int backward: Zero searches forward, any nonzero value backward.\n"
    ":Return: ``(return_flags, tret, attr, serr)``. A negative code indicates\n"
    "    an error. On success the mask includes eclipse type and visibility\n"
    "    bits, including ``SE_ECL_VISIBLE`` and the corresponding maximum,\n"
    "    partial, total and penumbral phase visibility bits. ``serr`` is the\n"
    "    original warning or error text, or an empty string. The ten values\n"
    "    of ``tret`` are Julian days UT:\n"
    "\n"
    "    * 0: maximum observable eclipse, possibly at moonrise or moonset.\n"
    "    * 1: unused.\n"
    "    * 2 and 3: partial phase beginning and end.\n"
    "    * 4 and 5: total phase beginning and end.\n"
    "    * 6 and 7: penumbral phase beginning and end.\n"
    "    * 8 and 9: moonrise and moonset if they occur during the eclipse.\n"
    "\n"
    "    Unavailable or unobservable phase times are zero. The 20 ``attr``\n"
    "    values describe the local observable maximum:\n"
    "\n"
    "    * 0 and 1: umbral and penumbral magnitude.\n"
    "    * 4: Moon azimuth in degrees from south toward west.\n"
    "    * 5 and 6: true and apparent Moon altitude in degrees.\n"
    "    * 7: angular distance from opposition in degrees.\n"
    "    * 8: umbral magnitude, equal to attr[0].\n"
    "    * 9 and 10: Saros series and member, or -99999999 if unknown.\n"
    "\n"
    "    Other indices are currently unused. Both arrays are initialized to\n"
    "    zero before calling libswe and are retained on error.\n"
    ":Rtype: tuple[int, tuple[float, ...], tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument has an incompatible type, or geopos\n"
    "    is not a sequence of at least three numeric items.\n"
    ":Raises OverflowError: If an argument exceeds its C type range.\n"
    ":Raises ValueError: If an input exceeds the safe native arithmetic\n"
    "    range.\n"
    "\n"
    "Libswe sets the topocentric position during the search and may change\n"
    "tidal acceleration; these state changes persist after the call. The\n"
    "search assumes a finite, representable starting date."
);

static PyObject *
capi_swe_lun_eclipse_when_loc(PyObject *self, PyObject *args)
{
    double tjd_start, geopos[3], tret[10] = {0}, attr[20] = {0};
    double *values[2] = {tret, attr};
    int lengths[2] = {10, 20};
    int ifl, backward;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *position, *arrays[2] = {NULL, NULL}, *message;

    if (!PyArg_ParseTuple(args, "diOi:swe_lun_eclipse_when_loc",
                          &tjd_start, &ifl, &position, &backward))
        return NULL;
    if (capi_sequence_to_doubles(position, 3, geopos,
                                 "swe_lun_eclipse_when_loc", "geopos") < 0)
        return NULL;
    /* SWE-003: The local search delegates to swe_lun_eclipse_when,
     * which casts the lunation index to int before stepping it. */
    if (capi_check_range(fabs((tjd_start - 2451545.0) / 365.2425 * 12.3685) <=
                         INT_MAX - 1024.0, "starting date is outside the safe lunation range") < 0)
        return NULL;
    code = swe_lun_eclipse_when_loc(tjd_start, (int32) ifl, geopos, tret,
                                    attr, (int32) backward, serr);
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
