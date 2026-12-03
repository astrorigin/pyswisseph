/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_version_doc,
    "Return the Swiss Ephemeris version.\n"
    "\n"
    ":Args: None\n"
    "\n"
    ":Return: The Swiss Ephemeris version string.\n"
    ":Rtype: str"
);

static PyObject *
capi_swe_version(PyObject *self, PyObject *args)
{
    char version[AS_MAXCH];

    return PyUnicode_FromString(swe_version(version));
}
