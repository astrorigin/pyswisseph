# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Static assertions for swisseph.SwissEphemerisError.

Run with mypy --strict: an expected error is marked with a type: ignore
comment, and --strict reports the comment as unused if the error is gone.
"""

from typing import assert_type
import swisseph as swe

try:
    swe.fixstar_mag("Spica")
except swe.SwissEphemerisError as error:
    assert_type(error.function, str)
    assert_type(error.return_code, int)
    assert_type(error.serr, str)
    assert_type(error.xx, tuple[float, ...] | tuple[tuple[float, ...], ...])
    # Optional attributes: declared, present only where documented.
    assert_type(error.star, str | None)
    assert_type(error.magnitude, float)
    assert_type(error.sector, float)
    assert_type(error.attributes, tuple[float, ...])
    assert_type(error.atmosphere, tuple[float, ...])
    assert_type(error.observer, tuple[float, ...])
    assert_type(error.objectname, str)
    first = error.xx[0]
    if isinstance(first, tuple):
        assert_type(first, tuple[float, ...])
    else:
        # Pyright spells a narrowed float as float | int, which assert_type
        # does not match; an assignment checks the same in every tool.
        number: float = first

    # Expected errors.
    error.xx[0] + 1.0  # type: ignore[operator]
    error.nonexistent  # type: ignore[attr-defined]
    error.star = 1  # type: ignore[assignment]
    swe.SwissEphemerisError("calc", -1, [1.0], "")  # type: ignore[arg-type]
