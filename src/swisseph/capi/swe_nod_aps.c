/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_nod_aps_doc,
    "swe_nod_aps(tjd_et, ipl, iflag, method, /)\n"
    "\n"
    "Calculate orbital nodes and apsides for a body.\n"
    "\n"
    ":Args: float tjd_et, int ipl, int iflag, int method\n"
    "\n"
    ":Param float tjd_et: Julian day in Terrestrial Time (TT), historically\n"
    "    called Ephemeris Time (ET).\n"
    ":Param int ipl: Swiss Ephemeris identifier of the planet or Moon, or\n"
    "    ``SE_AST_OFFSET`` plus the asteroid catalog number. Libswe rejects\n"
    "    lunar nodes and apsides and other unsupported identifiers. For the\n"
    "    Sun it computes points associated with the Earth orbit.\n"
    ":Param int iflag: Calculation flags as for swe_calc, including ephemeris\n"
    "    selection, center, reference frame, coordinates and speed. Positions\n"
    "    are geocentric by default; heliocentric and topocentric flags change\n"
    "    the observer. ``SEFLG_SPEED`` requests velocities.\n"
    ":Param int method: Method bits. Zero or ``SE_NODBIT_MEAN`` selects mean\n"
    "    points for the Moon and Mercury through Neptune and osculating\n"
    "    points for other supported bodies. ``SE_NODBIT_OSCU`` selects\n"
    "    osculating points; ``SE_NODBIT_OSCU_BAR`` uses barycentric\n"
    "    osculating orbits for planets beyond Jupiter. Combining MEAN and\n"
    "    OSCU_BAR retains mean points where available. ``SE_NODBIT_FOPOINT``\n"
    "    may be combined with a method to return the second orbital focus\n"
    "    instead of the aphelion.\n"
    ":Return: ``(return_code, xnasc, xndsc, xperi, xaphe, serr)``. The four\n"
    "    six-float tuples contain ascending node, descending node, periapsis\n"
    "    and apoapsis (or second focus), respectively. The code is 0 on\n"
    "    success and negative on error, not a mask of effective calculation\n"
    "    flags. Serr is the original warning or error text, or an empty\n"
    "    string. All arrays are initialized to zero and preserved even when\n"
    "    libswe reports an error.\n"
    "\n"
    "    Normally each tuple contains longitude and latitude in degrees,\n"
    "    distance in astronomical units (AU), then their speeds in\n"
    "    degrees/day, degrees/day and AU/day. Speed components are zero\n"
    "    unless ``SEFLG_SPEED`` is set. ``SEFLG_EQUATORIAL`` substitutes\n"
    "    right ascension and declination; ``SEFLG_RADIANS`` uses radians and\n"
    "    radians/day for angular values. ``SEFLG_XYZ`` returns Cartesian x,\n"
    "    y, z in AU and their speeds in AU/day. ``SEFLG_J2000`` expresses\n"
    "    points on the ecliptic of date in J2000 coordinates; it does not\n"
    "    change the plane defining the nodes.\n"
    ":Rtype: tuple[int, tuple[float, ...], tuple[float, ...], tuple[float,\n"
    "    ...], tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If an integer exceeds its C type range.\n"
);

static PyObject *
capi_swe_nod_aps(PyObject *self, PyObject *args)
{
    double tjd_et, values[4][6] = {{0}};
    int ipl, iflag, method;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *arrays[4] = {NULL, NULL, NULL, NULL}, *message;

    if (!PyArg_ParseTuple(args, "diii:swe_nod_aps", &tjd_et, &ipl, &iflag, &method))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_et) < 0)
        return NULL;
    code = swe_nod_aps(tjd_et, (int32) ipl, (int32) iflag, (int32) method,
                      values[0], values[1], values[2], values[3], serr);
    for (int i = 0; i < 4; i++) {
        arrays[i] = PyTuple_New(6);
        if (arrays[i] == NULL)
            goto error;
        for (int j = 0; j < 6; j++) {
            PyObject *value = PyFloat_FromDouble(values[i][j]);
            if (value == NULL)
                goto error;
            PyTuple_SET_ITEM(arrays[i], j, value);
        }
    }
    message = capi_decode_serr(serr);
    if (message == NULL)
        goto error;
    return Py_BuildValue("iNNNNN", (int) code, arrays[0], arrays[1], arrays[2], arrays[3], message);

error:
    for (int i = 0; i < 4; i++)
        Py_XDECREF(arrays[i]);
    return NULL;
}
