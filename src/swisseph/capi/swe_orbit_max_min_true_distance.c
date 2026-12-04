/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_orbit_max_min_true_distance_doc,
    "swe_orbit_max_min_true_distance(tjd_et, ipl, iflag, /)\n"
    "\n"
    "Calculate maximum, minimum and current orbital distances.\n"
    "\n"
    ":Args: float tjd_et, int ipl, int iflag\n"
    "\n"
    ":Param float tjd_et: Julian day in Terrestrial Time (TT), historically\n"
    "    called Ephemeris Time (ET), at which the osculating orbits are\n"
    "    found.\n"
    ":Param int ipl: Swiss Ephemeris body identifier, such as ``SE_MARS``,\n"
    "    ``SE_MOON`` or ``SE_SUN``, or ``SE_AST_OFFSET`` plus an asteroid\n"
    "    catalog number. Unsupported bodies produce an error. For the Sun,\n"
    "    libswe uses the Earth-Moon barycentre's orbit. The Moon is handled\n"
    "    separately using its geocentric orbital elements.\n"
    ":Param int iflag: Ephemeris selection and optional ``SEFLG_HELCTR``\n"
    "    or ``SEFLG_BARYCTR``. Libswe retains these bits and discards other\n"
    "    bits. With neither center flag, planetary calculations compare the\n"
    "    body's orbit with that of the Earth-Moon barycentre.\n"
    ":Return: ``(return_code, dmax, dmin, dtrue, serr)``. The code is 0 on\n"
    "    success and negative on error, not a mask of effective flags. Dmax\n"
    "    and dmin are the estimated maximum and minimum possible distances,\n"
    "    and dtrue is the current distance derived from the osculating\n"
    "    elements; all three are in astronomical units (AU). Serr is the\n"
    "    original error or warning, or an empty string. Distances are\n"
    "    initialized to zero before the call and preserved on error.\n"
    ":Rtype: tuple[int, float, float, float, str]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If an integer exceeds its C type range.\n"
    "\n"
    "These extrema describe the instantaneous osculating ellipses, not all\n"
    "future distances. The geocentric calculation compares all positions on\n"
    "the body and Earth-Moon barycentre ellipses. It is relatively expensive;\n"
    "the search can rarely miss the global minimum."
);

static PyObject *
capi_swe_orbit_max_min_true_distance(PyObject *self, PyObject *args)
{
    double tjd_et, dmax = 0.0, dmin = 0.0, dtrue = 0.0;
    int ipl, iflag;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *message;

    if (!PyArg_ParseTuple(args, "dii:swe_orbit_max_min_true_distance",
                          &tjd_et, &ipl, &iflag))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_et) < 0)
        return NULL;
    code = swe_orbit_max_min_true_distance(tjd_et, (int32) ipl, (int32) iflag,
                                            &dmax, &dmin, &dtrue, serr);
    message = capi_decode_serr(serr);
    if (message == NULL)
        return NULL;
    return Py_BuildValue("idddN", (int) code, dmax, dmin, dtrue, message);
}
