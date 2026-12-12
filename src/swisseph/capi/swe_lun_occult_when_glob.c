/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_lun_occult_when_glob_doc,
    "swe_lun_occult_when_glob(tjd_start, ipl, starname, ifl, ifltype,\n"
    "    backward, /)\n"
    "\n"
    "Search globally for a lunar occultation or solar eclipse.\n"
    "\n"
    ":Args: float tjd_start, int ipl, str starname, int ifl, int ifltype, int\n"
    "    backward\n"
    "\n"
    ":Param float tjd_start: Starting Julian day in Universal Time (UT).\n"
    ":Param int ipl: Object identifier; use ``SE_SUN`` for a solar eclipse.\n"
    "    A nonempty starname selects a fixed star instead.\n"
    ":Param str starname: Fixed-star search name or an empty string for a\n"
    "    numbered object. Traditional names, comma-prefixed designations and\n"
    "    catalogue line numbers follow swe_fixstar. UTF-8 input must contain\n"
    "    no NUL and fit within twice ``SE_MAX_STNAME`` bytes. Libswe may\n"
    "    rewrite the name during the search.\n"
    ":Param int ifl: Ephemeris flag mask; libswe retains its ephemeris bits.\n"
    ":Param int ifltype: Eclipse type and centrality mask, or zero for any\n"
    "    type. Bits include ``SE_ECL_TOTAL``, ``SE_ECL_PARTIAL``,\n"
    "    ``SE_ECL_ANNULAR``, ``SE_ECL_ANNULAR_TOTAL``, ``SE_ECL_CENTRAL``\n"
    "    and ``SE_ECL_NONCENTRAL``. CAPI passes the mask unchanged.\n"
    ":Param int backward: Bit 0 selects backward search. Combine with\n"
    "    ``SE_ECL_ONE_TRY`` to examine only one conjunction. Libswe reads\n"
    "    that bit here rather than in ifl.\n"
    ":Return: ``(return_flags, starname_out, tret, serr)``. A negative code\n"
    "    indicates error; nonnegative bits describe type and centrality.\n"
    "    Zero can indicate no occultation in one-try mode, with tret[0] a\n"
    "    date suitable for the next search. The post-call name, ten dates and\n"
    "    warning or error text are retained even on error. Dates are UT:\n"
    "\n"
    "    * 0: maximum occultation; 1: local apparent noon.\n"
    "    * 2 and 3: beginning and end of occultation.\n"
    "    * 4 and 5: beginning and end of totality.\n"
    "    * 6 and 7: beginning and end of the central line.\n"
    "    * 8 and 9: annular-total transition times, not currently\n"
    "      implemented.\n"
    "\n"
    "    Unwritten dates are initialized to zero.\n"
    ":Rtype: tuple[int, str, tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument has an incompatible type.\n"
    ":Raises ValueError: If starname is invalid, or an empty starname is\n"
    "    paired with SE_MOON or its remapped identifiers 9100 through 9199.\n"
    ":Raises OverflowError: If a numeric argument exceeds its C type range.\n"
    "\n"
    "A search without one-try can be long or reach the end of available\n"
    "ephemerides. Libswe can change tidal acceleration and other internal\n"
    "state and can report ephemeris fallback warnings.\n"
    "\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-005. Libswe 2.10.04 can broaden an explicit centrality filter.\n"
    "CAPI returns the actual event flags without a Python warning.\n"
    "\n"
    "SWE-020. In libswe 2.10.04 centrality alone can exhaust the ephemeris.\n"
    "For non-solar targets an annular-only selection can fail immediately,\n"
    "exhaust the ephemeris or silently select another type. One-try mode\n"
    "limits the search to one conjunction.\n"
);

static PyObject *
capi_swe_lun_occult_when_glob(PyObject *self, PyObject *args)
{
    double start, tret[10] = {0};
    int ipl, ifl, ifltype, backward;
    int32 code;
    char star[2 * SE_MAX_STNAME + 1] = {0};
    /* Libswe may include the full star name in its diagnostic. */
    char serr[AS_MAXCH + sizeof(star)] = {0};
    PyObject *input_obj, *times, *name, *message;
    const char *input;
    Py_ssize_t length;

    if (!PyArg_ParseTuple(args, "diUiii:swe_lun_occult_when_glob",
                          &start, &ipl, &input_obj, &ifl, &ifltype, &backward))
        return NULL;
    if (capi_check_ephemeris_jd(start) < 0)
        return NULL;
    input = PyUnicode_AsUTF8AndSize(input_obj, &length);
    if (input == NULL)
        return NULL;
    if (memchr(input, '\0', (size_t) length) != NULL) {
        PyErr_SetString(PyExc_ValueError, "starname must not contain NUL");
        return NULL;
    }
    if (length > 2 * SE_MAX_STNAME) {
        PyErr_SetString(PyExc_ValueError, "starname exceeds 2 * SE_MAX_STNAME UTF-8 bytes");
        return NULL;
    }
    if (capi_check_star_number(input, length) < 0)
        return NULL;
    if (capi_check_occultation_body(ipl, length) < 0)
        return NULL;
    memcpy(star, input, (size_t) length);
    code = swe_lun_occult_when_glob(start, (int32) ipl, star, (int32) ifl,
                                    (int32) ifltype, tret, (int32) backward, serr);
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
    name = PyUnicode_DecodeUTF8(star, (Py_ssize_t) strlen(star), "surrogateescape");
    if (name == NULL) {
        Py_DECREF(times);
        return NULL;
    }
    message = capi_decode_serr(serr);
    if (message == NULL) {
        Py_DECREF(times);
        Py_DECREF(name);
        return NULL;
    }
    return Py_BuildValue("iNNN", (int) code, name, times, message);
}
