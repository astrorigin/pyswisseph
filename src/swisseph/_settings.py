# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Native settings and state: ephemeris files, observer, sidereal mode
and ayanamsa, tidal acceleration, delta T, astronomical models."""

from __future__ import annotations

from os import PathLike
from typing import SupportsIndex
import operator as _operator
import os as _os
import re as _re

from . import capi as _capi
from . import constants
from . import types
from .types import FloatLike
from ._errors import SwissEphemerisError
from ._validation import (
    _check_latitude,
    _finite_float,
)


def _validate_astro_models(
    models: str,
    *,
    allow_listing: bool = False,
) -> None:
    if not isinstance(models, str):
        raise TypeError("models must be a string")
    if len(models.encode("ascii")) > 255:
        raise ValueError("models must contain at most 255 ASCII bytes")
    if models == "" or (allow_listing and models == "+"):
        return

    selection = models.removesuffix("+") if allow_listing else models
    if len(selection) <= 20 and _re.fullmatch(
        r"SE[0-9]\.(?:[0-9]{1,2}|[0-9]{2}\.[0-9]{2}(?:b[0-9]+)?)",
        selection,
    ):
        return
    if _re.fullmatch(r"[0-9]+(?:,[0-9]+){0,7}", selection):
        return
    raise ValueError(
        "models must be empty, a Swiss Ephemeris version such as SE2.06, "
        "or one to eight comma-separated model numbers"
    )


def close() -> None:
    """Release resources and reset internal Swiss Ephemeris state.

    :Args: None

    :Return: ``None``.
    :Rtype: None

    This function closes open Swiss Ephemeris, JPL, and fixed-star files;
    frees cached planetary, fixed-star, and Earth orientation data; and
    clears cached positions, obliquity, nutation, topocentric, and sidereal
    state. It also restores automatic tidal acceleration.

    The official libswe documentation instructs callers to configure the
    ephemeris path again and, when required, the JPL file before resuming
    Swiss Ephemeris calculations after this call. Calling :func:`close` more
    than once is safe with the current libswe implementation.
    """
    return _capi.swe_close()


def get_astro_models(
    models: str | None = None, *, flags: SupportsIndex = constants.SEFLG_SWIEPH
) -> types.AstroModelsResult:
    """Describe the current astronomical models or apply an explicit selection.

    :Args: str or None models=None, int flags=SEFLG_SWIEPH

    :Param models: None, the default, reports the current settings without
        changing them. An explicit ASCII selection allows at most 255 bytes
        and no NUL. An empty string selects the models associated with the
        current libswe version. Use a version selector such as ``SE2.06``,
        ``SE2.10.04`` or ``SE2.05.02b04`` (at most 20 bytes before any
        listing suffix). A list of one to eight unsigned decimal numbers
        separated by commas, with no whitespace, selects models for Delta T,
        long-term precession, short-term precession, nutation, frame bias,
        JPL Horizons, JPL Horizons approximation and sidereal time, in that
        order. Zero selects the default for a model. Numeric fields must be
        known model numbers. Append ``+`` to a version or numeric list
        to request the list of all available models. A selection of
        ``"+"`` lists all models and keeps the current selection.
    :Type models: str or None
    :Param int flags: Keyword-only ephemeris and JPL Horizons flag mask,
        default ``SEFLG_SWIEPH``. It affects the description and may affect
        the tidal acceleration selected for old models.
    :Return: ``(models_out, details)``. The first string is the model
        selection after the call, or None for a read-only query. The
        second is a multiline description, optionally including all models.
        Text is decoded as UTF-8 with surrogateescape.
    :Rtype: swisseph.types.AstroModelsResult
    :Raises TypeError: If models is neither a string nor None, or flags is
        not an integer.
    :Raises UnicodeEncodeError: If models contains non-ASCII characters.
    :Raises ValueError: If models is malformed, is too long or specifies
        a numeric model outside the known range.
    :Raises OverflowError: If flags exceeds the C integer range.

    The call can initialize libswe on first use. An explicit selection can
    change the models and tidal acceleration for later calculations.
    """
    if models is None:
        # This non-null selector reports the current models without changing them.
        _, details = _capi.swe_get_astro_models("?", flags)
        return types.AstroModelsResult(None, details)
    _validate_astro_models(models, allow_listing=True)
    return types.AstroModelsResult(*_capi.swe_get_astro_models(models, flags))


def get_ayanamsa(tjd_et: FloatLike) -> float:
    """Calculate the ayanamsha without nutation.

    :Args: float tjd_et

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET), not Universal Time.
    :Return: Ayanamsha without nutation, in degrees. It is the angular
        distance of the tropical vernal point from the sidereal zero point.
        The selected sidereal mode affects the result; if none has been
        selected, libswe uses Fagan/Bradley.
    :Rtype: float
    :Raises TypeError: If *tjd_et* is textual or cannot be converted to a
        real C double.
    :Raises ValueError: If *tjd_et* is NaN or infinite.

    This older function guesses the ephemeris from libswe state and provides
    no status code or warning message. The extended ayanamsha functions
    allow an explicit ephemeris choice and report errors. For sidereal
    planetary positions, libswe recommends using :func:`swisseph.calc` or
    :func:`swisseph.calc_ut` with the sidereal flag directly.
    """
    tjd_et = _finite_float(tjd_et, "tjd_et")
    return _capi.swe_get_ayanamsa(tjd_et)


def get_ayanamsa_ex(
    tjd_et: FloatLike, flags: SupportsIndex = constants.SEFLG_SWIEPH
) -> types.AyanamsaResult:
    """Calculate the ayanamsha with an explicit ephemeris flag.

    :Args: float tjd_et, int flags=SEFLG_SWIEPH

    :Param float tjd_et: Finite Julian day in Terrestrial Time (TT),
        historically called Ephemeris Time (ET), not Universal Time.
    :Param int flags: Signed 32-bit mask, default ``SEFLG_SWIEPH``. Select
        an ephemeris with ``SEFLG_SWIEPH``, ``SEFLG_JPLEPH`` or
        ``SEFLG_MOSEPH``. Include ``SEFLG_NONUT`` to omit nutation;
        otherwise nutation in longitude is added. For true star-based modes,
        ``SEFLG_TRUEPOS``, ``SEFLG_NOABERR`` and ``SEFLG_NOGDEFL`` can
        affect the reference star calculation.
    :Return: ``(return_flags, ayanamsa, message)``. ``ayanamsa`` is the
        angle in degrees from the sidereal zero point to the tropical vernal
        point. ``return_flags`` is the non-negative code supplied by libswe;
        ``message`` is its exact diagnostic text or an empty string.
    :Rtype: swisseph.types.AyanamsaResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code in ``return_code``, the angle in
        ``xx`` as a one-item tuple, and the exact message in ``serr``.
    :Raises TypeError: If *tjd_et* is textual or cannot be converted to a
        real C double, or *flags* is not an integer.
    :Raises ValueError: If *tjd_et* is NaN or infinite.
    :Raises OverflowError: If a numeric argument exceeds its C type.

    Libswe uses the configured sidereal mode, or Fagan/Bradley by default.
    This TT function does not itself require Delta T. For true star-based
    modes the selected solar ephemeris can affect the reference star
    position. Configure the appropriate ephemeris path or JPL file before
    calculations requiring external files. For sidereal planetary positions,
    libswe recommends using calc or calc_ut with the sidereal flag directly.
    """
    tjd_et = _finite_float(tjd_et, "tjd_et")
    return_code, ayanamsa, serr = _capi.swe_get_ayanamsa_ex(tjd_et, flags)
    if return_code < 0:
        raise SwissEphemerisError("get_ayanamsa_ex", return_code, (ayanamsa,), serr)
    return types.AyanamsaResult(return_code, ayanamsa, serr)


def get_ayanamsa_ex_ut(
    tjd_ut: FloatLike, flags: SupportsIndex = constants.SEFLG_SWIEPH
) -> types.AyanamsaResult:
    """Calculate the ayanamsha from Universal Time with ephemeris flags.

    :Args: float tjd_ut, int flags=SEFLG_SWIEPH

    :Param float tjd_ut: Finite Julian day in Universal Time (UT). Libswe
        calculates Delta T and adds it to obtain Terrestrial Time (TT).
    :Param int flags: Signed 32-bit mask, default ``SEFLG_SWIEPH``. Select
        an ephemeris with ``SEFLG_SWIEPH``, ``SEFLG_JPLEPH`` or
        ``SEFLG_MOSEPH``; if none is selected, libswe chooses SWIEPH. Set
        ``SEFLG_NONUT`` to omit nutation; otherwise nutation in longitude is
        added. For true star-based modes, ``SEFLG_TRUEPOS``,
        ``SEFLG_NOABERR`` and ``SEFLG_NOGDEFL`` can affect the reference
        star calculation.
    :Return: ``(return_flags, ayanamsa, message)``. ``ayanamsa`` is the
        angle in degrees from the sidereal zero point to the tropical vernal
        point. ``return_flags`` is the non-negative code supplied by libswe;
        ``message`` is its exact diagnostic text or an empty string.
    :Rtype: swisseph.types.AyanamsaResult
    :Raises SwissEphemerisError: If libswe returns a negative code. The
        exception preserves the code in ``return_code``, the angle in ``xx``
        as a one-item tuple, and the exact message in ``serr``.
    :Raises TypeError: If *tjd_ut* is textual or cannot be converted to a
        real C double, or *flags* is not an integer.
    :Raises ValueError: If *tjd_ut* is NaN or infinite.
    :Raises OverflowError: If a numeric argument exceeds its C type.

    Libswe uses the configured sidereal mode, or Fagan/Bradley by default.
    It calculates Delta T for the selected ephemeris and can recalculate it
    when the returned ephemeris differs. Configure the appropriate ephemeris
    path or JPL file before calculations requiring external files. For
    sidereal planetary positions, libswe recommends calc_ut with the
    sidereal flag.
    """
    tjd_ut = _finite_float(tjd_ut, "tjd_ut")
    return_code, ayanamsa, serr = _capi.swe_get_ayanamsa_ex_ut(tjd_ut, flags)
    if return_code < 0:
        raise SwissEphemerisError("get_ayanamsa_ex_ut", return_code, (ayanamsa,), serr)
    return types.AyanamsaResult(return_code, ayanamsa, serr)


def get_ayanamsa_name(sidmode: SupportsIndex) -> str | None:
    """Get the name of a predefined sidereal mode.

    :Args: int sidmode

    :Param int sidmode: Signed 32-bit sidereal mode, optionally including
        sidereal option bits. Libswe reduces the value using C remainder
        modulo ``SE_SIDBITS`` before looking up the predefined mode.
    :Return: The mode name, or None for an undefined or user-defined mode.
    :Rtype: str or None
    :Raises TypeError: If *sidmode* is not an integer.
    :Raises ValueError: If its C remainder modulo ``SE_SIDBITS`` is
        negative, which would cause an invalid array access in the current
        libswe.
    :Raises OverflowError: If *sidmode* does not fit in a signed 32-bit
        integer.
    """
    return _capi.swe_get_ayanamsa_name(sidmode)


def get_ayanamsa_ut(tjd_ut: FloatLike) -> float:
    """Calculate the ayanamsha without nutation from Universal Time.

    :Args: float tjd_ut

    :Param float tjd_ut: Finite Julian day in Universal Time (UT). Libswe
        adds Delta T to obtain Terrestrial Time (TT).
    :Return: Ayanamsha without nutation in degrees, the angular distance of
        the tropical vernal point from the sidereal zero point. The result
        depends on the selected sidereal mode, which defaults to
        Fagan/Bradley.
    :Rtype: float
    :Raises TypeError: If *tjd_ut* is textual or cannot be converted to a
        real C double.
    :Raises ValueError: If *tjd_ut* is NaN or infinite.

    This older function guesses the ephemeris from libswe state for Delta T
    and provides no return code or warning message. The extended UT function
    allows explicit ephemeris selection and reports errors. For sidereal
    planetary positions, libswe recommends calc_ut with the sidereal flag.
    """
    tjd_ut = _finite_float(tjd_ut, "tjd_ut")
    return _capi.swe_get_ayanamsa_ut(tjd_ut)


def get_current_file_data(ifno: SupportsIndex) -> types.EphemerisFileData:
    """Get metadata for an ephemeris file used by a previous calculation.

    :Args: int ifno

    :Param int ifno: File slot number, from 0 to 4. The slots identify
        the following kinds of file:

        * 0: planetary file (``sepl_*.se1``) for the Sun through Pluto, or a
          JPL ephemeris file.
        * 1: lunar file (``semo_*.se1``).
        * 2: main asteroid file (``seas_*.se1``).
        * 3: another asteroid or planetary moon file.
        * 4: fixed-star catalog.

    :Return: A tuple containing the file path, coverage start and end in
        Julian days of ephemeris time, and the number of the JPL ephemeris
        from which the Swiss Ephemeris file was derived. For a JPL file or
        fixed-star catalog, libswe documents zero for the dates and number.
        If the slot is empty, the tuple is (None, 0.0, 0.0, 0).
    :Rtype: swisseph.types.EphemerisFileData
    :Raises TypeError: If *ifno* is not an integer.
    :Raises ValueError: If *ifno* is outside the range 0 through 4.

    The data reflects the files used by calls such as :func:`calc` and
    :func:`fixstar`. Calling :func:`close` clears the file slots. The path
    is decoded using Python's filesystem encoding.
    """
    ifno = _operator.index(ifno)
    if not 0 <= ifno <= 4:
        raise ValueError("ifno must be between 0 and 4")
    return types.EphemerisFileData(*_capi.swe_get_current_file_data(ifno))


def get_denum() -> int:
    """Return the JPL DE number underlying the current Swiss planetary file.

    :Args: None

    :Return: Integer DE number from the open Swiss Ephemeris planetary file,
        such as 441 for DE441. If no planetary file is open, libswe returns
        its default ``SE_DE_NUMBER``; that value alone does not establish
        that a file is open. The result reflects the current libswe file
        state.
    :Rtype: int

    This does not report the DE number of a JPL file configured with
    :func:`set_jpl_file`. For information about open Swiss Ephemeris files,
    see :func:`get_current_file_data`.
    """
    return _capi.swe_get_denum()


def get_library_path() -> str:
    """Get the path of the Swiss Ephemeris library or executable in use.

    :Args: None

    :Return: The path provided by libswe, decoded using Python's filesystem
        encoding. It may be empty when libswe cannot provide a path, and may
        be truncated to fit its buffer.
    :Rtype: str

    On supported Unix systems libswe resolves symbolic links where possible.
    If resolution fails, it returns the original path. On Windows it may
    return the executable path instead of the DLL path. The current libswe
    implementation returns an empty string on macOS.
    """
    return _capi.swe_get_library_path()


def get_tid_acc() -> float:
    """Get the current lunar tidal acceleration used for Delta T.

    :Args: None

    :Return: The value stored by libswe, in arcseconds per century squared.
        The current libswe implementation initially stores 0.0 before
        initialization. This function reads the state without initializing
        it.
    :Rtype: float

    Libswe normally selects the value automatically according to the
    ephemeris. A manual setting disables automatic selection until it is
    restored, including by :func:`close`. The returned value alone does not
    indicate whether automatic or manual selection is active.
    """
    return _capi.swe_get_tid_acc()


def set_astro_models(
    models: str,
    *,
    flags: SupportsIndex = constants.SEFLG_SWIEPH,
) -> None:
    """Select the astronomical models used by libswe.

    :Args: str models, int flags=SEFLG_SWIEPH

    :Param str models: ASCII selection without NUL, at most 255 bytes. An
        empty string selects the models associated with the current libswe
        version. Use a version selector such as ``SE2.06``, ``SE2.10.04``
        or ``SE2.05.02b04`` (at most 20 bytes). A list of one to eight
        unsigned decimal numbers separated by commas, with no whitespace,
        selects models for Delta T, long-term
        precession, short-term precession, nutation, frame bias, JPL
        Horizons, JPL Horizons approximation and sidereal time, in that
        order. Zero selects a model default; numeric fields must be known
        model numbers. Use :func:`get_astro_models` to request a model
        listing with a ``+`` suffix.
    :Param int flags: Keyword-only ephemeris and JPL Horizons flag mask,
        default ``SEFLG_SWIEPH``. Libswe may use it to select the tidal
        acceleration when loading certain historical model versions.
    :Return: None.
    :Rtype: None
    :Raises TypeError: If models is not a string or flags is not an integer.
    :Raises UnicodeEncodeError: If models contains non-ASCII characters.
    :Raises ValueError: If models is malformed, is too long or specifies
        a numeric model outside the known range.
    :Raises OverflowError: If flags exceeds the C integer range.

    Model changes affect subsequent calculations and persist. Some
    historical versions also change tidal acceleration; this setting
    persists as well.
    """
    _validate_astro_models(models)
    return _capi.swe_set_astro_models(models, flags)


def set_delta_t_userdef(delta_t: FloatLike) -> None:
    """Set a fixed Delta T or restore its automatic calculation.

    :Args: float delta_t

    :Param float delta_t: Finite Delta T, Terrestrial Time minus Universal
        Time, in days. Divide seconds by 86400 before passing them. Pass
        ``constants.SE_DELTAT_AUTOMATIC`` to restore the automatic
        calculation; other values, including zero and negative values, are
        used as supplied.
    :Return: None. Subsequent calls to ``deltat``, ``deltat_ex`` and
        UT-based calculations using Delta T use the fixed value. It stays
        active until changed; the current libswe ``close`` does not reset
        it.
    :Rtype: None
    :Raises TypeError: If delta_t is textual or cannot be converted to a
        real number.
    :Raises ValueError: If delta_t is non-finite.
    """
    delta_t = _finite_float(delta_t, "delta_t")
    return _capi.swe_set_delta_t_userdef(delta_t)


def set_ephe_path(
    path: str | bytes | PathLike[str] | PathLike[bytes] | None = None,
) -> None:
    """Initialize Swiss Ephemeris and set its ephemeris search path.

    :Args: str or bytes or os.PathLike or None path=None

    :Param path: Directory or platform-separated list of directories: colon
        on Unix, semicolon on Windows. Strings use the filesystem encoding;
        bytes are passed directly. None or an empty path selects the
        built-in libswe path if no environment override applies. Paths must
        not contain NUL or exceed 242 encoded bytes.
    :Type path: str or bytes or os.PathLike or None
    :Return: None. Libswe closes open ephemeris files, clears calculated
        position caches and initializes the selected path. The observer
        position is preserved; tidal acceleration can change.
    :Rtype: None
    :Raises TypeError: If path is not a supported path type.
    :Raises ValueError: If path contains NUL or exceeds 242 encoded bytes.
    :Raises UnicodeError: If a string cannot be encoded for the filesystem.

    A nonempty ``SE_EPHE_PATH`` environment variable of at most 242 encoded
    bytes takes priority over the argument. Libswe recommends initializing
    its path before calculations, even when using the Moshier ephemeris.
    """
    if path is None:
        return _capi.swe_set_ephe_path(None)
    path = _os.fspath(path)
    encoded = _os.fsencode(path)
    if b"\0" in encoded:
        raise ValueError("path must not contain NUL")
    if len(encoded) > 242:
        raise ValueError("path must not exceed 242 encoded bytes")
    return _capi.swe_set_ephe_path(encoded)


def set_interpolate_nut(enabled: bool) -> None:
    """Enable or disable interpolation of nutation.

    :Args: bool enabled

    :Param bool enabled: ``True`` enables nutation interpolation; ``False``
        disables it. Changing this setting clears the interpolation cache.
    :Return: None. The setting affects subsequent nutation calculations.
    :Rtype: None
    :Raises TypeError: If enabled is not a bool.

    Libswe interpolates quadratically between three nutation values one day
    apart. Its implementation comments estimate a maximum error of about
    3 milliarcseconds. This setter does not initialize libswe; the first
    initialization can erase a setting applied before initialization. The
    setting persists across ``close()`` after initialization in current
    libswe.
    """
    if not isinstance(enabled, bool):
        raise TypeError("enabled must be a bool")
    return _capi.swe_set_interpolate_nut(int(enabled))


def set_jpl_file(name: str | bytes | PathLike[str] | PathLike[bytes]) -> None:
    """Set the name of the JPL ephemeris file.

    :Args: str or bytes or os.PathLike name

    :Param name: Nonempty file name without directory separators. Strings
        use the filesystem encoding; bytes are passed directly. The name
        cannot contain NUL or exceed 255 encoded bytes. The file must be in
        a directory configured with ``set_ephe_path``. The initialized
        default is ``constants.SE_FNAME_DFT``, currently ``de441.eph``.
    :Type name: str or bytes or os.PathLike
    :Return: None. Libswe closes open files, clears calculated position
        caches and attempts to open the file immediately, preserving the
        observer position. This function returns no status: errors or
        fallback can appear in subsequent calculations using
        ``SEFLG_JPLEPH``.
    :Rtype: None
    :Raises TypeError: If name is not a supported path type.
    :Raises ValueError: If name is empty, contains NUL or a directory
        separator, or exceeds 255 encoded bytes.
    :Raises UnicodeError: If a string cannot be encoded for the filesystem.
    """
    name = _os.fspath(name)
    encoded = _os.fsencode(name)
    if not encoded:
        raise ValueError("name must not be empty")
    if b"\0" in encoded:
        raise ValueError("name must not contain NUL")
    if len(encoded) > 255:
        raise ValueError("name must not exceed 255 encoded bytes")
    if _os.fsencode(_os.sep) in encoded or (_os.altsep and _os.fsencode(_os.altsep) in encoded):
        raise ValueError("name must not contain directory separators")
    return _capi.swe_set_jpl_file(encoded)


def set_lapse_rate(lapse_rate: FloatLike) -> None:
    """Set the atmospheric temperature gradient used by libswe.

    :Args: float lapse_rate

    :Param float lapse_rate: Finite atmospheric temperature gradient in
        kelvin per meter (K/m), used in the horizon-dip calculation. The
        initial value in current libswe is 0.0065 K/m; pass that value to
        restore it.
    :Return: None. Subsequent calculations including ``azalt`` and
        ``rise_trans_true_hor`` with horizon height -100 use this gradient.
        ``refrac_extended`` uses its own explicit argument. Current libswe
        does not reset the gradient in ``close``.
    :Rtype: None
    :Raises TypeError: If lapse_rate is textual or not a real number.
    :Raises ValueError: If lapse_rate is non-finite.
    """
    lapse_rate = _finite_float(lapse_rate, "lapse_rate")
    return _capi.swe_set_lapse_rate(lapse_rate)


def set_sid_mode(
    mode: SupportsIndex,
    t0: FloatLike = 0.0,
    ayan_t0: FloatLike = 0.0,
) -> None:
    """Configure the sidereal mode and reference ayanamsha.

    :Args: int mode, float t0=0.0, float ayan_t0=0.0

    :Param int mode: A predefined ``SE_SIDM_*`` mode or ``SE_SIDM_USER``,
        optionally combined with ``SE_SIDBIT_*`` options from ``constants``.
        For example, ECL_T0 projects onto the ecliptic of t0, SSY_PLANE uses
        the solar system plane, and USER_UT makes a user epoch UT. Current
        libswe maps negative or unknown predefined modes to Fagan/Bradley
        and adjusts or discards option bits for some special modes.
    :Param float t0: Finite reference Julian day for ``SE_SIDM_USER``, in TT
        (ET), or UT when ``SE_SIDBIT_USER_UT`` is set. Ignored for
        predefined modes. Defaults to 0.0.
    :Param float ayan_t0: Finite ayanamsha for ``SE_SIDM_USER`` at t0 in
        degrees: tropical longitude minus sidereal longitude. Ignored for
        predefined modes. Defaults to 0.0.
    :Return: None. Subsequent sidereal calculations use this mode when
        ``SEFLG_SIDEREAL`` is requested. Without a configured mode,
        Fagan/Bradley is used. Some options change precession or nutation
        models. Current libswe clears the configured mode in ``close``.
    :Rtype: None
    :Raises TypeError: If mode is not an integer, or t0 or ayan_t0 is
        textual or not a real number.
    :Raises ValueError: If t0 or ayan_t0 is non-finite.
    :Raises OverflowError: If mode exceeds its C integer range.
    """
    mode = _operator.index(mode)
    values = [
        _finite_float(value, name)
        for name, value in (("t0", t0), ("ayan_t0", ayan_t0))
    ]
    return _capi.swe_set_sid_mode(mode, *values)


def set_tid_acc(acceleration: FloatLike) -> None:
    """Set lunar tidal acceleration or restore automatic selection.

    :Args: float acceleration

    :Param float acceleration: Finite lunar tidal acceleration in arcseconds
        per century squared. Constants such as ``SE_TIDAL_DE441`` and
        ``SE_TIDAL_DE404`` identify values associated with ephemerides. Any
        value other than ``SE_TIDAL_AUTOMATIC`` is stored as a manual
        setting. These constants are available from
        :mod:`swisseph.constants`.
    :Return: None. A manual value disables automatic selection and affects
        Delta T calculations. ``SE_TIDAL_AUTOMATIC`` re-enables selection
        and initially stores ``SE_TIDAL_DEFAULT`` (currently DE441). Current
        libswe also resets automatic selection in ``close``,
        ``set_ephe_path`` and ``set_jpl_file``. The setter does not
        initialize libswe: first initialization can replace a value set
        before it.
    :Rtype: None
    :Raises TypeError: If acceleration is textual or not a real number.
    :Raises ValueError: If acceleration is non-finite.
    """
    acceleration = _finite_float(acceleration, "acceleration")
    return _capi.swe_set_tid_acc(acceleration)


def set_topo(
    longitude: FloatLike,
    latitude: FloatLike,
    altitude: FloatLike = 0.0,
) -> None:
    """Set the observer location for topocentric calculations.

    :Args: float longitude, float latitude, float altitude=0.0

    :Param float longitude: Finite geographic longitude in degrees, east
        positive and west negative.
    :Param float latitude: Finite geodetic latitude in degrees, north
        positive, from -90 to 90.
    :Param float altitude: Finite observer altitude in meters above sea
        level, default 0.0.
    :Return: None. Subsequent calculations using ``SEFLG_TOPOCTR`` use this
        location. Some functions set their own observer and replace it; in
        current libswe ``close`` clears the location. Polar motion is not
        applied by libswe.
    :Rtype: None
    :Raises TypeError: If an argument is textual or not a real number.
    :Raises ValueError: If an argument is non-finite, or latitude is outside
        [-90, 90].
    """
    values = [
        _finite_float(value, name)
        for name, value in (("longitude", longitude), ("latitude", latitude),
                            ("altitude", altitude))
    ]
    _check_latitude(values[1], "latitude")
    return _capi.swe_set_topo(*values)


def version() -> str:
    """Return the Swiss Ephemeris version.

    :Args: None

    :Return: The Swiss Ephemeris version string.
    :Rtype: str
    """
    return _capi.swe_version()
