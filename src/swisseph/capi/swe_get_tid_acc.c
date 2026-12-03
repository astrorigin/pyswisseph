/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_get_tid_acc_doc,
    "swe_get_tid_acc()\n"
    "\n"
    "Get the current lunar tidal acceleration used for Delta T.\n"
    "\n"
    ":Args: None\n"
    "\n"
    ":Return: The value stored by libswe, in arcseconds per century squared.\n"
    "    The current libswe implementation initially stores 0.0 before\n"
    "    initialization; this function reads the state without initializing\n"
    "    it.\n"
    ":Rtype: float\n"
    "\n"
    "Libswe normally selects the value automatically according to the\n"
    "ephemeris. A manual setting disables automatic selection until it is\n"
    "restored, including by swe_close(). The value alone does not indicate\n"
    "whether automatic or manual selection is active."
);

static PyObject *
capi_swe_get_tid_acc(PyObject *self, PyObject *args)
{
    return PyFloat_FromDouble(swe_get_tid_acc());
}
