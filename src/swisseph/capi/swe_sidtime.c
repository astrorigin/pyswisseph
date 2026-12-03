/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_sidtime_doc,
    "swe_sidtime(tjd_ut, /)\n\n"
    "Calculate sidereal time at the Greenwich meridian.\n\n"
    ":Args: float tjd_ut\n\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT). Libswe obtains\n"
    "    Delta T and calculates obliquity and nutation internally.\n"
    ":Return: Greenwich sidereal time in hours; multiply by 15 to obtain\n"
    "    degrees. The result depends on Delta T and the active models.\n"
    ":Rtype: float\n"
    ":Raises TypeError: If tjd_ut cannot be converted to a C double.\n"
    ":Raises OverflowError: If an integer is too large for a C double."
);

static PyObject *
capi_swe_sidtime(PyObject *self, PyObject *args)
{
    double tjd_ut;
    if (!PyArg_ParseTuple(args, "d:swe_sidtime", &tjd_ut))
        return NULL;
    return PyFloat_FromDouble(swe_sidtime(tjd_ut));
}
