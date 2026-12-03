/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_cotrans_sp_doc,
    "swe_cotrans_sp(xpo, eps, /)\n"
    "\n"
    "Transform polar position and speed between equatorial and ecliptic\n"
    "systems.\n"
    "\n"
    ":Args: sequence xpo, float eps\n"
    "\n"
    ":Param xpo: Sequence containing at least six numeric values:\n"
    "\n"
    "    * ``xpo[0]`` is right ascension for an equatorial input, or ecliptic\n"
    "      longitude for an ecliptic input, in degrees. Right ascension is\n"
    "      expressed in degrees, not hours.\n"
    "    * ``xpo[1]`` is declination for an equatorial input, or ecliptic\n"
    "      latitude for an ecliptic input, in degrees.\n"
    "    * ``xpo[2]`` is distance. Libswe copies it unchanged to the result.\n"
    "    * ``xpo[3]`` is speed in right ascension or ecliptic longitude, in\n"
    "      degrees per the time unit used by the caller.\n"
    "    * ``xpo[4]`` is speed in declination or ecliptic latitude, in\n"
    "      degrees per the same time unit.\n"
    "    * ``xpo[5]`` is radial speed. Libswe copies it unchanged to the\n"
    "      result.\n"
    "\n"
    "    Additional sequence items are ignored by this CAPI adaptation.\n"
    ":Type xpo: sequence of float\n"
    ":Param float eps: Obliquity of the ecliptic in degrees. Use a positive\n"
    "    value to transform equatorial coordinates and speeds to ecliptic\n"
    "    values, and a negative value for the inverse transformation. The\n"
    "    value is passed to libswe without validation.\n"
    ":Return: A six-item tuple containing transformed longitude, latitude,\n"
    "    distance, longitudinal speed, latitudinal speed, and radial speed.\n"
    "    The angular values are in degrees and degrees per the caller's time\n"
    "    unit. Distance and radial speed are returned unchanged. For an\n"
    "    ecliptic-to-equatorial transformation, longitude and latitude mean\n"
    "    right ascension and declination, and right ascension is in degrees.\n"
    ":Rtype: tuple[float, float, float, float, float, float]\n"
    ":Raises TypeError: If *xpo* is not a sequence containing at least six\n"
    "    numeric values, or if *eps* cannot be converted to a C double."
);

static PyObject *
capi_swe_cotrans_sp(PyObject *self, PyObject *args)
{
    PyObject *xpo_object;
    double xpo[6];
    double xpn[6];
    double eps;

    if (!PyArg_ParseTuple(
            args,
            "Od:swe_cotrans_sp",
            &xpo_object,
            &eps)) {
        return NULL;
    }
    if (capi_sequence_to_doubles(
            xpo_object,
            6,
            xpo,
            "swe_cotrans_sp",
            "xpo") < 0) {
        return NULL;
    }

    swe_cotrans_sp(xpo, xpn, eps);

    return Py_BuildValue(
        "(dddddd)",
        xpn[0],
        xpn[1],
        xpn[2],
        xpn[3],
        xpn[4],
        xpn[5]
    );
}
