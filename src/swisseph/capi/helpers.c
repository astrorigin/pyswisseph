/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

#include <ctype.h>
#include <errno.h>
#include <limits.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <sweph.h>

static PyObject *
capi_decode_serr(const char *serr)
{
    return PyUnicode_DecodeUTF8(serr, (Py_ssize_t) strlen(serr), "surrogateescape");
}

static int
capi_check_range(int valid, const char *message)
{
    if (!valid) {
        PyErr_SetString(PyExc_ValueError, message);
        return -1;
    }
    return 0;
}

/* swe_revjul casts the resulting year to int. Leave room for the
 * Gregorian correction and for the caller's day adjustment. */
static int
capi_check_calendar_jd(double jd)
{
    return capi_check_range(
        jd >= swe_julday(INT_MIN + 2, 1, 1, 0, SE_GREG_CAL) &&
        jd <= swe_julday(INT_MAX - 2, 1, 1, 0, SE_JUL_CAL),
        "Julian day is outside the safe calendar conversion range");
}

static int
capi_check_ephemeris_jd(double jd)
{
    /* Ephemeris file selection converts the date to integer calendar
     * fields. Use 365 days per year and leave room for the calendar
     * epoch, time-scale offsets and intermediate search dates. */
    const double limit = 365.0 * (INT_MAX - 10000.0);
    return capi_check_range(fabs(jd) <= limit,
                            "Julian day is outside the safe ephemeris range");
}

static int
capi_check_heliacal_jd(double jd)
{
    /* The rise/set code casts the day itself to int. Leave room for a
     * long search (up to a million synodic periods of at most 780 days)
     * plus intermediate shifts around those dates. */
    const double margin = 1000000000.0;
    return capi_check_range(jd >= INT_MIN + margin && jd <= INT_MAX - margin,
                            "Julian day is outside the safe heliacal range");
}

static int
capi_check_crossing(double angle, double jd, int flags, int incompatible)
{
    if (capi_check_ephemeris_jd(jd) < 0)
        return -1;
    return capi_check_range(
        isfinite(angle) &&
        !(flags & (SEFLG_XYZ | SEFLG_RADIANS | incompatible)),
        "crossing requires finite inputs and compatible angular flags in degrees");
}

/* Match the prefix copied by libswe before DeterObject. Return one for a
 * positive asteroid prefix, zero otherwise, or minus one on error. */
static int
capi_heliacal_asteroid_prefix(const char *name, size_t length)
{
    char prefix[AS_MAXCH];
    char *end;
    long number;

    memcpy(prefix, name, length);
    prefix[length] = '\0';
    errno = 0;
    number = strtol(prefix, &end, 10);
    if (capi_check_range(end == prefix ||
        (errno != ERANGE && number >= INT_MIN && number <= INT_MAX - SE_AST_OFFSET),
        "objectname has an unsafe numeric prefix") < 0)
        return -1;
    return end != prefix && number > 0;
}

static int
capi_check_star_number(const char *name, Py_ssize_t length)
{
    /* Match fixstar_format_search_name before libswe calls atoi(). It
     * truncates to SWI_STAR_LENGTH bytes and removes ASCII spaces. */
    int number = 0;
    for (Py_ssize_t i = 0; i < length && i < SWI_STAR_LENGTH; i++) {
        if (name[i] == ' ')
            continue;
        if (name[i] < '0' || name[i] > '9')
            break;
        int digit = name[i] - '0';
        if (number > (INT_MAX - digit) / 10) {
            PyErr_SetString(PyExc_ValueError, "star number exceeds the C integer range");
            return -1;
        }
        number = number * 10 + digit;
    }
    return 0;
}

