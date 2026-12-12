==================================================================
Find the next occultation of a planet or star by the moon globally
==================================================================

.. libswe-source: P050 SWE-005 SWE-017 SWE-020

The same function can also be used for global solar eclipses instead of
``sol_eclipse_when_glob()``, but is a bit less efficient.

A centrality filter without an event type selects all compatible types.
The Python API expands the mask before calling libswe, following the
Swiss Ephemeris 3 convention (SWE-020).

=======================  =================================  ==================
Centrality               Sun                                Other targets
=======================  =================================  ==================
``SE_ECL_CENTRAL``       Total, annular, hybrid             Total
``SE_ECL_NONCENTRAL``    Total, annular, partial            Total, partial
Both                     Total, annular, hybrid, partial    Total, partial
=======================  =================================  ==================

For a planet or fixed star, a selection consisting only of annular
(``SE_ECL_ANNULAR``) or hybrid (``SE_ECL_ANNULAR_TOTAL``) types raises
``ValueError``, even in one-try mode. A mixed selection such as
``SE_ECL_TOTAL | SE_ECL_ANNULAR`` still allows a total occultation.

CAPI and legacy pass the mask unchanged. In libswe 2.10.04, centrality
alone can cause a search to run to the end of the ephemeris, and a
request for annular or hybrid events can silently return another type.
Check the event flags, including the centrality (SWE-005).

.. autofunction:: swisseph.lun_occult_when_glob

..
