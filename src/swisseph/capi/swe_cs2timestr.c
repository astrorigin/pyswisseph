/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_cs2timestr_doc,
    "swe_cs2timestr(t, sep, suppressZero, /)\n"
    "\n"
    "Format time centiseconds as hours, minutes, and seconds.\n"
    "\n"
    ":Args: int t, int sep, int suppressZero\n"
    "\n"
    ":Param int t: Signed 32-bit time in centiseconds. For non-negative\n"
    "    values, libswe rounds to the nearest whole second and reduces the\n"
    "    result to a 24-hour cycle. Negative values are passed through\n"
    "    unchanged and can produce non-digit characters because the C\n"
    "    implementation does not format a sign or absolute magnitude.\n"
    ":Param int sep: Integer assigned by libswe to a C ``char`` between hours\n"
    "    and minutes and between minutes and seconds. Use the numeric value\n"
    "    of a one-byte separator, for example ``ord(':')``. Values not\n"
    "    representable by ``char`` follow the platform C conversion rules.\n"
    ":Param int suppressZero: C boolean. When nonzero, libswe omits the\n"
    "    second separator and the seconds field if the rounded seconds equal\n"
    "    zero. Zero always retains the seconds field.\n"
    ":Return: A string in ``HH<sep>MM<sep>SS`` form, or ``HH<sep>MM`` when\n"
    "    zero seconds are suppressed. Hours and minutes always contain two\n"
    "    character positions. The C string is decoded with Latin-1 so the\n"
    "    separator byte is preserved.\n"
    ":Rtype: str\n"
    ":Raises TypeError: If an argument is not an integer.\n"
    ":Raises OverflowError: If an argument does not fit in a C ``int``.\n"
    "A NUL separator terminates the native string at its first occurrence.\n"
    "\n"
    ":Raises ValueError: If t exceeds 2147483597 centiseconds."
);

static PyObject *
capi_swe_cs2timestr(PyObject *self, PyObject *args)
{
    int t;
    int sep;
    int suppress_zero;
    char result[9];

    if (!PyArg_ParseTuple(
            args,
            "iii:swe_cs2timestr",
            &t,
            &sep,
            &suppress_zero)) {
        return NULL;
    }

    if (capi_check_range(t <= INT32_MAX - 50,
                         "t is too large to round in centiseconds") < 0)
        return NULL;
    swe_cs2timestr(
        (CSEC) t,
        sep,
        (AS_BOOL) suppress_zero,
        result
    );

    return PyUnicode_DecodeLatin1(
        result,
        (Py_ssize_t) strlen(result),
        NULL
    );
}
