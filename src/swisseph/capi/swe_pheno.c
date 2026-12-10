/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_pheno_doc,
    "swe_pheno(tjd_et, ipl, iflag, /)\n"
    "\n"
    "Calculate planetary phenomena.\n"
    "\n"
    ":Args: float tjd_et, int ipl, int iflag\n"
    "\n"
    ":Param float tjd_et: Julian day in Terrestrial Time (TT), historically\n"
    "    called Ephemeris Time (ET).\n"
    ":Param int ipl: Swiss Ephemeris identifier of the Sun, Moon, a planet or\n"
    "    an asteroid (``SE_AST_OFFSET`` plus its catalog number). Libswe may\n"
    "    reject unsupported bodies or report unavailable ephemeris data.\n"
    ":Param int iflag: Ephemeris selection and calculation flags. Libswe\n"
    "    retains ``SEFLG_TRUEPOS``, ``SEFLG_J2000``, ``SEFLG_NONUT``,\n"
    "    ``SEFLG_NOGDEFL``, ``SEFLG_NOABERR`` and ``SEFLG_TOPOCTR`` in\n"
    "    addition to ephemeris bits. Topocentric calculations require an\n"
    "    observer set with ``swe_set_topo``. Although older documentation\n"
    "    mentions ``SEFLG_HELCTR``, the current implementation masks it out.\n"
    ":Return: ``(return_flags, attr, serr)``. A negative code is an error;\n"
    "    nonnegative return flags include the effective ephemeris selection\n"
    "    after any fallback. Serr is the original error or warning text, or\n"
    "    empty. Attr is a 20-float tuple, preserved even on error:\n"
    "\n"
    "    * 0: phase angle, observer-body-Sun, in degrees.\n"
    "    * 1: illuminated fraction of the disc, dimensionless.\n"
    "    * 2: angular elongation from the Sun in degrees.\n"
    "    * 3: apparent disc diameter in degrees.\n"
    "    * 4: apparent visual magnitude.\n"
    "    * 5: lunar horizontal parallax in degrees; with ``SEFLG_TOPOCTR``,\n"
    "      the topocentric parallax calculated for the configured observer.\n"
    "    * 6 through 19: currently unused.\n"
    "\n"
    "    Libswe initializes the array to zero; an early error can leave\n"
    "    partial values. Lunar magnitude is an approximation based on phase\n"
    "    and distance.\n"
    ":Rtype: tuple[int, tuple[float, ...], str]\n"
    ":Raises TypeError: If an argument cannot be converted to its C type.\n"
    ":Raises ValueError: If *ipl* is ``SE_ECL_NUT``.\n"
    ":Raises OverflowError: If an integer exceeds its C type range.\n"
    "\n"
    ".. rubric:: Known issues\n"
    "\n"
    "SWE-019. Libswe accepts ``SE_ECL_NUT`` and then reads its diameter and\n"
    "magnitude tables before their start. CAPI rejects that body before\n"
    "calling libswe.\n"
);

static PyObject *
capi_swe_pheno(PyObject *self, PyObject *args)
{
    double tjd_et, attr[20] = {0};
    int ipl, iflag;
    int32 code;
    char serr[AS_MAXCH] = {0};
    PyObject *values, *message;

    if (!PyArg_ParseTuple(args, "dii:swe_pheno", &tjd_et, &ipl, &iflag))
        return NULL;
    if (capi_check_ephemeris_jd(tjd_et) < 0)
        return NULL;
    /* SWE-019: libswe indexes its diameter and magnitude tables with ipl. */
    if (capi_check_not_ecl_nut(ipl,
            "SE_ECL_NUT is not a celestial body for phenomena") < 0)
        return NULL;
    code = swe_pheno(tjd_et, (int32) ipl, (int32) iflag, attr, serr);
    values = PyTuple_New(20);
    if (values == NULL)
        return NULL;
    for (int i = 0; i < 20; i++) {
        PyObject *value = PyFloat_FromDouble(attr[i]);
        if (value == NULL) {
            Py_DECREF(values);
            return NULL;
        }
        PyTuple_SET_ITEM(values, i, value);
    }
    message = capi_decode_serr(serr);
    if (message == NULL) {
        Py_DECREF(values);
        return NULL;
    }
    return Py_BuildValue("iNN", (int) code, values, message);
}
