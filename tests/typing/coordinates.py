# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Static assertions for the coordinate types exposed by the built package."""

from typing import assert_type
import swisseph as swe
from swisseph import types
from swisseph.types import PositionCoordinates

planet = swe.calc_ut(2451545.0, 4).coordinates
assert_type(
    planet,
    PositionCoordinates
    | types.ObliquityNutation
    | tuple[float, float, float, float, float, float],
)
if isinstance(planet, types.EquatorialCoordinates):
    assert_type(planet.right_ascension, float)
elif isinstance(planet, types.CartesianCoordinates):
    assert_type(planet.z_speed, float)
elif isinstance(planet, types.ObliquityNutation):
    assert_type(planet.nutation_longitude, float)
elif isinstance(planet, types.SphericalCoordinates):
    assert_type(planet.longitude_speed, float)
else:
    # Index the plain tuple: ty spells the narrowed type as an
    # intersection that assert_type cannot match.
    assert_type(planet[5], float)

star = swe.fixstar2("Spica", 2451545.0).coordinates
assert_type(star, PositionCoordinates)
if isinstance(star, types.EquatorialCoordinates):
    assert_type(star.declination, float)
node = swe.nod_aps(2451545.0, 4).ascending_node
if isinstance(node, types.CartesianCoordinates):
    assert_type(node.x, float)
