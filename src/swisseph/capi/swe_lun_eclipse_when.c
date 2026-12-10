/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_lun_eclipse_when_doc,
    "swe_lun_eclipse_when(tjd_start, ifl, ifltype, backward, /)\n"
    "\n"
    "Search globally for a lunar eclipse.\n"
    "\n"
    ":Args: float tjd_start, int ifl, int ifltype, int backward\n"
    "\n"
    ":Param float tjd_start: Starting Julian day in Universal Time (UT).\n"
    ":Param int ifl: Ephemeris flag mask. Libswe retains the ephemeris bits\n"
    "    such as ``SEFLG_SWIEPH``, ``SEFLG_JPLEPH`` and ``SEFLG_MOSEPH``.\n"
    ":Param int ifltype: Eclipse type mask. Zero searches all lunar types;\n"
    "    otherwise combine ``SE_ECL_TOTAL``, ``SE_ECL_PARTIAL`` and\n"
    "    ``SE_ECL_PENUMBRAL``. Libswe removes central and noncentral bits\n"
    "    and annular bits, rejecting a purely annular request. Unsupported\n"
    "    masks may cause an unbounded search.\n"
    ":Param int backward: Zero searches forward, any nonzero value backward.\n"
    ":Return: ``(return_flags, tret, serr)``. A nonnegative return value is\n"
    "    a mask identifying the eclipse type; a negative value is an error.\n"
    "    ``serr`` contains the original warning or error text, or an empty\n"
    "    string. ``tret`` contains ten Julian days UT, initialized to zero\n"
    "    before the call, with the following indices:\n"
    "\n"
    "    * 0: maximum eclipse.\n"
    "    * 1: unused.\n"
    "    * 2 and 3: beginning and end of the partial phase.\n"
    "    * 4 and 5: beginning and end of totality.\n"
    "    * 6 and 7: beginning and end of the penumbral phase.\n"
    "    * 8 and 9: unused by this global search.\n"
    "\n"
    "    Phases that do not occur remain zero. Outputs and messages are\n"
    "    retained on error, including partial results.\n"
    ":Rtype: tuple[int, tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If an argument exceeds its C type range.\n"
    ":Raises ValueError: If an input exceeds the safe native arithmetic\n"
    "    range.\n"
    "\n"
    "Libswe can update its tidal acceleration and report ephemeris fallback\n"
    "warnings. The C search assumes a finite, representable starting date.\n"
    "\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-020. An ifltype without SE_ECL_TOTAL, SE_ECL_PARTIAL or\n"
    "SE_ECL_PENUMBRAL that is nonzero after libswe drops centrality and\n"
    "annular bits, such as SE_ECL_VISIBLE, makes libswe scan to the end of\n"
    "the ephemeris and return -1 with a date range message.\n"
);

static PyObject *
capi_swe_lun_eclipse_when(PyObject *self, PyObject *args)
{
    double tjd_start, tret[10] = {0};
    int ifl, ifltype, backward;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *times, *message;

    if (!PyArg_ParseTuple(args, "diii:swe_lun_eclipse_when",
                          &tjd_start, &ifl, &ifltype, &backward))
        return NULL;
    /* SWE-003: The native search casts the derived lunation index to
     * int. Reserve space for adjustments and search steps. */
    if (capi_check_range(fabs((tjd_start - 2451545.0) / 365.2425 * 12.3685) <=
                         INT_MAX - 1024.0, "starting date is outside the safe lunation range") < 0)
        return NULL;
    code = swe_lun_eclipse_when(tjd_start, (int32) ifl, (int32) ifltype,
                                tret, (int32) backward, serr);
    times = PyTuple_New(10);
    if (times == NULL)
        return NULL;
    for (int i = 0; i < 10; i++) {
        PyObject *value = PyFloat_FromDouble(tret[i]);
        if (value == NULL) {
            Py_DECREF(times);
            return NULL;
        }
        PyTuple_SET_ITEM(times, i, value);
    }
    message = capi_decode_serr(serr);
    if (message == NULL) {
        Py_DECREF(times);
        return NULL;
    }
    return Py_BuildValue("iNN", (int) code, times, message);
}
