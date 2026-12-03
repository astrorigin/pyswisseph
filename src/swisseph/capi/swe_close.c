/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_close_doc,
    "swe_close()\n"
    "\n"
    "Release resources and reset internal state used by the Swiss Ephemeris.\n"
    "\n"
    ":Args: None\n"
    "\n"
    ":Return: ``None``. The underlying C function returns no status value and\n"
    "    provides no error message.\n"
    ":Rtype: None\n"
    "\n"
    "The current libswe implementation closes open Swiss Ephemeris, JPL, and\n"
    "fixed-star files; frees cached planetary, fixed-star, and Earth\n"
    "orientation data; and clears cached positions, obliquity, nutation,\n"
    "topocentric, and sidereal state. It also restores automatic tidal\n"
    "acceleration.\n"
    "\n"
    "The official libswe documentation instructs callers to invoke\n"
    "``swe_set_ephe_path()`` again and, when required, ``swe_set_jpl_file()``\n"
    "before using Swiss Ephemeris calculation functions after this call.\n"
    "Calling ``swe_close()`` more than once is safe with the current libswe\n"
    "implementation."
);

static PyObject *
capi_swe_close(PyObject *Py_UNUSED(self), PyObject *Py_UNUSED(ignored))
{
    swe_close();
    Py_RETURN_NONE;
}
