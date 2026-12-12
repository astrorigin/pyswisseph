==============================
Chaotic orbits and time limits
==============================

Some asteroids come so close to a planet that their further path depends very
sensitively on tiny details of their orbit. Before such an encounter (or after
it, for the future), their positions cannot be computed reliably any more.

Our program detects this. For asteroids that cross the orbit of a planet, it
computes the orbit a second time with very slightly changed elements. Where the
two computations differ by more than 5 degrees, the file ends. Example: 8709
Kadlu passes Mars at 0.018 AU (2.7 million km) in the year 1006. With its
present orbit, its positions can be computed reliably back to about 340 CE.

..
