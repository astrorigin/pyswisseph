# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Exception raised by the Python-oriented API."""

# Output values: floats, or one tuple of floats per point for nod_aps()
# and nod_aps_ut() (ascending and descending node, perihelion, aphelion).
_Outputs = tuple[float, ...] | tuple[tuple[float, ...], ...]


class SwissEphemerisError(RuntimeError):
    """Fatal error reported by a Swiss Ephemeris calculation.

    The primary output is available in :attr:`xx`. Functions document
    any additional output attributes. The exception text includes the
    public function name, and :attr:`serr` preserves the original libswe
    message. Longitude and node crossings use a synthetic status of -1
    when libswe signals a failure by returning a date earlier than the
    search start.

    Additional output attributes exist only on errors raised by the
    functions that set them; reading one elsewhere raises
    AttributeError:

    - ``star``: fixstar(), fixstar2(), fixstar_ut(), fixstar2_ut(),
      fixstar_mag(), fixstar2_mag(); ``None`` for a planet with
      gauquelin_sector(), lun_occult_when_glob(), lun_occult_when_loc(),
      lun_occult_where(), rise_trans() and rise_trans_true_hor().
    - ``magnitude``: fixstar_mag(), fixstar2_mag().
    - ``sector``: gauquelin_sector().
    - ``attributes``: lun_eclipse_when_loc(), lun_occult_when_loc(),
      lun_occult_where(), sol_eclipse_when_loc(), sol_eclipse_where().
    - ``atmosphere`` and ``observer``: heliacal_angle(),
      heliacal_pheno_ut(), heliacal_ut(), topo_arcus_visionis(),
      vis_limit_mag().
    - ``objectname``: vis_limit_mag().

    :Param str function: Name of the public Python function that failed.
    :Param int return_code: Negative status from libswe or the wrapper.
    :Param tuple xx: Output values produced by libswe before the failure
        was reported: floats, or four tuples of floats for nod_aps() and
        nod_aps_ut().
    :Param str serr: Original libswe error message.
    """

    function: str
    return_code: int
    xx: _Outputs
    serr: str
    # Set after construction by the functions listed in the docstring.
    star: str | None
    magnitude: float
    sector: float
    attributes: tuple[float, ...]
    atmosphere: tuple[float, ...]
    observer: tuple[float, ...]
    objectname: str

    def __init__(self, function: str, return_code: int, xx: _Outputs, serr: str):
        """Initialize a Swiss Ephemeris error.

        :Args: str function, int return_code, tuple xx, str serr

        :Param str function: Name of the public Python function that failed.
        :Param int return_code: Negative status from libswe or the wrapper.
        :Param tuple xx: Output values produced by libswe.
        :Param str serr: Original libswe error message.
        """
        self.function = function
        self.return_code = return_code
        self.xx = xx
        self.serr = serr
        super().__init__("swisseph.%s: %s" % (function, serr))

    def __reduce__(self) -> tuple[object, ...]:
        # Class, constructor arguments, then the optional attributes.
        return type(self), (self.function, self.return_code, self.xx, self.serr), self.__dict__
