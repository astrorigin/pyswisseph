# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Arguments rejected statically, as they are at runtime (TypeError).

Run with mypy --strict: each expected error carries a type: ignore comment
with its code, and --strict reports the comment as unused if the error
disappears. ty does not honor codes in type: ignore comments.
"""

import swisseph as swe

# A numeric string is not a real number.
swe.degnorm("12.5")  # type: ignore[arg-type]
# A string is an iterable of strings, not of real numbers.
swe.cotrans("123", -23.4)  # type: ignore[arg-type]
# A float body does not implement the index protocol.
swe.calc_ut(2451545.0, 4.0)  # type: ignore[arg-type]
# A path is a str, bytes or os.PathLike, not a number.
swe.set_ephe_path(1)  # type: ignore[arg-type]
