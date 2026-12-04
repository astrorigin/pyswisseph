/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_fixstar_doc,
    "swe_fixstar(star, tjd_et, iflag, /)\n"
    "\n"
    "Calculate a fixed star position for a Julian day in Terrestrial Time.\n"
    "\n"
    ":Args: str star, float tjd_et, int iflag\n"
    "\n"
    ":Param str star: Search key encoded as UTF-8, without embedded NUL and\n"
    "    at most twice ``SE_MAX_STNAME`` bytes. A traditional name is matched\n"
    "    by prefix, ignoring spaces and case; a leading comma selects a\n"
    "    case-sensitive nomenclature designation (for example ``,alTau``).\n"
    "    A positive decimal number selects a non-comment catalogue line.\n"
    "    The current libswe implementation also contains built-in records for\n"
    "    some stars. Otherwise it searches ``sefstars.txt`` in the ephemeris\n"
    "    path, falling back to the older ``fixstars.cat``.\n"
    ":Param float tjd_et: Julian day in Terrestrial Time (TT), historically\n"
    "    called Ephemeris Time (ET).\n"
    ":Param int iflag: Required bit mask of ``SEFLG_*`` options selecting\n"
    "    ephemeris, reference center, coordinates, equinox and units. It is\n"
    "    passed to libswe unchanged; barycentric positions are not\n"
    "    implemented.\n"
    ":Return: ``(return_code, star, xx, serr)``. ``return_code`` is the\n"
    "    signed integer returned by libswe; a negative value indicates a\n"
    "    fatal error. The current implementation returns the input *iflag*\n"
    "    on success, which does not guarantee the flags actually used.\n"
    "    ``star`` is the buffer returned by libswe, normally the complete\n"
    "    traditional name and designation separated by a comma. ``serr``\n"
    "    is the error or warning text, or an empty string. Name and message\n"
    "    bytes are decoded as UTF-8 with ``surrogateescape``.\n"
    "\n"
    "    ``xx`` contains six floats: ecliptic longitude, latitude, distance,\n"
    "    and their daily speeds. Angles and angular speeds are in degrees\n"
    "    and degrees per day unless ``SEFLG_RADIANS`` is set; distance and\n"
    "    radial speed are in astronomical units and AU per day. With\n"
    "    ``SEFLG_EQUATORIAL`` the angles are right ascension and declination;\n"
    "    with ``SEFLG_XYZ`` the six values are x, y, z and their daily speeds\n"
    "    in AU and AU per day. Libswe provides distances and daily motions\n"
    "    for fixed stars; these motions include proper motion and coordinate\n"
    "    effects. On a fatal error the current implementation zeroes ``xx``.\n"
    ":Rtype: tuple[int, str, tuple[float, float, float, float, float, float],\n"
    "    str]\n"
    ":Raises TypeError: If the arguments have incompatible types.\n"
    ":Raises ValueError: If *star* contains NUL or its UTF-8 encoding is too\n"
    "    long.\n"
    ":Raises OverflowError: If an integer or floating-point conversion\n"
    "    overflows.\n\n"
    "Non-finite dates or dates outside the safe ephemeris calendar range\n"
    "raise ValueError before reaching libswe.\n"
);

static PyObject *
capi_swe_fixstar(PyObject *self, PyObject *args)
{
    const char *input;
    PyObject *input_object;
    Py_ssize_t length;
    char star[2 * SE_MAX_STNAME + 1] = {0};
    char serr[AS_MAXCH] = {0};
    double tjd_et;
    double xx[6] = {0.0};
    int iflag;
    int32 ret;
    PyObject *name, *message, *result;

    if (!PyArg_ParseTuple(args, "Udi:swe_fixstar", &input_object,
                          &tjd_et, &iflag))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_et) < 0)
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
    ret = swe_fixstar(star, tjd_et, (int32) iflag, xx, serr);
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
