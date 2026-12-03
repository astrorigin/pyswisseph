/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_set_tid_acc_doc,
    "swe_set_tid_acc(t_acc, /)\n\n"
    "Set lunar tidal acceleration or restore automatic selection.\n\n"
    ":Args: float t_acc\n\n"
    ":Param float t_acc: Lunar tidal acceleration in arcseconds per century\n"
    "    squared. Constants such as ``SE_TIDAL_DE441`` and ``SE_TIDAL_DE404``\n"
    "    identify values associated with ephemerides. Any value other than\n"
    "    ``SE_TIDAL_AUTOMATIC`` is stored as a manual setting.\n"
    ":Return: None. A manual value disables automatic selection and affects\n"
    "    Delta T calculations. ``SE_TIDAL_AUTOMATIC`` re-enables selection\n"
    "    and initially stores ``SE_TIDAL_DEFAULT`` (currently DE441).\n"
    "    Current libswe also resets automatic selection in ``swe_close``,\n"
    "    ``swe_set_ephe_path`` and ``swe_set_jpl_file``. This setter does not\n"
    "    initialize libswe: first initialization can replace a value set\n"
    "    before initialization.\n"
    ":Rtype: None\n"
    ":Raises TypeError: If t_acc cannot be converted to a C double.\n"
    ":Raises OverflowError: If an integer is too large for a C double."
);

static PyObject *
capi_swe_set_tid_acc(PyObject *self, PyObject *args)
{
    double t_acc;

    if (!PyArg_ParseTuple(args, "d:swe_set_tid_acc", &t_acc))
        return NULL;
    swe_set_tid_acc(t_acc);
    Py_RETURN_NONE;
}
