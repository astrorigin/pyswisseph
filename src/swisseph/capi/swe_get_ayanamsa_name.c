/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_get_ayanamsa_name_doc,
    "swe_get_ayanamsa_name(isidmode, /)\n\n"
    "Get the name of a predefined sidereal mode.\n\n"
    ":Args: int isidmode\n\n"
    ":Param int isidmode: Signed 32-bit sidereal mode, possibly including\n"
    "    sidereal option bits. Libswe reduces it using C remainder modulo\n"
    "    ``SE_SIDBITS`` before looking up a predefined mode. A negative\n"
    "    value with a negative remainder is rejected because the current C\n"
    "    implementation would access its name array at a negative index.\n"
    ":Return: The mode name as a string, or None if libswe returns a null\n"
    "    pointer for an undefined or user-defined mode.\n"
    ":Rtype: str or None\n"
    ":Raises TypeError: If *isidmode* is not an integer.\n"
    ":Raises ValueError: If its C remainder modulo SE_SIDBITS is negative.\n"
    ":Raises OverflowError: If it does not fit in a signed 32-bit integer."
);

static PyObject *
capi_swe_get_ayanamsa_name(PyObject *self, PyObject *args)
{
    int mode;
    const char *name;

    if (!PyArg_ParseTuple(args, "i:swe_get_ayanamsa_name", &mode))
        return NULL;
    if (mode < 0 && mode % SE_SIDBITS != 0) {
        PyErr_SetString(PyExc_ValueError, "isidmode has a negative C remainder modulo SE_SIDBITS");
        return NULL;
    }
    name = swe_get_ayanamsa_name((int32) mode);
    if (name == NULL)
        Py_RETURN_NONE;
    return PyUnicode_FromString(name);
}
