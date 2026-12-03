/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_cotrans_doc,
    "swe_cotrans(xpo, eps, /)\n"
    "\n"
    "Transform polar coordinates between the equatorial and ecliptic "
    "systems.\n"
    "\n"
    ":Args: sequence xpo, float eps\n"
    "\n"
    ":Param xpo: Sequence containing at least three numeric values:\n"
    "\n"
    "    * ``xpo[0]`` is right ascension for an equatorial input, or "
    "ecliptic\n"
    "      longitude for an ecliptic input, in degrees. Right ascension is\n"
    "      expressed in degrees, not hours.\n"
    "    * ``xpo[1]`` is declination for an equatorial input, or ecliptic\n"
    "      latitude for an ecliptic input, in degrees.\n"
    "    * ``xpo[2]`` is distance. Libswe does not use it in the angular\n"
    "      transformation and copies it unchanged to the result. It may be\n"
    "      set to ``1.0`` when no physical distance is required.\n"
    "\n"
    "    Additional sequence items are ignored by this CAPI adaptation.\n"
    ":Type xpo: sequence of float\n"
    ":Param float eps: Obliquity of the ecliptic in degrees. Use a positive\n"
    "    value to transform equatorial coordinates to ecliptic coordinates,\n"
    "    and a negative value to transform ecliptic coordinates to "
    "equatorial\n"
    "    coordinates. The value is passed to libswe without validation.\n"
    ":Return: A three-item tuple containing the transformed longitude and\n"
    "    latitude in degrees, followed by the original distance unchanged.\n"
    "    For an equatorial-to-ecliptic transformation the first two items "
    "are\n"
    "    ecliptic longitude and latitude. For an ecliptic-to-equatorial\n"
    "    transformation they are right ascension and declination; right\n"
    "    ascension is returned in degrees, not hours.\n"
    ":Rtype: tuple[float, float, float]\n"
    ":Raises TypeError: If *xpo* is not a sequence containing at least three\n"
    "    numeric values, or if *eps* cannot be converted to a C double."
);

static PyObject *
capi_swe_cotrans(PyObject *self, PyObject *args)
{
    PyObject *xpo_object;
    double xpo[3];
    double xpn[3];
    double eps;

    if (!PyArg_ParseTuple(
            args,
            "Od:swe_cotrans",
            &xpo_object,
            &eps)) {
        return NULL;
    }
    if (capi_sequence_to_doubles(
            xpo_object,
            3,
            xpo,
            "swe_cotrans",
            "xpo") < 0) {
        return NULL;
    }

    swe_cotrans(xpo, xpn, eps);

    return Py_BuildValue(
        "(ddd)",
        xpn[0],
        xpn[1],
        xpn[2]
    );
}
