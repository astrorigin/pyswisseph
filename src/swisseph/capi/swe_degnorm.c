/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_degnorm_doc,
    "swe_degnorm(x, /)\n"
    "\n"
    "Normalize a degree value to one complete revolution.\n"
    "\n"
    ":Args: float x\n"
    "\n"
    ":Param float x: Angle in degrees. The input may be positive, negative,\n"
    "    or outside one revolution. Libswe computes the floating-point\n"
    "    remainder modulo 360 degrees, replaces a remainder whose absolute\n"
    "    value is strictly below 1e-13 degrees with positive zero, and adds\n"
    "    360 degrees if the remaining value is negative.\n"
    ":Return: For finite input, the equivalent angle as a float in the\n"
    "    half-open interval [0, 360). NaN or infinite input produces NaN.\n"
    ":Rtype: float\n"
    ":Raises TypeError: If *x* cannot be converted to a C ``double``.\n"
    ":Raises OverflowError: If a Python integer is too large to convert to a\n"
    "    C ``double``."
);

static PyObject *
capi_swe_degnorm(PyObject *self, PyObject *args)
{
    double x;
    double normalized;

    if (!PyArg_ParseTuple(args, "d:swe_degnorm", &x)) {
        return NULL;
    }

    normalized = swe_degnorm(x);

    return PyFloat_FromDouble(normalized);
}
