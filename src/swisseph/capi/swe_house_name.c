/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

#include <limits.h>
#include <stdio.h>

PyDoc_STRVAR(
    capi_swe_house_name_doc,
    "swe_house_name(hsys, /)\n\n"
    "Get the name of a house system.\n\n"
    ":Args: int hsys\n\n"
    ":Param int hsys: C integer code of the house system, normally the ASCII\n"
    "    code of a letter, for example ``ord('P')`` for Placidus. Codes must\n"
    "    be representable as an unsigned char or equal the C value EOF.\n"
    "    Libswe converts lowercase letters to uppercase except for ``i``:\n"
    "    ``I`` selects Sunshine and ``i`` selects Sunshine/alt.\n"
    ":Return: The method name returned by libswe. Unknown codes return\n"
    "    ``Placidus``, as do ``P`` and ``p``.\n"
    ":Rtype: str\n"
    ":Raises TypeError: If hsys is not an integer.\n"
    ":Raises OverflowError: If hsys does not fit in a C int.\n"
    ":Raises ValueError: If hsys is outside the unsigned-char range and is\n"
    "    not EOF, because libswe passes it to the C toupper function."
);

static PyObject *
capi_swe_house_name(PyObject *self, PyObject *args)
{
    int hsys;

    if (!PyArg_ParseTuple(args, "i:swe_house_name", &hsys))
        return NULL;
    if (hsys != EOF && (hsys < 0 || hsys > UCHAR_MAX)) {
        PyErr_SetString(PyExc_ValueError, "hsys must fit in unsigned char or be EOF");
        return NULL;
    }
    return PyUnicode_FromString(swe_house_name(hsys));
}
