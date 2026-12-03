/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_revjul_doc,
    "swe_revjul(jd, gregflag, /)\n"
    "\n"
    "Convert a Julian day number to a calendar date and decimal hour.\n"
    "\n"
    ":Args: float jd, int gregflag\n"
    "\n"
    ":Param float jd: Julian day number to convert. Midnight corresponds to\n"
    "    a fractional part of 0.5 because Julian days begin at noon. The C\n"
    "    implementation assumes a finite value whose resulting calendar\n"
    "    fields fit C integers; other inputs can lead to undefined\n"
    "    floating-to-integer conversions.\n"
    ":Param int gregflag: Calendar selector passed directly to libswe.\n"
    "    ``SE_GREG_CAL`` (1) selects the Gregorian calendar. Every other\n"
    "    integer, including ``SE_JUL_CAL`` (0), follows the Julian-calendar\n"
    "    branch in the current implementation.\n"
    ":Return: A four-item tuple ``(year, month, day, hour)``. The year uses\n"
    "    astronomical numbering, with year zero corresponding to 1 BCE. The\n"
    "    month and day are calendar integers. The decimal hour normally\n"
    "    ranges from 0 inclusive to 24 exclusive and uses the time scale of\n"
    "    the supplied Julian day; it is UT only when jd is UT.\n"
    ":Rtype: tuple[int, int, int, float]\n"
    ":Raises TypeError: If *jd* cannot be converted to a C ``double`` or\n"
    "    *gregflag* is not an integer.\n"
    ":Raises OverflowError: If *gregflag* does not fit in a C ``int``.\n"
    ":Raises ValueError: If jd is non-finite or the converted year is too\n"
    "    close to a C int limit."
);

static PyObject *
capi_swe_revjul(PyObject *self, PyObject *args)
{
    double jd;
    int gregflag;
    int year;
    int month;
    int day;
    double hour;

    if (!PyArg_ParseTuple(
            args,
            "di:swe_revjul",
            &jd,
            &gregflag)) {
        return NULL;
    }

    if (capi_check_calendar_jd(jd) < 0)
        return NULL;
    swe_revjul(jd, gregflag, &year, &month, &day, &hour);

    return Py_BuildValue("(iiid)", year, month, day, hour);
}
