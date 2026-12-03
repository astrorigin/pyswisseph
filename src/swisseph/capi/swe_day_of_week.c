/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_day_of_week_doc,
    "swe_day_of_week(jd, /)\n"
    "\n"
    "Return the weekday for a Julian day number.\n"
    "\n"
    ":Args: float jd\n"
    "\n"
    ":Param float jd: Julian day number. Julian days begin at noon, while the\n"
    "    weekday changes at civil midnight, represented by a fractional part\n"
    "    of 0.5. Libswe subtracts 2433283.5, applies ``floor()``, converts\n"
    "    the result to a C ``int``, and reduces it modulo seven. The C\n"
    "    implementation does not validate finiteness or range; NaN,\n"
    "    infinities, or a floored intermediate value outside the range of a C\n"
    "    ``int`` invoke undefined conversion behavior.\n"
    ":Return: Weekday number as an integer: 0 for Monday, 1 for Tuesday, 2\n"
    "    for Wednesday, 3 for Thursday, 4 for Friday, 5 for Saturday, or 6\n"
    "    for Sunday.\n"
    ":Rtype: int\n"
    ":Raises TypeError: If *jd* cannot be converted to a C ``double``.\n"
    ":Raises OverflowError: If a Python integer is too large to convert to a\n"
    "    C ``double``.\n"
    ":Raises ValueError: If the day offset used by libswe does not fit in a C\n"
    "    int."
);

static PyObject *
capi_swe_day_of_week(PyObject *self, PyObject *args)
{
    double jd;
    int weekday;

    if (!PyArg_ParseTuple(args, "d:swe_day_of_week", &jd)) {
        return NULL;
    }

    if (capi_check_range(floor(jd - 2433282 - 1.5) >= INT_MIN &&
                         floor(jd - 2433282 - 1.5) <= INT_MAX,
                         "Julian day is outside the safe weekday range") < 0)
        return NULL;
    weekday = swe_day_of_week(jd);

    return PyLong_FromLong((long) weekday);
}
