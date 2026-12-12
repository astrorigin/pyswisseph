/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(capi_swe_fixstar2_mag_doc,
    "swe_fixstar2_mag(star, /)\n"
    "\n"
    "Look up a fixed star's catalogue magnitude.\n"
    "\n"
    ":Args: str star\n"
    "\n"
    ":Param str star: UTF-8 search key without embedded NUL, at most twice\n"
    "    ``SE_MAX_STNAME`` bytes. A traditional name must match completely,\n"
    "    ignoring case and spaces; append ``%`` for a prefix search. A\n"
    "    leading comma selects a case-sensitive designation such as\n"
    "    ``,alTau``; a positive decimal number selects an entry in the list\n"
    "    sorted by designation, not a catalogue line. The indexed catalogue\n"
    "    is loaded from the initialized ephemeris path and retained until\n"
    "    ``swe_close()``.\n"
    ":Return: ``(return_code, star, magnitude, serr)``. The code is zero on\n"
    "    success and negative on error. ``star`` is the returned traditional\n"
    "    name and designation separated by a comma. ``magnitude`` is the\n"
    "    catalogue magnitude as a float; on error libswe sets it to zero,\n"
    "    which does not indicate a successful lookup. ``serr`` is the exact\n"
    "    warning or error text, or an empty string. The returned strings use\n"
    "    UTF-8 decoding with ``surrogateescape``. Catalogue magnitudes are\n"
    "    strictly valid for the year 2000: variability and changes in\n"
    "    distance are not accounted for. Unlike the position function's\n"
    "    built-in star records, this function searches the indexed catalogue.\n"
    "    A star-not-found diagnostic can also indicate that libswe could\n"
    "    not load the catalogue (SWE-021).\n"
    ":Rtype: tuple[int, str, float, str]\n"
    ":Raises TypeError: If *star* is not a string or a keyword is supplied.\n"
    ":Raises ValueError: If *star* contains NUL or exceeds the UTF-8 byte\n"
    "    limit."
);

static PyObject *
capi_swe_fixstar2_mag(PyObject *self, PyObject *args)
{
    PyObject *input_object, *name, *message, *result;
    const char *input;
    Py_ssize_t length;
    char star[2 * SE_MAX_STNAME + 1] = {0}, serr[AS_MAXCH] = {0};
    double magnitude = 0.0;
    int32 ret;

    if (!PyArg_ParseTuple(args, "U:swe_fixstar2_mag", &input_object))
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
    ret = swe_fixstar2_mag(star, &magnitude, serr);
    name = PyUnicode_DecodeUTF8(star, (Py_ssize_t) strlen(star), "surrogateescape");
    if (name == NULL)
        return NULL;
    message = capi_decode_serr(serr);
    if (message == NULL) {
        Py_DECREF(name);
        return NULL;
    }
    result = Py_BuildValue("iOdO", (int) ret, name, magnitude, message);
    Py_DECREF(name);
    Py_DECREF(message);
    return result;
}
