# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

from collections.abc import Iterable, Mapping, Set
from itertools import islice
from math import isfinite
from operator import index
from typing import SupportsIndex, TypeGuard

from .types import FloatLike


# A nonempty star name selects the target. Avoid the solar ID for
# rise/set twilight options (SWE-022), as in pyswisseph3.
_STAR_BODY_PLACEHOLDER = -1


def _check_latitude(value: float, name: str) -> None:
    if not -90 <= value <= 90:
        raise ValueError(f"{name} must be between -90 and 90 degrees")


def _check_geopos_altitude(value: float) -> None:
    if not -500 <= value <= 25000:
        raise ValueError("geopos[2] must be between -500 and 25000 meters")


def _check_geopos(geopos: tuple[float, ...], *, altitude: bool) -> None:
    _check_latitude(geopos[1], "geopos[1]")
    if altitude:
        _check_geopos_altitude(geopos[2])


def _finite_float(value: object, name: str, *, plural: bool = False) -> float:
    type_message = f"{name} must be {'real numbers' if plural else 'a real number'}"
    number = _real_float(value, type_message)
    if not isfinite(number):
        raise ValueError(f"{name} must be finite")
    return number


def _float_items(
    items: tuple[object, ...], name: str, *, finite: bool = True
) -> tuple[float, ...]:
    # Item errors name the Python argument and index, such as geopos[1].
    if finite:
        return tuple(_finite_float(value, f"{name}[{index}]")
                     for index, value in enumerate(items))
    return tuple(_real_float(value, f"{name}[{index}] must be a real number")
                 for index, value in enumerate(items))


def _geopos_items(value: Iterable[object]) -> tuple[object, object, object]:
    items = _leading_items(value, "geopos", 3)
    return items[0], items[1], items[2]


def _integer(value: SupportsIndex, name: str) -> int:
    try:
        return index(value)
    except TypeError:
        raise TypeError(f"{name} must be an integer") from None


def _leading_items(
    value: Iterable[object],
    name: str,
    length: int,
) -> tuple[object, ...]:
    # Sequence convention: take the first *length* items in iteration order
    # and ignore the rest; the iterator is not advanced past them. A
    # TypeError from iter() (not iterable, or raised by __iter__) becomes
    # "must be a sequence"; other exceptions from iter(), and any exception
    # raised while iterating, propagate unchanged.
    _require_positional(value, name)
    try:
        iterator = iter(value)
    except TypeError:
        raise TypeError(f"{name} must be a sequence") from None
    items = tuple(islice(iterator, length))
    if len(items) < length:
        raise TypeError(
            f"{name} must be a sequence of at least {length} items"
        )
    return items


def _latin1_char(value: str, name: str) -> bytes:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    if len(value) != 1:
        raise ValueError(f"{name} must contain exactly one character")
    try:
        return value.encode("latin-1")
    except UnicodeEncodeError:
        raise ValueError(f"{name} must be a Latin-1 character") from None


def _c_double(value: object) -> float:
    # Convert once, exactly as the CAPI "d" format (PyFloat_AsDouble) would:
    # a float, including a subclass, is read without calling __float__;
    # otherwise __float__, then __index__. Text and byte buffers have
    # neither method, so they are rejected as by the CAPI, with its message.
    if isinstance(value, float):
        return float.__float__(value)
    if not _is_float_like(value):
        raise TypeError(f"must be real number, not {type(value).__name__}")
    return float(value)


def _real_float(value: object, type_message: str) -> float:
    # float() also parses text and byte buffers. Require the numeric protocol.
    if isinstance(value, (str, bytes, bytearray)) or not _is_float_like(value):
        raise TypeError(type_message)
    return float(value)


def _is_float_like(value: object) -> TypeGuard[FloatLike]:
    # Look the methods up on the type, as float() does.
    cls = type(value)
    return hasattr(cls, "__float__") or hasattr(cls, "__index__")


def _require_positional(value: object, name: str) -> None:
    # Mappings and sets (also set-like views such as dict.keys()) have no
    # positional order; str, bytes and bytearray are not sequences of numbers.
    if isinstance(value, (Mapping, Set, str, bytes, bytearray)):
        raise TypeError(f"{name} must be a sequence")
