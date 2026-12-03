/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_difrad2n_doc,
    "swe_difrad2n(p1, p2, /)\n"
    "\n"
    "Calculate a signed angular difference in radians.\n"
    "\n"
    ":Args: float p1, float p2\n"
    "\n"
    ":Param float p1: First angular value in radians.\n"
    ":Param float p2: Second angular value in radians, subtracted from *p1*.\n"
    ":Return: ``p1 - p2`` normalized to the half-open interval from -pi\n"
    "    inclusive to +pi exclusive, in radians. An exact positive pi\n"
    "    difference is returned as -pi. Libswe sets a remainder whose\n"
    "    absolute value is less than 1e-13 radians to positive zero before\n"
    "    adjusting negative remainders. Non-finite inputs or an overflowing\n"
    "    difference normally yield NaN.\n"
    ":Rtype: float\n"
    ":Raises TypeError: If either argument cannot be converted to a C\n"
    "    ``double``.\n"
    ":Raises OverflowError: If an integer argument is too large for a C\n"
    "    ``double``."
);

static PyObject *
capi_swe_difrad2n(PyObject *self, PyObject *args)
{
    double p1;
    double p2;

    if (!PyArg_ParseTuple(args, "dd:swe_difrad2n", &p1, &p2)) {
        return NULL;
    }

    return PyFloat_FromDouble(swe_difrad2n(p1, p2));
}
