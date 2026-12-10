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

/* SWE-002: swe_revjul casts the resulting year to int. Leave room for
 * the Gregorian correction and for the caller's day adjustment. */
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
    /* SWE-002: swi_gen_filename reaches swe_revjul during file selection.
     * A finite JD can still exceed the integer year range. Use 365 days
     * per year and leave room for the epoch, offsets and search steps. */
    const double limit = 365.0 * (INT_MAX - 10000.0);
    return capi_check_range(fabs(jd) <= limit,
                            "Julian day is outside the safe ephemeris range");
}

static int
capi_check_heliacal_jd(double jd)
{
    /* SWE-002: calc_rise_and_set casts the day itself to int. Leave room for a
     * long search (up to a million synodic periods of at most 780 days)
     * plus intermediate shifts around those dates. */
    const double margin = 1000000000.0;
    return capi_check_range(jd >= INT_MIN + margin && jd <= INT_MAX - margin,
                            "Julian day is outside the safe heliacal range");
}

/* SWE-010: The SE_ECL_NUT branch only writes four values, while the
 * three-point speed code reads the other position slots. */
static int
capi_check_ecl_nut_speed(int flags, int normalize_first)
{
    /* SWE-010: UT and planetocentric callers run plaus_iflag first.
     * TRUEPOS then sets NOABERR before swecalc_1 decides on speed.
     * The direct TT path decides before that normalization. */
    if (normalize_first && (flags & SEFLG_TRUEPOS))
        flags |= SEFLG_NOABERR;

    /* SPEED overrides SPEED3, but topocentric SPEED with aberration
     * still uses three samples. Checking SPEED3 alone misses that path. */
    int speed = flags & SEFLG_SPEED;
    int three_point = speed
        ? (flags & SEFLG_TOPOCTR) && !(flags & SEFLG_NOABERR)
        : (flags & SEFLG_SPEED3) != 0;

    return capi_check_range(!three_point,
        "SE_ECL_NUT cannot safely use three-point speed calculation");
}

/* SWE-019: Phenomena and rise/set code index pla_diam[] and mag_elem[] with
 * the raw body number. swe_calc accepts SE_ECL_NUT (-1), so it reaches those
 * tables and reads before their start. Other negative numbers are rejected
 * by swe_calc first, and larger numbers are bounds-checked by libswe. */
static int
capi_check_not_ecl_nut(int body, const char *message)
{
    return capi_check_range(body != SE_ECL_NUT, message);
}

/* SWE-019: Rise or set without SE_BIT_DISC_CENTER reads pla_diam[ipl].
 * Transits and star names do not reach it. Gauquelin methods 4 and 5
 * reach it through swe_rise_trans without the disc-center bit. */
