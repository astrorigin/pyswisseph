# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Static assertions for swisseph.constants (constants.pyi).

Run with mypy --strict: an expected error is marked with a type: ignore
comment, and --strict reports the comment as unused if the error is gone.
"""

from typing import assert_type
import swisseph as swe
from swisseph import constants
from swisseph.constants import SE_AUNIT_TO_KM, SE_FNAME_DE441, SE_MARS
from swisseph.constants import *  # noqa: F403

assert_type(SE_MARS, int)
assert_type(SE_AUNIT_TO_KM, float)
assert_type(SE_FNAME_DE441, str)
assert_type(constants.SEFLG_MOSEPH | constants.SEFLG_SPEED, int)
assert_type(swe.constants.TJD_INVALID, float)
assert_type(SEFLG_SWIEPH, int)  # from the star import
assert_type(constants.describe("SE_MARS"), str)
assert_type(swe.capi._constant_docs, dict[str, str])  # private, used by describe()
swe.calc_ut(2451545.0, SE_MARS, SEFLG_SPEED)

# Expected errors.
constants.SE_MRAS  # type: ignore[attr-defined]
constants.SE_MARS = 5  # type: ignore[misc]
constants.describe(4)  # type: ignore[arg-type]
constants._capi  # type: ignore[attr-defined]
