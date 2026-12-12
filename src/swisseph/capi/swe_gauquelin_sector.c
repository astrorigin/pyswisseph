/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_gauquelin_sector_doc,
    "swe_gauquelin_sector(t_ut, ipl, starname, iflag, imeth, geopos, atpress,\n"
    "    attemp, /)\n"
    "\n"
    "Calculate the fractional Gauquelin sector of a planet or fixed star.\n"
    "\n"
    ":Args: float t_ut, int ipl, str or None starname, int iflag, int imeth,\n"
    "    seq geopos, float atpress, float attemp\n"
    "\n"
    ":Param float t_ut: Julian day in Universal Time (UT).\n"
    ":Param int ipl: Swiss Ephemeris body number, used when *starname* is\n"
    "    None or empty.\n"
    ":Param starname: A non-empty string selects a fixed star instead of\n"
    "    *ipl*. Use a traditional name or prefix, a designation preceded by\n"
    "    a comma, or a catalogue line number, as in ``swe_fixstar()``. The\n"
    "    UTF-8 input must contain no NUL and fit within twice\n"
    "    ``SE_MAX_STNAME`` bytes. None passes a null C pointer.\n"
    ":Type starname: str or None\n"
    ":Param int iflag: Calculation flags. For methods 0 and 1,\n"
    "    ``SEFLG_TOPOCTR`` uses the observer already configured through\n"
    "    ``swe_set_topo()``. The location in *geopos* still defines the\n"
    "    sector geometry. Methods 2 through 5 use the ephemeris bits and\n"
    "    may leave the observer set to *geopos* through the rise/set calls.\n"
    ":Param int imeth: Calculation method:\n"
    "\n"
    "    * 0: Use ecliptic longitude and latitude.\n"
    "    * 1: Use ecliptic longitude with ecliptic latitude set to zero.\n"
    "    * 2: Use rise and set of the disc center without refraction.\n"
    "    * 3: Use rise and set of the disc center with refraction.\n"
    "    * 4: Use rise and set of the disc edge without refraction.\n"
    "    * 5: Use rise and set of the disc edge with refraction.\n"
    "\n"
    ":Param geopos: Sequence of at least three numbers: geographic\n"
    "    longitude in degrees (east positive), geodetic latitude in degrees\n"
    "    (north positive), and altitude in meters above sea level, in that\n"
    "    order. Extra items are ignored. For methods 2 through 5, only the\n"
    "    general rise and set algorithm checks the altitude range of -500\n"
    "    through 25000 meters. The fast algorithm skips it (SWE-029).\n"
    ":Type geopos: sequence of float\n"
    ":Param float atpress: Atmospheric pressure in mbar (hPa). Zero lets\n"
    "    libswe estimate pressure from altitude when applying refraction.\n"
    ":Param float attemp: Atmospheric temperature in degrees Celsius, used\n"
    "    with pressure in the rise and set refraction calculation.\n"
    ":Return: ``(return_code, starname, dgsect, serr)``. The code is zero on\n"
    "    success or -1 on error, such as an invalid method or a missing rise\n"
    "    or set. The name reflects the post-call buffer, or None for a null\n"
    "    input. ``dgsect`` is the fractional sector, numbered clockwise from\n"
    "    1 inclusive to 37 exclusive for a valid calculation. The output\n"
    "    starts at 0.0, which is outside the valid range. ``serr`` is the\n"
    "    original libswe message or an empty string. Returned strings use\n"
    "    UTF-8 decoding with ``surrogateescape``.\n"
    ":Rtype: tuple[int, str | None, float, str]\n"
    ":Raises TypeError: If an argument has an incompatible type or *geopos*\n"
    "    contains fewer than three items.\n"
    ":Raises ValueError: If *starname* contains NUL or exceeds the byte\n"
    "    limit.\n"
    "    Also raised for unsafe three-point speed (SWE-010) and for\n"
    "    SE_ECL_NUT with methods 4 and 5 (SWE-019).\n"
    "\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-010. Methods 0 and 1 with SE_ECL_NUT and no star name can reach unsafe\n"
    "three-point speed calculation. CAPI rejects those combinations.\n"
    "SEFLG_SPEED overrides SEFLG_SPEED3, but with SEFLG_TOPOCTR it still\n"
    "selects three-point speed unless SEFLG_NOABERR is set.\n"
    "\n"
    "SWE-019. Methods 4 and 5 with SE_ECL_NUT and no star name reach an\n"
    "out-of-bounds diameter table read in rise and set. CAPI rejects them.\n"
);

static PyObject *
capi_swe_gauquelin_sector(PyObject *self, PyObject *args)
{
    double t_ut, atpress, attemp, dgsect = 0.0;
    double geopos[3];
    int ipl, iflag, imeth;
    PyObject *pyname, *pygeopos, *name, *message, *result;
    char star[2 * SE_MAX_STNAME + 1] = {0};
    char serr[AS_MAXCH] = {0};
    char *starname = NULL;
    int32 code;

    if (!PyArg_ParseTuple(args, "diOiiOdd:swe_gauquelin_sector", &t_ut,
                          &ipl, &pyname, &iflag, &imeth, &pygeopos,
                          &atpress, &attemp))
        return NULL;
    if (capi_check_ephemeris_jd(t_ut) < 0)
        return NULL;
    if (pyname != Py_None) {
        Py_ssize_t length;
        const char *input = PyUnicode_AsUTF8AndSize(pyname, &length);
        if (input == NULL)
            return NULL;
        if (memchr(input, '\0', (size_t) length) != NULL) {
            PyErr_SetString(PyExc_ValueError, "starname must not contain NUL");
            return NULL;
        }
        if (length > 2 * SE_MAX_STNAME) {
            PyErr_SetString(PyExc_ValueError,
                            "starname exceeds 2 * SE_MAX_STNAME UTF-8 bytes");
            return NULL;
        }
        if (capi_check_star_number(input, length) < 0)
            return NULL;
        memcpy(star, input, (size_t) length);
        starname = star;
    }
    if (capi_sequence_to_doubles(pygeopos, 3, geopos,
                                 "swe_gauquelin_sector", "geopos") < 0)
        return NULL;

    /* SWE-010: Methods 0 and 1 pass the body and raw flags to swe_calc
     * when no star was supplied. The rise/set methods mask speed flags. */
    if (ipl == SE_ECL_NUT && (imeth == 0 || imeth == 1) &&
        (starname == NULL || *starname == '\0') &&
        capi_check_ecl_nut_speed(iflag, 0) < 0)
        return NULL;
    /* SWE-019: methods 4 and 5 call swe_rise_trans without the disc-center
     * bit. Methods 2 and 3 use it, and 0 and 1 only call swe_calc. */
    if ((imeth == 4 || imeth == 5) &&
        capi_check_rise_body(ipl, SE_CALC_RISE, starname) < 0)
        return NULL;
    code = swe_gauquelin_sector(t_ut, (int32) ipl, starname, (int32) iflag,
                               (int32) imeth, geopos, atpress, attemp,
                               &dgsect, serr);
    if (starname == NULL) {
        name = Py_None;
        Py_INCREF(name);
    } else {
        name = PyUnicode_DecodeUTF8(star, (Py_ssize_t) strlen(star),
                                    "surrogateescape");
        if (name == NULL)
            return NULL;
    }
    message = capi_decode_serr(serr);
    if (message == NULL) {
        Py_DECREF(name);
        return NULL;
    }
    result = Py_BuildValue("iOdO", (int) code, name, dgsect, message);
    Py_DECREF(name);
    Py_DECREF(message);
    return result;
}
