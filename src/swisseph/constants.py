# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Constants exported by the Swiss Ephemeris C API."""

from . import capi as _capi


_names = tuple(name for name in dir(_capi) if name.isupper())

globals().update({name: getattr(_capi, name) for name in _names})

__all__ = (*_names, "describe")


def describe(name: str) -> str:
    """Return the description of a Swiss Ephemeris constant.

    :Args: str name

    :Param str name: Exact, case-sensitive constant name, including its
        original Swiss Ephemeris prefix, for example ``"SE_MARS"``.
    :Return: The English reST description associated with the constant.
    :Rtype: str
    :Raises KeyError: If no constant with that name is documented.
    :Raises TypeError: If name is unhashable.
    """
    return _capi._constant_docs[name]
