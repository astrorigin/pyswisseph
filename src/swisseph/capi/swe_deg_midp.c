/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_deg_midp_doc,
    "swe_deg_midp(x1, x0, /)\n"
    "\n"
    "Return the midpoint of the shortest arc between two degree positions.\n"
    "\n"
    ":Args: float x1, float x0\n"
    "\n"
    ":Param float x1: End position of the directed arc, in degrees. The input\n"
    "    need not already be normalized.\n"
    ":Param float x0: Start position of the directed arc, in degrees. Libswe\n"
    "    computes ``x1 - x0`` in the half-open interval [-180, 180), halves\n"
    "    that signed difference, and adds it to this position.\n"
    ":Return: Midpoint in degrees, normalized to the half-open interval [0,\n"
    "    360). At an exact separation of 180 degrees, the signed difference\n"
    "    is -180 degrees, so argument order determines which antipodal\n"
    "    midpoint is returned. During normalization, libswe replaces a\n"
    "    remainder whose absolute value is below 1e-13 degrees with zero.\n"
    "    NaN or infinite input normally produces NaN.\n"
    ":Rtype: float\n"
    ":Raises TypeError: If an argument cannot be converted to a C\n"
    "    ``double``.\n"
    ":Raises OverflowError: If a Python integer is too large to convert to a\n"
    "    C ``double``."
);

static PyObject *
capi_swe_deg_midp(PyObject *self, PyObject *args)
{
    double x1;
    double x0;
    double midpoint;

    if (!PyArg_ParseTuple(args, "dd:swe_deg_midp", &x1, &x0)) {
        return NULL;
    }

    midpoint = swe_deg_midp(x1, x0);

    return PyFloat_FromDouble(midpoint);
}
