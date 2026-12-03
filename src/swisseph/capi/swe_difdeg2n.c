/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_difdeg2n_doc,
    "swe_difdeg2n(p1, p2, /)\n"
    "\n"
    "Calculate the shortest signed angular difference in degrees.\n"
    "\n"
    ":Args: float p1, float p2\n"
    "\n"
    ":Param float p1: First angular value in degrees. Values outside one\n"
    "    revolution are reduced by libswe.\n"
    ":Param float p2: Second angular value in degrees, in the same unit as\n"
    "    *p1*. Values outside one revolution are reduced by libswe.\n"
    ":Return: ``p1 - p2`` normalized to the half-open interval from -180\n"
    "    degrees inclusive to +180 degrees exclusive. Thus an exact positive\n"
    "    180-degree difference is returned as -180 degrees. NaN inputs, or\n"
    "    differences involving infinite values, produce the floating-point\n"
    "    result supplied by libswe, normally NaN.\n"
    ":Rtype: float\n"
    ":Raises TypeError: If *p1* or *p2* cannot be converted to a C\n"
    "    ``double``."
);

static PyObject *
capi_swe_difdeg2n(PyObject *self, PyObject *args)
{
    double p1;
    double p2;
    double result;

    if (!PyArg_ParseTuple(args, "dd:swe_difdeg2n", &p1, &p2)) {
        return NULL;
    }

    result = swe_difdeg2n(p1, p2);

    return PyFloat_FromDouble(result);
}
