# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

# Continue from datetime_example1.py.
utc = swe.jdet_to_utc(jdet)
local = swe.utc_time_zone(*utc, offset=-tzoffset)
