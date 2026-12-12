==========================
Where the orbits come from
==========================

An ephemeris can only be as good as the orbit it starts from. An orbit is
determined from all observations of an asteroid, which usually cover only the
last few decades.

- Most asteroids: we use the orbital elements of the asteroid database
  astorb.dat of Lowell Observatory (Flagstaff, Arizona), which is updated
  daily.

- The 362 largest asteroids and Kuiper Belt objects: for these we do not
  compute the orbits ourselves but take the positions directly from JPL's
  ephemeris SB441-N373. JPL computed this ephemeris together with its planetary
  ephemeris DE441, including the mutual attraction of these 373 bodies.
  Exceptions are 28978 Ixion and 307261 Mani, which agree better with JPL
  Horizons when computed with our own method.

- Near-Earth asteroids and other special cases: for about 2700 asteroids our
  files are made from positions computed by JPL Horizons. These are:

    - 2293 asteroids that cross the orbit of the Earth (94 named, 2199
      unnamed);

    - 239 asteroids that do not cross the Earth's orbit but come closer than
      0.05 AU (7.5 million km) to Mercury, Venus or Mars between 1900 and 2100;

    - about 160 further asteroids for which files computed with our own program
      showed the largest differences from Horizons.

For the first two groups too, files computed with our own program differed more
or less consistently from Horizons, so we use Horizons' positions instead.
Because Horizons provides asteroid positions only from 1600 on, these files
cover the years 1600 to 2100 (Apophis to 2200). They are short files, even for
named asteroids such as 1566 Icarus or 3200 Phaethon.

When an asteroid has been observed again, its orbit improves. We recompute an
asteroid when its observation period has grown by more than 5 percent since its
file was made, and also when it has received a name, because it then needs a
long file.

..
