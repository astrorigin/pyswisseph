# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

from collections.abc import Mapping
from math import isfinite
from operator import index
from typing import Any


def _check_latitude(value: float, name: str) -> None:
    if not -90 <= value <= 90:
        raise ValueError(f"{name} must be between -90 and 90 degrees")


def _exact_items(value: Any, name: str, length: int) -> tuple[Any, ...]:
    items = _iterable_items(value, name)
    if len(items) != length:
        raise ValueError(f"{name} must contain exactly {length} items")
    return items


def _finite_float(value: Any, name: str, *, plural: bool = False) -> float:
    type_message = f"{name} must be {'real numbers' if plural else 'a real number'}"
    number = _real_float(value, type_message)
    if not isfinite(number):
        raise ValueError(f"{name} must be finite")
    return number


def _geopos_items(value: Any) -> tuple[Any, Any, Any]:
    try:
        if isinstance(value, (Mapping, str, bytes, bytearray)) or len(value) < 3:
            raise TypeError
        return value[0], value[1], value[2]
    except (TypeError, KeyError, IndexError):
        raise TypeError("geopos must be a sequence of at least three items") from None


def _indexed_items(value: Any, name: str, length: int) -> tuple[Any, ...]:
    _require_positional(value, name)
    try:
        if len(value) >= length:
            return tuple(value[i] for i in range(length))
    except (TypeError, KeyError, IndexError):
        pass
    raise TypeError(f"{name} must be a sequence of at least {length} items")


def _integer(value: Any, name: str) -> int:
    try:
        return index(value)
    except TypeError:
        raise TypeError(f"{name} must be an integer") from None


def _iterable_items(value: Any, name: str) -> tuple[Any, ...]:
    _require_positional(value, name)
    try:
        return tuple(value)
    except TypeError:
        raise TypeError(f"{name} must be a sequence") from None


def _latin1_char(value: str, name: str) -> bytes:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    if len(value) != 1:
        raise ValueError(f"{name} must contain exactly one character")
    try:
        return value.encode("latin-1")
    except UnicodeEncodeError:
        raise ValueError(f"{name} must be a Latin-1 character") from None


def _real_float(value: Any, type_message: str) -> float:
    # float() also parses text and byte buffers. Require the numeric protocol.
    cls = type(value)
    if isinstance(value, (str, bytes, bytearray)) or not (
        hasattr(cls, "__float__") or hasattr(cls, "__index__")
    ):
        raise TypeError(type_message)
    return float(value)


def _require_positional(value: Any, name: str) -> None:
    if isinstance(value, (Mapping, str, bytes, bytearray)):
        raise TypeError(f"{name} must be a sequence")
