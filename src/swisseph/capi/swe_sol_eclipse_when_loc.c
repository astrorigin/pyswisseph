/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_sol_eclipse_when_loc_doc,
    "swe_sol_eclipse_when_loc(tjd_start, ifl, geopos, backward, /)\n"
    "\n"
    "Search for a solar eclipse visible at a geographic location.\n"
    "\n"
    ":Args: float tjd_start, int ifl, sequence geopos, int backward\n"
    "\n"
    ":Param float tjd_start: Starting Julian day in Universal Time (UT).\n"
    ":Param int ifl: Ephemeris flag mask; libswe retains the ephemeris bits.\n"
    ":Param geopos: At least three numbers: longitude in degrees east\n"
    "    positive, latitude in degrees north positive, and altitude in meters\n"
    "    above sea level, from -500 to 25000. Additional items are ignored.\n"
    ":Type geopos: sequence of float\n"
    ":Param int backward: Zero searches forward; nonzero searches backward.\n"
    ":Return: ``(return_flags, tret, attr, serr)``. Negative flags indicate\n"
    "    an error; otherwise they identify eclipse type and visibility of the\n"
    "    eclipse, maximum and individual contacts. ``serr`` is the original\n"
    "    error or warning text. ``tret`` contains ten Julian days UT:\n"
    "\n"
    "    * 0: maximum observable eclipse, possibly at sunrise or sunset.\n"
    "    * 1 to 4: first, second, third and fourth contact.\n"
    "    * 5 and 6: sunrise and sunset between first and fourth contact.\n"
    "    * 7 to 9: unused. Unavailable times are zero.\n"
    "\n"
    "    ``attr`` contains twenty floats at maximum eclipse:\n"
    "\n"
    "    * 0: linear magnitude (IMCCE for total or annular eclipses).\n"
    "      It can exceed 1 in totality.\n"
    "    * 1: ratio of lunar diameter to solar diameter.\n"
    "    * 2: native obscuration, normally the fraction covered for partial\n"
    "      overlap and the disc area ratio for an annular eclipse.\n"
    "    * 3: core shadow diameter in kilometers.\n"
    "    * 4: Sun azimuth in degrees from south toward west.\n"
    "    * 5 and 6: true and apparent Sun altitude in degrees.\n"
    "    * 7: Moon-Sun angular separation in degrees.\n"
    "    * 8: NASA magnitude: attr[0] for partial, attr[1] for total or\n"
    "      annular.\n"
    "    * 9 and 10: Saros series and member, or -99999999 if unknown.\n"
    "    * 11 to 19: unused. Arrays are initialized to zero, even on error.\n"
    ":Rtype: tuple[int, tuple[float, ...], tuple[float, ...], str]\n"
    ":Raises TypeError: If arguments have incompatible types or geopos is too\n"
    "    short.\n"
    ":Raises OverflowError: If an argument exceeds its C type range.\n"
    ":Raises ValueError: If an input exceeds the safe native arithmetic\n"
    "    range.\n"
    "\n"
    "Libswe changes the topocentric position and may change tidal\n"
    "acceleration; these changes persist. A finite, representable starting\n"
    "date is required.\n\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-016. In totality, attr[2] is the ratio of apparent disc areas\n"
    "(Moon to Sun), which exceeds 1 for a finite target.\n"
    "See :ref:`occultation-magnitude` for the formulas and special cases.\n"
);

static PyObject *
capi_swe_sol_eclipse_when_loc(PyObject *self, PyObject *args)
{
    double tjd_start, geopos[3], tret[10] = {0}, attr[20] = {0};
    double *values[2] = {tret, attr};
    int lengths[2] = {10, 20};
    int ifl, backward;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *position, *arrays[2] = {NULL, NULL}, *message;

    if (!PyArg_ParseTuple(args, "diOi:swe_sol_eclipse_when_loc",
                          &tjd_start, &ifl, &position, &backward))
        return NULL;
    if (capi_sequence_to_doubles(position, 3, geopos,
                                 "swe_sol_eclipse_when_loc", "geopos") < 0)
        return NULL;
    /* SWE-003: The native search casts the derived lunation index to
     * int. Reserve space for adjustments and search steps. */
    if (capi_check_range(fabs((tjd_start - 2451545.0) / 365.2425 * 12.3685) <=
                         INT_MAX - 1024.0, "starting date is outside the safe lunation range") < 0)
        return NULL;
    code = swe_sol_eclipse_when_loc(tjd_start, (int32) ifl, geopos, tret,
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
