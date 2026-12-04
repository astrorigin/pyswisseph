/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_get_ayanamsa_ex_ut_doc,
    "swe_get_ayanamsa_ex_ut(tjd_ut, iflag, /)\n"
    "\n"
    "Calculate the ayanamsha from Universal Time with ephemeris flags.\n"
    "\n"
    ":Args: float tjd_ut, int iflag\n"
    "\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT). Libswe\n"
    "    calculates Delta T and adds it to obtain Terrestrial Time (TT). Its\n"
    "    Delta T models assume finite input.\n"
    ":Param int iflag: Signed 32-bit mask passed directly to libswe. Select\n"
    "    an ephemeris with ``SEFLG_SWIEPH``, ``SEFLG_JPLEPH`` or\n"
    "    ``SEFLG_MOSEPH``. If none is selected, libswe chooses SWIEPH. Set\n"
    "    ``SEFLG_NONUT`` to omit nutation; otherwise nutation in longitude\n"
    "    is added. For true star-based modes, ``SEFLG_TRUEPOS``,\n"
    "    ``SEFLG_NOABERR`` and ``SEFLG_NOGDEFL`` affect the reference star.\n"
    ":Return: ``(return_code, ayanamsa, serr)``. The signed code is returned\n"
    "    by libswe; a negative value indicates an error and a non-negative\n"
    "    value contains flags returned by libswe. ``ayanamsa`` is the output\n"
    "    angle in degrees. ``serr`` is the exact error or warning text, or an\n"
    "    empty string. All outputs are preserved on error; the returned angle\n"
    "    then need not be valid.\n"
    ":Rtype: tuple[int, float, str]\n"
    ":Raises TypeError: If the arguments cannot be converted to a C double\n"
    "    and signed integer respectively.\n"
    ":Raises OverflowError: If a numeric argument exceeds the C type range.\n"
    "\n"
    "Libswe uses the configured sidereal mode, or Fagan/Bradley by default.\n"
    "It computes Delta T using the chosen ephemeris and can recalculate it\n"
    "when the returned ephemeris differs. Configure the ephemeris path or\n"
    "JPL file before calculations requiring external files. For sidereal\n"
    "planetary positions, libswe recommends swe_calc_ut with SEFLG_SIDEREAL."
);

static PyObject *
capi_swe_get_ayanamsa_ex_ut(PyObject *self, PyObject *args)
{
    double tjd_ut, ayanamsa = 0.0;
    int iflag;
    int32 code;
    char serr[AS_MAXCH] = {0};

    if (!PyArg_ParseTuple(args, "di:swe_get_ayanamsa_ex_ut", &tjd_ut, &iflag))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_ut) < 0)
        return NULL;
    code = swe_get_ayanamsa_ex_ut(tjd_ut, (int32) iflag, &ayanamsa, serr);
    return Py_BuildValue("idN", (int) code, ayanamsa, capi_decode_serr(serr));
}
