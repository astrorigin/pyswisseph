/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_refrac_extended_doc,
    "swe_refrac_extended(inalt, geoalt, atpress, attemp, lapse_rate,\n"
    "    calc_flag, /)\n"
    "\n"
    "Convert true and apparent altitude, accounting for horizon dip.\n"
    "\n"
    ":Args: float inalt, float geoalt, float atpress, float attemp, float\n"
    "    lapse_rate, int calc_flag\n"
    "\n"
    ":Param float inalt: Input altitude in degrees above the geometric\n"
    "    horizon, the plane perpendicular to gravity. Its meaning is true\n"
    "    or apparent altitude according to calc_flag. Libswe replaces values\n"
    "    over 90 by 180 minus the input.\n"
    ":Param float geoalt: Observer altitude above sea level, in meters.\n"
    ":Param float atpress: Atmospheric pressure at the observer, in millibars\n"
    "    (hPa). Zero does not estimate pressure or necessarily eliminate\n"
    "    refraction: this formula differs from ``swe_refrac``.\n"
    ":Param float attemp: Atmospheric temperature at the observer in degrees\n"
    "    Celsius. The horizon dip formula divides by 273.15 + attemp.\n"
    ":Param float lapse_rate: Atmospheric temperature gradient in kelvin per\n"
    "    meter, used to calculate the dip of the horizon.\n"
    ":Param int calc_flag: ``SE_TRUE_TO_APP`` converts true to apparent\n"
    "    altitude; ``SE_APP_TO_TRUE`` converts apparent to true. Libswe\n"
    "    treats every other value as apparent to true.\n"
    ":Return: ``(converted_altitude, dret)`` in degrees. Dret contains 20\n"
    "    floats, initialized to zero before the call. Libswe writes:\n"
    "\n"
    "    * 0: true altitude, or input if conversion is not applied.\n"
    "    * 1: apparent altitude, or input if conversion is not applied.\n"
    "    * 2: refraction correction, or zero if conversion is not applied.\n"
    "    * 3: horizon dip, normally nonpositive.\n"
    "    * 4 through 19: currently unwritten.\n"
    "\n"
    "    Below the observable horizon, libswe generally returns the input.\n"
    "    At apparent altitude exactly equal to dip, its return value is the\n"
    "    true altitude but dret[0:3] report unchanged input and zero\n"
    "    correction. Some atmospheric combinations or observer altitudes\n"
    "    make the dip formula undefined and produce NaN.\n"
    ":Rtype: tuple[float, tuple[float, ...]]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If an argument exceeds its C type range.\n"
    "\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-008. The horizon dip formula can yield NaN below sea level or with\n"
    "some atmospheric inputs.\n"
);

static PyObject *
capi_swe_refrac_extended(PyObject *self, PyObject *args)
{
    double inalt, geoalt, atpress, attemp, lapse_rate, result, dret[20] = {0};
    int calc_flag;
    PyObject *values;

    if (!PyArg_ParseTuple(args, "dddddi:swe_refrac_extended", &inalt, &geoalt,
                          &atpress, &attemp, &lapse_rate, &calc_flag))
        return NULL;
    result = swe_refrac_extended(inalt, geoalt, atpress, attemp, lapse_rate,
                                 (int32) calc_flag, dret);
    values = PyTuple_New(20);
    if (values == NULL)
        return NULL;
    for (int i = 0; i < 20; i++) {
        PyObject *value = PyFloat_FromDouble(dret[i]);
        if (value == NULL) {
            Py_DECREF(values);
            return NULL;
        }
        PyTuple_SET_ITEM(values, i, value);
    }
    return Py_BuildValue("dN", result, values);
}
