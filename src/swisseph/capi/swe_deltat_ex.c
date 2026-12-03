/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_deltat_ex_doc,
    "swe_deltat_ex(tjd, iflag, /)\n"
    "\n"
    "Calculate ephemeris-dependent Delta T and preserve libswe's message.\n"
    "\n"
    ":Args: float tjd, int iflag\n"
    "\n"
    ":Param float tjd: Julian day number in Universal Time (UT). The\n"
    "    implementation assumes a finite value; non-finite input eventually\n"
    "    reaches unsafe floating-to-integer conversions in the Delta T\n"
    "    models.\n"
    ":Param int iflag: Signed 32-bit flag value passed directly to libswe.\n"
    "    Normally select one ephemeris with ``SEFLG_SWIEPH``,\n"
    "    ``SEFLG_JPLEPH``, or ``SEFLG_MOSEPH``. The special value -1, used\n"
    "    internally by libswe, requests its default lunar tidal acceleration.\n"
    ":Return: A two-item tuple ``(delta_t, serr)``. ``delta_t`` is\n"
    "    Terrestrial Time minus Universal Time in days; multiply it by 86400\n"
    "    to obtain seconds, and add it to *tjd* to obtain Terrestrial Time.\n"
    "    ``serr`` is the exact warning or error message produced by libswe,\n"
    "    or an empty string when no message was produced. The C function has\n"
    "    no separate return code, and this wrapper preserves both outputs\n"
    "    instead of translating a non-empty message into an exception.\n"
    ":Rtype: tuple[float, str]\n"
    ":Raises TypeError: If *tjd* cannot be converted to a C ``double`` or\n"
    "    *iflag* is not an integer.\n"
    ":Raises OverflowError: If *iflag* does not fit in a signed 32-bit C\n"
    "    integer, or a Python integer *tjd* is too large for a C ``double``.\n"
    "\n"
    "Delta T used in UT-based ephemeris calculations depends on the lunar\n"
    "tidal acceleration inherent in the selected ephemeris. Unlike the older\n"
    "``swe_deltat``, this function lets the caller select that ephemeris\n"
    "explicitly. The current libswe default tidal acceleration is based on\n"
    "DE441. Mixing older files based on ephemerides such as DE406 with\n"
    "current DE441-based files can lead to inconsistent results.\n"
    "\n"
    "Before requesting SWIEPH, configure a consistent ephemeris path before\n"
    "the first relevant libswe call, for example through ``SE_EPHE_PATH``.\n"
    "Before requesting JPLEPH, configure the intended JPL file. A request\n"
    "made without the required prior configuration can still return a Delta T\n"
    "value while placing a diagnostic in ``serr``. Moshier and the special -1\n"
    "mode do not require ephemeris data files for this calculation."
);

static PyObject *
capi_swe_deltat_ex(PyObject *self, PyObject *args)
{
    double tjd;
    int iflag;
    char serr[AS_MAXCH] = {0};
    double delta_t;

    if (!PyArg_ParseTuple(args, "di:swe_deltat_ex", &tjd, &iflag)) {
        return NULL;
    }

    delta_t = swe_deltat_ex(tjd, (int32) iflag, serr);

    return Py_BuildValue("(dN)", delta_t, capi_decode_serr(serr));
}
