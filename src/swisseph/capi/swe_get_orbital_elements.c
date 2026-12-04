/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_get_orbital_elements_doc,
    "swe_get_orbital_elements(tjd_et, ipl, iflag, /)\n\n"
    "Calculate osculating Kepler elements and orbital periods.\n\n"
    ":Args: float tjd_et, int ipl, int iflag\n\n"
    ":Param float tjd_et: Julian day of the calculation in Terrestrial\n"
    "    Time (TT), historically called Ephemeris Time (ET), not UT.\n"
    ":Param int ipl: Object identifier, such as ``SE_MARS`` or\n"
    "    ``SE_MOON``, or ``SE_AST_OFFSET`` plus an asteroid's catalog\n"
    "    number. Libswe rejects the Sun, lunar nodes and apsides. For\n"
    "    ``SE_EARTH`` it calculates the Earth-Moon barycentre.\n"
    ":Param int iflag: Bit mask selecting ``SEFLG_SWIEPH``,\n"
    "    ``SEFLG_JPLEPH`` or ``SEFLG_MOSEPH``. The Sun is the default\n"
    "    center, also selectable with ``SEFLG_HELCTR``. ``SEFLG_BARYCTR``\n"
    "    selects the solar-system barycentre for objects whose initial\n"
    "    geocentric distance exceeds 6 AU. The Moon is geocentric.\n"
    "    ``SEFLG_ORBEL_AA`` includes the masses inside the orbit using the\n"
    "    Astronomical Almanac method. The reference ecliptic is J2000;\n"
    "    the documented ecliptic-of-date alternative is not implemented.\n"
    ":Return: A tuple ``(return_code, dret, serr)``. The return code is\n"
    "    0 for success or -1 for an error. ``serr`` is libswe's error or\n"
    "    warning text, or an empty string. ``dret`` is a tuple of 50 floats;\n"
    "    its first 17 values are:\n\n"
    "    * 0: semimajor axis, in astronomical units (AU).\n"
    "    * 1: eccentricity, dimensionless.\n"
    "    * 2: inclination in degrees.\n"
    "    * 3: longitude of ascending node in degrees.\n"
    "    * 4: argument of periapsis in degrees.\n"
    "    * 5: longitude of periapsis in degrees.\n"
    "    * 6: mean anomaly at the input epoch in degrees.\n"
    "    * 7: true anomaly at the input epoch in degrees.\n"
    "    * 8: eccentric anomaly at the input epoch in degrees.\n"
    "    * 9: mean longitude at the input epoch in degrees.\n"
    "    * 10: sidereal orbital period in tropical years.\n"
    "    * 11: mean daily motion in degrees per day.\n"
    "    * 12: tropical orbital period in tropical years.\n"
    "    * 13: synodic period in days, negative for inner planets and\n"
    "      the Moon; zero for Earth.\n"
    "    * 14: time of perihelion passage as a Julian day in TT.\n"
    "    * 15: perihelion distance in AU.\n"
    "    * 16: aphelion distance in AU.\n\n"
    "    Libswe currently writes only indices 0 through 16. The wrapper\n"
    "    initializes all 50 values to zero before calling libswe, so\n"
    "    unwritten values are zero, including on an early error.\n"
    ":Rtype: tuple[int, tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If an argument exceeds its C type's range.\n\n"
    "The elements assume an unperturbed two-body orbit; the strongly\n"
    "perturbed Moon is particularly poorly described. Libswe advises\n"
    "against using these elements to calculate ephemerides. Periapsis and\n"
    "apoapsis positions lie on the orbit, not necessarily the ecliptic.\n"
    "Nodes refer to mean J2000 and are not precessed to the ecliptic or\n"
    "equator of date. Use swe_nod_aps or swe_nod_aps_ut for ecliptic\n"
    "positions of nodes or apsides."
);

static PyObject *
capi_swe_get_orbital_elements(PyObject *self, PyObject *args)
{
    double tjd_et;
    int ipl, iflag;
    double dret[50] = {0.0};
    char serr[AS_MAXCH] = {0};
    int32 return_code;
    PyObject *elements;

    if (!PyArg_ParseTuple(args, "dii:swe_get_orbital_elements",
                          &tjd_et, &ipl, &iflag))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_et) < 0)
        return NULL;
    return_code = swe_get_orbital_elements(tjd_et, (int32) ipl,
                                          (int32) iflag, dret, serr);
    elements = PyTuple_New(50);
    if (elements == NULL)
        return NULL;
    for (int i = 0; i < 50; i++) {
        PyObject *value = PyFloat_FromDouble(dret[i]);
        if (value == NULL) {
            Py_DECREF(elements);
            return NULL;
        }
        PyTuple_SET_ITEM(elements, i, value);
    }
    return Py_BuildValue("iNN", (int) return_code, elements, capi_decode_serr(serr));
}
