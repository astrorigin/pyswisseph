/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_utc_to_jd_doc,
    "swe_utc_to_jd(iyear, imonth, iday, ihour, imin, dsec, gregflag, /)\n"
    "\n"
    "Convert a UTC calendar date and time to Julian days in TT and UT1.\n"
    "\n"
    ":Args: int iyear, int imonth, int iday, int ihour, int imin, float dsec,\n"
    "    int gregflag\n"
    "\n"
    ":Param int iyear: Astronomical year; 0 represents 1 BCE. Libswe assumes\n"
    "    its calendar and integer date calculations remain representable.\n"
    ":Param int imonth: Calendar month, 1 through 12.\n"
    ":Param int iday: Day of the selected calendar month.\n"
    ":Param int ihour: UTC hour, 0 through 23.\n"
    ":Param int imin: UTC minute, 0 through 59.\n"
    ":Param float dsec: Finite UTC seconds including fractions, from 0 to\n"
    "    less than 61. Seconds >= 60 require a valid positive leap second\n"
    "    at 23:59 on an applicable date when libswe treats input as UTC.\n"
    ":Param int gregflag: ``SE_GREG_CAL`` (1) for Gregorian or ``SE_JUL_CAL``\n"
    "    (0) for Julian dates. Other integers are passed directly to libswe.\n"
    ":Return: ``(return_code, dates, serr)``. The status is 0 on success and\n"
    "    negative on error. Dates is ``(jd_tt, jd_ut1)`` in Terrestrial Time\n"
    "    (TT, historically ET) and Universal Time (UT1). Both values are\n"
    "    initialized to zero and retained on error. Serr is the original\n"
    "    libswe error or warning text, or an empty string.\n"
    ":Rtype: tuple[int, tuple[float, float], str]\n"
    ":Raises TypeError: If an argument has an incompatible type.\n"
    ":Raises OverflowError: If an argument exceeds its C type range.\n"
    ":Raises ValueError: If seconds are non-finite or year is outside\n"
    "    [-214700, 214700].\n"
    "\n"
    "Before 1972 libswe treats the input as UT1. It can also do so later if\n"
    "its leap-second table is insufficient. The table can be extended using\n"
    "seleapsec.txt in the ephemeris path."
);

static PyObject *
capi_swe_utc_to_jd(PyObject *self, PyObject *args)
{
    int year, month, day, hour, minute, cal;
    double second, dates[2] = {0.0, 0.0};
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *message;

    if (!PyArg_ParseTuple(args, "iiiiidi:swe_utc_to_jd", &year, &month, &day,
                          &hour, &minute, &second, &cal))
        return NULL;
    if (capi_check_range(isfinite(second) && year >= -214700 && year <= 214700,
                         "UTC conversion requires finite seconds and a representable year") < 0)
        return NULL;
    code = swe_utc_to_jd((int32) year, (int32) month, (int32) day,
                         (int32) hour, (int32) minute, second, (int32) cal,
                         dates, serr);
    message = capi_decode_serr(serr);
    if (message == NULL)
        return NULL;
    return Py_BuildValue("i(dd)N", (int) code, dates[0], dates[1], message);
}