static int
capi_check_rise_body(int body, int rsmi, const char *starname)
{
    if ((starname != NULL && *starname != '\0') ||
        (rsmi & (SE_CALC_MTRANSIT | SE_CALC_ITRANSIT | SE_BIT_DISC_CENTER)))
        return 0;
    return capi_check_not_ecl_nut(body,
        "SE_ECL_NUT is not supported for rise or set without SE_BIT_DISC_CENTER");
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

static int
capi_check_helio_cross_body(int body)
{
    /* SWE-011 in BUGS.txt: x[3] is nutation for SE_ECL_NUT and may be zero.
     * For the Sun block, swecalc_1 remaps the ID after the solver has
     * checked for SE_SUN, so the solver can divide by the Sun's zero speed.
     * Raw planetary moon file testing has no supported orbit in this block. */
    if (capi_check_range(body != SE_ECL_NUT,
            "SE_ECL_NUT is not supported for heliocentric crossings") < 0)
        return -1;
    return capi_check_range(
        body < SE_PLMOON_OFFSET || body >= SE_PLMOON_OFFSET + 100,
        "body identifiers 9000 to 9099 are not supported for heliocentric crossings");
}

/* SWE-004: Match the prefix seen by DeterObject. Its atoi result must fit
 * even after adding SE_AST_OFFSET. Return one for a positive asteroid
 * prefix, zero otherwise, or minus one on error. */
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

/* SWE-017: occultation paths calculate the target and Moon in the same
 * frame, then eclipse_where() normalizes their separation. The Moon and
 * 9nxx identifiers remapped to it produce a zero-length vector. A nonempty
 * star name selects swe_fixstar() instead of the numerical body. */
static int
capi_check_occultation_body(int body, Py_ssize_t star_length)
{
    int moon_first = SE_PLMOON_OFFSET + SE_MOON * 100;

    if (star_length == 0 &&
        (body == SE_MOON || (body >= moon_first && body < moon_first + 100))) {
        PyErr_SetString(PyExc_ValueError,
                        "the Moon cannot be occulted by itself");
        return -1;
    }
    return 0;
}

static int
capi_check_star_number(const char *name, Py_ssize_t length)
{
    /* SWE-004: Match fixstar_format_search_name before the native atoi.
     * Truncation and removal of ASCII spaces can change the numeric prefix,
     * so checking the original string would miss some overflows. */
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

/* Longest array a CAPI function reads through capi_sequence_to_doubles
 * (ascmc of swe_houses_armc and swe_houses_armc_ex2 has 10 items). */
#define CAPI_SEQUENCE_MAX 16

/* Sequence convention: at least *length* items; only those are requested
 * from the object's iterator and converted.
 *
 * Memory safety. Converting an item can run Python code (__float__,
 * __index__) that mutates the caller's container. The previous version
 * read a list in place through PySequence_Fast with borrowed references
 * and a length checked once: a __float__ that cleared the list made the
 * next read go past its end (segfault). Here every item is first taken
 * from an iterator into an owned reference, and only then converted: a
 * list iterator checks its bounds at each step, and the owned references
 * keep the items alive whatever the conversion does to the container.
 * This fixes which objects are converted, not their values: a conversion
 * may still change the state of a later item. Taking only the prefix also
 * avoids copying a long sequence in full.
 *
 * PySequence_Check is kept, so the accepted types do not change. It is
 * true for a type with item access (sq_item; any __getitem__ in a Python
 * class) except dict and its subclasses: generators, sets, dict views and
 * MappingProxyType are rejected, but str, bytes, bytearray and mappings
 * such as UserDict pass (their iteration gives characters, byte values or
 * keys; only numbers are then converted). */
static int
capi_sequence_to_doubles(
    PyObject *sequence,
    Py_ssize_t length,
    double *values,
    const char *function_name,
    const char *argument_name
)
{
    PyObject *items[CAPI_SEQUENCE_MAX];
    PyObject *iterator;
    Py_ssize_t count = 0;
    Py_ssize_t i;
    int failed;
    int status = -1;

    if (length < 0 || length > CAPI_SEQUENCE_MAX) {
        PyErr_Format(
            PyExc_SystemError,
            "swisseph.capi.%s: %s: unsupported length %zd",
            function_name,
            argument_name,
            length
        );
        return -1;
    }

    if (!PySequence_Check(sequence)) {
        PyErr_Format(
            PyExc_TypeError,
            "swisseph.capi.%s: %s is not a sequence",
            function_name,
            argument_name
        );
        return -1;
    }

    iterator = PyObject_GetIter(sequence);
    if (iterator == NULL) {
        return -1;
    }
    while (count < length) {
        PyObject *item = PyIter_Next(iterator);

        if (item == NULL) {
            break;
        }
        items[count++] = item;
    }
    /* Record an iteration error before releasing the iterator, which may
     * run finalizers. */
    failed = PyErr_Occurred() != NULL;
    Py_DECREF(iterator);
    if (failed) {
        goto done;
    }

    if (count < length) {
        PyErr_Format(
            PyExc_TypeError,
            "swisseph.capi.%s: %s must contain at least %zd items",
            function_name,
            argument_name,
            length
        );
        goto done;
    }

    for (i = 0; i < length; i++) {
        if (!PyNumber_Check(items[i])) {
            PyErr_Format(
                PyExc_TypeError,
                "swisseph.capi.%s: %s[%zd] is not a number",
                function_name,
                argument_name,
                i
            );
            goto done;
        }

        values[i] = PyFloat_AsDouble(items[i]);
        if (values[i] == -1.0 && PyErr_Occurred()) {
            goto done;
        }
    }
    status = 0;

done:
    for (i = 0; i < count; i++) {
        Py_DECREF(items[i]);
    }
    return status;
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
    /* SWE-002: calc_rise_and_set casts the longitude-shifted date as well. */
    return capi_check_heliacal_jd(jd - geo[0] / 360.0);
}
