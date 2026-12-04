/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_time_equ_doc,
    "swe_time_equ(tjd, /)\n\n"
    "Calculate the equation of time at a Julian day in Universal Time.\n\n"
    ":Args: float tjd\n\n"
    ":Param float tjd: Julian day in Universal Time (UT). Libswe uses solar\n"
    "    positions to evaluate the equation and expects a finite date within\n"
    "    the range supported by the selected ephemeris.\n"
    ":Return: ``(return_code, equation, serr)``. The status is 0 on success\n"
    "    and negative on error. Equation is local apparent solar time minus\n"
    "    local mean solar time in days; multiply by 1440 for minutes. It is\n"
    "    initialized to zero before the call and preserved on error. Serr is\n"
    "    libswe's original error or warning message, or an empty string; a\n"
    "    warning can accompany a successful result.\n"
    ":Rtype: tuple[int, float, str]\n"
    ":Raises TypeError: If tjd cannot be converted to a C double.\n"
    ":Raises OverflowError: If tjd exceeds the C double range.\n\n"
    "The function has no ephemeris flag argument. The selected ephemeris\n"
    "and messages can depend on prior initialization, an open JPL file,\n"
    "and the availability of ephemeris files."
);

static PyObject *
capi_swe_time_equ(PyObject *self, PyObject *args)
{
    double tjd, equation = 0.0;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *message;

    if (!PyArg_ParseTuple(args, "d:swe_time_equ", &tjd))
        return NULL;
    if (capi_check_ephemeris_jd(tjd) < 0)
        return NULL;
    code = swe_time_equ(tjd, &equation, serr);
    message = capi_decode_serr(serr);
    if (message == NULL)
        return NULL;
    return Py_BuildValue("idN", (int) code, equation, message);
}
