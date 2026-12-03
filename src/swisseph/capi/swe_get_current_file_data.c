/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_get_current_file_data_doc,
    "swe_get_current_file_data(ifno, /)\n\n"
    "Get metadata for a file used by a previous Swiss Ephemeris call.\n\n"
    ":Args: int ifno\n\n"
    ":Param int ifno: Positional file slot number in libswe.\n\n"
    "    * 0: Planetary ephemeris file (``sepl_*.se1``), used for the Sun\n"
    "      through Pluto, or a JPL ephemeris file.\n"
    "    * 1: Lunar ephemeris file (``semo_*.se1``).\n"
    "    * 2: Main asteroid ephemeris file (``seas_*.se1``), if such an\n"
    "      object was computed.\n"
    "    * 3: Ephemeris file for another asteroid or a planetary moon, if\n"
    "      such an object was computed.\n"
    "    * 4: Fixed-star catalog.\n\n"
    ":Return: Tuple (path, tfstart, tfend, denum).\n\n"
    "    * path: File path reported by libswe, decoded using Python's\n"
    "      filesystem encoding, or None if libswe returned NULL.\n"
    "    * tfstart, tfend: Start and end of the file's coverage in Julian\n"
    "      days (ephemeris time), as floats.\n"
    "    * denum: Number of the JPL ephemeris from which the Swiss\n"
    "      Ephemeris file was derived, as an integer.\n\n"
    "    Libswe documents zero dates and ephemeris number for JPL files\n"
    "    and fixed-star catalogs. An empty slot or an index outside\n"
    "    0 through 4 gives (None, 0.0, 0.0, 0).\n"
    ":Rtype: tuple[str or None, float, float, int]\n"
    ":Raises TypeError: If ifno does not provide an integer index.\n"
    ":Raises OverflowError: If ifno does not fit in a C int.\n\n"
    "The function reads the current file slots used by calls such as\n"
    "swe_calc() and swe_fixstar(). Calling swe_close() clears them."
);

static PyObject *
capi_swe_get_current_file_data(PyObject *self, PyObject *args)
{
    int ifno;
    double tfstart = 0.0;
    double tfend = 0.0;
    int denum = 0;

    if (!PyArg_ParseTuple(args, "i:swe_get_current_file_data", &ifno))
        return NULL;

    const char *path = swe_get_current_file_data(ifno, &tfstart, &tfend, &denum);
    if (path == NULL)
        return Py_BuildValue("(Oddi)", Py_None, tfstart, tfend, denum);

    PyObject *path_object = PyUnicode_DecodeFSDefault(path);
    if (path_object == NULL)
        return NULL;
    return Py_BuildValue("(Nddi)", path_object, tfstart, tfend, denum);
}
