Python modules and constants
============================

.. automodule:: swisseph

.. automodule:: swisseph.capi

.. py:module:: swisseph.legacy

The compatibility interface retains the calling conventions of the original
wrapper. See :doc:`migration` for examples of adapting code to the current
Python interface.

Input validation
----------------

Integer arguments accept objects that implement the integer index protocol,
including ``IntEnum`` and ``IntFlag`` values. Real arguments accept the numeric
float or index protocol. Numeric strings and byte buffers do not stand in
for numbers. Booleans are accepted as numbers, but options documented as
booleans, such as ``backwards`` and ``one_try``, require ``bool``.

Use ordered sequences for coordinates and other positional arrays. Some
functions accept an iterable of a fixed length; others use the required
prefix of an indexable sequence. Each function documents the expected
length and units. Geographic longitude is east-positive and remains
unnormalized by the Python layer. Latitude is north-positive. Altitude
limits depend on the calculation.

Expect ``TypeError`` for incompatible input types, ``ValueError`` for values
outside a supported domain, and ``OverflowError`` when a number cannot be
represented by the conversion. The native boundary also rejects arguments
that would make a call unsafe. Calculation failures from libswe retain
their diagnostics in :class:`swisseph.SwissEphemerisError` where documented.
The first error reported for a call with several invalid inputs may vary.

Native validation limits
~~~~~~~~~~~~~~~~~~~~~~~~

The bundled libswe's heliacal search uses an event and body to index a
conjunction table for the visibility-limit method. The wrapper rejects
out-of-range event numbers and numbered asteroid searches that would use
that table. An upstream fix could check the event, bounds-check the table
index, and compute asteroid conjunctions without the planet table.

Parts of libswe convert Julian days or derived dates to C integers.
The wrappers guard the affected date inputs before calling those paths.
An upstream fix could validate dates and intermediate conversions before
using integer calendar fields or starting a rise and set search.

Fixed-star lookups also accept catalogue numbers as strings. The wrapper
rejects a number that would overflow libswe's integer conversion. Upstream,
the lookup could use a checked conversion and report the out-of-range
number through its normal error result.

The global occultation routine may broaden its centrality mask even when
the caller specifies centrality. Inspect the returned flags to see which
type was found. An upstream fix could default the centrality bits only
when the caller omits them.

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
