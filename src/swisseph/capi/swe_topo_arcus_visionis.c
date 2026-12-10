/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_topo_arcus_visionis_doc,
    "swe_topo_arcus_visionis(tjdut, dgeo, datm, dobs, helflag, mag, azi_obj,\n"
    "    alt_obj, azi_sun, azi_moon, alt_moon, /)\n"
    "\n"
    "Calculate topocentric arcus visionis at a given object altitude.\n"
    "\n"
    ":Args: float tjdut, sequence dgeo, sequence datm, sequence dobs, int\n"
    "    helflag, float mag, float azi_obj, float alt_obj, float azi_sun,\n"
    "    float azi_moon, float alt_moon\n"
    "\n"
    ":Param float tjdut: Julian day in Universal Time (UT).\n"
    ":Param dgeo: At least three numbers: geographic longitude in degrees\n"
    "    east positive, latitude in degrees north positive and altitude in\n"
    "    meters above sea level. Libswe accepts altitudes from -500 to 25000.\n"
    "    Additional items are ignored.\n"
    ":Type dgeo: sequence of float\n"
    ":Param datm: At least four numbers: pressure in mbar (hPa), temperature\n"
    "    in degrees Celsius, relative humidity in percent, and visibility.\n"
    "    Visibility >= 1 gives meteorological range in km; between 0 and 1\n"
    "    it is an extinction coefficient; zero lets libswe derive it. A\n"
    "    nonpositive pressure requests an altitude-based estimate; in that\n"
    "    case zero temperature and humidity request default estimates.\n"
    "    Additional items are ignored.\n"
    ":Type datm: sequence of float\n"
    ":Param dobs: At least six numbers: age in years, Snellen visual acuity,\n"
    "    binocular flag (0 monocular, 1 binocular), optical magnification,\n"
    "    aperture in mm and optical transmission. Zero age and acuity default\n"
    "    to 36 and 1; zero magnification selects binocular naked eye. The\n"
    "    last four values apply with ``SE_HELFLAG_OPTICAL_PARAMS``.\n"
    "    Additional items are ignored.\n"
    ":Type dobs: sequence of float\n"
    ":Param int helflag: Ephemeris and heliacal options, including\n"
    "    ``SE_HELFLAG_OPTICAL_PARAMS`` and photopic or scotopic options.\n"
    ":Param float mag: Visual magnitude of the object.\n"
    ":Param float azi_obj: Object azimuth in degrees, north toward east.\n"
    ":Param float alt_obj: Object altitude above the horizon in degrees.\n"
    ":Param float azi_sun: Sun azimuth in degrees, north toward east.\n"
    ":Param float azi_moon: Moon azimuth in degrees, north toward east.\n"
    ":Param float alt_moon: Moon altitude above the horizon in degrees.\n"
    ":Return: ``(code, arcus, datm_out, dobs_out, serr)``. Code is zero\n"
    "    on success and negative on error. Arcus is the topocentric arcus\n"
    "    visionis in degrees: object altitude minus limiting Sun altitude.\n"
    "    Libswe returns at least the object altitude; if it finds no solution\n"
    "    in its search interval it uses 99 degrees before that minimum is\n"
    "    applied. Arcus is initialized to zero before the call. The post-call\n"
    "    atmospheric and observer arrays and libswe's original message are\n"
    "    preserved on success or error.\n"
    ":Rtype: tuple[int, float, tuple[float, ...], tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument has an incompatible type or a sequence\n"
    "    is too short. Extra sequence items are ignored.\n"
    ":Raises OverflowError: If an argument exceeds its C type range.\n"
    "\n"
    "Libswe may change tidal acceleration; this state change persists. An\n"
    "initial solar calculation message, even a fallback warning, produces\n"
    "an error code before atmosphere and observer defaults are applied.\n\n"
    "Dates outside the safe native range or non-finite array items raise\n"
    "ValueError before reaching libswe.\n"
);

static PyObject *
capi_swe_topo_arcus_visionis(PyObject *self, PyObject *args)
{
    double tjdut, geo[3], atm[4], obs[6], mag, azi_obj, alt_obj, azi_sun, azi_moon, alt_moon;
    double arcus = 0.0, *values[2] = {atm, obs};
    int lengths[2] = {4, 6}, flags;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *geo_obj, *atm_obj, *obs_obj, *arrays[2] = {NULL, NULL}, *message;

    if (!PyArg_ParseTuple(args, "dOOOidddddd:swe_topo_arcus_visionis", &tjdut,
                          &geo_obj, &atm_obj, &obs_obj, &flags, &mag, &azi_obj, &alt_obj,
                          &azi_sun, &azi_moon, &alt_moon))
        return NULL;
    if (capi_heliacal_arrays(geo_obj, atm_obj, obs_obj, geo, atm, obs, tjdut,
                             "swe_topo_arcus_visionis") < 0)
        return NULL;
    code = swe_topo_arcus_visionis(tjdut, geo, atm, obs, (int32) flags, mag,
                              azi_obj, alt_obj, azi_sun, azi_moon, alt_moon, &arcus, serr);
    for (int i = 0; i < 2; i++) {
        arrays[i] = PyTuple_New(lengths[i]);
        if (arrays[i] == NULL)
            goto error;
        for (int j = 0; j < lengths[i]; j++) {
            PyObject *value = PyFloat_FromDouble(values[i][j]);
            if (value == NULL)
                goto error;
            PyTuple_SET_ITEM(arrays[i], j, value);
        }
    }
    message = capi_decode_serr(serr);
    if (message == NULL)
        goto error;
    return Py_BuildValue("idNNN", (int) code, arcus, arrays[0], arrays[1], message);

error:
    for (int i = 0; i < 2; i++)
        Py_XDECREF(arrays[i]);
    return NULL;
}
