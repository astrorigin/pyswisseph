/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_azalt_doc,
    "swe_azalt(tjd_ut, calc_flag, geopos, atpress, attemp, xin, /)\n"
    "\n"
    "Compute horizontal coordinates from ecliptic or equatorial coordinates.\n"
    "\n"
    ":Args: float tjd_ut, int calc_flag, seq geopos, float atpress, float\n"
    "    attemp, seq xin\n"
    "\n"
    ":Param float tjd_ut: Julian day in Universal Time. The date and time are\n"
    "    used to determine the local sidereal time at the observer's\n"
    "    longitude.\n"
    ":Param int calc_flag: Input coordinate system. Expected values are:\n"
    "\n"
    "    * :data:`swisseph.capi.SE_ECL2HOR` for ecliptic coordinates;\n"
    "    * :data:`swisseph.capi.SE_EQU2HOR` for equatorial coordinates.\n"
    "\n"
    "    The CAPI wrapper does not validate this value before passing it to\n"
    "    libswe.\n"
    ":Param geopos: Sequence of at least three numbers describing the\n"
    "    geographic position of the observer:\n"
    "\n"
    "    * ``geopos[0]`` is the geographic longitude in degrees. Eastern\n"
    "      longitudes are positive and western longitudes are negative. For\n"
    "      example, Zurich at 8 degrees 33 minutes east is approximately\n"
    "      ``+8.55``, whereas Chicago at 87 degrees 39 minutes west is\n"
    "      approximately ``-87.65``. The longitude is used with *tjd_ut* to\n"
    "      determine the local sidereal time.\n"
    "    * ``geopos[1]`` is the geographic (geodetic) latitude in degrees.\n"
    "      Northern latitudes are positive and southern latitudes are\n"
    "      negative. The expected geographic range is -90 to +90 degrees. The\n"
    "      latitude is used to transform the input coordinates to the\n"
    "      observer's horizon.\n"
    "    * ``geopos[2]`` is the observer's altitude in meters relative to sea\n"
    "      level. If *atpress* is zero, libswe uses this altitude to estimate\n"
    "      the atmospheric pressure. It therefore affects the apparent\n"
    "      refracted altitude, but not the returned azimuth or true altitude.\n"
    "\n"
    "    Additional items are ignored. The CAPI wrapper requires the first\n"
    "    three items to be numeric but does not validate their geographic\n"
    "    ranges.\n"
    ":Type geopos: sequence of float\n"
    ":Param float atpress: Atmospheric pressure in mbar (hPa). If zero,\n"
    "    libswe estimates the pressure from ``geopos[2]``. If ``geopos[2]``\n"
    "    is also zero, pressure is estimated for sea level. Pressure affects\n"
    "    only the apparent altitude.\n"
    ":Param float attemp: Atmospheric temperature in degrees Celsius.\n"
    "    Temperature affects only the apparent altitude.\n"
    ":Param xin: Sequence of at least three numbers containing the input\n"
    "    coordinates. Its meaning depends on *calc_flag*:\n"
    "\n"
    "    For ``SE_ECL2HOR``:\n"
    "\n"
    "    * ``xin[0]`` is the ecliptic longitude in degrees;\n"
    "    * ``xin[1]`` is the ecliptic latitude in degrees;\n"
    "    * ``xin[2]`` is the distance, not used by ``swe_azalt``.\n"
    "\n"
    "    For ``SE_EQU2HOR``:\n"
    "\n"
    "    * ``xin[0]`` is the right ascension in degrees;\n"
    "    * ``xin[1]`` is the declination in degrees;\n"
    "    * ``xin[2]`` is the distance, not used by ``swe_azalt``.\n"
    "\n"
    "    Additional items are ignored.\n"
    ":Type xin: sequence of float\n"
    ":Return: A tuple containing:\n"
    "\n"
    "    * item 0: azimuth in degrees, measured from the south point towards\n"
    "      west;\n"
    "    * item 1: true altitude above the horizon in degrees;\n"
    "    * item 2: apparent altitude above the horizon in degrees, corrected\n"
    "      for atmospheric refraction.\n"
    "\n"
    ":Rtype: tuple[float, float, float]"
);

static PyObject *
capi_swe_azalt(PyObject *self, PyObject *args)
{
    double tjd_ut;
    int calc_flag;
    PyObject *pygeopos;
    double geopos[3];
    double atpress;
    double attemp;
    PyObject *pyxin;
    double xin[3];
    double xaz[3];

    if (!PyArg_ParseTuple(
            args,
            "diOddO:swe_azalt",
            &tjd_ut,
            &calc_flag,
            &pygeopos,
            &atpress,
            &attemp,
            &pyxin)) {
        return NULL;
    }

    if (capi_sequence_to_doubles(
            pygeopos, 3, geopos, "swe_azalt", "geopos") < 0) {
        return NULL;
    }
    if (capi_sequence_to_doubles(
            pyxin, 3, xin, "swe_azalt", "xin") < 0) {
        return NULL;
    }

    swe_azalt(
        tjd_ut,
        (int32) calc_flag,
        geopos,
        atpress,
        attemp,
        xin,
        xaz
    );

    return Py_BuildValue("ddd", xaz[0], xaz[1], xaz[2]);
}
