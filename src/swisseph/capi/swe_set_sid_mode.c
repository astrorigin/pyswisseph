/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_set_sid_mode_doc,
    "swe_set_sid_mode(sid_mode, t0, ayan_t0, /)\n"
    "\n"
    "Configure the sidereal mode and reference ayanamsha.\n"
    "\n"
    ":Args: int sid_mode, float t0, float ayan_t0\n"
    "\n"
    ":Param int sid_mode: A predefined ``SE_SIDM_*`` mode or\n"
    "    ``SE_SIDM_USER``, optionally combined with ``SE_SIDBIT_*`` options.\n"
    "    For example, ECL_T0 projects onto the ecliptic of t0, SSY_PLANE uses\n"
    "    the solar system plane, and USER_UT interprets a user epoch as UT.\n"
    "    Current libswe maps negative or unknown predefined modes to\n"
    "    Fagan/Bradley; it adjusts or discards option bits for some special\n"
    "    modes.\n"
    ":Param float t0: For ``SE_SIDM_USER``, reference Julian day in TT (ET),\n"
    "    or UT when ``SE_SIDBIT_USER_UT`` is set. Ignored for predefined\n"
    "    modes.\n"
    ":Param float ayan_t0: For ``SE_SIDM_USER``, ayanamsha at t0 in degrees,\n"
    "    tropical longitude minus sidereal longitude. Ignored for predefined\n"
    "    modes.\n"
    ":Return: None. Subsequent sidereal calculations use this mode when\n"
    "    ``SEFLG_SIDEREAL`` is requested. Without a configured mode,\n"
    "    Fagan/Bradley is used. Some options change precession or nutation\n"
    "    models. Current libswe clears the configured mode in ``swe_close``.\n"
    ":Rtype: None\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If an argument exceeds its C type range."
);

static PyObject *
capi_swe_set_sid_mode(PyObject *self, PyObject *args)
{
    int sid_mode;
    double t0, ayan_t0;

    if (!PyArg_ParseTuple(args, "idd:swe_set_sid_mode", &sid_mode, &t0, &ayan_t0))
        return NULL;
    swe_set_sid_mode((int32) sid_mode, t0, ayan_t0);
    Py_RETURN_NONE;
}
