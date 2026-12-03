/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_csroundsec_doc,
    "swe_csroundsec(x, /)\n"
    "\n"
    "Round angular centiseconds to a whole arcsecond.\n"
    "\n"
    ":Args: int x\n"
    "\n"
    ":Param int x: Signed 32-bit angle in centiseconds of arc. One\n"
    "    centisecond of arc is 1/100 of an arcsecond. Libswe adds 50 and\n"
    "    applies C integer division by 100, so its behavior for negative\n"
    "    values is asymmetric. If ordinary upward rounding would reach an\n"
    "    exact multiple of 30 degrees, libswe instead truncates to the\n"
    "    preceding whole arcsecond. This keeps values from 29 degrees,\n"
    "    59 arcminutes, and 59.50 arcseconds through 59.99 arcseconds in\n"
    "    the preceding zodiacal sign. The current C implementation does\n"
    "    not check whether adding 50 overflows at the top of the signed\n"
    "    32-bit range.\n"
    ":Return: The value produced by libswe, as centiseconds of arc and\n"
    "    normally divisible by 100.\n"
    ":Rtype: int\n"
    ":Raises TypeError: If *x* is not an integer.\n"
    ":Raises OverflowError: If *x* does not fit in a signed 32-bit integer."
    "\n:Raises ValueError: If x exceeds 2147483597 centiseconds."
);

static PyObject *
capi_swe_csroundsec(PyObject *self, PyObject *args)
{
    int x;
    centisec result;

    if (!PyArg_ParseTuple(args, "i:swe_csroundsec", &x)) {
        return NULL;
    }

    if (capi_check_range(x <= INT32_MAX - 50,
                         "x is too large to round in centiseconds") < 0)
        return NULL;
    result = swe_csroundsec((centisec) x);

    return PyLong_FromLong((long) result);
}
