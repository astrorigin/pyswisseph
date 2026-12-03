/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_deltat_doc,
    "swe_deltat(tjd, /)\n"
    "\n"
    "Calculate Delta T for a Julian day in Universal Time.\n"
    "\n"
    ":Args: float tjd\n"
    "\n"
    ":Param float tjd: Julian day number in Universal Time (UT). The\n"
    "    implementation assumes a finite value; non-finite input eventually\n"
    "    reaches unsafe floating-to-integer conversions in the Delta T\n"
    "    models.\n"
    ":Return: Delta T, or Terrestrial Time minus Universal Time, expressed\n"
    "    in days as a float. Multiply the result by 86400 to obtain seconds.\n"
    "    The corresponding Terrestrial Time is ``tjd + swe_deltat(tjd)``.\n"
    ":Rtype: float\n"
    ":Raises TypeError: If *tjd* cannot be converted to a C ``double``.\n"
    ":Raises OverflowError: If a Python integer is too large to convert to a\n"
    "    C ``double``.\n"
    "\n"
    "This is the older, state-dependent Delta T interface. It guesses the\n"
    "ephemeris from the current libswe state: SWIEPH is assumed unless a JPL\n"
    "file is open. The calculation also depends on the lunar tidal\n"
    "acceleration selected by previous ephemeris or configuration calls. The\n"
    "current libswe default is the DE441 value ``SE_TIDAL_DEFAULT``.\n"
    "\n"
    "Consistent results require using the same ephemeris flags and a\n"
    "consistent set of ephemeris files throughout an application. For\n"
    "SWIEPH, configure a single ephemeris path before the first relevant\n"
    "libswe call, for example with the ``SE_EPHE_PATH`` environment variable.\n"
    "For JPL ephemerides, configure one JPL file consistently. Mixing older\n"
    "files based on ephemerides such as DE406 with current files based on\n"
    "DE441 can select different inherent lunar tidal accelerations and lead\n"
    "to inconsistent Delta T and UT-based ephemeris results. Calling an older\n"
    "or fallback ephemeris can likewise change the automatically selected\n"
    "tidal acceleration.\n"
    "\n"
    "For explicit control of the ephemeris flag and access to libswe's error\n"
    "or warning message, use ``swe_deltat_ex``. The C function ``swe_deltat``\n"
    "has no return code or ``serr`` output, so this wrapper can only return\n"
    "the computed value."
);

static PyObject *
capi_swe_deltat(PyObject *self, PyObject *args)
{
    double tjd;
    double delta_t;

    if (!PyArg_ParseTuple(args, "d:swe_deltat", &tjd)) {
        return NULL;
    }

    delta_t = swe_deltat(tjd);

    return PyFloat_FromDouble(delta_t);
}
