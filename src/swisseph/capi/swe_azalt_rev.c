/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_azalt_rev_doc,
    "swe_azalt_rev(tjd_ut, calc_flag, geopos, xin, /)\n"
    "\n"
    "Compute ecliptic or equatorial coordinates from azimuth and true\n"
    "altitude.\n"
    "\n"
    ":Args: float tjd_ut, int calc_flag, seq geopos, seq xin\n"
    "\n"
    ":Param float tjd_ut: Julian day in Universal Time. The date and time are\n"
    "    used to determine the local sidereal time at the observer's\n"
    "    longitude and, for an ecliptic result, the true obliquity of the\n"
    "    ecliptic.\n"
    ":Param int calc_flag: Output coordinate system. Expected values are:\n"
    "\n"
    "    * :data:`swisseph.capi.SE_HOR2ECL` for ecliptic coordinates;\n"
    "    * :data:`swisseph.capi.SE_HOR2EQU` for equatorial coordinates.\n"
    "\n"
    "    The CAPI wrapper does not validate this value before passing it to\n"
    "    libswe. The current libswe implementation treats every value other\n"
    "    than ``SE_HOR2ECL`` as ``SE_HOR2EQU``.\n"
    ":Param geopos: Sequence of at least three numbers describing the\n"
    "    geographic position of the observer:\n"
    "\n"
    "    * ``geopos[0]`` is the geographic longitude in degrees. Eastern\n"
    "      longitudes are positive and western longitudes are negative. It\n"
    "      is used with *tjd_ut* to determine the local sidereal time.\n"
    "    * ``geopos[1]`` is the geographic (geodetic) latitude in degrees.\n"
    "      Northern latitudes are positive and southern latitudes are\n"
    "      negative. The expected geographic range is -90 to +90 degrees.\n"
    "    * ``geopos[2]`` is the observer's altitude in meters relative to sea\n"
    "      level. It is part of the documented C array but is not used by\n"
    "      ``swe_azalt_rev``.\n"
    "\n"
    "    Additional items are ignored. The CAPI wrapper requires the first\n"
    "    three items to be numeric but does not validate their geographic\n"
    "    ranges.\n"
    ":Type geopos: sequence of float\n"
    ":Param xin: Sequence of at least two numbers containing the horizontal\n"
    "    coordinates:\n"
    "\n"
    "    * ``xin[0]`` is the azimuth in degrees, measured from the south\n"
    "      point towards the west;\n"
    "    * ``xin[1]`` is the true altitude above the horizon in degrees.\n"
    "\n"
    "    Additional items are ignored. The apparent, refracted altitude must\n"
    "    not be supplied directly. Convert an apparent altitude to a true\n"
    "    altitude with :func:`swisseph.capi.swe_refrac` before calling this\n"
    "    function.\n"
    ":Type xin: sequence of float\n"
    ":Return: A tuple containing:\n"
    "\n"
    "    * item 0: ecliptic longitude for ``SE_HOR2ECL``, or right ascension\n"
    "      for ``SE_HOR2EQU``, in degrees;\n"
    "    * item 1: ecliptic latitude for ``SE_HOR2ECL``, or declination for\n"
    "      ``SE_HOR2EQU``, in degrees.\n"
    "\n"
    ":Rtype: tuple[float, float]\n"
    "\n"
    "This function is not the exact inverse of\n"
    ":func:`swisseph.capi.swe_azalt`\n"
    "when apparent altitude is used, because atmospheric refraction is not\n"
    "reversed by ``swe_azalt_rev``."
);

static PyObject *
capi_swe_azalt_rev(PyObject *self, PyObject *args)
{
    double tjd_ut;
    int calc_flag;
    PyObject *pygeopos;
    double geopos[3];
    PyObject *pyxin;
    double xin[2];
    double xout[2];

    if (!PyArg_ParseTuple(
            args,
            "diOO:swe_azalt_rev",
            &tjd_ut,
            &calc_flag,
            &pygeopos,
            &pyxin)) {
        return NULL;
    }

    if (capi_sequence_to_doubles(
            pygeopos, 3, geopos, "swe_azalt_rev", "geopos") < 0) {
        return NULL;
    }
    if (capi_sequence_to_doubles(
            pyxin, 2, xin, "swe_azalt_rev", "xin") < 0) {
        return NULL;
    }

    swe_azalt_rev(
        tjd_ut,
        (int32) calc_flag,
        geopos,
        xin,
        xout
    );

    return Py_BuildValue("dd", xout[0], xout[1]);
}
