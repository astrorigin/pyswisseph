/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_sidtime0_doc,
    "swe_sidtime0(tjd_ut, eps, nut, /)\n\n"
    "Calculate Greenwich sidereal time with supplied obliquity and nutation.\n\n"
    ":Args: float tjd_ut, float eps, float nut\n\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT).\n"
    ":Param float eps: True obliquity of the ecliptic, including nutation in\n"
    "    obliquity, in degrees.\n"
    ":Param float nut: Nutation in longitude, in degrees.\n"
    ":Return: Greenwich sidereal time in hours; multiply by 15 for degrees.\n"
    "    Some sidereal-time models still use Delta T despite the supplied\n"
    "    angles; the result depends on the active models.\n"
    ":Rtype: float\n"
    ":Raises TypeError: If an argument cannot be converted to a C double.\n"
    ":Raises OverflowError: If an integer is too large for a C double."
);

static PyObject *
capi_swe_sidtime0(PyObject *self, PyObject *args)
{
    double tjd_ut, eps, nut;
    if (!PyArg_ParseTuple(args, "ddd:swe_sidtime0", &tjd_ut, &eps, &nut))
        return NULL;
    return PyFloat_FromDouble(swe_sidtime0(tjd_ut, eps, nut));
}
