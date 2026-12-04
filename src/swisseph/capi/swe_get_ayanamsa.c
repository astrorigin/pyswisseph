/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_get_ayanamsa_doc,
    "swe_get_ayanamsa(tjd_et, /)\n\n"
    "Calculate the ayanamsha without nutation.\n\n"
    ":Args: float tjd_et\n\n"
    ":Param float tjd_et: Julian day in Terrestrial Time (TT), historically\n"
    "    called Ephemeris Time (ET), not Universal Time.\n"
    ":Return: Ayanamsha in degrees as a float, without nutation. This is the\n"
    "    angular distance of the tropical vernal point from the sidereal\n"
    "    zero point. The selected sidereal mode affects the result; libswe\n"
    "    defaults to Fagan/Bradley if no mode has been selected.\n"
    ":Rtype: float\n"
    ":Raises TypeError: If *tjd_et* cannot be converted to a C double.\n"
    ":Raises OverflowError: If an integer is too large for a C double.\n\n"
    "This older function guesses the ephemeris from libswe state. It has no\n"
    "flag argument, return code, or error message output, and its underlying\n"
    "calculation's status is not exposed. The extended functions allow an\n"
    "explicit ephemeris choice and report a return code and message. For\n"
    "sidereal planetary positions, the libswe documentation recommends\n"
    "using the sidereal flag in swe_calc or swe_calc_ut directly."
);

static PyObject *
capi_swe_get_ayanamsa(PyObject *self, PyObject *args)
{
    double tjd_et;

    if (!PyArg_ParseTuple(args, "d:swe_get_ayanamsa", &tjd_et))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_et) < 0)
        return NULL;
    return PyFloat_FromDouble(swe_get_ayanamsa(tjd_et));
}
