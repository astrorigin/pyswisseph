/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_sol_eclipse_when_glob_doc,
    "swe_sol_eclipse_when_glob(tjd_start, ifl, ifltype, backward, /)\n"
    "\n"
    "Search globally for a solar eclipse.\n"
    "\n"
    ":Args: float tjd_start, int ifl, int ifltype, int backward\n"
    "\n"
    ":Param float tjd_start: Starting Julian day in Universal Time (UT).\n"
    "    Libswe converts a derived lunation index to C int: a non-finite or\n"
    "    unrepresentable date can cause undefined behavior.\n"
    ":Param int ifl: Ephemeris flag mask; libswe retains only ephemeris bits.\n"
    ":Param int ifltype: Eclipse type and centrality mask: ``SE_ECL_TOTAL``,\n"
    "    ``SE_ECL_ANNULAR``, ``SE_ECL_PARTIAL``, ``SE_ECL_ANNULAR_TOTAL``,\n"
    "    ``SE_ECL_CENTRAL`` and ``SE_ECL_NONCENTRAL``. Zero searches all.\n"
    "    Libswe reports an error for exactly partial plus central or hybrid\n"
    "    plus noncentral. Unsupported masks can cause very long searches.\n"
    ":Param int backward: Zero searches forward; any nonzero value backward.\n"
    ":Return: ``(return_flags, tret, serr)``. A negative code is an error;\n"
    "    nonnegative bits describe eclipse type and centrality. Serr is the\n"
    "    original warning or error text. Tret contains ten Julian days UT:\n"
    "\n"
    "    * 0: maximum eclipse.\n"
    "    * 1: eclipse at local apparent noon, or zero if none.\n"
    "    * 2 and 3: global eclipse beginning and end.\n"
    "    * 4 and 5: total or annular phase beginning and end.\n"
    "    * 6 and 7: central line beginning and end.\n"
    "    * 8 and 9: hybrid transition times, currently not implemented.\n"
    "\n"
    "    Unwritten values are initialized to zero; partial output and the\n"
    "    message are preserved even on error.\n"
    ":Rtype: tuple[int, tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If an argument exceeds its C type range.\n"
    ":Raises ValueError: If an input exceeds the safe native arithmetic\n"
    "    range.\n"
    "\n"
    "Libswe may change tidal acceleration and the current topocentric\n"
    "observer while searching; these effects persist, including on error.\n"
    "\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-020. A nonzero ifltype that no eclipse can satisfy, such as\n"
    "SE_ECL_TOTAL | SE_ECL_PARTIAL without centrality bits, makes libswe\n"
    "scan to the end of the ephemeris and return -1 with a date range\n"
    "message. Combine types with both centrality bits, or pass zero.\n"
);

static PyObject *
capi_swe_sol_eclipse_when_glob(PyObject *self, PyObject *args)
{
    double tjd_start, tret[10] = {0};
    int ifl, ifltype, backward;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *times, *message;

    if (!PyArg_ParseTuple(args, "diii:swe_sol_eclipse_when_glob",
                          &tjd_start, &ifl, &ifltype, &backward))
        return NULL;
    /* SWE-003: The native search casts the derived lunation index to
     * int. Reserve space for adjustments and search steps. */
    if (capi_check_range(fabs((tjd_start - 2451545.0) / 365.2425 * 12.3685) <=
                         INT_MAX - 1024.0, "starting date is outside the safe lunation range") < 0)
        return NULL;
    code = swe_sol_eclipse_when_glob(tjd_start, (int32) ifl, (int32) ifltype,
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
