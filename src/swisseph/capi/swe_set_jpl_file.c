/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_set_jpl_file_doc,
    "swe_set_jpl_file(fname, /)\n\n"
    "Set the name of the JPL ephemeris file.\n\n"
    ":Args: str or bytes fname\n\n"
    ":Param fname: File name or path, encoded with Python's filesystem\n"
    "    encoding for str; bytes are passed directly. NUL is not allowed.\n"
    "    Libswe first truncates to 255 bytes and then keeps only the part\n"
    "    following the last native directory separator. It searches the\n"
    "    existing ephemeris path; it does not set the directory from fname.\n"
    "    The initialized default is ``SE_FNAME_DFT``, currently de441.eph.\n"
    ":Type fname: str or bytes\n"
    ":Return: None. Libswe closes open files, clears calculated position\n"
    "    caches and attempts to open the file immediately, preserving the\n"
    "    observer position. This function returns no status: errors or\n"
    "    fallback can appear in subsequent ``SEFLG_JPLEPH`` calculations.\n"
    ":Rtype: None\n"
    ":Raises TypeError: If fname is not str or bytes.\n"
    ":Raises ValueError: If fname contains NUL.\n"
    ":Raises UnicodeError: If fname cannot be encoded for the filesystem."
);

static PyObject *
capi_swe_set_jpl_file(PyObject *self, PyObject *args)
{
    PyObject *path, *encoded = NULL;
    char *data;
    Py_ssize_t length;

    if (!PyArg_ParseTuple(args, "O:swe_set_jpl_file", &path))
        return NULL;
    if (PyUnicode_Check(path)) {
        encoded = PyUnicode_EncodeFSDefault(path);
        if (encoded == NULL)
            return NULL;
    } else if (PyBytes_Check(path)) {
        encoded = path;
        Py_INCREF(encoded);
    } else {
        PyErr_SetString(PyExc_TypeError, "name must be str or bytes");
        return NULL;
    }
    if (PyBytes_AsStringAndSize(encoded, &data, &length) < 0) {
        Py_DECREF(encoded);
        return NULL;
    }
    if (memchr(data, '\0', (size_t) length) != NULL) {
        Py_DECREF(encoded);
        PyErr_SetString(PyExc_ValueError, "name must not contain NUL");
        return NULL;
    }
    swe_set_jpl_file(data);
    Py_DECREF(encoded);
    Py_RETURN_NONE;
}
