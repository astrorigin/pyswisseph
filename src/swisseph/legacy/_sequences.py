# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Sequence arguments of the legacy functions."""

from collections.abc import Mapping as _Mapping
from numbers import Number as _Number


def _sequence_to_legacy_doubles(sequence, function, argument, length=3):
    if isinstance(sequence, _Mapping) or not hasattr(type(sequence), "__getitem__"):
        raise TypeError(
            "swisseph.%s: %s: is not a sequence object" % (function, argument)
        )

    try:
        sequence_length = len(sequence)
    except TypeError:
        raise TypeError(
            "swisseph.%s: %s: is not a sequence object" % (function, argument)
        ) from None

    if sequence_length < length:
        raise TypeError(
            "swisseph.%s: %s: is not a sequence of length >= %d"
            % (function, argument, length)
        )

    result = []
    for index in range(length):
        item = sequence[index]
        if not isinstance(item, (int, float)):
            if not isinstance(item, _Number):
                raise TypeError(
                    "swisseph.%s: %s: item %d is not a number"
                    % (function, argument, index)
                )
            raise TypeError(
                "swisseph.%s: %s: item %d must be a float or int"
                % (function, argument, index)
            )
        result.append(float(item))

    return tuple(result)