static int
capi_astro_models_string(PyObject *model_obj, char samod[AS_MAXCH])
{
    PyObject *encoded;
    char *input, *start, *end;
    Py_ssize_t length;
    static const int limits[NSE_MODELS] = {
        SEMOD_NDELTAT, SEMOD_NPREC, SEMOD_NPREC, SEMOD_NNUT,
        SEMOD_NBIAS, SEMOD_NJPLHOR, SEMOD_NJPLHORA, SEMOD_NSIDT
    };

    encoded = PyUnicode_AsASCIIString(model_obj);
    if (encoded == NULL)
        return -1;
    if (PyBytes_AsStringAndSize(encoded, &input, &length) < 0) {
        Py_DECREF(encoded);
        return -1;
    }
    if (length >= AS_MAXCH || memchr(input, '\0', (size_t) length) != NULL) {
        Py_DECREF(encoded);
        PyErr_SetString(PyExc_ValueError, "samod contains NUL or exceeds 255 bytes");
        return -1;
    }
    memcpy(samod, input, (size_t) length);
    samod[length] = '\0';
    Py_DECREF(encoded);
    if (isdigit((unsigned char) samod[0])) {
        start = samod;
        for (int i = 0; i < NSE_MODELS; i++) {
            long value;
            errno = 0;
            value = strtol(start, &end, 10);
            if (errno == ERANGE || value < 0 || value > limits[i]) {
                PyErr_SetString(PyExc_ValueError, "samod contains an invalid numeric model");
                return -1;
            }
            start = strchr(start, ',');
            if (start == NULL)
                break;
            start++;
        }
    }
    return 0;
}

static int
capi_sequence_to_doubles(
    PyObject *sequence,
    Py_ssize_t length,
    double *values,
    const char *function_name,
    const char *argument_name
)
{
    PyObject *items;
    Py_ssize_t i;

    if (!PySequence_Check(sequence)) {
        PyErr_Format(
            PyExc_TypeError,
            "swisseph.capi.%s: %s is not a sequence",
            function_name,
            argument_name
        );
        return -1;
    }

    items = PySequence_Fast(sequence, "expected a sequence");
    if (items == NULL) {
        return -1;
    }

    if (PySequence_Fast_GET_SIZE(items) < length) {
        PyErr_Format(
            PyExc_TypeError,
            "swisseph.capi.%s: %s must contain at least %zd items",
            function_name,
            argument_name,
            length
        );
        Py_DECREF(items);
        return -1;
    }

    for (i = 0; i < length; i++) {
        PyObject *item = PySequence_Fast_GET_ITEM(items, i);

        if (!PyNumber_Check(item)) {
            PyErr_Format(
                PyExc_TypeError,
                "swisseph.capi.%s: %s[%zd] is not a number",
                function_name,
                argument_name,
                i
            );
            Py_DECREF(items);
            return -1;
        }

        values[i] = PyFloat_AsDouble(item);
        if (values[i] == -1.0 && PyErr_Occurred()) {
            Py_DECREF(items);
            return -1;
        }
    }

    Py_DECREF(items);
    return 0;
}

static int
capi_heliacal_arrays(PyObject *geo_obj, PyObject *atm_obj, PyObject *obs_obj,
                     double *geo, double *atm, double *obs, double jd,
                     const char *function)
{
    PyObject *objects[] = {geo_obj, atm_obj, obs_obj};
    double *values[] = {geo, atm, obs};
    const int lengths[] = {3, 4, 6};
    const char *names[] = {"dgeo", "datm", "dobs"};

    if (capi_check_heliacal_jd(jd) < 0)
        return -1;
    for (int i = 0; i < 3; i++) {
        if (capi_sequence_to_doubles(objects[i], lengths[i], values[i],
                                     function, names[i]) < 0)
            return -1;
        for (int j = 0; j < lengths[i]; j++) {
            if (!isfinite(values[i][j])) {
                PyErr_Format(PyExc_ValueError, "%s[%d] must be finite", names[i], j);
                return -1;
            }
        }
    }
    /* The fast rise/set routine shifts the trial date by longitude. */
    return capi_check_heliacal_jd(jd - geo[0] / 360.0);
}
