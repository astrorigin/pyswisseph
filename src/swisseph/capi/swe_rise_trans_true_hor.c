/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_rise_trans_true_hor_doc,
    "swe_rise_trans_true_hor(tjd_ut, ipl, starname, epheflag, rsmi, geopos,\n"
    "    atpress, attemp, horhgt, /)\n"
    "\n"
    "Find a rise, set or meridian transit after a given time.\n"
    "\n"
    ":Args: float tjd_ut, int ipl, str or None starname, int epheflag, int\n"
    "    rsmi, sequence geopos, float atpress, float attemp, float horhgt\n"
    "\n"
    ":Param float tjd_ut: Starting Julian day in Universal Time (UT).\n"
    ":Param int ipl: Swiss Ephemeris identifier of a planet, Moon or\n"
    "    asteroid; a nonempty starname selects a fixed star instead.\n"
    ":Param starname: Fixed-star search name, empty string for a numbered\n"
    "    body, or None for a null pointer. Names follow swe_fixstar\n"
    "    conventions; UTF-8 input cannot contain NUL or exceed twice\n"
    "    SE_MAX_STNAME bytes. Libswe can rewrite the name.\n"
    ":Type starname: str or None\n"
    ":Param int epheflag: Ephemeris and calculation flags passed to libswe.\n"
    "    Libswe uses only the ephemeris bits, plus SEFLG_TRUEPOS and\n"
    "    SEFLG_NONUT for a rise or set; swe_rise_trans() can ignore these two\n"
    "    (SWE-026).\n"
    ":Param int rsmi: Event and option bits. ``SE_CALC_RISE`` and\n"
    "    ``SE_CALC_SET`` select rise and set; ``SE_CALC_MTRANSIT`` and\n"
    "    ``SE_CALC_ITRANSIT`` select upper and lower meridian transit. Zero\n"
    "    defaults to rise. For rise or set, ``SE_BIT_DISC_CENTER`` or\n"
    "    ``SE_BIT_DISC_BOTTOM`` selects the disc point; the default is upper\n"
    "    limb. ``SE_BIT_NO_REFRACTION`` disables refraction;\n"
    "    ``SE_BIT_FIXED_DISC_SIZE`` fixes disc size.\n"
    "    ``SE_BIT_CIVIL_TWILIGHT``, ``SE_BIT_NAUTIC_TWILIGHT`` and\n"
    "    ``SE_BIT_ASTRO_TWILIGHT`` select solar twilight.\n"
    "    ``SE_BIT_GEOCTR_NO_ECL_LAT`` uses geocentric position with ecliptic\n"
    "    latitude zero; ``SE_BIT_HINDU_RISING`` combines that option with\n"
    "    disc center and no refraction.\n"
    ":Param geopos: At least three numbers: geographic longitude in degrees\n"
    "    east positive, latitude in degrees north positive, altitude in\n"
    "    meters above sea level. Extra items are ignored. Libswe checks\n"
    "    altitude from -500 to 25000 m.\n"
    ":Type geopos: sequence of float\n"
    ":Param float atpress: Atmospheric pressure in mbar/hPa. Zero requests an\n"
    "    estimate from observer altitude and temperature.\n"
    ":Param float attemp: Atmospheric temperature in degrees Celsius.\n"
    ":Param float horhgt: Local horizon height in degrees at the rise or\n"
    "    set point. -100 requests horizon dip computed using the supplied\n"
    "    pressure directly. Solar twilight bits override this height.\n"
    ":Return: ``(code, starname_out, tret, serr)``. Code is 0 for a found\n"
    "    event, -2 if no rise or set is found within about one day after\n"
    "    tjd_ut (circumpolar body, body below the horizon all day, unreached\n"
    "    twilight depth or horizon height: SWE-025), or -1 for an error.\n"
    "    Tret is one Julian day UT, initialized to zero before the call;\n"
    "    post-call name and message are preserved on error.\n"
    "    Meridian transit is not generally the same as culmination.\n"
    ":Rtype: tuple[int, str or None, float, str]\n"
    ":Raises TypeError: If an argument has an incompatible type or geopos\n"
    "    has fewer than three numeric items.\n"
    ":Raises ValueError: If starname contains NUL or exceeds its byte limit.\n"
    "    Also raised for SE_ECL_NUT as a rise or set body without\n"
    "    SE_BIT_DISC_CENTER (SWE-019).\n"
    ":Raises OverflowError: If an integer exceeds its C type range.\n"
    "\n"
    "Except with SE_BIT_GEOCTR_NO_ECL_LAT, libswe sets its topocentric\n"
    "observer to geopos and leaves it changed (SWE-009).\n"
    "\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-019. Rise or set of SE_ECL_NUT without SE_BIT_DISC_CENTER reads the\n"
    "planetary diameter table before its start. CAPI rejects it. Transits,\n"
    "star names and SE_BIT_DISC_CENTER keep libswe behavior.\n"
    "SWE-008. Automatic horizon dip (-100) can be undefined below sea level\n"
    "even within the accepted altitude range. Supply an explicit horizon\n"
    "altitude to avoid this formula.\n"
    "\n"
    "SWE-022. With ipl ``SE_SUN``, twilight bits also apply to a star: libswe\n"
    "computes the star for the solar twilight horizon. For a nonempty star\n"
    "name, Python and legacy pass ipl -1 to avoid this. CAPI keeps the\n"
    "supplied ipl.\n"
    "\n"
    "SWE-023. With SE_CALC_MTRANSIT or SE_CALC_ITRANSIT, the rise and set\n"
    "options have no effect, except that SE_BIT_GEOCTR_NO_ECL_LAT makes libswe\n"
    "skip setting the observer to geopos. The transit then uses the meridian\n"
    "of geopos but the topocentric position for the observer set by an\n"
    "earlier call, a mixture of two sites, or fails if no observer is set.\n"
    "\n"
    "SWE-024. With several event bits, the event computed depends on the\n"
    "search method libswe selects (function, body, latitude). CAPI keeps the\n"
    "native behavior in both cases; the Python API rejects these masks.\n"
);

static PyObject *
capi_swe_rise_trans_true_hor(PyObject *self, PyObject *args)
{
    double t_ut, atpress, attemp, horhgt, tret = 0.0;
    double geopos[3];
    int ipl, iflag, rsmi;
    PyObject *pyname, *pygeopos, *name, *message, *result;
    char star[2 * SE_MAX_STNAME + 1] = {0};
    char serr[AS_MAXCH] = {0};
    char *starname = NULL;
    int32 code;

    if (!PyArg_ParseTuple(args, "diOiiOddd:swe_rise_trans_true_hor", &t_ut,
                          &ipl, &pyname, &iflag, &rsmi, &pygeopos,
                          &atpress, &attemp, &horhgt))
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
                                 "swe_rise_trans_true_hor", "geopos") < 0)
        return NULL;

    /* SWE-019: pla_diam[ipl] is read unless the disc center is used. */
    if (capi_check_rise_body(ipl, rsmi, starname) < 0)
        return NULL;
    code = swe_rise_trans_true_hor(t_ut, (int32) ipl, starname, (int32) iflag,
                               (int32) rsmi, geopos, atpress, attemp, horhgt,
                               &tret, serr);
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
    result = Py_BuildValue("iOdO", (int) code, name, tret, message);
    Py_DECREF(name);
    Py_DECREF(message);
    return result;
}
