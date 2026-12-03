/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_get_library_path_doc,
    "swe_get_library_path()\n\n"
    "Get the path of the Swiss Ephemeris library or executable in use.\n\n"
    ":Args: None\n\n"
    ":Return: The path returned by libswe as a string, decoded using\n"
    "    Python's filesystem encoding. It can be empty if libswe cannot\n"
    "    provide a path, and can be truncated to fit its buffer.\n"
    ":Rtype: str\n\n"
    "On supported Unix systems libswe resolves symbolic links where\n"
    "possible. If resolution fails, it returns the original path. On\n"
    "Windows the executable path can be returned instead of the DLL path.\n"
    "The current libswe implementation returns an empty string on macOS."
);

static PyObject *
capi_swe_get_library_path(PyObject *self, PyObject *args)
{
    char path[AS_MAXCH];

    return PyUnicode_DecodeFSDefault(swe_get_library_path(path));
}
