# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import swisseph as swe

tzoffset = 5.5  # Indian Standard Time
utc = swe.utc_time_zone(2021, 8, 19, 15, 25, 0, offset=tzoffset)
status, (jdet, jdut), message = swe.utc_to_jd(*utc)
if message:
    print(message)
