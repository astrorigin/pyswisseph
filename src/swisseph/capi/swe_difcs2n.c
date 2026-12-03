/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_difcs2n_doc,
    "swe_difcs2n(p1, p2, /)\n"
    "\n"
    "Calculate a signed angular difference in centiseconds.\n"
    "\n"
    ":Args: int p1, int p2\n"
    "\n"
    ":Param int p1: First signed 32-bit angular value in centiseconds of\n"
    "    arc. One centisecond of arc is 1/100 of an arcsecond; one degree is\n"
    "    360000 centiseconds.\n"
    ":Param int p2: Second signed 32-bit angular value in centiseconds of\n"
    "    arc, in the same unit as *p1*.\n"
    ":Return: ``p1 - p2`` normalized to the half-open interval from -180\n"
    "    degrees inclusive to +180 degrees exclusive, as an integer from\n"
    "    -64800000 through 64799999 centiseconds of arc. Thus an exact\n"
    "    positive 180-degree difference is returned as -180 degrees. The\n"
    "    current libswe implementation subtracts the two signed 32-bit C\n"
    "    values before normalizing; callers must avoid a difference that\n"
    "    overflows that C type.\n"
    ":Rtype: int\n"
    ":Raises TypeError: If *p1* or *p2* is not an integer.\n"
    ":Raises OverflowError: If *p1* or *p2* does not fit in a signed\n"
    "    32-bit integer."
    "\n:Raises ValueError: If p1 minus p2 is outside the signed 32-bit range."
);

static PyObject *
capi_swe_difcs2n(PyObject *self, PyObject *args)
{
    int p1;
    int p2;
    centisec result;

    if (!PyArg_ParseTuple(args, "ii:swe_difcs2n", &p1, &p2)) {
        return NULL;
    }

    const long long difference = (long long) p1 - p2;
    if (capi_check_range(difference >= INT32_MIN && difference <= INT32_MAX,
                         "difference is outside the signed 32-bit range") < 0)
        return NULL;
    result = swe_difcs2n((centisec) p1, (centisec) p2);

    return PyLong_FromLong((long) result);
}
