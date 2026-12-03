#!/usr/bin/env python3
# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import swisseph as swe
from swisseph import constants as c

flags = c.SEFLG_MOSEPH
start = swe.julday(2000, 1, 1)
eclipse_type = c.SE_ECL_TOTAL | c.SE_ECL_CENTRAL | c.SE_ECL_NONCENTRAL

# Find the next total solar eclipse and the position of its maximum.
event_flags, times, message = swe.sol_eclipse_when_glob(
    start, flags=flags, eclipse_type=eclipse_type
)
maximum = times[0]
event_flags, geopos, attributes, location_message = swe.sol_eclipse_where(
    maximum, flags=flags
)

# Find the contact times at that position, starting one day earlier.
observer = (geopos[0], geopos[1], 0.0)
event_flags, times, attributes, local_message = swe.sol_eclipse_when_loc(
    maximum - 1, observer, flags=flags
)
for diagnostic in (message, location_message, local_message):
    if diagnostic:
        print(diagnostic)

for label, jd in zip(("Maximum", "First contact", "Second contact",
                      "Third contact", "Fourth contact"), times):
    if jd:
        print(label, swe.revjul(jd))
