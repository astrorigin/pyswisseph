/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_set_lapse_rate_doc,
    "swe_set_lapse_rate(lapse_rate, /)\n\n"
    "Set the atmospheric temperature gradient used by libswe.\n\n"
    ":Args: float lapse_rate\n\n"
    ":Param float lapse_rate: Temperature gradient in kelvin per meter (K/m),\n"
    "    used in the horizon-dip calculation. The initial value in current\n"
    "    libswe is 0.0065 K/m; pass that value to restore it.\n"
    ":Return: None. Subsequent calculations including ``swe_azalt`` and\n"
    "    ``swe_rise_trans_true_hor`` with horizon height -100 use this\n"
    "    gradient. ``swe_refrac_extended`` uses its own explicit argument.\n"
    "    Current libswe does not reset the gradient in ``swe_close``.\n"
    ":Rtype: None\n"
    ":Raises TypeError: If lapse_rate cannot be converted to a C double.\n"
    ":Raises OverflowError: If an integer is too large for a C double."
);

static PyObject *
capi_swe_set_lapse_rate(PyObject *self, PyObject *args)
{
    double lapse_rate;

    if (!PyArg_ParseTuple(args, "d:swe_set_lapse_rate", &lapse_rate))
        return NULL;
    swe_set_lapse_rate(lapse_rate);
    Py_RETURN_NONE;
}
