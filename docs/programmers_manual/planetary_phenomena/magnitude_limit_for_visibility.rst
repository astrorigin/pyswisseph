==============================
Magnitude limit for visibility
==============================

.. libswe-source: P062 SWE-014

Check ``result.return_code`` before interpreting the result of
:func:`swisseph.vis_limit_mag`. A value of -2 means the object is below
the local horizon. For a nonnegative status, the model predicts visibility
when ``result.details.object_magnitude`` is smaller than
``result.details.limiting_magnitude``.

The native test options ``SE_HELFLAG_VISLIM_PHOTOPIC`` and
``SE_HELFLAG_VISLIM_SCOTOPIC`` select a vision model on input. To read
the model used, test the output mask only after checking the sign.
For example, in Python ``-2 & 2`` evaluates to ``2``, even though -2
carries no vision information.

.. code-block:: python

    from swisseph.constants import SE_SCOTOPIC_FLAG

    if result.return_code >= 0:
        scotopic = bool(result.return_code & SE_SCOTOPIC_FLAG)

The bundled library does not report proximity to the transition between
the two models. An unset ``SE_MIXEDOPIC_FLAG`` cannot rule it out.

.. autofunction:: swisseph.vis_limit_mag
