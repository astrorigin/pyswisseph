/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_set_interpolate_nut_doc,
    "swe_set_interpolate_nut(do_interpolate, /)\n"
    "\n"
    "Enable or disable interpolation of nutation.\n"
    "\n"
    ":Args: int do_interpolate\n"
    "\n"
    ":Param int do_interpolate: Zero disables interpolation; any nonzero C\n"
    "    integer enables it. A change clears the nutation interpolation\n"
    "    cache.\n"
    ":Return: None.\n"
    ":Rtype: None\n"
    ":Raises TypeError: If do_interpolate is not an integer.\n"
    ":Raises OverflowError: If do_interpolate exceeds the C integer range.\n"
    "\n"
    "Interpolation uses a quadratic polynomial through three nutation values\n"
    "one day apart; libswe's implementation comments estimate a maximum error\n"
    "of about 3 milliarcseconds. The setting affects later calculations. This\n"
    "setter does not initialize libswe; a subsequent first initialization can\n"
    "erase a setting made before initialization. The setting persists across\n"
    "swe_close() after initialization in the current implementation."
);

static PyObject *
capi_swe_set_interpolate_nut(PyObject *self, PyObject *args)
{
    int enabled;
    if (!PyArg_ParseTuple(args, "i:swe_set_interpolate_nut", &enabled))
        return NULL;
    swe_set_interpolate_nut((AS_BOOL) enabled);
    Py_RETURN_NONE;
}
