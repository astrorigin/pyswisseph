/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_d2l_doc,
    "swe_d2l(x, /)\n"
    "\n"
    "Round a double to a signed 32-bit integer.\n"
    "\n"
    ":Args: float x\n"
    "\n"
    ":Param float x: Value to round. Libswe adds 0.5 to non-negative values\n"
    "    and subtracts the conversion of ``0.5 - x`` for negative values,\n"
    "    causing exact half-integers to be rounded away from zero. Libswe\n"
    "    performs no range or finiteness check before converting to\n"
    "    ``int32``. Finite inputs strictly between -2147483647.5 and\n"
    "    2147483647.5 produce a representable result; NaN, infinities, and\n"
    "    values outside that interval invoke undefined or implementation-\n"
    "    dependent C conversion behavior.\n"
    ":Return: The value returned by libswe as a Python integer.\n"
    ":Rtype: int\n"
    ":Raises TypeError: If *x* cannot be converted to a C ``double``.\n"
    ":Raises OverflowError: If a Python integer is too large to convert to a\n"
    "    C ``double``.\n"
    ":Raises ValueError: If x is non-finite or its absolute value is at least\n"
    "    2147483647.5."
);

static PyObject *
capi_swe_d2l(PyObject *self, PyObject *args)
{
    double x;
    int32 result;

    if (!PyArg_ParseTuple(args, "d:swe_d2l", &x)) {
        return NULL;
    }

    if (capi_check_range(fabs(x) < 2147483647.5,
                         "x is outside the safe rounding range") < 0)
        return NULL;
    result = swe_d2l(x);
    return PyLong_FromLong((long) result);
}
