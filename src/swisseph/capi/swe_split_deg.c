/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

PyDoc_STRVAR(
    capi_swe_split_deg_doc,
    "swe_split_deg(ddeg, roundflag, /)\n"
    "\n"
    "Split decimal degrees into degrees, arcminutes and arcseconds.\n"
    "\n"
    ":Args: float ddeg, int roundflag\n"
    "\n"
    ":Param float ddeg: Angle in decimal degrees. Libswe assumes a finite\n"
    "    value whose intermediate integer conversions fit in signed 32 bits.\n"
    ":Param int roundflag: Bit mask. Zero keeps the fractional second;\n"
    "    ``SE_SPLIT_DEG_ROUND_SEC``, ``SE_SPLIT_DEG_ROUND_MIN`` and\n"
    "    ``SE_SPLIT_DEG_ROUND_DEG`` round to seconds, minutes and degrees. If\n"
    "    combined, degree takes precedence over minute and second, and minute\n"
    "    over second. ``SE_SPLIT_DEG_ZODIACAL`` returns the zodiac sector;\n"
    "    ``SE_SPLIT_DEG_NAKSHATRA`` selects nakshatras for nonnegative angles\n"
    "    and takes precedence over zodiacal mode. ``SE_SPLIT_DEG_KEEP_SIGN``\n"
    "    suppresses rounding across a sector boundary;\n"
    "    ``SE_SPLIT_DEG_KEEP_DEG`` suppresses rounding across a degree\n"
    "    boundary and takes precedence if both are set.\n"
    ":Return: ``(degrees, minutes, seconds, second_fraction, sign)``.\n"
    "    The first three fields are integers, the fraction is a float, and\n"
    "    sign is an integer: normally +1 or -1, or the zero-based zodiac\n"
    "    sign or nakshatra index when the corresponding mode applies.\n"
    "    Rounded seconds have zero fractional part; rounding to minutes\n"
    "    also zeros seconds, and rounding to degrees zeros minutes.\n"
    "    For negative input libswe skips nakshatra mode; zodiacal mode uses\n"
    "    the absolute value and replaces the sign with the sector index.\n"
    "    Libswe does not generally normalize arbitrary angles to [0, 360).\n"
    ":Rtype: tuple[int, int, int, float, int]\n"
    ":Raises TypeError: If an argument has an incompatible type.\n"
    ":Raises OverflowError: If roundflag exceeds the C integer range.\n"
    ":Raises ValueError: If ddeg is non-finite or an intermediate integer\n"
    "    would overflow.\n"
    "\n"
    "The configured sidereal mode affects nakshatra splitting: Sheoran\n"
    "mode applies a 3 degrees 20 minutes offset and normalizes the angle."
);

static PyObject *
capi_swe_split_deg(PyObject *self, PyObject *args)
{
    double ddeg, fraction;
    int roundflag;
    int32 degrees, minutes, seconds, sign;

    if (!PyArg_ParseTuple(args, "di:swe_split_deg", &ddeg, &roundflag))
        return NULL;
    double rounding = 0.0;
    if (roundflag & SE_SPLIT_DEG_ROUND_DEG)
        rounding = 0.5;
    else if (roundflag & SE_SPLIT_DEG_ROUND_MIN)
        rounding = 0.5 / 60.0;
    else if (roundflag & SE_SPLIT_DEG_ROUND_SEC)
        rounding = 0.5 / 3600.0;
    /* KEEP_DEG, if selected, casts the rounded value before any reduction.
     * Nakshatra and zodiacal modes otherwise reduce the angle before
     * converting degrees, but still cast the sector index. */
    double magnitude = fabs(ddeg) + rounding;
    double integral = magnitude;
    if (ddeg >= 0.0 && (roundflag & SE_SPLIT_DEG_NAKSHATRA))
        integral /= 13.33333333333333;
    else if (!(roundflag & SE_SPLIT_DEG_KEEP_DEG) && (roundflag & SE_SPLIT_DEG_ZODIACAL))
        integral /= 30.0;
    if (capi_check_range(integral < (double) INT32_MAX + 1.0,
                         "angle is outside the safe split-degree range") < 0)
        return NULL;
    swe_split_deg(ddeg, (int32) roundflag, &degrees, &minutes, &seconds,
                  &fraction, &sign);
    return Py_BuildValue("iiidi", (int) degrees, (int) minutes, (int) seconds,
                         fraction, (int) sign);
}
