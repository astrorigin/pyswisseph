/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_rad_midp_doc,
    "swe_rad_midp(x1, x0, /)\n"
    "\n"
    "Return the midpoint of the shortest directed arc between two angles.\n"
    "\n"
    ":Args: float x1, float x0\n"
    "\n"
    ":Param float x1: Ending position in radians, not necessarily normalized.\n"
    ":Param float x0: Starting position in radians, not necessarily\n"
    "    normalized. Libswe computes the directed difference from x0 to x1.\n"
    ":Return: Midpoint in radians normalized to one revolution. Libswe\n"
    "    converts both arguments to degrees, computes the signed difference\n"
    "    in [-180, 180), then converts the normalized midpoint back to\n"
    "    radians. At exact opposition the difference is -180 degrees, so\n"
    "    swapping the arguments selects the other midpoint. Degree\n"
    "    normalization replaces remainders smaller than 1e-13 degrees\n"
    "    in absolute value with zero. Non-finite input normally yields NaN.\n"
    ":Rtype: float\n"
    ":Raises TypeError: If an argument cannot be converted to a C double.\n"
    ":Raises OverflowError: If an integer is too large for a C double."
);

static PyObject *
capi_swe_rad_midp(PyObject *self, PyObject *args)
{
    double x1, x0;
    if (!PyArg_ParseTuple(args, "dd:swe_rad_midp", &x1, &x0))
        return NULL;
    return PyFloat_FromDouble(swe_rad_midp(x1, x0));
}
