/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_jdet_to_utc_doc,
    "swe_jdet_to_utc(tjd_et, gregflag, /)\n"
    "\n"
    "Convert a Julian day in Terrestrial Time (TT), historically Ephemeris\n"
    "Time (ET) to UTC calendar fields.\n"
    "\n"
    ":Args: float tjd_et, int gregflag\n"
    "\n"
    ":Param float tjd_et: Julian day in Terrestrial Time (TT), historically\n"
    "    Ephemeris Time (ET). Libswe assumes a finite\n"
    "    value in a range representable by its calendar integer arithmetic.\n"
    ":Param int gregflag: Calendar selector. ``SE_GREG_CAL`` (1) requests\n"
    "    Gregorian and ``SE_JUL_CAL`` (0) requests Julian dates. Other\n"
    "    integers are passed through: before 1972 the reverse-calendar\n"
    "    conversion uses the Julian branch for values other than 1; later\n"
    "    conversion selects Julian only for 0 and otherwise uses Gregorian.\n"
    ":Return: ``(year, month, day, hour, minute, second)``. The first five\n"
    "    values are integers; seconds are a float, including fractional\n"
    "    seconds and values from 60 up to 61 during a positive leap second.\n"
    "    Years use astronomical numbering, with year 0 representing 1 BCE.\n"
    ":Rtype: tuple[int, int, int, int, int, float]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If gregflag exceeds the C integer range.\n"
    ":Raises ValueError: If tjd_et is non-finite or outside [-75000000,\n"
    "    75000000].\n"
    "\n"
    "Libswe returns UT1 before 1972, and may return UT1 when its leap-second\n"
    "table is insufficient. Known leap seconds are built in; additional\n"
    "entries can be supplied through seleapsec.txt in the ephemeris path."
);

static PyObject *
capi_swe_jdet_to_utc(PyObject *self, PyObject *args)
{
    double jd, second;
    int gregflag;
    int32 year, month, day, hour, minute;

    if (!PyArg_ParseTuple(args, "di:swe_jdet_to_utc", &jd, &gregflag))
        return NULL;
    if (capi_check_range(fabs(jd) <= 75000000.0,
                         "Julian day is outside the safe UTC conversion range") < 0)
        return NULL;
    swe_jdet_to_utc(jd, (int32) gregflag, &year, &month, &day, &hour, &minute, &second);
    return Py_BuildValue("(iiiiid)", (int) year, (int) month, (int) day,
                         (int) hour, (int) minute, second);
}
