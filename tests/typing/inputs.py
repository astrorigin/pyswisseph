# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Static assertions for the argument annotations of the Python layer.

Every call below is accepted at runtime, so a type checker must accept it
too: mypy --strict, Pyright and ty report no error. Calls rejected
statically are in inputs_rejected.py.
"""

from collections.abc import Iterator
from decimal import Decimal
from enum import IntEnum
from fractions import Fraction
from pathlib import Path
from typing import assert_type

import swisseph as swe
from swisseph import constants, types
from swisseph.types import FloatLike, PositionCoordinates


class Body(IntEnum):
    MARS = constants.SE_MARS


class Real:
    """A user type implementing only the float protocol."""

    def __float__(self) -> float:
        return 2451545.0


class Index:
    """A user type implementing only the index protocol."""

    def __index__(self) -> int:
        return constants.SE_MARS


def site() -> Iterator[FloatLike]:
    yield Fraction(17, 2)
    yield Decimal("47.37")
    yield 400


# Real arguments: float protocol, index protocol, user types.
assert_type(swe.calc_ut(Real(), Index(), constants.SEFLG_MOSEPH),
            types.CalculationResult)
assert_type(swe.pheno_ut(2451545, Body.MARS, flags=Index()),
            types.PhenomenaResult)
assert_type(swe.julday(2000, 1, 1, Fraction(25, 2)), float)
assert_type(swe.degnorm(True), float)  # bool is an int, here and at runtime

# Positional arrays: any iterable of real numbers.
assert_type(swe.cotrans([10, 20.5, Fraction(1)], -23.4),
            types.CoordinateTransformResult)
assert_type(swe.house_pos(100.0, 47.0, 23.4, (10.0, 0.0)).position, float)
assert_type(swe.rise_trans(2451545.0, "Spica", 1, site()),
            types.RiseTransitResult)
assert_type(swe.lun_eclipse_how(2451545.0, None),
            types.LunarEclipseCircumstances)

# Paths.
swe.set_ephe_path(Path("/usr/share/sweph"))
swe.set_ephe_path(b"/usr/share/sweph")
swe.set_ephe_path(None)
swe.set_jpl_file(Path("de441.eph"))


# Aliases are reusable in user annotations.
def longitude(position: PositionCoordinates) -> float:
    if isinstance(position, types.SphericalCoordinates):
        return position.longitude
    return 0.0
