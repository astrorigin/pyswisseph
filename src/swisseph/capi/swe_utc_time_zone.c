/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_utc_time_zone_doc,
    "swe_utc_time_zone(iyear, imonth, iday, ihour, imin, dsec, d_timezone, /)\n"
    "\n"
    "Convert a Gregorian date and time by subtracting a time-zone offset.\n"
    "\n"
    ":Args: int iyear, int imonth, int iday, int ihour, int imin, float dsec,\n"
    "    float d_timezone\n"
    "\n"
    ":Param int iyear: Gregorian year, using astronomical numbering: year 0\n"
    "    is 1 BCE. Libswe assumes calendar arithmetic remains representable.\n"
    ":Param int imonth: Gregorian month, normally 1 through 12.\n"
    ":Param int iday: Day of month, normally 1 through the month's last day.\n"
    ":Param int ihour: Hour of day, normally 0 through 23.\n"
    ":Param int imin: Minute of hour, normally 0 through 59.\n"
    ":Param float dsec: Seconds with a fractional part; values from 60 to\n"
    "    below 61 represent a positive leap second.\n"
    ":Param float d_timezone: Offset in hours to subtract. For local time to\n"
    "    UTC, positive offsets are east of Greenwich, negative west. For UTC\n"
    "    to local time, supply the opposite sign. Fractional hours are valid.\n"
    ":Return: ``(year, month, day, hour, minute, second)``. The first five\n"
    "    values are integers and second is a float, possibly including a\n"
    "    fractional or leap second. A date change may occur.\n"
    ":Rtype: tuple[int, int, int, int, int, float]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If an argument exceeds its C type range.\n"
    ":Raises ValueError: If the date or adjusted hour cannot safely be\n"
    "    converted to C integers.\n"
    "\n"
    "Libswe uses the Gregorian calendar for all dates and makes at most one\n"
    "day adjustment. It does not look up time zones or daylight saving rules,\n"
    "validate the date or check whether a leap second actually occurred.\n"
    "\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-006. Rounding can move an exact minute to the preceding minute\n"
    "with seconds just below 60. This can happen even with a zero offset.\n"
);

static PyObject *
capi_swe_utc_time_zone(PyObject *self, PyObject *args)
{
    int year, month, day, hour, minute;
    double second, offset, out_second;
    int32 out_year, out_month, out_day, out_hour, out_minute;

    if (!PyArg_ParseTuple(args, "iiiiidd:swe_utc_time_zone", &year, &month,
                          &day, &hour, &minute, &second, &offset))
        return NULL;
    if (capi_check_calendar_jd(swe_julday(year, month, day, 0, SE_GREG_CAL)) < 0)
        return NULL;
    /* Check the adjusted hour before libswe converts it to int. */
    double adjusted_hour = hour + minute / 60.0 +
                           (second >= 60.0 ? second - 1.0 : second) / 3600.0 - offset;
    if (adjusted_hour < 0.0)
        adjusted_hour += 24.0;
    if (adjusted_hour >= 24.0)
        adjusted_hour -= 24.0;
    if (capi_check_range(adjusted_hour > (double) INT_MIN - 1.0 &&
                         adjusted_hour < (double) INT_MAX + 1.0,
                         "adjusted hour is outside the safe calendar conversion range") < 0)
        return NULL;
    swe_utc_time_zone((int32) year, (int32) month, (int32) day, (int32) hour,
                      (int32) minute, second, offset, &out_year, &out_month,
                      &out_day, &out_hour, &out_minute, &out_second);
    return Py_BuildValue("iiiiid", (int) out_year, (int) out_month,
                         (int) out_day, (int) out_hour, (int) out_minute,
                         out_second);
}
