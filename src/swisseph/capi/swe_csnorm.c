/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_csnorm_doc,
    "swe_csnorm(p, /)\n"
    "\n"
    "Normalize angular centiseconds to one 360-degree cycle.\n"
    "\n"
    ":Args: int p\n"
    "\n"
    ":Param int p: Signed 32-bit angle in centiseconds of arc. One\n"
    "    centisecond of arc is 1/100 of an arcsecond; one degree is\n"
    "    360000 centiseconds. Positive and negative values are accepted.\n"
    ":Return: The equivalent angle in the half-open interval from 0 degrees\n"
    "    inclusive to 360 degrees exclusive, represented as an integer from\n"
    "    0 through 129599999 centiseconds of arc. Multiples of 360 degrees\n"
    "    return zero.\n"
    ":Rtype: int\n"
    ":Raises TypeError: If *p* is not an integer.\n"
    ":Raises OverflowError: If *p* does not fit in a signed 32-bit integer."
);

static PyObject *
capi_swe_csnorm(PyObject *self, PyObject *args)
{
    int p;
    centisec result;

    if (!PyArg_ParseTuple(args, "i:swe_csnorm", &p)) {
        return NULL;
    }

    result = swe_csnorm((centisec) p);

    return PyLong_FromLong((long) result);
}
