/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_cs2degstr_doc,
    "swe_cs2degstr(t, /)\n"
    "\n"
    "Format an angle expressed in centiseconds as degrees, minutes, and\n"
    "seconds.\n"
    "\n"
    ":Args: int t\n"
    "\n"
    ":Param int t: Signed 32-bit angle in centiseconds of arc. Libswe\n"
    "    truncates the value towards zero to a whole number of arcseconds and\n"
    "    applies the C remainder operator for a 30-degree cycle. Non-negative\n"
    "    values therefore produce a position from 0 through 29 degrees.\n"
    "    Negative values are passed through unchanged and can produce\n"
    "    negative minute or second fields.\n"
    ":Return: A string formatted as two character positions for degrees, the\n"
    "    degree sign, two digits for minutes, an apostrophe, and two digits\n"
    "    for seconds. A single-digit non-negative degree value has a leading\n"
    "    space, for example ``\" 4°47'17\"``. The string has no trailing\n"
    "    arcsecond symbol.\n"
    ":Rtype: str\n"
    ":Raises TypeError: If *t* is not an integer.\n"
    ":Raises OverflowError: If *t* does not fit in the C ``int`` used to\n"
    "    represent libswe's signed 32-bit ``CSEC`` value."
);

static PyObject *
capi_swe_cs2degstr(PyObject *self, PyObject *args)
{
    int t;
    char result[16];

    if (!PyArg_ParseTuple(
            args,
            "i:swe_cs2degstr",
            &t)) {
        return NULL;
    }

    swe_cs2degstr((CSEC) t, result);

    return PyUnicode_FromString(result);
}
