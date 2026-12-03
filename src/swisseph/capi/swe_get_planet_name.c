/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_get_planet_name_doc,
    "swe_get_planet_name(ipl, /)\n\n"
    "Look up the name of a planet, asteroid, or other object.\n\n"
    ":Args: int ipl\n\n"
    ":Param int ipl: Object identifier, passed positionally as a C int.\n"
    "    Use constants such as ``SE_SUN``, ``SE_MOON``, or ``SE_NEPTUNE``\n"
    "    for planets and other predefined objects. For a numbered asteroid,\n"
    "    add its catalog number to ``SE_AST_OFFSET``. Planetary moon\n"
    "    identifiers use ``SE_PLMOON_OFFSET``. Libswe also recognizes\n"
    "    predefined asteroid aliases and fictitious planet identifiers.\n"
    ":Return: The name or other text returned by libswe, decoded as UTF-8.\n"
    "    For some unknown identifiers libswe returns the decimal identifier;\n"
    "    for an asteroid or planetary moon whose file cannot be found it\n"
    "    can return a message containing ``not found``.\n"
    ":Rtype: str\n"
    ":Raises TypeError: If *ipl* is not an integer.\n"
    ":Raises OverflowError: If *ipl* does not fit in a C int.\n"
    ":Raises UnicodeDecodeError: If the returned name is not valid UTF-8.\n\n"
    "For an asteroid, libswe first looks for its name in the ephemeris\n"
    "file. When that name is provisional or missing, it may look in\n"
    "``seasnam.txt`` in the ephemeris path for a more recent name. Each\n"
    "entry contains the asteroid catalog number followed by its name;\n"
    "the number may be bracketed and the file need not be sorted. The\n"
    "file can be updated from the Minor Planet Center's named asteroid\n"
    "list. Results depend on the available files and libswe's current\n"
    "ephemeris path and cached state."
);

static PyObject *
capi_swe_get_planet_name(PyObject *self, PyObject *args)
{
    int ipl;
    char name[AS_MAXCH];

    if (!PyArg_ParseTuple(args, "i:swe_get_planet_name", &ipl))
        return NULL;
    return PyUnicode_FromString(swe_get_planet_name(ipl, name));
}
