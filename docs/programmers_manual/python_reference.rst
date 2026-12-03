Python modules and constants
============================

.. automodule:: swisseph

.. automodule:: swisseph.capi

.. py:module:: swisseph.legacy

The compatibility interface retains the calling conventions of the original
wrapper. See :doc:`migration` for examples of adapting code to the current
Python interface.

Calculation errors
------------------

.. autoclass:: swisseph.SwissEphemerisError

   .. py:attribute:: function

      Name of the public Python function that reported the error.

   .. py:attribute:: return_code

      Negative status associated with the failure.

   .. py:attribute:: xx

      Output values available when the calculation failed.

   .. py:attribute:: serr

      Original Swiss Ephemeris diagnostic message.

Constants
---------

.. autofunction:: swisseph.constants.describe

This alphabetical reference lists every public constant with its value
and description from the bundled extension. The names retain their
original Swiss Ephemeris spelling. See :doc:`planetary_positions/bodies/index`
for body numbers and
:doc:`planetary_positions/options_chosen_by_flag_bits/index`
for guidance on combining calculation flags.

.. automodule:: swisseph.constants
