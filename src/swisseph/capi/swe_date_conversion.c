/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_date_conversion_doc,
    "swe_date_conversion(y, m, d, utime, c, /)\n"
    "\n"
    "Convert a calendar date to a Julian day and check the date.\n"
    "\n"
    ":Args: int y, int m, int d, float utime, bytes or bytearray c\n"
    "\n"
    ":Param int y: Calendar year using astronomical year numbering. Year\n"
    "    zero corresponds to 1 BCE, year -1 to 2 BCE, and so on.\n"
    ":Param int m: Calendar month. Libswe accepts values outside 1 through\n"
    "    12, converts them to a Julian day, and reports the date as invalid\n"
    "    if reverse conversion does not reproduce this value.\n"
    ":Param int d: Calendar day of month. Libswe likewise converts invalid\n"
    "    day numbers but reports that the input date is invalid.\n"
    ":Param float utime: Universal Time as decimal hours, including any\n"
    "    fractional hour. Libswe includes this value in the Julian day but\n"
    "    does not compare the original and reverse-converted hours directly\n"
    "    when determining the return code.\n"
    ":Param c: A bytes or bytearray object containing exactly one byte. It\n"
    "    selects the calendar. The byte ``b'g'`` selects the Gregorian\n"
    "    calendar. Every other byte, including\n"
    "    the documented ``b'j'`` and arbitrary values, selects the Julian\n"
    "    calendar in the current libswe implementation.\n"
    ":Return: A two-item tuple containing the libswe return code followed by\n"
    "    the Julian day number. The return code is ``OK`` (0) when reverse\n"
    "    conversion reproduces *y*, *m*, and *d*, or ``ERR`` (-1)\n"
    "    otherwise. The Julian day is returned in both cases and represents\n"
    "    libswe's normalized interpretation of the supplied values.\n"
    ":Rtype: tuple[int, float]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type, or\n"
    "    if *c* is not a bytes or bytearray object with exactly one byte.\n"
    ":Raises OverflowError: If *y*, *m*, or *d* does not fit in a C ``int``.\n"
    ":Raises ValueError: If the derived Julian day cannot safely be converted\n"
    "    back to calendar fields."
);

static PyObject *
capi_swe_date_conversion(PyObject *self, PyObject *args)
{
    int y;
    int m;
    int d;
    double utime;
    char c;
    double tjd;
    int return_code;

    if (!PyArg_ParseTuple(
            args,
            "iiidc:swe_date_conversion",
            &y,
            &m,
            &d,
            &utime,
            &c)) {
        return NULL;
    }

    if (capi_check_calendar_jd(swe_julday(y, m, d, utime,
                            c == 'g' ? SE_GREG_CAL : SE_JUL_CAL)) < 0)
        return NULL;
    return_code = swe_date_conversion(y, m, d, utime, c, &tjd);

    return Py_BuildValue("(id)", return_code, tjd);
}
