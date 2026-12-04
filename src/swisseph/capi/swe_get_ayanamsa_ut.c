/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_get_ayanamsa_ut_doc,
    "swe_get_ayanamsa_ut(tjd_ut, /)\n\n"
    "Calculate the ayanamsha without nutation from Universal Time.\n\n"
    ":Args: float tjd_ut\n\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT). Libswe adds\n"
    "    Delta T to obtain Terrestrial Time. Its Delta T models assume a\n"
    "    finite input.\n"
    ":Return: Ayanamsha in degrees as a float, without nutation. It is the\n"
    "    angular distance of the tropical vernal point from the sidereal\n"
    "    zero point. The selected sidereal mode affects the result; libswe\n"
    "    defaults to Fagan/Bradley when no mode has been selected.\n"
    ":Rtype: float\n"
    ":Raises TypeError: If *tjd_ut* cannot be converted to a C double.\n"
    ":Raises OverflowError: If an integer is too large for a C double.\n\n"
    "This older function guesses the ephemeris from libswe state for Delta T\n"
    "and exposes no flags, return code or error message. The extended UT\n"
    "function allows an explicit ephemeris choice and reports errors. For\n"
    "sidereal planetary positions, libswe recommends swe_calc_ut with the\n"
    "sidereal flag directly."
);

static PyObject *
capi_swe_get_ayanamsa_ut(PyObject *self, PyObject *args)
{
    double tjd_ut;

    if (!PyArg_ParseTuple(args, "d:swe_get_ayanamsa_ut", &tjd_ut))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_ut) < 0)
        return NULL;
    return PyFloat_FromDouble(swe_get_ayanamsa_ut(tjd_ut));
}
