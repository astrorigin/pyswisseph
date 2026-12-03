#!/usr/bin/env python3
# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import swisseph as swe
from swisseph import constants as c

flags = c.SEFLG_MOSEPH | c.SEFLG_SPEED
bodies = (c.SE_SUN, c.SE_MOON, c.SE_MERCURY, c.SE_VENUS, c.SE_MARS,
          c.SE_JUPITER, c.SE_SATURN, c.SE_URANUS, c.SE_NEPTUNE, c.SE_PLUTO)

while True:
    date = input("Date (d.m.y)? Type . to exit: ")
    if date == ".":
        break
    try:
        day, month, year = map(int, date.split("."))
        valid, jd = swe.date_conversion(year, month, day, hour=0.0)
    except (ValueError, OverflowError):
        valid = False
    if not valid:
        print("Invalid calendar date.")
        continue

    print(f"Julian day at midnight UT: {jd}")
    print("Body\tLongitude\tLatitude\tDistance\tSpeed in longitude")
    for body in bodies:
        try:
            used_flags, coordinates, message = swe.calc_ut(jd, body, flags=flags)
        except swe.SwissEphemerisError as error:
            print(error)
            continue
        if message:
            print(message)
        name = swe.get_planet_name(body)
        values = "\t".join(f"{value:.7f}" for value in coordinates[:4])
        print(f"{name}\t{values}")
