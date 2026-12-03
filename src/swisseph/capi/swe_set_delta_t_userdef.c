/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_set_delta_t_userdef_doc,
    "swe_set_delta_t_userdef(dt, /)\n"
    "\n"
    "Set a fixed Delta T or restore its automatic calculation.\n"
    "\n"
    ":Args: float dt\n"
    "\n"
    ":Param float dt: Delta T, Terrestrial Time minus Universal Time, in\n"
    "    days. ``SE_DELTAT_AUTOMATIC`` restores the automatic calculation.\n"
    "    Other values, including zero or negative values, are used as\n"
    "    supplied.\n"
    ":Return: None. The fixed value is used by later Delta T calculations and\n"
    "    UT-based calculations that use Delta T, such as ``swe_calc_ut``.\n"
    "    It remains active until changed; in current libswe ``swe_close``\n"
    "    does not reset it.\n"
    ":Rtype: None\n"
    ":Raises TypeError: If dt cannot be converted to a C double.\n"
    ":Raises OverflowError: If an integer is too large for a C double."
);

static PyObject *
capi_swe_set_delta_t_userdef(PyObject *self, PyObject *args)
{
    double dt;

    if (!PyArg_ParseTuple(args, "d:swe_set_delta_t_userdef", &dt))
        return NULL;
    swe_set_delta_t_userdef(dt);
    Py_RETURN_NONE;
}
