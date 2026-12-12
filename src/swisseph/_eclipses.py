# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Solar and lunar eclipses and lunar occultations."""

from __future__ import annotations

from collections.abc import Iterable
from typing import SupportsIndex
import operator as _operator
import warnings as _warnings

from . import capi as _capi
from . import constants
from . import types
from .types import FloatLike
from ._errors import SwissEphemerisError
from ._validation import (
    _STAR_BODY_PLACEHOLDER,
    _check_geopos,
    _finite_float,
    _float_items,
    _geopos_items,
    _real_float,
)


def _eclipse_geopos(geopos: Iterable[FloatLike]) -> tuple[float, ...]:
    geopos = _float_items(_geopos_items(geopos), "geopos")
    _check_geopos(geopos, altitude=True)
    return geopos


def lun_eclipse_how(
    tjd_ut: FloatLike,
    geopos: Iterable[FloatLike] | None = None,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.LunarEclipseCircumstances:
    """Calculate lunar eclipse attributes at a given Universal Time.

    :Args: float tjd_ut, sequence or None geopos=None, int
        flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param geopos: None, the default, for geocentric attributes, or a
        sequence or other iterable of at least three finite numbers:
        geographic longitude in degrees east positive, latitude in degrees
        north positive from -90 through 90, and altitude in meters above sea
        level from -500 through 25000. Extra items are ignored. A supplied
        position also gives the Moon's azimuth and altitudes.
    :Type geopos: iterable of float or None
    :Param int flags: Keyword-only ephemeris flag mask, defaulting to
        ``SEFLG_SWIEPH``. Libswe removes ``SEFLG_TOPOCTR`` and the JPL
        Horizons approximation flags when calculating eclipse attributes.
    :Return: ``(return_flags, attributes, message)``. Flags identify a total,
        partial or penumbral eclipse. Zero means no eclipse or, at a
        supplied site, that the Moon is at or below the horizon. Attributes
        is a :class:`swisseph.types.LunarEclipseAttributes` with eleven values
        from the 20-slot CAPI buffer, including when flags are zero.
        Reserved indices 2 and 3 retain their native values.
    :Rtype: swisseph.types.LunarEclipseCircumstances
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        exception preserves the status, all attributes in ``xx``, and the
        original message in ``serr``.
    :Raises TypeError: If an argument has an incompatible type or *geopos*
        has fewer than three items.
    :Raises ValueError: If time or a geographic coordinate is non-finite,
        latitude is outside [-90, 90], or altitude is outside [-500, 25000].
    :Raises OverflowError: If an argument exceeds its C type range.

    Libswe may change the current tidal acceleration. When a position is
    supplied, libswe sets the current topocentric position and does not
    restore it, including if a later calculation fails.
    """
    tjd_ut = _finite_float(tjd_ut, "tjd_ut")
    if geopos is not None:
        geopos = _eclipse_geopos(geopos)
    code, attributes, message = _capi.swe_lun_eclipse_how(tjd_ut, flags, geopos)
    if code < 0:
        raise SwissEphemerisError("lun_eclipse_how", code, attributes, message)
    return types.LunarEclipseCircumstances(
        code, types.LunarEclipseAttributes(*attributes[:11]),
        message,
    )


def lun_eclipse_when(
    tjd_start: FloatLike,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
    eclipse_type: SupportsIndex = 0,
    backwards: bool = False,
) -> types.LunarEclipseSearchResult:
    """Search globally for a lunar eclipse.

    :Args: float tjd_start, int flags=SEFLG_SWIEPH, int eclipse_type=0, bool
        backwards=False

    :Param float tjd_start: Finite starting Julian day in Universal Time
        (UT).
        CAPI checks the derived signed integer lunation index.
    :Param int flags: Keyword-only ephemeris flag mask, default
        ``SEFLG_SWIEPH``. Libswe retains the ephemeris selection bits.
    :Param int eclipse_type: Keyword-only mask selecting ``SE_ECL_TOTAL``,
        ``SE_ECL_PARTIAL`` and/or ``SE_ECL_PENUMBRAL``. Zero, the default,
        searches all three types. Annular lunar eclipses do not exist.
    :Param bool backwards: Keyword-only search direction. False, the
        default, searches forward; True searches backward.
    :Return: ``(return_flags, julian_days, message)``. Flags identify a total,
        partial or penumbral eclipse. The
        :class:`swisseph.types.LunarEclipseTimes` contains eight values in
        UT from the 10-slot CAPI buffer. Zero indicates an unavailable
        phase. Reserved index 1 retains its native value. The diagnostic
        is preserved.
    :Rtype: swisseph.types.LunarEclipseSearchResult
    :Raises SwissEphemerisError: If libswe returns a negative code. Its
        status, ten output values and message remain in ``return_code``,
        ``xx`` and ``serr`` respectively.
    :Raises TypeError: If an argument has an incompatible type or
        *backwards* is not a bool.
    :Raises ValueError: If *tjd_start* is non-finite or *eclipse_type* is
        not zero or a combination of the three lunar eclipse type flags.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe can update its tidal acceleration and report ephemeris fallback
    warnings. This search is global and does not test visibility at a site.
    """
    tjd_start = _real_float(tjd_start, "tjd_start must be a real number")
    eclipse_type = _operator.index(eclipse_type)
    allowed = constants.SE_ECL_TOTAL | constants.SE_ECL_PARTIAL | constants.SE_ECL_PENUMBRAL
    if eclipse_type < 0 or eclipse_type & ~allowed:
        raise ValueError("eclipse_type must contain only lunar eclipse type flags")
    if not isinstance(backwards, bool):
        raise TypeError("backwards must be a bool")
    code, times, message = _capi.swe_lun_eclipse_when(
        tjd_start, flags, eclipse_type, int(backwards)
    )
    if code < 0:
        raise SwissEphemerisError("lun_eclipse_when", code, times, message)
    return types.LunarEclipseSearchResult(
        code, types.LunarEclipseTimes(*times[:8]), message,
    )


def lun_eclipse_when_loc(
    tjd_start: FloatLike,
    geopos: Iterable[FloatLike],
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
    backwards: bool = False,
) -> types.LocalLunarEclipseResult:
    """Search for a lunar eclipse visible at a geographic location.

    :Args: float tjd_start, sequence geopos, int flags=SEFLG_SWIEPH, bool
        backwards=False

    :Param float tjd_start: Finite starting Julian day in Universal Time
        (UT).
        CAPI checks the derived signed integer lunation index.
    :Param geopos: Sequence or other iterable of at least three finite
        values: geographic longitude in degrees east positive, latitude in
        degrees north positive from -90 through 90, and altitude in meters
        above sea level from -500 through 25000. Additional items are
        ignored.
    :Type geopos: iterable of float
    :Param int flags: Keyword-only ephemeris flag mask, default
        ``SEFLG_SWIEPH``. Libswe removes JPL Horizons approximation flags.
    :Param bool backwards: Keyword-only search direction. False, the
        default, searches forward; True searches backward.
    :Return: ``(return_flags, julian_days, attributes, message)``. Flags
        describe eclipse type and local visibility.
        :class:`swisseph.types.LocalLunarEclipseTimes` contains ten values
        in UT from the 10-slot CAPI buffer. Libswe can zero contacts
        outside the observable interval and report moonrise or moonset.
        :class:`swisseph.types.LunarEclipseAttributes` contains eleven
        values at the observable maximum from the 20-slot CAPI buffer.
        Date index 1 and attribute indices 2 and 3 are reserved and
        retain their native values.
    :Rtype: swisseph.types.LocalLunarEclipseResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the status, times in ``xx``, attributes in
        ``attributes``, and the original message in ``serr``.
    :Raises TypeError: If an argument has an incompatible type, geopos is
        too short, or backwards is not a bool.
    :Raises ValueError: If time or a geographic coordinate is non-finite,
        latitude is outside [-90, 90], or altitude is outside [-500, 25000].
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe sets its topocentric position during the search and may change
    tidal acceleration. These changes persist, including on a later error.
    """
    tjd_start = _real_float(tjd_start, "tjd_start must be a real number")
    geopos = _eclipse_geopos(geopos)
    if not isinstance(backwards, bool):
        raise TypeError("backwards must be a bool")
    code, times, attributes, message = _capi.swe_lun_eclipse_when_loc(
        tjd_start, flags, geopos, int(backwards)
    )
    if code < 0:
        error = SwissEphemerisError("lun_eclipse_when_loc", code, times, message)
        error.attributes = attributes
        raise error
    return types.LocalLunarEclipseResult(
        code, types.LocalLunarEclipseTimes(*times[:10]),
        types.LunarEclipseAttributes(*attributes[:11]), message,
    )


def lun_occult_when_glob(
    tjd_start: FloatLike,
    body: SupportsIndex | str,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
    eclipse_type: SupportsIndex = 0,
    backwards: bool = False,
    one_try: bool = False,
) -> types.GlobalOccultationResult:
    """Search globally for a lunar occultation or solar eclipse.

    :Args: float tjd_start, int or str body, int flags=SEFLG_SWIEPH, int
        eclipse_type=0, bool backwards=False, bool one_try=False

    :Param float tjd_start: Finite starting Julian day in Universal Time
        (UT).
    :Param body: Swiss Ephemeris object identifier, or a nonempty fixed-star
        search string. Use ``SE_SUN`` for a solar eclipse. Star names follow
        swe_fixstar conventions, must not contain NUL and must fit within
        twice ``SE_MAX_STNAME`` UTF-8 bytes.
    :Type body: int or str
    :Param int flags: Keyword-only ephemeris flag mask, default
        ``SEFLG_SWIEPH``. Libswe retains its ephemeris bits.
    :Param int eclipse_type: Keyword-only combination of ``SE_ECL_TOTAL``,
        ``SE_ECL_PARTIAL``, ``SE_ECL_ANNULAR``, ``SE_ECL_ANNULAR_TOTAL``,
        ``SE_ECL_CENTRAL`` and ``SE_ECL_NONCENTRAL``. Zero searches any
        type. Centrality alone selects all compatible types for the target.
        Only solar eclipses can be annular or hybrid (annular-total).
        Libswe may broaden the requested centrality filter.
        Check the returned flags before using the event.
    :Param bool backwards: Keyword-only direction, False forward by default.
    :Param bool one_try: Keyword-only choice to examine a single
        conjunction, default False. Libswe receives ``SE_ECL_ONE_TRY`` in
        its direction argument, not in the ephemeris flags.
    :Return: ``(return_flags, julian_days, star_name, message)``. Flags
        classify the event and its centrality. See SWE-005 for native
        centrality filtering. :class:`swisseph.types.GlobalOccultationTimes`
        preserves eight entries from the 10-slot CAPI buffer. With zero
        flags in one-try mode, the first entry is a retry value.
        Star_name is the resolved name or None for a numbered body.
    :Rtype: swisseph.types.GlobalOccultationResult
    :Warns RuntimeWarning: If exactly one of ``SE_ECL_CENTRAL`` and
        ``SE_ECL_NONCENTRAL`` was requested and the event has the opposite
        centrality. This also applies with ``one_try=True``.
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the status, dates in ``xx``, returned name in
        ``star``, and message in ``serr``.
    :Raises TypeError: If an argument has an incompatible type, or backwards
        or one_try is not a bool.
    :Raises ValueError: If tjd_start is non-finite, body is an empty star
        name, eclipse_type contains unrecognized bits, or only annular
        or hybrid types are requested for a non-solar target (SWE-020).
    :Raises ValueError: If a numbered body is the Moon, including the
        remapped identifiers 9100 through 9199 (SWE-017).
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    A search without one_try may be long or reach the end of available
    ephemerides. Libswe may update its tidal acceleration and other state.

    .. rubric:: Known issues

    SWE-005. Libswe 2.10.04 can return an event of the opposite centrality.
    The wrapper preserves the event and native diagnostic without retrying.

    SWE-020. The Python API expands centrality-only masks before calling
    libswe to avoid a search to the end of the ephemeris in 2.10.04.
    """
    tjd_start = _finite_float(tjd_start, "tjd_start")
    if isinstance(body, str):
        if not body:
            raise ValueError("body must not be an empty star name")
        ipl, star = _STAR_BODY_PLACEHOLDER, body
    else:
        ipl, star = _operator.index(body), ""
    eclipse_type = _operator.index(eclipse_type)
    central, noncentral = constants.SE_ECL_CENTRAL, constants.SE_ECL_NONCENTRAL
    annular = constants.SE_ECL_ANNULAR | constants.SE_ECL_ANNULAR_TOTAL
    ordinary = constants.SE_ECL_TOTAL | constants.SE_ECL_PARTIAL
    allowed = ordinary | annular | central | noncentral
    if eclipse_type < 0 or eclipse_type & ~allowed:
        raise ValueError("eclipse_type contains unrecognized bits")
    # Libswe maps negative numeric IDs to the Sun, even when the name
    # actually selects a star. Keep that distinction here (SWE-020).
    solar = not star and ipl <= constants.SE_SUN
    if not solar and eclipse_type & annular and not eclipse_type & ordinary:
        raise ValueError("annular and hybrid occultations require the Sun")
    if eclipse_type and not eclipse_type & (ordinary | annular):
        # Match libswe 3's centrality defaults, preserving the requested bits.
        eclipse_type |= constants.SE_ECL_TOTAL
        if eclipse_type & noncentral:
            eclipse_type |= constants.SE_ECL_PARTIAL
        if solar:
            eclipse_type |= constants.SE_ECL_ANNULAR
            if eclipse_type & central:
                eclipse_type |= constants.SE_ECL_ANNULAR_TOTAL
    if not isinstance(backwards, bool) or not isinstance(one_try, bool):
        raise TypeError("backwards and one_try must be bools")
    direction = int(backwards) | (constants.SE_ECL_ONE_TRY if one_try else 0)
    code, star_out, times, message = _capi.swe_lun_occult_when_glob(
        tjd_start, ipl, star, flags, eclipse_type, direction
    )
    resolved_star = star_out if star else None
    if code < 0:
        error = SwissEphemerisError("lun_occult_when_glob", code, times, message)
        error.star = resolved_star
        raise error
    # SWE-005: diagnose the actual event, independent of the libswe version.
    requested = eclipse_type & (central | noncentral)
    found = code & (central | noncentral)
    if (requested, found) in ((central, noncentral), (noncentral, central)):
        wanted = "central" if requested == central else "noncentral"
        actual = "central" if found == central else "noncentral"
        _warnings.warn(
            f"lun_occult_when_glob() requested a {wanted} event but libswe "
            f"returned a {actual} event (SWE-005)",
            RuntimeWarning, stacklevel=2,
        )
    return types.GlobalOccultationResult(
        code, types.GlobalOccultationTimes(*times[:8]), resolved_star, message,
    )


def lun_occult_when_loc(
    tjd_start: FloatLike,
    body: SupportsIndex | str,
    geopos: Iterable[FloatLike],
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
    backwards: bool = False,
    one_try: bool = False,
) -> types.LocalOccultationResult:
    """Search for a lunar occultation visible at a geographic location.

    :Args: float tjd_start, int or str body, sequence geopos, int
        flags=SEFLG_SWIEPH, bool backwards=False, bool one_try=False

    :Param float tjd_start: Finite starting Julian day in Universal Time
        (UT).
    :Param body: Swiss Ephemeris object identifier or nonempty fixed-star
        search string. Use ``SE_SUN`` for a solar eclipse. Star names follow
        swe_fixstar conventions, must not contain NUL and must fit within
        twice ``SE_MAX_STNAME`` UTF-8 bytes.
    :Type body: int or str
    :Param geopos: Sequence or other iterable of at least three finite
        values: geographic longitude in degrees east positive, latitude in
        degrees north positive from -90 through 90, and altitude in meters
        above sea level from -500 through 25000. Additional items are
        ignored.
    :Type geopos: iterable of float
    :Param int flags: Keyword-only ephemeris flag mask, default
        ``SEFLG_SWIEPH``. Libswe retains its ephemeris bits.
    :Param bool backwards: Keyword-only direction, False forward by default.
    :Param bool one_try: Keyword-only choice to examine one conjunction,
        default False. Libswe receives ``SE_ECL_ONE_TRY`` in its direction
        argument, not in the ephemeris flags.
    :Return: ``(return_flags, julian_days, attributes, star_name, message)``.
        Flags describe event type, visibility and daylight conditions.
        :class:`swisseph.types.LocalOccultationTimes` contains seven entries
        from the 10-slot buffer, including rise or set of the occulted body
        when calculated. With zero flags in one-try mode, the first entry
        is a retry value. :class:`swisseph.types.OccultationAttributes`
        contains eleven values from the 20-slot buffer, with NASA
        magnitude and Saros populated only for the Sun. Star_name is
        the resolved name or None for a numbered body.
        Linear magnitude and obscuration can both exceed 1 in totality.
        See :ref:`occultation-magnitude` (SWE-016).
    :Rtype: swisseph.types.LocalOccultationResult
    :Raises SwissEphemerisError: If libswe returns a negative status. The
        exception preserves the status, dates in ``xx``, attributes in
        ``attributes``, returned name in ``star``, and message in ``serr``.
    :Raises TypeError: If an argument has an incompatible type, geopos is
        too short, or backwards or one_try is not a bool.
    :Raises ValueError: If an input is non-finite, body is an empty star
        name, latitude is outside [-90, 90], or altitude is outside [-500,
        25000].
    :Raises ValueError: If a numbered body is the Moon, including the
        remapped identifiers 9100 through 9199 (SWE-017).
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Searches without one_try may be long or reach the end of the ephemeris.
    Libswe sets its topocentric position and may change tidal acceleration;
    these changes persist, including after a later error.
    """
    tjd_start = _finite_float(tjd_start, "tjd_start")
    if isinstance(body, str):
        if not body:
            raise ValueError("body must not be an empty star name")
        ipl, star = _STAR_BODY_PLACEHOLDER, body
    else:
        ipl, star = _operator.index(body), ""
    geopos = _eclipse_geopos(geopos)
    if not isinstance(backwards, bool) or not isinstance(one_try, bool):
        raise TypeError("backwards and one_try must be bools")
    direction = int(backwards) | (constants.SE_ECL_ONE_TRY if one_try else 0)
    code, star_out, times, attributes, message = _capi.swe_lun_occult_when_loc(
        tjd_start, ipl, star, flags, geopos, direction
    )
    resolved_star = star_out if star else None
    if code < 0:
        error = SwissEphemerisError("lun_occult_when_loc", code, times, message)
        error.attributes = attributes
        error.star = resolved_star
        raise error
    return types.LocalOccultationResult(
        code, types.LocalOccultationTimes(*times[:7]),
        types.OccultationAttributes(*attributes[:11]), resolved_star, message,
    )


def lun_occult_where(
    tjd_ut: FloatLike,
    body: SupportsIndex | str,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.OccultationLocation:
    """Find where a lunar occultation is central or maximal at a given time.

    :Args: float tjd_ut, int or str body, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param body: Swiss Ephemeris object identifier or nonempty fixed-star
        search string. Use ``SE_SUN`` for a solar eclipse. Star names follow
        swe_fixstar conventions, must contain no NUL and fit within twice
        ``SE_MAX_STNAME`` UTF-8 bytes.
    :Type body: int or str
    :Param int flags: Keyword-only ephemeris flags, default
        ``SEFLG_SWIEPH``. Libswe retains only ephemeris bits.
    :Return: ``(return_flags, geopos, attributes, star_name, message)``. Flags
        describe event type and centrality. Zero means no occultation.
        :class:`swisseph.types.ShadowLocation` keeps the two calculated
        coordinates from the 10-slot buffer.
        :class:`swisseph.types.OccultationAttributes` keeps eleven slots
        from the 20-slot buffer. Star_name is the resolved name or None.

        Linear magnitude and obscuration can both exceed 1 in totality.
        With zero flags, obscuration can be 1 even without overlap.
        See :ref:`occultation-magnitude` (SWE-016).
    :Rtype: swisseph.types.OccultationLocation
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the position in ``xx``, attributes in
        ``attributes``, returned name in ``star``, status and message.
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If tjd_ut is non-finite or body is an empty star
        name, contains NUL, or exceeds the UTF-8 byte limit.
    :Raises ValueError: If a numbered body is the Moon, including the
        remapped identifiers 9100 through 9199 (SWE-017).
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe sets its topocentric position and may change tidal acceleration;
    these changes persist, including after a later error.
    """
    tjd_ut = _finite_float(tjd_ut, "tjd_ut")
    if isinstance(body, str):
        if not body:
            raise ValueError("body must not be an empty star name")
        ipl, star = _STAR_BODY_PLACEHOLDER, body
    else:
        ipl, star = _operator.index(body), ""
    code, star_out, geopos, attributes, message = _capi.swe_lun_occult_where(
        tjd_ut, ipl, star, flags
    )
    resolved_star = star_out if star else None
    if code < 0:
        error = SwissEphemerisError("lun_occult_where", code, geopos, message)
        error.attributes = attributes
        error.star = resolved_star
        raise error
    return types.OccultationLocation(
        code, types.ShadowLocation(*geopos[:2]),
        types.OccultationAttributes(*attributes[:11]), resolved_star, message,
    )


def sol_eclipse_how(
    tjd_ut: FloatLike,
    geopos: Iterable[FloatLike],
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> types.SolarEclipseCircumstances:
    """Calculate solar eclipse attributes at a location and time.

    :Args: float tjd_ut, sequence geopos, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param geopos: Sequence or other iterable of at least three finite
        numbers: geographic longitude in degrees east positive, latitude in
        degrees north positive from -90 to 90, and altitude in meters above
        sea level from -500 to 25000. Extra items are ignored.
    :Type geopos: iterable of float
    :Param int flags: Keyword-only ephemeris flag mask, default
        ``SEFLG_SWIEPH``. Libswe retains only the ephemeris bits.
    :Return: ``(return_flags, attributes, message)``. Flags describe eclipse
        type and centrality. Zero means no visible eclipse at the site
        and time, including when the Sun is at or below the horizon.
        :class:`swisseph.types.SolarEclipseAttributes` keeps eleven values
        from the 20-slot CAPI buffer, including horizontal coordinates
        and separation when flags are zero.
        Linear magnitude and obscuration can both exceed 1 in totality.
        See :ref:`occultation-magnitude` (SWE-016).
    :Rtype: swisseph.types.SolarEclipseCircumstances
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves all attributes in ``xx``, the code in
        ``return_code`` and the original message in ``serr``.
    :Raises TypeError: If an argument is incompatible or geopos is too
        short.
    :Raises ValueError: If a number is non-finite, latitude is outside
        [-90, 90], or altitude is outside [-500, 25000].
    :Raises OverflowError: If an argument exceeds its C type range.

    After checking altitude, libswe may change tidal acceleration and sets
    the topocentric observer to geopos, even if a later calculation fails.
    """
    coordinates = _geopos_items(geopos)
    tjd_ut, lon, lat, altitude = [
        _finite_float(value, name)
        for name, value in (("tjd_ut", tjd_ut), ("geopos[0]", coordinates[0]),
                            ("geopos[1]", coordinates[1]), ("geopos[2]", coordinates[2]))
    ]
    _check_geopos((lon, lat, altitude), altitude=True)
    code, attributes, message = _capi.swe_sol_eclipse_how(
        tjd_ut, flags, (lon, lat, altitude)
    )
    if code < 0:
        raise SwissEphemerisError("sol_eclipse_how", code, attributes, message)
    return types.SolarEclipseCircumstances(
        code, types.SolarEclipseAttributes(*attributes[:11]), message,
    )


def sol_eclipse_when_glob(
    tjd_start: FloatLike, *, flags: SupportsIndex = constants.SEFLG_SWIEPH,
    eclipse_type: SupportsIndex = 0, backwards: bool = False,
) -> types.SolarEclipseSearchResult:
    """Search globally for a solar eclipse.

    :Args: float tjd_start, int flags=SEFLG_SWIEPH, int eclipse_type=0, bool
        backwards=False

    :Param float tjd_start: Finite starting Julian day in Universal Time
        (UT). The derived lunation index must fit in a signed 32-bit C
        integer.
    :Param int flags: Keyword-only ephemeris mask, default ``SEFLG_SWIEPH``.
        Libswe retains only the ephemeris bits.
    :Param int eclipse_type: Keyword-only eclipse type and centrality mask,
        default zero for all types. Combine ``SE_ECL_TOTAL``,
        ``SE_ECL_ANNULAR``, ``SE_ECL_PARTIAL`` or ``SE_ECL_ANNULAR_TOTAL``
        with ``SE_ECL_CENTRAL`` and/or ``SE_ECL_NONCENTRAL``. With
        centrality omitted, the search includes both for total and annular
        eclipses, noncentral for partial eclipses, and central for hybrid
        eclipses. Partial central and noncentral hybrid eclipses do not
        exist; libswe reports these exact combinations as errors.
    :Param bool backwards: Keyword-only direction. False searches forward;
        True searches backward. The default is False.
    :Return: ``(return_flags, julian_days, message)``. Flags describe eclipse
        type and centrality. :class:`swisseph.types.GlobalSolarEclipseTimes`
        contains eight UT date slots from the 10-slot CAPI buffer.
        Dates for unavailable phases are zero.
    :Rtype: swisseph.types.SolarEclipseSearchResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code, ten dates in ``xx`` and message in
        ``serr``.
    :Raises TypeError: If an argument is incompatible or backwards is not
        bool.
    :Raises ValueError: If tjd_start is non-finite or its lunation index is
        outside the supported range, or eclipse_type is an unsupported mask.
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe may change tidal acceleration and the current topocentric
    observer while searching; these effects persist, including on error.
    """
    tjd_start = _real_float(tjd_start, "tjd_start must be a real number")
    eclipse_type = _operator.index(eclipse_type)
    eclipse_types = (constants.SE_ECL_TOTAL | constants.SE_ECL_ANNULAR |
                     constants.SE_ECL_PARTIAL | constants.SE_ECL_ANNULAR_TOTAL)
    centrality = constants.SE_ECL_CENTRAL | constants.SE_ECL_NONCENTRAL
    selected = eclipse_type & eclipse_types
    if (eclipse_type < 0 or eclipse_type & ~(eclipse_types | centrality) or
            (eclipse_type and not selected)):
        raise ValueError("eclipse_type must specify valid solar types and centrality")
    if selected and not eclipse_type & centrality:
        if selected & (constants.SE_ECL_TOTAL | constants.SE_ECL_ANNULAR |
                       constants.SE_ECL_ANNULAR_TOTAL):
            eclipse_type |= constants.SE_ECL_CENTRAL
        if selected & (constants.SE_ECL_TOTAL | constants.SE_ECL_ANNULAR |
                       constants.SE_ECL_PARTIAL):
            eclipse_type |= constants.SE_ECL_NONCENTRAL
    if not isinstance(backwards, bool):
        raise TypeError("backwards must be a bool")
    code, times, message = _capi.swe_sol_eclipse_when_glob(
        tjd_start, flags, eclipse_type, int(backwards)
    )
    if code < 0:
        raise SwissEphemerisError("sol_eclipse_when_glob", code, times, message)
    return types.SolarEclipseSearchResult(
        code, types.GlobalSolarEclipseTimes(*times[:8]), message,
    )


def sol_eclipse_when_loc(
    tjd_start: FloatLike,
    geopos: Iterable[FloatLike],
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
    backwards: bool = False,
) -> types.LocalSolarEclipseResult:
    """Search for a solar eclipse visible at a geographic location.

    :Args: float tjd_start, sequence geopos, int flags=SEFLG_SWIEPH, bool
        backwards=False

    :Param float tjd_start: Finite starting Julian day in Universal Time
        (UT). The derived lunation index must fit in a signed 32-bit C
        integer.
    :Param geopos: Sequence or other iterable of at least three finite
        numbers: geographic longitude in degrees east positive, latitude in
        degrees north positive from -90 to 90, and altitude in meters above
        sea level from -500 to 25000. Extra items are ignored.
    :Type geopos: iterable of float
    :Param int flags: Keyword-only ephemeris mask, default ``SEFLG_SWIEPH``.
        Libswe retains only the ephemeris bits.
    :Param bool backwards: Keyword-only direction; False searches forward,
        True backward. The default is False.
    :Return: ``(return_flags, julian_days, attributes, message)``. Flags
        describe eclipse type and local visibility.
        :class:`swisseph.types.LocalSolarEclipseTimes` contains seven UT
        dates from the 10-slot CAPI buffer. The observable maximum can
        fall at sunrise or sunset.
        :class:`swisseph.types.SolarEclipseAttributes` contains eleven
        values at that maximum from the 20-slot CAPI buffer.
        Linear magnitude and obscuration can both exceed 1 in totality.
        See :ref:`occultation-magnitude` (SWE-016).
    :Rtype: swisseph.types.LocalSolarEclipseResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception retains the code, times in ``xx``, attributes in
        ``attributes``, and the original message in ``serr``.
    :Raises TypeError: If an argument has an incompatible type, geopos is
        too short, or backwards is not a bool.
    :Raises ValueError: If the date is non-finite or outside the supported
        lunation range, a coordinate is non-finite, latitude is outside
        [-90, 90], or altitude is outside [-500, 25000].
    :Raises OverflowError: If a numeric argument exceeds its C type range.

    Libswe changes the topocentric position and may change tidal
    acceleration. These changes persist, including on a later error.
    """
    tjd_start = _real_float(tjd_start, "tjd_start must be a real number")
    geopos = _eclipse_geopos(geopos)
    if not isinstance(backwards, bool):
        raise TypeError("backwards must be a bool")
    code, times, attributes, message = _capi.swe_sol_eclipse_when_loc(
        tjd_start, flags, geopos, int(backwards)
    )
    if code < 0:
        error = SwissEphemerisError("sol_eclipse_when_loc", code, times, message)
        error.attributes = attributes
        raise error
    return types.LocalSolarEclipseResult(
        code, types.LocalSolarEclipseTimes(*times[:7]),
        types.SolarEclipseAttributes(*attributes[:11]), message,
    )


def sol_eclipse_where(
    tjd_ut: FloatLike, *, flags: SupportsIndex = constants.SEFLG_SWIEPH
) -> types.SolarEclipseLocation:
    """Find where a solar eclipse is central or maximal at a given time.

    :Args: float tjd_ut, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT).
    :Param int flags: Keyword-only ephemeris flag mask, default
        ``SEFLG_SWIEPH``. Libswe retains only the ephemeris bits.
    :Return: ``(return_flags, geopos, attributes, message)``. Flags describe
        eclipse type and centrality. Zero means no solar eclipse.
        :class:`swisseph.types.ShadowLocation` contains two calculated
        coordinates from the 10-slot CAPI buffer.
        :class:`swisseph.types.SolarEclipseAttributes` contains eleven
        values from the 20-slot CAPI buffer at that position and time.

        Linear magnitude and obscuration can both exceed 1 in totality.
        With zero flags, obscuration can be 1 even without overlap.
        See :ref:`occultation-magnitude` (SWE-016).
    :Rtype: swisseph.types.SolarEclipseLocation
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the position in ``xx``, attributes in
        ``attributes``, the code in ``return_code`` and message in ``serr``.
    :Raises TypeError: If an argument has an incompatible type.
    :Raises ValueError: If tjd_ut is non-finite.
    :Raises OverflowError: If flags exceeds its C integer range.

    Libswe sets its topocentric position and may change tidal acceleration;
    these changes persist, including after a later error.
    """
    tjd_ut = _finite_float(tjd_ut, "tjd_ut")
    code, geopos, attributes, message = _capi.swe_sol_eclipse_where(tjd_ut, flags)
    if code < 0:
        error = SwissEphemerisError("sol_eclipse_where", code, geopos, message)
        error.attributes = attributes
        raise error
    return types.SolarEclipseLocation(
        code, types.ShadowLocation(*geopos[:2]),
        types.SolarEclipseAttributes(*attributes[:11]), message,
    )
