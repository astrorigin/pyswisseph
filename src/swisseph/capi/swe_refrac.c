/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_refrac_doc,
    "swe_refrac(inalt, atpress, attemp, calc_flag, /)\n"
    "\n"
    "Convert between true and apparent altitude using atmospheric refraction.\n"
    "\n"
    ":Args: float inalt, float atpress, float attemp, int calc_flag\n"
    "\n"
    ":Param float inalt: Input altitude in degrees above the geometric\n"
    "    horizon, the plane perpendicular to gravity. It is true or apparent\n"
    "    according to calc_flag.\n"
    ":Param float atpress: Atmospheric pressure at the observer, in millibars\n"
    "    (hPa). Zero makes the pressure factor zero; this function does not\n"
    "    estimate pressure from observer height.\n"
    ":Param float attemp: Atmospheric temperature at the observer in degrees\n"
    "    Celsius. The formula divides by 273 + attemp.\n"
    ":Param int calc_flag: ``SE_TRUE_TO_APP`` converts true to apparent\n"
    "    altitude. ``SE_APP_TO_TRUE`` converts apparent to true altitude;\n"
    "    libswe also uses this direction for any other flag value.\n"
    ":Return: Converted altitude in degrees. Libswe leaves the input\n"
    "    unchanged when its horizon conditions do not permit applying the\n"
    "    correction. This simplified formula does not model an elevated\n"
    "    observer seeing below the geometric horizon; see\n"
    "    ``swe_refrac_extended``.\n"
    ":Rtype: float\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises OverflowError: If an argument exceeds its C type range."
);

static PyObject *
capi_swe_refrac(PyObject *self, PyObject *args)
{
    double inalt, atpress, attemp;
    int calc_flag;

    if (!PyArg_ParseTuple(args, "dddi:swe_refrac", &inalt, &atpress,
                          &attemp, &calc_flag))
        return NULL;
    return PyFloat_FromDouble(swe_refrac(inalt, atpress, attemp, (int32) calc_flag));
}
