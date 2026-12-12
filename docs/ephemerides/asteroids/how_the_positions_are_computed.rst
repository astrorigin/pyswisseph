==============================
How the positions are computed
==============================

Our program numint3 computes the motion of each asteroid by numerical
integration. It goes back to the numerical integrator of the solar system in
Stephen L. Moshier's program DE118i, which Dieter Koch adapted for the Swiss
Ephemeris from 1996 on.

The program starts from the orbit at the date for which the elements are given
and integrates step by step backward to 3000 BCE (1500 for short files) and
forward to 3000 CE (2100). It takes into account:

- the attraction of the Sun, the planets, the Moon and Pluto, with their
  positions from JPL's planetary ephemeris DE441;

- the attraction of the 16 most massive asteroids (Ceres, Pallas, Vesta, Juno,
  Hygiea, Davida, Interamnia, Europa, Sylvia, Eunomia, Psyche, Camilla, Thisbe,
  Iris, Euphrosyne, Cybele), with their positions and masses from JPL;

- the effects of general relativity.

The step size depends on how close the asteroid comes to the Sun: from 8 days
for distant bodies down to 3 hours for those that come closest. The results are
then compressed into the files, using the same method as for the planets.

Why 16 asteroids? JPL Horizons, the reference that most people use to check
asteroid positions, works with exactly these 16 asteroids. Our positions are
therefore computed in the same way as those of Horizons and can be checked
against them. In tests we also computed asteroids with all 343 main-belt
asteroids of JPL's planetary ephemeris. Over 1500 to 2100 this moved the
positions of typical asteroids by about 2 arcseconds (as seen from the Sun).

Distant bodies. For Kuiper Belt objects, the other large Kuiper Belt objects
(such as Eris, Haumea or Makemake) matter more than the main-belt asteroids.
Between 3000 BCE and 3000 CE they change the positions by up to 10 arcseconds.
Between 1920 and 2050 their effect is below 0.02 arcsecond. Horizons does not
include them either. We may add them later for distant bodies, together with
further large Kuiper Belt objects whose orbits become well established.

Files made before November 2026 were computed with only Ceres, Pallas and Vesta
as perturbing asteroids. They are replaced as the asteroids are recomputed.

..
