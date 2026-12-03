/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_set_ephe_path_doc,
    "swe_set_ephe_path(path, /)\n"
    "\n"
    "Initialize Swiss Ephemeris and set its ephemeris search path.\n"
    "\n"
    ":Args: str or bytes or None path\n"
    "\n"
    ":Param path: Directory or platform-separated directory list: colon on\n"
    "    Unix, semicolon on Windows. Strings use Python's filesystem\n"
    "    encoding; bytes are passed directly. None passes a null pointer. NUL\n"
    "    is not allowed. In current libswe a nonempty ``SE_EPHE_PATH``\n"
    "    environment variable of at most 242 bytes takes priority. Otherwise\n"
    "    None, an empty path or a path longer than 242 bytes selects the\n"
    "    built-in path.\n"
    ":Type path: str or bytes or None\n"
    ":Return: None. Libswe closes open ephemeris files, clears calculated\n"
    "    position caches and initializes the selected path. It preserves\n"
    "    the observer position, but can update tidal acceleration.\n"
    ":Rtype: None\n"
    ":Raises TypeError: If path has an incompatible type.\n"
    ":Raises ValueError: If path contains NUL.\n"
    ":Raises UnicodeError: If a string cannot be encoded for the filesystem."
);

static PyObject *
capi_swe_set_ephe_path(PyObject *self, PyObject *args)
{
    PyObject *path, *encoded = NULL;
    char *data;
    Py_ssize_t length;

    if (!PyArg_ParseTuple(args, "O:swe_set_ephe_path", &path))
        return NULL;
    if (path == Py_None) {
        swe_set_ephe_path(NULL);
        Py_RETURN_NONE;
    }
    if (PyUnicode_Check(path)) {
        encoded = PyUnicode_EncodeFSDefault(path);
        if (encoded == NULL)
            return NULL;
    } else if (PyBytes_Check(path)) {
        encoded = path;
        Py_INCREF(encoded);
    } else {
        PyErr_SetString(PyExc_TypeError, "path must be str, bytes, or None");
        return NULL;
    }
    if (PyBytes_AsStringAndSize(encoded, &data, &length) < 0) {
        Py_DECREF(encoded);
        return NULL;
    }
    if (memchr(data, '\0', (size_t) length) != NULL) {
        Py_DECREF(encoded);
        PyErr_SetString(PyExc_ValueError, "path must not contain NUL");
        return NULL;
    }
    swe_set_ephe_path(data);
    Py_DECREF(encoded);
    Py_RETURN_NONE;
}
