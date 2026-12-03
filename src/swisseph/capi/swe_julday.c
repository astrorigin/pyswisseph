/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_julday_doc,
    "swe_julday(year, month, day, hour, gregflag, /)\n"
    "\n"
    "Return the Julian day number for a calendar date.\n"
    "\n"
    ":Args: int year, int month, int day, float hour, int gregflag\n"
    "\n"
    ":Return: Julian day number, including the fractional day.\n"
    ":Rtype: float"
);

static PyObject *
capi_swe_julday(PyObject *self, PyObject *args)
{
    int year;
    int month;
    int day;
    double hour;
    int gregflag;

    if (!PyArg_ParseTuple(args, "iiidi:swe_julday",
                          &year, &month, &day, &hour, &gregflag)) {
        return NULL;
    }

    return PyFloat_FromDouble(
        swe_julday(year, month, day, hour, gregflag));
}
