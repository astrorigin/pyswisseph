================
Heliacal details
================

.. libswe-source: P063 SWE-013

The function ``heliacal_pheno_ut()`` provides data that are relevant for the
calculation of heliacal risings and settings. This function does not provide
data of heliacal risings and settings, just some additional data mostly used
for test purposes. To calculate heliacal risings and settings, please use the
function ``heliacal_ut()`` documented further above
(See :doc:`heliacal_risings_and_settings`).

.. autofunction:: swisseph.heliacal_pheno_ut

Interpreting a VR visibility interval
=====================================

A successful calculation can return only part of a visibility window.
When neither threshold crossing is found, libswe can estimate one endpoint
by offsetting the optimum by 0.000001 day (0.0864 seconds). This offset
does not measure the duration of visibility. If the optimum is unavailable,
the result can even contain an endpoint near Julian day zero.

Libswe also limits an endpoint using the object's rise or set time. The
selected set can precede the first visibility estimate. The signed
difference is then negative. Its meaning as a diagnostic is undocumented.
Do not swap the dates or take the absolute value of the duration.

For example, to select a complete interval within a particular observing
period, supply its bounds as Julian days UT. This example accepts a missing
optimum but checks its position when present. The tolerance of one
millisecond allows for rounding when subtracting modern Julian dates.

.. code-block:: python

    import math
    from swisseph.constants import TJD_INVALID

    def visibility_interval(result, start_ut, end_ut):
        d = result.details
        first, best, last = (d.vr_first_julian_day, d.vr_optimum_julian_day,
                             d.vr_last_julian_day)
        duration = d.visibility_duration_days
        if any(v == TJD_INVALID or not math.isfinite(v)
               for v in (first, last, duration)):
            return None
        if not start_ut <= first <= last <= end_ut or duration < 0:
            return None
        if best != TJD_INVALID and not first <= best <= last:
            return None
        if not math.isclose(duration, last - first, rel_tol=0, abs_tol=0.001 / 86400):
            return None
        return first, last

A skipped calculation can return three unavailable dates and a zero
duration. A rejected interval does not establish that the object was
invisible. The original estimates remain available in ``result.details``.

Visibility geometry
===================

.. autofunction:: swisseph.heliacal_angle

.. autofunction:: swisseph.topo_arcus_visionis
