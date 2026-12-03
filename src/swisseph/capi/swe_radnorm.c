/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_radnorm_doc,
    "swe_radnorm(x, /)\n\n"
    "Normalize a radian angle to one complete revolution.\n\n"
    ":Args: float x\n\n"
    ":Param float x: Angle in radians, possibly negative or spanning multiple\n"
    "    revolutions. Libswe takes the remainder modulo 2*pi, replaces a\n"
    "    remainder strictly smaller than 1e-13 radians in absolute value\n"
    "    with positive zero, then adds 2*pi if the remainder is negative.\n"
    ":Return: Normalized angle in radians, normally in [0, 2*pi). NaN and\n"
    "    infinite input produce NaN.\n"
    ":Rtype: float\n"
    ":Raises TypeError: If x cannot be converted to a C double.\n"
    ":Raises OverflowError: If an integer is too large for a C double."
);

static PyObject *
capi_swe_radnorm(PyObject *self, PyObject *args)
{
    double x;
    if (!PyArg_ParseTuple(args, "d:swe_radnorm", &x))
        return NULL;
    return PyFloat_FromDouble(swe_radnorm(x));
}
