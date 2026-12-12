# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Positions of planets, fixed stars, nodes and apsides; orbital
elements and planetary phenomena."""

from __future__ import annotations

from typing import SupportsIndex
import operator as _operator

from . import capi as _capi
from . import constants
from . import types
from .types import FloatLike
from ._errors import SwissEphemerisError
from ._validation import (
    _finite_float,
)


def _calculation_coordinates(
    body: int,
    flags: int,
    values: types._RawCoordinates,
) -> (
    types.PositionCoordinates | types.ObliquityNutation | types._RawCoordinates
):
    if body == _capi.SE_ECL_NUT:
        # SWE-010: these bits can expose stale saved positions or nutation.
        if flags & (
            _capi.SEFLG_XYZ | _capi.SEFLG_EQUATORIAL | _capi.SEFLG_NONUT
        ):
            return values
        return types.ObliquityNutation(values[0], values[1], values[2], values[3])
    return _position_type(flags)(*values)


def _position_type(
    flags: int, *, fixed_star: bool = False
) -> type[types.PositionCoordinates]:
    if flags & _capi.SEFLG_XYZ:
        return types.CartesianCoordinates
    if flags & _capi.SEFLG_EQUATORIAL:
        # Fixed-star sidereal algorithms can change the angular origin.
        if not (fixed_star and flags & _capi.SEFLG_SIDEREAL):
            return types.EquatorialCoordinates
    return types.SphericalCoordinates


def calc(
    tjd_et: FloatLike,
    body: SupportsIndex,
    flags: SupportsIndex = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> types.CalculationResult:
    """Compute the position and speed of a celestial body.

    :Args: float tjd_et, int body, int flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param float tjd_et: Julian day in Terrestrial Time (TT), historically
        called Ephemeris Time (ET). This is not a Julian day in Universal
        Time. Use :func:`swisseph.calc_ut` for Universal Time, or add Delta T
        before calling ``calc``.
    :Param int body: Swiss Ephemeris body number. Constants in
        :mod:`swisseph.constants` identify planets, the Moon, lunar nodes,
        apsides, and other predefined bodies. Numbered asteroids use
        ``SE_AST_OFFSET + minor_planet_number``. ``SE_ECL_NUT`` requests
        obliquity and nutation rather than a body position.
    :Param int flags: Bit mask composed from ``SEFLG_*`` constants. It
        selects the ephemeris, reference center, coordinate system, equinox,
        apparent or true position, angular unit, and whether speed is
        calculated. The default explicitly requests the Swiss Ephemeris and
        high-precision speed. The mask is passed to libswe without
        Python-side validation; consult the returned flags to determine what
        was actually applied.
    :Return: A tuple ``(return_flags, coordinates, message)`` containing:

        * ``coordinates``: usually six values. For polar ecliptic output
          these are longitude, latitude, distance, speed in longitude,
          speed in latitude, and radial speed. Angular positions are in
          degrees and angular speeds in degrees per day, or radians and
          radians per day with ``SEFLG_RADIANS``. Distances are in AU and
          radial speeds are in AU per day. Without a speed flag, the final three
          values are zero.
        * ``return_flags``: the non-negative flag mask returned by libswe.
          It describes the calculation actually performed and can differ
          from *flags*, for example after an ephemeris fallback or
          correction of incompatible options.
        * ``message``: the exact warning returned by libswe, or an empty
          string. A warning does not cause an exception because the
          calculation succeeded.

        With ``SEFLG_EQUATORIAL``, the first two coordinates are right
        ascension and declination and the corresponding angular speeds
        replace the ecliptic speeds. With ``SEFLG_XYZ``, the six values are
        ``x, y, z, dx, dy, dz`` in astronomical units and astronomical units
        per day.

        Results use :class:`swisseph.types.SphericalCoordinates`,
        :class:`swisseph.types.EquatorialCoordinates` or
        :class:`swisseph.types.CartesianCoordinates`, selected by the
        returned coordinate bits. ``SEFLG_RADIANS`` has no effect on
        Cartesian components, even if the returned mask includes it.

        With ``body == SE_ECL_NUT``, the usual result is
        :class:`swisseph.types.ObliquityNutation` with four angles in
        degrees or radians. Libswe does not compute rates for this
        identifier. The wrapper omits the two unwritten tail slots.
        With ``SEFLG_XYZ``, ``SEFLG_EQUATORIAL`` or effective
        ``SEFLG_NONUT``, it retains a plain six-tuple instead.

    :Rtype: swisseph.types.CalculationResult
    :Raises ValueError: If flags select unsafe three-point speed
        calculation (SWE-010).
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, all six output values, and the exact
        error message.

    CAPI rejects non-finite dates and dates outside the safe calendar
    range for ephemeris calculations with ValueError.

    .. rubric:: Known issues

    SWE-010. Equatorial or Cartesian flags can select zero or stale
    coordinates for SE_ECL_NUT. NONUT, also implied by J2000 and
    SIDEREAL, can leave nutation values from a different date. CAPI blocks
    the unsafe three-point speed path. SEFLG_SPEED overrides SEFLG_SPEED3.
    With SEFLG_TOPOCTR it still selects three-point speed unless
    SEFLG_NOABERR is set.
    """
    body = _operator.index(body)
    return_code, xx, serr = _capi.swe_calc(tjd_et, body, flags)
    if return_code < 0:
        raise SwissEphemerisError("calc", return_code, xx, serr)
    coordinates = _calculation_coordinates(body, return_code, xx)
    return types.CalculationResult(return_code, coordinates, serr)


def calc_pctr(
    tjd_et: FloatLike,
    body: SupportsIndex,
    center: SupportsIndex,
    flags: SupportsIndex = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> types.CalculationResult:
    """Compute the position and speed of a body relative to another body.

    :Args: float tjd_et, int body, int center, int
        flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param float tjd_et: Julian day in Terrestrial Time (TT), historically
        called Ephemeris Time (ET). This is not a Julian day in Universal
        Time. Unlike :func:`swisseph.calc_ut`, libswe provides no
        ``swe_calc_pctr_ut`` variant that converts UT to TT internally.
    :Param int body: Swiss Ephemeris body number of the target object whose
        position is requested. Constants in :mod:`swisseph.constants`
        identify planets, the Moon, planetary moons, lunar factors, and
        other predefined bodies. Numbered asteroids use ``SE_AST_OFFSET +
        minor_planet_number``.
    :Param int center: Swiss Ephemeris body number of the object from which
        *body* is observed. It may be a planet, planetary moon, asteroid, or
        another object supported by libswe, but it must differ from *body*.
    :Param int flags: Bit mask composed from ``SEFLG_*`` constants. It
        selects the ephemeris, coordinate system, equinox, apparent or true
        position, angular unit, and whether speed is calculated. The default
        explicitly requests the Swiss Ephemeris and high-precision speed.
        Because *center* explicitly defines the origin, libswe removes
        ``SEFLG_HELCTR`` and ``SEFLG_BARYCTR``. Use ``SEFLG_RADIANS`` only
        for polar coordinates. For Cartesian coordinates, request
        ``SEFLG_XYZ`` alone or with other compatible flags. Consult both
        the returned flags and message to determine what was applied.
    :Return: A tuple ``(return_flags, coordinates, message)`` containing:

        * ``coordinates``: six floats describing *body* relative to
          *center*. For polar ecliptic coordinates these are longitude,
          latitude, distance, speed in longitude, speed in latitude, and
          speed in distance. Angular positions are in degrees and angular
          speeds in degrees per day unless ``SEFLG_RADIANS`` is active.
          Distances are in astronomical units and radial speeds in
          astronomical units per day. Without ``SEFLG_SPEED``, the final
          three values are zero.
        * ``return_flags``: the non-negative flag mask returned by libswe.
          It can differ from *flags* when libswe removes incompatible
          options. For this function it can retain the requested ephemeris
          flag even after an internal fallback, so it must not be examined
          in isolation.
        * ``message``: the exact warning returned by libswe, or an empty
          string. A warning does not cause an exception because the
          calculation succeeded. In particular, inspect this value for an
          ephemeris fallback even when *return_flags* still contains the
          requested ephemeris flag.

        With ``SEFLG_EQUATORIAL``, the first two coordinates are right
        ascension and declination and the corresponding angular speeds
        replace the ecliptic speeds. With ``SEFLG_XYZ``, the six values are
        ``x, y, z, dx, dy, dz`` in astronomical units and astronomical units
        per day.

        The ordinary result uses the named coordinate types described
        in :func:`swisseph.calc`. For the cases below where coordinate
        semantics are unreliable, it preserves a plain six-tuple.

        The current libswe implementation cannot perform this calculation
        when ``SEFLG_MOSEPH`` is explicitly requested because it requires
        barycentric positions, which the Moshier ephemeris does not provide.

    :Rtype: swisseph.types.CalculationResult
    :Raises ValueError: If *flags* combines ``SEFLG_XYZ`` and
        ``SEFLG_RADIANS`` (SWE-018) or selects unsafe three-point speed
        calculation (SWE-010).
    :Raises OverflowError: If *flags* is outside the signed 32-bit range.
    :Raises SwissEphemerisError: If libswe returns a negative code,
        including when *body* and *center* are identical or the requested
        ephemeris cannot provide the required barycentric positions. The
        exception preserves the code, all six output values, and the exact
        error message.

    CAPI rejects non-finite dates and dates outside the safe calendar
    range for ephemeris calculations with ValueError.

    .. rubric:: Known issues

    SWE-010. The native routine computes obliquity and nutation internally
    even for ordinary bodies. CAPI blocks flags that select three-point
    speed for this step. SEFLG_SPEED overrides SEFLG_SPEED3, but with
    SEFLG_TOPOCTR it still selects three-point speed unless SEFLG_NOABERR or
    SEFLG_TRUEPOS is set.

    SWE-018. Libswe can apply angular scaling to selected Cartesian
    components. If it unexpectedly returns both XYZ and RADIANS, the
    coordinates remain a raw tuple. TOPOCTR can be echoed even though the
    configured terrestrial observer is not applied. SE_ECL_NUT as the
    target or center can feed unrelated data into the relative-position
    calculation. These SE_ECL_NUT cases also return raw tuples.
    """
    body = _operator.index(body)
    center = _operator.index(center)
    flags = _operator.index(flags)
    # Preserve CAPI's integer range check before interpreting any bits.
    if not -(2**31) <= flags < 2**31:
        raise OverflowError("flags must be between -2147483648 and 2147483647")
    cartesian_radians = _capi.SEFLG_XYZ | _capi.SEFLG_RADIANS
    if (flags & cartesian_radians) == cartesian_radians:
        raise ValueError("SEFLG_XYZ and SEFLG_RADIANS cannot be combined in calc_pctr()")
    return_code, xx, serr = _capi.swe_calc_pctr(
        tjd_et,
        body,
        center,
        flags,
    )
    if return_code < 0:
        raise SwissEphemerisError("calc_pctr", return_code, xx, serr)
    # SWE-018: the Cartesian conversion and the pseudo-body operands
    # can produce vectors whose components have no reliable physical units.
    if (
        _capi.SE_ECL_NUT in (body, center)
        or (return_code & cartesian_radians) == cartesian_radians
    ):
        return types.CalculationResult(return_code, xx, serr)
    coordinates = _position_type(return_code)(*xx)
    return types.CalculationResult(return_code, coordinates, serr)


def calc_ut(
    tjd_ut: FloatLike,
    body: SupportsIndex,
    flags: SupportsIndex = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> types.CalculationResult:
    """Compute the position and speed of a celestial body from Universal Time.

    :Args: float tjd_ut, int body, int flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param float tjd_ut: Julian day in Universal Time (UT). Libswe computes
        Delta T internally and evaluates the ephemeris in Terrestrial Time.
        Use :func:`swisseph.calc` instead when the input is already
        expressed in Terrestrial Time (TT), historically called Ephemeris
        Time (ET).
    :Param int body: Swiss Ephemeris body number. Constants in
        :mod:`swisseph.constants` identify planets, the Moon, lunar nodes,
        apsides, and other predefined bodies. Numbered asteroids use
        ``SE_AST_OFFSET + minor_planet_number``. ``SE_ECL_NUT`` requests
        obliquity and nutation rather than a body position.
    :Param int flags: Bit mask composed from ``SEFLG_*`` constants. It
        selects the ephemeris, reference center, coordinate system, equinox,
        apparent or true position, angular unit, and whether speed is
        calculated. The default explicitly requests the Swiss Ephemeris and
        high-precision speed. The mask is passed to libswe without
        Python-side validation; consult the returned flags to determine what
        was actually applied.
    :Return: A tuple ``(return_flags, coordinates, message)`` containing:

        * ``coordinates``: usually six values. For polar ecliptic output
          these are longitude, latitude, distance, speed in longitude,
          speed in latitude, and radial speed. Angular positions are in
          degrees and angular speeds in degrees per day, or radians and
          radians per day with ``SEFLG_RADIANS``. Distances are in AU and
          radial speeds are in AU per day. Without a speed flag, the final three
          values are zero.
        * ``return_flags``: the non-negative flag mask returned by libswe.
          It describes the calculation actually performed and can differ
          from *flags*, for example after an ephemeris fallback or
          correction of incompatible options.
        * ``message``: the exact warning returned by libswe, or an empty
          string. A warning does not cause an exception because the
          calculation succeeded.

        With ``SEFLG_EQUATORIAL``, the first two coordinates are right
        ascension and declination and the corresponding angular speeds
        replace the ecliptic speeds. With ``SEFLG_XYZ``, the six values are
        ``x, y, z, dx, dy, dz`` in astronomical units and astronomical units
        per day.

        Results use :class:`swisseph.types.SphericalCoordinates`,
        :class:`swisseph.types.EquatorialCoordinates` or
        :class:`swisseph.types.CartesianCoordinates`, selected by the
        returned coordinate bits. ``SEFLG_RADIANS`` has no effect on
        Cartesian components, even if the returned mask includes it.

        With ``body == SE_ECL_NUT``, the usual result is
        :class:`swisseph.types.ObliquityNutation` with four angles in
        degrees or radians. Libswe does not compute rates for this
        identifier. The wrapper omits the two unwritten tail slots.
        With ``SEFLG_XYZ``, ``SEFLG_EQUATORIAL`` or effective
        ``SEFLG_NONUT``, it retains a plain six-tuple instead.

    :Rtype: swisseph.types.CalculationResult
    :Raises ValueError: If flags select unsafe three-point speed
        calculation (SWE-010).
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, all six output values, and the exact
        error message.

    CAPI rejects non-finite dates and dates outside the safe calendar
    range for ephemeris calculations with ValueError.

    .. rubric:: Known issues

    SWE-010. Equatorial or Cartesian flags can select zero or stale
    coordinates for SE_ECL_NUT. NONUT, also implied by J2000 and
    SIDEREAL, can leave nutation values from a different date. CAPI blocks
    the unsafe three-point speed path. SEFLG_SPEED overrides SEFLG_SPEED3.
    With SEFLG_TOPOCTR it still selects three-point speed unless
    SEFLG_NOABERR or SEFLG_TRUEPOS is set.
    """
    body = _operator.index(body)
    return_code, xx, serr = _capi.swe_calc_ut(tjd_ut, body, flags)
    if return_code < 0:
        raise SwissEphemerisError("calc_ut", return_code, xx, serr)
    coordinates = _calculation_coordinates(body, return_code, xx)
    return types.CalculationResult(return_code, coordinates, serr)


def fixstar(
    star: str,
    tjd_et: FloatLike,
    flags: SupportsIndex = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> types.FixedStarResult:
    """Calculate the position and daily motion of a fixed star.

    :Args: str star, float tjd_et, int flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param str star: Search key for a fixed star. A traditional name is
        matched by prefix, ignoring spaces and case. A leading comma selects
        a case-sensitive nomenclature designation, for example ``,alTau``. A
        positive decimal number selects a non-comment catalogue line. The
        UTF-8 encoding must contain no NUL and fit within twice
        ``SE_MAX_STNAME`` bytes. Libswe has built-in records for some stars;
        otherwise it searches ``sefstars.txt`` in the ephemeris path,
        falling back to the older ``fixstars.cat``. Configure the ephemeris
        path before looking up a catalogue entry.
    :Param float tjd_et: Julian day in Terrestrial Time (TT), historically
        called Ephemeris Time (ET), not Universal Time.
    :Param int flags: Bit mask of ``SEFLG_*`` constants selecting the
        ephemeris, reference center, coordinates, equinox, angular units and
        speed. The default requests Swiss Ephemeris and speed. The mask is
        passed to libswe unchanged; barycentric positions are not
        implemented.
    :Return: ``(return_code, coordinates, star_name, message)``.
        ``coordinates`` contains six floats: ecliptic longitude, latitude
        and distance, followed by their daily rates. Angles and angular
        rates are in degrees and degrees per day unless ``SEFLG_RADIANS`` is
        active; distance and radial rate are in astronomical units and AU
        per day. With ``SEFLG_EQUATORIAL`` the angles are right ascension
        and declination; with ``SEFLG_XYZ`` the values are x, y, z and their
        rates in AU and AU per day. Daily motion includes proper motion and
        effects such as precession, nutation, aberration and parallax.
        ``star_name`` is the returned traditional name and designation
        separated by a comma. ``return_code`` is the non-negative value
        returned by libswe; its current implementation returns the requested
        *flags*, which does not guarantee the flags actually used.
        ``message`` is the exact diagnostic text, or an empty string. Returned
        text uses UTF-8 with surrogateescape.

    Coordinates use the named layouts in :func:`swisseph.calc`.
    Cartesian axes stay in AU even with RADIANS. The combination of
    SIDEREAL and EQUATORIAL in polar output uses generic spherical
    longitude and latitude because the longitude origin depends on the
    configured sidereal mode. Libswe zeros rates without SEFLG_SPEED;
    SEFLG_SPEED3 alone does not request fixed-star output rates.

    :Rtype: swisseph.types.FixedStarResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, coordinates and message in
        ``return_code``, ``xx`` and ``serr``, and the returned star name in
        ``star``.
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If *star* contains NUL or exceeds the CAPI byte
        limit.
    :Raises OverflowError: If conversion to a C numeric type overflows.

    CAPI rejects non-finite dates and dates outside the safe calendar
    range for ephemeris calculations with ValueError.
    """
    return_code, star_name, xx, serr = _capi.swe_fixstar(star, tjd_et, flags)
    if return_code < 0:
        error = SwissEphemerisError("fixstar", return_code, xx, serr)
        error.star = star_name
        raise error
    coordinates = _position_type(return_code, fixed_star=True)(*xx)
    return types.FixedStarResult(return_code, coordinates, star_name, serr)


def fixstar2(
    star: str,
    tjd_et: FloatLike,
    flags: SupportsIndex = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> types.FixedStarResult:
    """Calculate a fixed star position using the indexed star catalogue.

    :Args: str star, float tjd_et, int flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param str star: Search key. A traditional name must match fully,
        ignoring case and spaces; append ``%`` for a prefix search, for
        example ``"aldeb%"``. A leading comma selects a case-sensitive
        nomenclature designation such as ``",alTau"``. A positive decimal
        number selects an entry in the list sorted by designation, not a
        catalogue line. Its UTF-8 encoding must contain no NUL and fit
        within twice ``SE_MAX_STNAME`` bytes. Libswe contains some built-in
        stars and otherwise searches ``sefstars.txt`` or the older
        ``fixstars.cat`` on the configured ephemeris path. It caches the
        indexed catalogue in memory; :func:`swisseph.close` releases it and
        a later call reloads it.
    :Param float tjd_et: Julian day in Terrestrial Time (TT), historically
        called Ephemeris Time (ET), not Universal Time.
    :Param int flags: Bit mask of ``SEFLG_*`` constants selecting ephemeris,
        reference center, coordinate system, equinox, angular units and
        speed. The default requests Swiss Ephemeris and speed. The mask is
        passed to libswe unchanged; barycentric positions are not
        implemented.
    :Return: ``(return_code, coordinates, star_name, message)``. The six
        ``coordinates`` are ecliptic longitude, latitude, distance and their
        daily rates. Angles and angular rates are in degrees and degrees per
        day unless ``SEFLG_RADIANS`` is active; distance and radial rate are
        in astronomical units and AU per day. ``SEFLG_EQUATORIAL`` selects
        right ascension and declination; ``SEFLG_XYZ`` selects x, y, z and
        their rates in AU and AU per day. Daily motion includes proper
        motion and effects such as precession, nutation, aberration and
        parallax. ``star_name`` is the traditional name and designation
        separated by a comma. ``return_code`` is the non-negative value
        returned by libswe; its current implementation returns the requested
        *flags*, which does not guarantee the flags actually used.
        ``message`` is the exact diagnostic text or an empty string. Returned
        text uses UTF-8 with surrogateescape.

    Coordinates use the named layouts in :func:`swisseph.calc`.
    Cartesian axes stay in AU even with RADIANS. The combination of
    SIDEREAL and EQUATORIAL in polar output uses generic spherical
    longitude and latitude because the longitude origin depends on the
    configured sidereal mode. Libswe zeros rates without SEFLG_SPEED;
    SEFLG_SPEED3 alone does not request fixed-star output rates.

    :Rtype: swisseph.types.FixedStarResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, coordinates and message in
        ``return_code``, ``xx`` and ``serr``, and the returned star name in
        ``star``.
        A star-not-found message can also mean that libswe could not
        load the catalogue (SWE-021).
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If *star* contains NUL or exceeds the CAPI byte
        limit.
    :Raises OverflowError: If conversion to a C numeric type overflows.

    CAPI rejects non-finite dates and dates outside the safe calendar
    range for ephemeris calculations with ValueError.
    """
    return_code, star_name, xx, serr = _capi.swe_fixstar2(star, tjd_et, flags)
    if return_code < 0:
        error = SwissEphemerisError("fixstar2", return_code, xx, serr)
        error.star = star_name
        raise error
    coordinates = _position_type(return_code, fixed_star=True)(*xx)
    return types.FixedStarResult(return_code, coordinates, star_name, serr)


def fixstar2_mag(star: str) -> types.FixedStarMagnitudeResult:
    """Look up a fixed star's magnitude in the indexed catalogue.

    :Args: str star

    :Param str star: Star search key. A traditional name must match fully,
        ignoring case and spaces; append ``%`` to search by prefix, such as
        ``"aldeb%"``. A leading comma selects a case-sensitive designation
        such as ``",alTau"``. A positive decimal number selects an entry in
        the list sorted by designation, not a line in the catalogue. Its
        UTF-8 encoding must contain no NUL and fit within twice
        ``SE_MAX_STNAME`` bytes. Libswe loads the catalogue from the
        initialized ephemeris path and caches it until
        :func:`swisseph.close` releases it.
    :Return: ``(return_code, magnitude, star_name, message)``. ``magnitude``
        is the catalogue magnitude as a float; ``star_name`` is the returned
        traditional name and designation separated by a comma.
        ``return_code`` is the non-negative code from libswe, currently zero
        on success. ``message`` is the exact diagnostic text or an empty
        string. Returned text uses UTF-8 with surrogateescape. Catalogue
        magnitudes are strictly valid for the year 2000: stellar variability
        and changes in distance are not accounted for. This function
        searches the indexed catalogue, even when a star has a built-in
        record for position calculations.
    :Rtype: swisseph.types.FixedStarMagnitudeResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves ``return_code``, ``serr``, the returned name in
        ``star``, and the returned value in ``magnitude`` and ``xx`` as a
        one-item tuple. Libswe currently returns zero magnitude on error.
        A star-not-found message can also mean that libswe could not
        load the catalogue (SWE-021).
    :Raises TypeError: If *star* is not a string.
    :Raises ValueError: If *star* contains NUL or exceeds the CAPI byte
        limit.
    """
    return_code, star_name, magnitude, serr = _capi.swe_fixstar2_mag(star)
    if return_code < 0:
        error = SwissEphemerisError("fixstar2_mag", return_code, (magnitude,), serr)
        error.star = star_name
        error.magnitude = magnitude
        raise error
    return types.FixedStarMagnitudeResult(return_code, magnitude, star_name, serr)


def fixstar2_ut(
    star: str,
    tjd_ut: FloatLike,
    flags: SupportsIndex = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> types.FixedStarResult:
    """Calculate a fixed star position from Universal Time.

    :Args: str star, float tjd_ut, int flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param str star: Star search key. A traditional name must match fully,
        ignoring case and spaces; append ``%`` for a prefix search such as
        ``"aldeb%"``. A leading comma selects a case-sensitive designation,
        for example ``",alTau"``. A positive decimal number selects an entry
        in the list sorted by designation, not a catalogue line. Its UTF-8
        encoding must contain no NUL and fit within twice ``SE_MAX_STNAME``
        bytes. Libswe contains some built-in stars; otherwise it searches
        the indexed catalogue on the configured ephemeris path. The
        catalogue is cached until :func:`swisseph.close` releases it.
    :Param float tjd_ut: Julian day in Universal Time (UT). Libswe
        calculates Delta T and adds it to this value to obtain Terrestrial
        Time for the position calculation.
    :Param int flags: Bit mask of ``SEFLG_*`` constants selecting ephemeris,
        reference center, coordinates, equinox, angular units and speed. The
        default requests Swiss Ephemeris and speed. Libswe can adjust the
        mask or select a default ephemeris; barycentric positions are not
        implemented.
    :Return: ``(return_code, coordinates, star_name, message)``. The six
        ``coordinates`` are ecliptic longitude, latitude, distance and their
        daily rates. Angles and angular rates are in degrees and degrees per
        day unless ``SEFLG_RADIANS`` is active; distance and radial rate are
        in astronomical units and AU per day. ``SEFLG_EQUATORIAL`` selects
        right ascension and declination; ``SEFLG_XYZ`` selects x, y, z and
        their rates in AU and AU per day. Daily motion includes proper
        motion and effects such as precession, nutation, aberration and
        parallax. ``star_name`` is the traditional name and designation
        separated by a comma. ``return_code`` is the non-negative value
        returned by libswe; it can reflect adjusted flags and does not
        necessarily identify the ephemeris actually used. ``message`` is the
        exact diagnostic text or an empty string. Returned text uses UTF-8 with
        surrogateescape.

    Coordinates use the named layouts in :func:`swisseph.calc`.
    Cartesian axes stay in AU even with RADIANS. The combination of
    SIDEREAL and EQUATORIAL in polar output uses generic spherical
    longitude and latitude because the longitude origin depends on the
    configured sidereal mode. Libswe zeros rates without SEFLG_SPEED;
    SEFLG_SPEED3 alone does not request fixed-star output rates.

    :Rtype: swisseph.types.FixedStarResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, coordinates and message in
        ``return_code``, ``xx`` and ``serr``, and the returned star name in
        ``star``.
        A star-not-found message can also mean that libswe could not
        load the catalogue (SWE-021).
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If *star* contains NUL or exceeds the CAPI byte
        limit.
    :Raises OverflowError: If conversion to a C numeric type overflows.

    CAPI rejects non-finite dates and dates outside the safe calendar
    range for ephemeris calculations with ValueError.
    """
    return_code, star_name, xx, serr = _capi.swe_fixstar2_ut(star, tjd_ut, flags)
    if return_code < 0:
        error = SwissEphemerisError("fixstar2_ut", return_code, xx, serr)
        error.star = star_name
        raise error
    coordinates = _position_type(return_code, fixed_star=True)(*xx)
    return types.FixedStarResult(return_code, coordinates, star_name, serr)


def fixstar_mag(star: str) -> types.FixedStarMagnitudeResult:
    """Look up a fixed star's magnitude in the catalogue.

    :Args: str star

    :Param str star: Star search key. A traditional name matches by prefix,
        ignoring case and spaces; for example,
        ``"aldeb"``. A leading comma selects a case-sensitive designation
        such as ``",alTau"``. A positive decimal number selects an entry in
        the non-comment lines in the catalogue. Its UTF-8
        encoding must contain no NUL and fit within twice ``SE_MAX_STNAME``
        bytes. Libswe searches the catalogue on the initialized ephemeris
        path.
    :Return: ``(return_code, magnitude, star_name, message)``. ``magnitude``
        is the catalogue magnitude as a float; ``star_name`` is the returned
        traditional name and designation separated by a comma.
        ``return_code`` is the non-negative code from libswe, currently zero
        on success. ``message`` is the exact diagnostic text or an empty
        string. Returned text uses UTF-8 with surrogateescape. Catalogue
        magnitudes are strictly valid for the year 2000: stellar variability
        and changes in distance are not accounted for. This function
        searches the catalogue, even when a star has a built-in record for
        position calculations.
    :Rtype: swisseph.types.FixedStarMagnitudeResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves ``return_code``, ``serr``, the returned name in
        ``star``, and the returned value in ``magnitude`` and ``xx`` as a
        one-item tuple. Libswe currently returns zero magnitude on error.
    :Raises TypeError: If *star* is not a string.
    :Raises ValueError: If *star* contains NUL or exceeds the CAPI byte
        limit.
    """
    return_code, star_name, magnitude, serr = _capi.swe_fixstar_mag(star)
    if return_code < 0:
        error = SwissEphemerisError("fixstar_mag", return_code, (magnitude,), serr)
        error.star = star_name
        error.magnitude = magnitude
        raise error
    return types.FixedStarMagnitudeResult(return_code, magnitude, star_name, serr)


def fixstar_ut(
    star: str,
    tjd_ut: FloatLike,
    flags: SupportsIndex = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> types.FixedStarResult:
    """Calculate a fixed star position from Universal Time.

    :Args: str star, float tjd_ut, int flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param str star: Star search key. A traditional name matches by prefix,
        ignoring case and spaces; for example, ``"aldeb"``. A leading comma
        selects a case-sensitive designation, for example ``",alTau"``. A
        positive decimal number selects an entry in the non-comment lines in
        the catalogue. Its UTF-8 encoding must contain no NUL and fit within
        twice ``SE_MAX_STNAME`` bytes. Libswe contains some built-in stars;
        otherwise it searches the catalogue on the configured ephemeris
        path.
    :Param float tjd_ut: Julian day in Universal Time (UT). Libswe
        calculates Delta T and adds it to this value to obtain Terrestrial
        Time for the position calculation.
    :Param int flags: Bit mask of ``SEFLG_*`` constants selecting ephemeris,
        reference center, coordinates, equinox, angular units and speed. The
        default requests Swiss Ephemeris and speed. Libswe can adjust the
        mask or select a default ephemeris; barycentric positions are not
        implemented.
    :Return: ``(return_code, coordinates, star_name, message)``. The six
        ``coordinates`` are ecliptic longitude, latitude, distance and their
        daily rates. Angles and angular rates are in degrees and degrees per
        day unless ``SEFLG_RADIANS`` is active; distance and radial rate are
        in astronomical units and AU per day. ``SEFLG_EQUATORIAL`` selects
        right ascension and declination; ``SEFLG_XYZ`` selects x, y, z and
        their rates in AU and AU per day. Daily motion includes proper
        motion and effects such as precession, nutation, aberration and
        parallax. ``star_name`` is the traditional name and designation
        separated by a comma. ``return_code`` is the non-negative value
        returned by libswe; it can reflect adjusted flags and does not
        necessarily identify the ephemeris actually used. ``message`` is the
        exact diagnostic text or an empty string. Returned text uses UTF-8 with
        surrogateescape.

    Coordinates use the named layouts in :func:`swisseph.calc`.
    Cartesian axes stay in AU even with RADIANS. The combination of
    SIDEREAL and EQUATORIAL in polar output uses generic spherical
    longitude and latitude because the longitude origin depends on the
    configured sidereal mode. Libswe zeros rates without SEFLG_SPEED;
    SEFLG_SPEED3 alone does not request fixed-star output rates.

    :Rtype: swisseph.types.FixedStarResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, coordinates and message in
        ``return_code``, ``xx`` and ``serr``, and the returned star name in
        ``star``.
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If *star* contains NUL or exceeds the CAPI byte
        limit.
    :Raises OverflowError: If conversion to a C numeric type overflows.

    CAPI rejects non-finite dates and dates outside the safe calendar
    range for ephemeris calculations with ValueError.
    """
    return_code, star_name, xx, serr = _capi.swe_fixstar_ut(star, tjd_ut, flags)
    if return_code < 0:
        error = SwissEphemerisError("fixstar_ut", return_code, xx, serr)
        error.star = star_name
        raise error
    coordinates = _position_type(return_code, fixed_star=True)(*xx)
    return types.FixedStarResult(return_code, coordinates, star_name, serr)


def get_orbital_elements(
    tjd_et: FloatLike,
    body: SupportsIndex,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.OrbitalElementsResult:
    """Calculate osculating Kepler elements and orbital periods.

    :Args: float tjd_et, int body, int flags=SEFLG_SWIEPH

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET), rather than Universal Time.
    :Param int body: Swiss Ephemeris object identifier, such as
        ``constants.SE_MARS`` or ``constants.SE_MOON``. For numbered
        asteroids add the catalog number to ``constants.SE_AST_OFFSET``.
        Libswe rejects the Sun, lunar nodes and apsides. For Earth it
        calculates the Earth-Moon barycentre.
    :Param int flags: Bit mask selecting ``SEFLG_SWIEPH`` (the default),
        ``SEFLG_JPLEPH`` or ``SEFLG_MOSEPH``. The center is the Sun by
        default, also selectable with ``SEFLG_HELCTR``. ``SEFLG_BARYCTR``
        selects the solar-system barycentre when the initial geocentric
        distance exceeds 6 AU and the ephemeris supports that center.
        The Moon is geocentric. ``SEFLG_ORBEL_AA``
        includes masses inside the orbit by the Astronomical Almanac method.
        The reference ecliptic is mean J2000. Libswe does not implement the
        documented alternative of the mean ecliptic of date.
    :Return: ``(return_code, elements, message)``. The status code is
        normally zero on success. The message contains any libswe warning,
        including a possible ephemeris fallback, or an empty string.
        Elements is an :class:`swisseph.types.OrbitalElements` tuple with
        native indices 0 through 16. It omits unused indices 17 through
        49 of the 50-slot CAPI buffer.
    :Rtype: swisseph.types.OrbitalElementsResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves it in ``return_code``, all 50 output values in
        ``xx`` and the exact message in ``serr``.
    :Raises TypeError: If *tjd_et* is textual or cannot be converted to a
        real C double, or *body* or *flags* is not an integer.
    :Raises ValueError: If *tjd_et* is outside the safe ephemeris calendar
        range.
    :Raises OverflowError: If *body* or *flags* does not fit in a C int.

    The elements assume an unperturbed two-body orbit. The Moon is strongly
    perturbed and particularly poorly described. Libswe advises against
    using these elements to calculate ephemerides. Periapsis and apoapsis
    positions lie on the orbit, which need not be the ecliptic. Nodes refer
    to mean J2000 and are not precessed to the ecliptic or equator of date.
    Libswe provides swe_nod_aps and swe_nod_aps_ut for ecliptic positions
    of nodes and apsides.
    """
    tjd_et = _finite_float(tjd_et, "tjd_et")

    return_code, elements, message = _capi.swe_get_orbital_elements(
        tjd_et, body, flags
    )
    if return_code < 0:
        raise SwissEphemerisError(
            "get_orbital_elements", return_code, elements, message
        )
    return types.OrbitalElementsResult(
        return_code, types.OrbitalElements(*elements[:17]), message
    )


def get_planet_name(planet: SupportsIndex) -> str:
    """Get the name of a planet, asteroid, or other object.

    :Args: int planet

    :Param int planet: Object identifier. Use constants such as
        ``constants.SE_SUN``, ``constants.SE_MOON``, or
        ``constants.SE_NEPTUNE`` for predefined objects. For a numbered
        asteroid, add its catalog number to ``constants.SE_AST_OFFSET``.
        Planetary moon identifiers use ``constants.SE_PLMOON_OFFSET``.
        Libswe also recognizes predefined asteroid aliases and fictitious
        planet identifiers.
    :Return: The name or other text returned by libswe, decoded as UTF-8.
        For some unknown identifiers libswe returns the decimal identifier.
        If an asteroid or planetary moon file cannot be found, it can return
        a message containing ``not found``.
    :Rtype: str
    :Raises TypeError: If *planet* is not an integer.
    :Raises OverflowError: If *planet* does not fit in a C int.
    :Raises UnicodeDecodeError: If the result is not valid UTF-8.

    Libswe first looks for an asteroid's name in its ephemeris file.
    Asteroids can have a provisional designation there, such as 1968 HB,
    even after receiving a name. In such cases libswe may search
    ``seasnam.txt`` in the ephemeris path for a more recent name. The file
    can be updated from the Minor Planet Center's named asteroid list.
    Each entry contains the catalog number followed by the name. The number
    may be bracketed and the file need not be sorted. Results depend on the
    available files, the ephemeris path and libswe's cached state.
    """
    return _capi.swe_get_planet_name(planet)


def nod_aps(
    tjd_et: FloatLike,
    body: SupportsIndex,
    *,
    method: SupportsIndex = constants.SE_NODBIT_MEAN,
    flags: SupportsIndex = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> types.NodesApsidesResult:
    """Calculate orbital nodes and apsides for a body.

    :Args: float tjd_et, int body, int method=SE_NODBIT_MEAN, int
        flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET).
    :Param int body: Swiss Ephemeris identifier of a planet or the Moon, or
        ``SE_AST_OFFSET`` plus an asteroid catalog number. Libswe rejects
        lunar nodes and apsides and other unsupported identifiers; for the
        Sun it computes points associated with the Earth orbit.
    :Param int method: Keyword-only method bits, default ``SE_NODBIT_MEAN``.
        Zero or MEAN selects mean points for the Moon and Mercury through
        Neptune and osculating points for other supported bodies.
        ``SE_NODBIT_OSCU`` selects osculating points; ``SE_NODBIT_OSCU_BAR``
        uses barycentric osculating orbits for planets beyond Jupiter. MEAN
        combined with OSCU_BAR retains mean
        points where available. Combine ``SE_NODBIT_FOPOINT`` with a method
        to return the second orbital focus instead of the aphelion.
    :Param int flags: Keyword-only calculation flags, default ``SEFLG_SWIEPH
        | SEFLG_SPEED``. As with calc, flags select ephemeris, observer,
        reference frame, coordinate representation and speeds. Results are
        geocentric by default; heliocentric and topocentric flags change the
        observer. ``SEFLG_SPEED`` requests velocity components.
    :Return: ``(code, ascending, descending, periapsis, apoapsis,
        message)``. Each position is a six-float tuple. The fourth position
        is the second focus when FOPOINT is set. Code is 0 on success, not a
        mask of flags; message is the original libswe diagnostic or an empty
        string.

        Each tuple normally contains longitude and latitude in degrees,
        distance in astronomical units (AU), followed by their speeds in
        degrees/day, degrees/day and AU/day. Speeds are zero unless SPEED is
        set. EQUATORIAL replaces longitude and latitude with right ascension
        and declination; RADIANS uses radians and radians/day for angles and
        their rates; XYZ yields Cartesian x, y, z in AU and speeds in
        AU/day. With J2000, points on the ecliptic of date are expressed in
        J2000 coordinates; the flag does not change the plane defining the
        nodes.

    Each of the four vectors uses the named coordinate layouts in
    :func:`swisseph.calc`. This routine selects the layout from the
    requested flags because it returns a status rather than a flag mask.
    Cartesian output uses AU and AU per day even with RADIANS. Without
    SEFLG_SPEED, the rate slots are zero. Earth and the Sun have no
    nodes in this calculation, so their node vectors are zero-filled.

    :Rtype: swisseph.types.NodesApsidesResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the four six-float tuples in ``xx``, the code in
        ``return_code``, and the original message in ``serr``.
    :Raises TypeError: If the date is textual or cannot be converted to a
        real number, or body, flags or method is not an integer.
    :Raises ValueError: If the date is non-finite.
    :Raises OverflowError: If body, flags or method exceeds the C integer
        range.
    """
    tjd_et = _finite_float(tjd_et, "tjd_et")
    body = _operator.index(body)
    flags = _operator.index(flags)
    code, asc, desc, peri, aphe, message = _capi.swe_nod_aps(
        tjd_et, body, flags, method
    )
    positions = (asc, desc, peri, aphe)
    if code < 0:
        raise SwissEphemerisError("nod_aps", code, positions, message)
    position = _position_type(flags)
    return types.NodesApsidesResult(
        code, position(*asc), position(*desc), position(*peri),
        position(*aphe), message,
    )


def nod_aps_ut(
    tjd_ut: FloatLike,
    body: SupportsIndex,
    *,
    method: SupportsIndex = constants.SE_NODBIT_MEAN,
    flags: SupportsIndex = constants.SEFLG_SWIEPH | constants.SEFLG_SPEED,
) -> types.NodesApsidesResult:
    """Calculate orbital nodes and apsides for a body.

    :Args: float tjd_ut, int body, int method=SE_NODBIT_MEAN, int
        flags=SEFLG_SWIEPH|SEFLG_SPEED

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param int body: Swiss Ephemeris identifier of a planet or the Moon, or
        ``SE_AST_OFFSET`` plus an asteroid catalog number. Libswe rejects
        lunar nodes and apsides and other unsupported identifiers; for the
        Sun it computes points associated with the Earth orbit.
    :Param int method: Keyword-only method bits, default ``SE_NODBIT_MEAN``.
        Zero or MEAN selects mean points for the Moon and Mercury through
        Neptune and osculating points for other supported bodies.
        ``SE_NODBIT_OSCU`` selects osculating points; ``SE_NODBIT_OSCU_BAR``
        uses barycentric osculating orbits for planets beyond Jupiter. MEAN
        combined with OSCU_BAR retains mean
        points where available. Combine ``SE_NODBIT_FOPOINT`` with a method
        to return the second orbital focus instead of the aphelion.
    :Param int flags: Keyword-only calculation flags, default ``SEFLG_SWIEPH
        | SEFLG_SPEED``. As with calc, flags select ephemeris, observer,
        reference frame, coordinate representation and speeds. Results are
        geocentric by default; heliocentric and topocentric flags change the
        observer. ``SEFLG_SPEED`` requests velocity components.
    :Return: ``(code, ascending, descending, periapsis, apoapsis,
        message)``. Each position is a six-float tuple. The fourth position
        is the second focus when FOPOINT is set. Code is 0 on success, not a
        mask of flags; message is the original libswe diagnostic or an empty
        string.

        Each tuple normally contains longitude and latitude in degrees,
        distance in astronomical units (AU), followed by their speeds in
        degrees/day, degrees/day and AU/day. Speeds are zero unless SPEED is
        set. EQUATORIAL replaces longitude and latitude with right ascension
        and declination; RADIANS uses radians and radians/day for angles and
        their rates; XYZ yields Cartesian x, y, z in AU and speeds in
        AU/day. With J2000, points on the ecliptic of date are expressed in
        J2000 coordinates; the flag does not change the plane defining the
        nodes.

    Each of the four vectors uses the named coordinate layouts in
    :func:`swisseph.calc`. This routine selects the layout from the
    requested flags because it returns a status rather than a flag mask.
    Cartesian output uses AU and AU per day even with RADIANS. Without
    SEFLG_SPEED, the rate slots are zero. Earth and the Sun have no
    nodes in this calculation, so their node vectors are zero-filled.

    :Rtype: swisseph.types.NodesApsidesResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the four six-float tuples in ``xx``, the code in
        ``return_code``, and the original message in ``serr``.
    :Raises TypeError: If the date is textual or cannot be converted to a
        real number, or body, flags or method is not an integer.
    :Raises ValueError: If the date is non-finite.
    :Raises OverflowError: If body, flags or method exceeds the C integer
        range.
    """
    tjd_ut = _finite_float(tjd_ut, "tjd_ut")
    body = _operator.index(body)
    flags = _operator.index(flags)
    code, asc, desc, peri, aphe, message = _capi.swe_nod_aps_ut(
        tjd_ut, body, flags, method
    )
    positions = (asc, desc, peri, aphe)
    if code < 0:
        raise SwissEphemerisError("nod_aps_ut", code, positions, message)
    position = _position_type(flags)
    return types.NodesApsidesResult(
        code, position(*asc), position(*desc), position(*peri),
        position(*aphe), message,
    )


def orbit_max_min_true_distance(
    tjd_et: FloatLike,
    body: SupportsIndex,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.OrbitalDistanceResult:
    """Calculate maximum, minimum and current orbital distances.

    :Args: float tjd_et, int body, int flags=SEFLG_SWIEPH

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET), at which the osculating
        orbits are calculated.
    :Param int body: Swiss Ephemeris identifier of a planet, the Sun or
        Moon, or ``SE_AST_OFFSET`` plus an asteroid catalog number.
        Unsupported identifiers produce a libswe error. For the Sun, libswe
        uses the Earth-Moon barycentre's orbit; the Moon is handled
        separately using its geocentric orbital elements.
    :Param int flags: Keyword-only ephemeris selection, default
        ``SEFLG_SWIEPH``, optionally combined with ``SEFLG_HELCTR`` or
        ``SEFLG_BARYCTR``. Libswe retains those bits and ignores others.
        With neither center flag, planetary calculations compare the body's
        orbit with that of the Earth-Moon barycentre.
    :Return: ``(code, dmax, dmin, dtrue, message)``. The first two floats
        are estimated maximum and minimum distances, and the third is the
        current distance derived from the osculating elements. All are in
        astronomical units (AU). Code is the libswe status, normally zero on
        success, not a mask of effective flags; message is the original
        warning or an empty string.
    :Rtype: swisseph.types.OrbitalDistanceResult
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        exception preserves the three distances in ``xx``, the status in
        ``return_code`` and the original message in ``serr``.
    :Raises TypeError: If the date is textual or cannot be converted to a
        real number, or body or flags is not an integer.
    :Raises ValueError: If the date is non-finite.
    :Raises OverflowError: If body or flags exceeds the C integer range.

    These extrema describe instantaneous osculating ellipses, not all future
    distances. The geocentric calculation compares all positions on the body
    and Earth-Moon barycentre ellipses. It is relatively expensive, and the
    search can rarely miss the global minimum.
    """
    tjd_et = _finite_float(tjd_et, "tjd_et")
    code, dmax, dmin, dtrue, message = _capi.swe_orbit_max_min_true_distance(
        tjd_et, body, flags
    )
    if code < 0:
        raise SwissEphemerisError(
            "orbit_max_min_true_distance", code, (dmax, dmin, dtrue), message
        )
    return types.OrbitalDistanceResult(code, dmax, dmin, dtrue, message)


def pheno(
    tjd_et: FloatLike,
    body: SupportsIndex,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.PhenomenaResult:
    """Calculate planetary phenomena.

    :Args: float tjd_et, int body, int flags=SEFLG_SWIEPH

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET).
    :Param int body: Swiss Ephemeris identifier of the Sun, Moon, a planet
        or an asteroid (``SE_AST_OFFSET`` plus its catalog number). Libswe
        may reject unsupported bodies or report unavailable ephemeris data.
    :Param int flags: Keyword-only calculation mask, default
        ``SEFLG_SWIEPH``. In addition to ephemeris bits, libswe retains
        ``SEFLG_TRUEPOS``, ``SEFLG_J2000``, ``SEFLG_NONUT``,
        ``SEFLG_NOGDEFL``, ``SEFLG_NOABERR`` and ``SEFLG_TOPOCTR``.
        Topocentric calculations require an observer set with ``set_topo``.
        Although older documentation mentions ``SEFLG_HELCTR``, the current
        implementation masks it out.
    :Return: ``(return_flags, attributes, message)``. The nonnegative mask
        reflects the filtered request with ephemeris bits adjusted from
        the first body calculation. The TT call can omit the implicit
        default ephemeris bit. The mask cannot describe all internal
        calculations. Message is the native diagnostic or an empty string.
        Attributes is a :class:`swisseph.types.PlanetaryPhenomena` tuple
        with native indices 0 through 5. It omits unused indices 6 through
        19 of the 20-slot CAPI buffer.
    :Rtype: swisseph.types.PhenomenaResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves all 20 attributes in ``xx``, the code in
        ``return_code`` and the original message in ``serr``.
    :Raises TypeError: If the date is textual or cannot be converted to a
        real number, or body or flags is not an integer.
    :Raises ValueError: If the date is non-finite or body is ``SE_ECL_NUT`` (SWE-019).
    :Raises OverflowError: If body or flags exceeds the C integer range.
    """
    tjd_et = _finite_float(tjd_et, "tjd_et")
    code, attributes, message = _capi.swe_pheno(tjd_et, body, flags)
    if code < 0:
        raise SwissEphemerisError("pheno", code, attributes, message)
    return types.PhenomenaResult(
        code, types.PlanetaryPhenomena(*attributes[:6]), message
    )


def pheno_ut(
    tjd_ut: FloatLike,
    body: SupportsIndex,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.PhenomenaResult:
    """Calculate planetary phenomena.

    :Args: float tjd_ut, int body, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param int body: Swiss Ephemeris identifier of the Sun, Moon, a planet
        or an asteroid (``SE_AST_OFFSET`` plus its catalog number). Libswe
        may reject unsupported bodies or report unavailable ephemeris data.
    :Param int flags: Keyword-only calculation mask, default
        ``SEFLG_SWIEPH``. In addition to ephemeris bits, libswe retains
        ``SEFLG_TRUEPOS``, ``SEFLG_J2000``, ``SEFLG_NONUT``,
        ``SEFLG_NOGDEFL``, ``SEFLG_NOABERR`` and ``SEFLG_TOPOCTR``.
        Topocentric calculations require an observer set with ``set_topo``.
        Although older documentation mentions ``SEFLG_HELCTR``, the current
        implementation masks it out.
    :Return: ``(return_flags, attributes, message)``. The nonnegative mask
        reflects the filtered request with ephemeris bits adjusted from
        the first body calculation. The TT call can omit the implicit
        default ephemeris bit. The mask cannot describe all internal
        calculations. Message is the native diagnostic or an empty string.
        Attributes is a :class:`swisseph.types.PlanetaryPhenomena` tuple
        with native indices 0 through 5. It omits unused indices 6 through
        19 of the 20-slot CAPI buffer.
    :Rtype: swisseph.types.PhenomenaResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves all 20 attributes in ``xx``, the code in
        ``return_code`` and the original message in ``serr``.
    :Raises TypeError: If the date is textual or cannot be converted to a
        real number, or body or flags is not an integer.
    :Raises ValueError: If the date is non-finite or body is ``SE_ECL_NUT`` (SWE-019).
    :Raises OverflowError: If body or flags exceeds the C integer range.
    """
    tjd_ut = _finite_float(tjd_ut, "tjd_ut")
    code, attributes, message = _capi.swe_pheno_ut(tjd_ut, body, flags)
    if code < 0:
        raise SwissEphemerisError("pheno_ut", code, attributes, message)
    return types.PhenomenaResult(
        code, types.PlanetaryPhenomena(*attributes[:6]), message
    )
