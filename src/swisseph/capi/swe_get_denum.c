/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_get_denum_doc,
    "swe_get_denum()\n\n"
    "Return the JPL DE number underlying the current Swiss planetary file.\n\n"
    ":Args: None\n\n"
    ":Return: Integer DE number from the open Swiss Ephemeris planetary\n"
    "    file, such as 441 for DE441. If no such file is open, libswe\n"
    "    returns its default ``SE_DE_NUMBER``. The number alone therefore\n"
    "    does not establish that a planetary file is open.\n"
    ":Rtype: int\n\n"
    "This reads libswe's current planetary file state. It does not report\n"
    "the DE number of a JPL file selected with swe_set_jpl_file()."
);

static PyObject *
capi_swe_get_denum(PyObject *self, PyObject *unused)
{
    return PyLong_FromLong((long) swe_get_denum());
}
