/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

#include <limits.h>
#include <stdio.h>

PyDoc_STRVAR(
    capi_swe_house_pos_doc,
    "swe_house_pos(armc, geolat, eps, hsys, xpin, /)\n"
    "\n"
    "Calculate the house position of an object.\n"
    "\n"
    ":Args: float armc, float geolat, float eps, int hsys, sequence xpin\n"
    "\n"
    ":Param float armc: Right ascension of the midheaven (ARMC), in degrees.\n"
    ":Param float geolat: Geographic latitude in degrees, north positive.\n"
    ":Param float eps: Obliquity of the ecliptic in degrees.\n"
    ":Param int hsys: C integer code for the house system, normally the ASCII\n"
    "    code of a letter such as ``ord('P')`` for Placidus or ``ord('G')``\n"
    "    for Gauquelin sectors. It must fit in unsigned char or equal EOF.\n"
    "    Libswe converts the code to uppercase, including lowercase ``i``.\n"
    ":Param xpin: Sequence of at least two numeric values: tropical ecliptic\n"
    "    longitude and latitude of the object, in degrees. Extra items are\n"
    "    ignored. To approximate the Huber hand-calculation method, set the\n"
    "    latitude to zero.\n"
    ":Type xpin: sequence of float\n"
    ":Return: ``(house_position, serr)``. A valid position is normally in [1,\n"
    "    13), with the fractional part giving the position within a house.\n"
    "    For Gauquelin, it is normally in [1, 37), numbered clockwise rather\n"
    "    than counterclockwise. Koch can return 0 when a position cannot be\n"
    "    calculated, including for circumpolar objects below the polar\n"
    "    circle. ``serr`` contains libswe's error or warning text, or an\n"
    "    empty string. Some systems use a simplified calculation and return a\n"
    "    warning.\n"
    ":Rtype: tuple[float, str]\n"
    ":Raises TypeError: If an argument has an incompatible type or xpin\n"
    "    contains fewer than two items.\n"
    ":Raises OverflowError: If a numeric argument exceeds its C type range.\n"
    ":Raises ValueError: If hsys is outside the unsigned-char range and is\n"
    "    not EOF, because libswe passes it to C toupper.\n"
    "\n"
    "Input positions must be tropical. Traditional sidereal house positions\n"
    "are identical to tropical house positions. For nontraditional sidereal\n"
    "projections this equivalence depends on the house system; consult the\n"
    "Swiss Ephemeris documentation. Sunshine houses can depend on the Sun's\n"
    "declination saved by an earlier libswe house calculation."
);

static PyObject *
capi_swe_house_pos(PyObject *self, PyObject *args)
{
    double armc, geolat, eps, xpin[2], position;
    int hsys;
    char serr[AS_MAXCH] = {0};
    PyObject *coordinates;

    if (!PyArg_ParseTuple(args, "dddiO:swe_house_pos",
                          &armc, &geolat, &eps, &hsys, &coordinates))
        return NULL;
    if (hsys != EOF && (hsys < 0 || hsys > UCHAR_MAX)) {
        PyErr_SetString(PyExc_ValueError, "hsys must fit in unsigned char or be EOF");
        return NULL;
    }
    if (capi_sequence_to_doubles(coordinates, 2, xpin, "swe_house_pos", "xpin") < 0)
        return NULL;
    position = swe_house_pos(armc, geolat, eps, hsys, xpin, serr);
    return Py_BuildValue("dN", position, capi_decode_serr(serr));
}
