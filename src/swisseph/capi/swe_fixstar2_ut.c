/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(capi_swe_fixstar2_ut_doc,
    "swe_fixstar2_ut(star, tjd_ut, iflag, /)\n"
    "\n"
    "Calculate a fixed star position from Universal Time.\n"
    "\n"
    ":Args: str star, float tjd_ut, int iflag\n"
    "\n"
    ":Param str star: UTF-8 search key without NUL, at most twice\n"
    "    ``SE_MAX_STNAME`` bytes. A traditional name matches fully, ignoring\n"
    "    spaces and case; append ``%`` for a prefix. A leading comma selects\n"
    "    a case-sensitive designation such as ``,alTau``; a positive decimal\n"
    "    number selects an entry in the list sorted by designation. Libswe\n"
    "    has built-in records for some stars and otherwise uses the indexed\n"
    "    catalogue on the initialized ephemeris path. ``swe_close()`` frees\n"
    "    the catalogue, which is reloaded on a subsequent lookup.\n"
    ":Param float tjd_ut: Julian day in Universal Time (UT). Libswe applies\n"
    "    Delta T to obtain Terrestrial Time for the position calculation.\n"
    ":Param int iflag: Required ``SEFLG_*`` bit mask selecting ephemeris,\n"
    "    reference center, coordinates, equinox, units and speed. Libswe may\n"
    "    adjust the mask and select the default ephemeris. Barycentric fixed\n"
    "    star positions are not implemented.\n"
    ":Return: ``(return_code, star, xx, serr)``. A negative code indicates\n"
    "    fatal error. On success the code is the value returned by libswe;\n"
    "    it may reflect adjusted flags and does not necessarily identify the\n"
    "    ephemeris actually used. ``star`` is the returned traditional name\n"
    "    and designation separated by a comma. ``serr`` is the warning or\n"
    "    error text, or an empty string. Strings use UTF-8 decoding with\n"
    "    ``surrogateescape``. ``xx`` contains six floats: ecliptic longitude,\n"
    "    latitude, distance and their daily speeds, in degrees, degrees/day,\n"
    "    AU and AU/day. ``SEFLG_RADIANS`` selects radians and radians/day;\n"
    "    ``SEFLG_EQUATORIAL`` selects right ascension and declination, and\n"
    "    ``SEFLG_XYZ`` selects x, y, z and their rates in AU and AU/day.\n"
    "    Libswe zeros the six values on fatal error.\n"
    "    A star-not-found diagnostic can also indicate that libswe could\n"
    "    not load the catalogue (SWE-021).\n"
    ":Rtype: tuple[int, str, tuple[float, float, float, float, float, float],\n"
    "    str]\n"
    ":Raises TypeError: If argument types are incompatible.\n"
    ":Raises ValueError: If *star* contains NUL or exceeds the UTF-8 byte\n"
    "    limit.\n"
    ":Raises OverflowError: If a numeric conversion overflows.\n\n"
    "Non-finite dates or dates outside the safe ephemeris calendar range\n"
    "raise ValueError before reaching libswe.\n"
);

static PyObject *
capi_swe_fixstar2_ut(PyObject *self, PyObject *args)
{
    PyObject *input_object, *name, *message, *result;
    const char *input;
    Py_ssize_t length;
    char star[2 * SE_MAX_STNAME + 1] = {0}, serr[AS_MAXCH] = {0};
    double tjd_ut, xx[6] = {0.0};
    int iflag;
    int32 ret;

    if (!PyArg_ParseTuple(args, "Udi:swe_fixstar2_ut", &input_object, &tjd_ut, &iflag))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_ut) < 0)
        return NULL;
    input = PyUnicode_AsUTF8AndSize(input_object, &length);
    if (input == NULL)
        return NULL;
    if (memchr(input, '\0', (size_t) length) != NULL) {
        PyErr_SetString(PyExc_ValueError, "star must not contain NUL");
        return NULL;
    }
    if (length > 2 * SE_MAX_STNAME) {
        PyErr_SetString(PyExc_ValueError, "star exceeds 2 * SE_MAX_STNAME UTF-8 bytes");
        return NULL;
    }
    if (capi_check_star_number(input, length) < 0)
        return NULL;
    memcpy(star, input, (size_t) length);
    ret = swe_fixstar2_ut(star, tjd_ut, (int32) iflag, xx, serr);
    name = PyUnicode_DecodeUTF8(star, (Py_ssize_t) strlen(star), "surrogateescape");
    if (name == NULL)
        return NULL;
    message = capi_decode_serr(serr);
    if (message == NULL) {
        Py_DECREF(name);
        return NULL;
    }
    result = Py_BuildValue("iO(dddddd)O", (int) ret, name,
                           xx[0], xx[1], xx[2], xx[3], xx[4], xx[5], message);
    Py_DECREF(name);
    Py_DECREF(message);
    return result;
}
