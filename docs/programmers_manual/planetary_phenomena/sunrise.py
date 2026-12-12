#!/usr/bin/env python3
# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import swisseph as swe
from swisseph import constants as c

geopos = (76.5, 30.0, 0.0)  # east longitude, north latitude, altitude in meters
start = swe.julday(2017, 4, 12, hour=0.0) - geopos[0] / 360.0
method = c.SE_BIT_HINDU_RISING

for label, event in (("Sunrise", c.SE_CALC_RISE), ("Sunset", c.SE_CALC_SET)):
    code, time, star_name, message = swe.rise_trans(
        start, c.SE_SUN, event | method, geopos, flags=c.SEFLG_MOSEPH
    )
    if message:
        print(message)
    if code == -2:  # No event found in the search window.
        print(f"{label}: no event found")
    else:
        year, month, day, hour = swe.revjul(time)
        print(f"{label}: {year:04d}-{month:02d}-{day:02d} at {hour:.6f} UT")
