/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(capi_swe_fixstar2_doc,
    "swe_fixstar2(star, tjd_et, iflag, /)\n"
    "\n"
    "Calculate a fixed star position using the indexed star catalogue.\n"
    "\n"
    ":Args: str star, float tjd_et, int iflag\n"
    "\n"
    ":Param str star: Search key encoded in UTF-8, without NUL and at most\n"
    "    twice ``SE_MAX_STNAME`` bytes. A traditional name must match fully,\n"
    "    ignoring case and spaces; append ``%`` for a prefix search. A\n"
    "    leading comma selects a case-sensitive nomenclature designation such\n"
    "    as ``,alTau``. A positive decimal number selects an entry in the\n"
    "    list sorted by nomenclature, not its line number in the catalogue.\n"
    "    Libswe contains some built-in stars and otherwise uses\n"
    "    ``sefstars.txt`` (or the older ``fixstars.cat``) on the initialized\n"
    "    ephemeris path. Libswe loads the catalogue into memory for indexed\n"
    "    searches; ``swe_close()`` releases it and a later call reloads it.\n"
    ":Param float tjd_et: Julian day in Terrestrial Time (TT), historically\n"
    "    Ephemeris Time (ET), not Universal Time.\n"
    ":Param int iflag: Required ``SEFLG_*`` bit mask selecting ephemeris,\n"
    "    center, coordinates, equinox, units and speed. Barycentric\n"
    "    fixed-star positions are not implemented. The mask is passed\n"
    "    unchanged.\n"
    ":Return: ``(return_code, star, xx, serr)``. A negative return code\n"
    "    indicates a fatal error; on success current libswe returns the input\n"
    "    *iflag*, which does not guarantee the flags actually used. ``star``\n"
    "    is the returned traditional name and designation separated by a\n"
    "    comma; ``serr`` is the warning or error message or an empty string.\n"
    "    Both strings use UTF-8 decoding with ``surrogateescape``. ``xx``\n"
    "    contains six floats: ecliptic longitude, latitude, distance and\n"
    "    their daily speeds, in degrees, degrees/day, AU and AU/day;\n"
    "    ``SEFLG_RADIANS`` selects radians and radians/day.\n"
    "    ``SEFLG_EQUATORIAL`` selects right ascension and declination;\n"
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
capi_swe_fixstar2(PyObject *self, PyObject *args)
{
    PyObject *input_object, *name, *message, *result;
    const char *input;
    Py_ssize_t length;
    char star[2 * SE_MAX_STNAME + 1] = {0}, serr[AS_MAXCH] = {0};
    double tjd_et, xx[6] = {0.0};
    int iflag;
    int32 ret;

    if (!PyArg_ParseTuple(args, "Udi:swe_fixstar2", &input_object, &tjd_et, &iflag))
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
    ret = swe_fixstar2(star, tjd_et, (int32) iflag, xx, serr);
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
