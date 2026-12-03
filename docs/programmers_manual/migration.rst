Migrating from v2.10.03.2
==========================

Update calculation calls
------------------------

With the v2.10.03.2 wrapper:

.. code-block:: python

   import swisseph as swe

   jd = swe.julday(2000, 1, 1, 12.0)
   coordinates, flags = swe.calc_ut(
       jd, swe.SUN, swe.FLG_MOSEPH | swe.FLG_SPEED
   )

With the redesigned package:

.. code-block:: python

   import swisseph as swe
   from swisseph import constants as c

   jd = swe.julday(2000, 1, 1, 12.0)
   flags, coordinates, message = swe.calc_ut(
       jd, c.SE_SUN, flags=c.SEFLG_MOSEPH | c.SEFLG_SPEED
   )

Constants live under :mod:`swisseph.constants` and retain their
``SE_`` or ``SEFLG_`` prefixes. This call now returns the flags first,
followed by coordinates and the original diagnostic message. A fatal
calculation raises :class:`swisseph.SwissEphemerisError`, which preserves
the status and diagnostic. Check each function's return contract when
updating existing code.

Choose an interface
-------------------

Use ``swisseph`` for new Python code. Existing code can import
``from swisseph import legacy as swe`` to use the compatibility interface.
Use ``swisseph.capi`` if you need the positional calls and raw return
codes of the native interface.

The published Pyswisseph distribution version follows the historical
scheme of the library version plus a wrapper release counter, such as
``2.10.03.2``. The optional ``.devN`` suffix marks a development release.
In Python, ``swisseph.__version__`` is the separate wrapper date code
(currently |wrapper-date-code|), and ``swisseph.version()`` reports the
bundled Swiss Ephemeris version.

Changes in the bundled Swiss Ephemeris
--------------------------------------

The development package bundles Swiss Ephemeris |libswe-version|. The current
planetary and lunar files described in the upstream manual are based on
JPL DE441, which is also the default for direct JPL lookups. The updated
Delta T model and ephemeris files can change numerical results. Calculation
results at file boundaries no longer depend on the call history, and
supported house systems now use closed-form cusp speeds.

Record the libswe version and the data files used when comparing results
against an older installation. See :func:`swisseph.get_denum` for the DE
number associated with the Swiss planetary ephemeris and
:func:`swisseph.get_current_file_data` for the active file metadata.
