/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_cs2lonlatstr_doc,
    "swe_cs2lonlatstr(t, pchar, mchar, /)\n"
    "\n"
    "Format longitude or latitude centiseconds with a sign-dependent marker.\n"
    "\n"
    ":Args: int t, bytes or bytearray pchar, bytes or bytearray mchar\n"
    "\n"
    ":Param int t: Signed 32-bit longitude or latitude in centiseconds of\n"
    "    arc. Libswe formats the absolute magnitude, rounded to the nearest\n"
    "    whole arcsecond, and uses the sign only to select a marker. Degrees\n"
    "    are reduced to the range 0 through 999.\n"
    ":Param pchar: A bytes or bytearray object with exactly one byte placed\n"
    "    between degrees and minutes when *t* is positive or zero.\n"
    "    Typical values identify an eastern or\n"
    "    northern direction, but libswe assigns no intrinsic meaning to the\n"
    "    byte.\n"
    ":Param mchar: A bytes or bytearray object with exactly one byte placed\n"
    "    between degrees and minutes when *t* is negative.\n"
    "    Typical values identify a western or southern\n"
    "    direction, but libswe assigns no intrinsic meaning to the byte.\n"
    ":Return: The absolute angle as ``degrees<marker>minutes'seconds``.\n"
    "    Leading spaces before degrees are removed. When the rounded seconds\n"
    "    equal zero, the apostrophe and seconds are omitted. The C string is\n"
    "    decoded with Latin-1 so every possible marker byte is preserved in\n"
    "    the Python string.\n"
    ":Rtype: str\n"
    ":Raises TypeError: If *t* is not an integer, or if *pchar* or *mchar* is\n"
    "    not a bytes or bytearray object containing exactly one byte.\n"
    ":Raises OverflowError: If *t* does not fit in the C ``int`` used to\n"
    "    represent libswe's signed 32-bit ``CSEC`` value.\n"
    "A NUL marker terminates the native string at its first occurrence.\n"
    "\n"
    ":Raises ValueError: If the absolute value of t exceeds 2147483597\n"
    "    centiseconds."
);

static PyObject *
capi_swe_cs2lonlatstr(PyObject *self, PyObject *args)
{
    int t;
    char pchar;
    char mchar;
    char result[10];

    if (!PyArg_ParseTuple(
            args,
            "icc:swe_cs2lonlatstr",
            &t,
            &pchar,
            &mchar)) {
        return NULL;
    }

    if (capi_check_range(t >= -(INT32_MAX - 50) && t <= INT32_MAX - 50,
                         "t is too large to round in centiseconds") < 0)
        return NULL;
    swe_cs2lonlatstr((CSEC) t, pchar, mchar, result);

    return PyUnicode_DecodeLatin1(
        result,
        (Py_ssize_t) strlen(result),
        NULL
    );
}
