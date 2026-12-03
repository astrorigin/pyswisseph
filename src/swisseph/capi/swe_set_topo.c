/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_set_topo_doc,
    "swe_set_topo(geolon, geolat, geoalt, /)\n\n"
    "Set the observer location for topocentric calculations.\n\n"
    ":Args: float geolon, float geolat, float geoalt\n\n"
    ":Param float geolon: Geographic longitude in degrees, east positive.\n"
    ":Param float geolat: Geodetic latitude in degrees, north positive,\n"
    "    normally in the range -90 to +90.\n"
    ":Param float geoalt: Observer altitude in meters above sea level.\n"
    ":Return: None. The location is used by subsequent calculations with\n"
    "    ``SEFLG_TOPOCTR``. In this version of libswe, ``swe_close()`` clears\n"
    "    the location. Functions that set their own observer can replace it.\n"
    ":Rtype: None\n\n"
    "The scope of the observer location depends on how libswe was built.\n"
    "When libswe uses thread-local state, call ``swe_set_topo()`` in each\n"
    "thread before making topocentric calculations in that thread."
);

static PyObject *
capi_swe_set_topo(PyObject *self, PyObject *args)
{
    double longitude, latitude, altitude;

    if (!PyArg_ParseTuple(args, "ddd:swe_set_topo",
                          &longitude, &latitude, &altitude))
        return NULL;
    swe_set_topo(longitude, latitude, altitude);
    Py_RETURN_NONE;
}
