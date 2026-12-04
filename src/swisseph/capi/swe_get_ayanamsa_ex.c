/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_get_ayanamsa_ex_doc,
    "swe_get_ayanamsa_ex(tjd_et, iflag, /)\n\n"
    "Calculate the ayanamsha with an explicit ephemeris flag.\n\n"
    ":Args: float tjd_et, int iflag\n\n"
    ":Param float tjd_et: Julian day in Terrestrial Time (TT), historically\n"
    "    called Ephemeris Time (ET), not Universal Time.\n"
    ":Param int iflag: Signed 32-bit mask passed directly to libswe. Select\n"
    "    an ephemeris with ``SEFLG_SWIEPH``, ``SEFLG_JPLEPH`` or\n"
    "    ``SEFLG_MOSEPH``. Include ``SEFLG_NONUT`` to omit nutation; without\n"
    "    it nutation in longitude is added. For true star-based modes,\n"
    "    ``SEFLG_TRUEPOS``, ``SEFLG_NOABERR`` and ``SEFLG_NOGDEFL`` can\n"
    "    affect the reference star calculation.\n"
    ":Return: ``(return_code, ayanamsa, serr)``. The signed return code is\n"
    "    supplied by libswe; a negative value indicates an error and a\n"
    "    non-negative value contains flags returned by libswe. ``ayanamsa``\n"
    "    is the output angle in degrees. ``serr`` is the exact error or\n"
    "    warning text, or an empty string. All outputs are retained even on\n"
    "    error; the returned angle then need not be a valid ayanamsha.\n"
    ":Rtype: tuple[int, float, str]\n"
    ":Raises TypeError: If the arguments cannot be converted to a C double\n"
    "    and signed integer respectively.\n"
    ":Raises OverflowError: If a numeric argument exceeds the C type range.\n\n"
    "The result depends on the sidereal mode configured in libswe, defaulting\n"
    "to Fagan/Bradley. This TT calculation does not itself require Delta T.\n"
    "For modes defined by fixed stars, the solar ephemeris can affect the\n"
    "reference-star position. Configure the relevant ephemeris path or JPL\n"
    "file before calculations requiring external files. For sidereal planet\n"
    "positions, libswe recommends using ``swe_calc`` or ``swe_calc_ut`` with\n"
    "the sidereal flag directly."
);

static PyObject *
capi_swe_get_ayanamsa_ex(PyObject *self, PyObject *args)
{
    double tjd_et, ayanamsa = 0.0;
    int iflag;
    int32 code;
    char serr[AS_MAXCH] = {0};

    if (!PyArg_ParseTuple(args, "di:swe_get_ayanamsa_ex", &tjd_et, &iflag))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_et) < 0)
        return NULL;
    code = swe_get_ayanamsa_ex(tjd_et, (int32) iflag, &ayanamsa, serr);
    return Py_BuildValue("idN", (int) code, ayanamsa, capi_decode_serr(serr));
}
