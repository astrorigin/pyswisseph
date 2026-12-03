========================
Get the name of a planet
========================

This function allows to find a planetary or asteroid name, when the planet
number is given. The function definition is:

.. autofunction:: swisseph.get_planet_name

.. note::

    You can create a copy named ``seasnam2.txt`` sorted by asteroid
    designation instead of by number:

    .. code-block:: console

        sort -k 1.7 seasnam.txt > seasnam2.txt

Here are short samples of ``seasnam.txt`` and its sorted variant.
Download ``seasnam.txt`` from the
`upstream GitHub ephe directory <https://github.com/aloistr/swisseph/tree/master/ephe>`_.

``seasnam.txt``:

.. literalinclude:: seasnam_sample.txt

``seasnam2.txt``:

.. literalinclude:: seasnam2_sample.txt

..
