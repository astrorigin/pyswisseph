==========
Refraction
==========

.. libswe-source: P060 SWE-008 SWE-012

The refraction depends on the atmospheric pressure and temperature at the
location of the observer.

.. autofunction:: swisseph.refrac

.. autofunction:: swisseph.refrac_extended

This function was created thanks to and with the help of the archaeoastronomer
Victor Reijs.

An elevated observer can see objects below the geometric horizon, the
plane perpendicular to gravity. The *dip* is the signed altitude of the
ideal horizon, as seen over an unobstructed spherical surface. It is
normally negative above sea level and zero at sea level.

Supply the atmospheric pressure at the observer in hPa. Passing zero to
``refrac_extended()`` does not request a pressure estimate and can still
produce a nonzero correction.

For a finite dip, the two directions use the apparent altitude to decide
whether to apply the conversion.

- With ``SE_TRUE_TO_APP``, libswe returns the apparent altitude if it
  reaches or exceeds the ideal horizon. Otherwise it returns the input
  true altitude.
- With ``SE_APP_TO_TRUE``, libswe converts an apparent altitude at or
  above the ideal horizon. Below it, libswe returns the input unchanged.

At the exact dip, use ``result.converted_altitude`` for the true altitude
in the second case. For example, at sea level with an apparent altitude
of 0°, pressure of 1013 hPa, temperature of 15 °C and lapse rate of
0.0065 K/m, the converted altitude is approximately −0.559739°. The
native details can still report two zero altitudes and zero correction.
Comparing the two detail altitudes alone cannot tell you whether libswe
converted the input.
