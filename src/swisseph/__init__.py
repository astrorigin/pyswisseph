# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Python interface to the Swiss Ephemeris.

This package provides a Python-oriented interface built on
:mod:`swisseph.capi`. Constants defined by the Swiss Ephemeris C API are
available from :mod:`swisseph.constants`. Named result types are available
from :mod:`swisseph.types`. When a result tuple includes a native status or return flags, that value comes first. Native diagnostic
messages come last.

Use :mod:`swisseph.capi` when direct access to the underlying C API is
required.

Project links
-------------

* `Pyswisseph on PyPI <https://pypi.org/project/pyswisseph/>`_
* `Swiss Ephemeris documentation <https://www.astro.com/swisseph/>`_
"""

from . import constants as constants
from . import types as types
from ._angles import (
    cotrans,
    cotrans_sp,
    cs2degstr,
    cs2lonlatstr,
    cs2timestr,
    csnorm,
    csroundsec,
    d2l,
    deg_midp,
    degnorm,
    difcs2n,
    difcsn,
    difdeg2n,
    difdegn,
    difrad2n,
    rad_midp,
    radnorm,
    split_deg,
)
from ._crossings import (
    helio_cross,
    helio_cross_ut,
    mooncross,
    mooncross_node,
    mooncross_node_ut,
    mooncross_ut,
    solcross,
    solcross_ut,
)
from ._eclipses import (
    lun_eclipse_how,
    lun_eclipse_when,
    lun_eclipse_when_loc,
    lun_occult_when_glob,
    lun_occult_when_loc,
    lun_occult_where,
    sol_eclipse_how,
    sol_eclipse_when_glob,
    sol_eclipse_when_loc,
    sol_eclipse_where,
)
from ._errors import (
    SwissEphemerisError,
)
from ._heliacal import (
    heliacal_angle,
    heliacal_pheno_ut,
    heliacal_ut,
    topo_arcus_visionis,
    vis_limit_mag,
)
from ._horizon import (
    azalt,
    azalt_rev,
    refrac,
    refrac_extended,
    rise_trans,
    rise_trans_true_hor,
)
from ._houses import (
    gauquelin_sector,
    house_name,
    house_pos,
    houses,
    houses_armc,
    houses_armc_ex2,
    houses_ex,
    houses_ex2,
)
from ._positions import (
    calc,
    calc_pctr,
    calc_ut,
    fixstar,
    fixstar2,
    fixstar2_mag,
    fixstar2_ut,
    fixstar_mag,
    fixstar_ut,
    get_orbital_elements,
    get_planet_name,
    nod_aps,
    nod_aps_ut,
    orbit_max_min_true_distance,
    pheno,
    pheno_ut,
)
from ._settings import (
    close,
    get_astro_models,
    get_ayanamsa,
    get_ayanamsa_ex,
    get_ayanamsa_ex_ut,
    get_ayanamsa_name,
    get_ayanamsa_ut,
    get_current_file_data,
    get_denum,
    get_library_path,
    get_tid_acc,
    set_astro_models,
    set_delta_t_userdef,
    set_ephe_path,
    set_interpolate_nut,
    set_jpl_file,
    set_lapse_rate,
    set_sid_mode,
    set_tid_acc,
    set_topo,
    version,
)
from ._time import (
    date_conversion,
    day_of_week,
    deltat,
    deltat_ex,
    jdet_to_utc,
    jdut1_to_utc,
    julday,
    lat_to_lmt,
    lmt_to_lat,
    revjul,
    sidtime,
    sidtime0,
    time_equ,
    utc_time_zone,
    utc_to_jd,
)


__version__ = 20261129

__all__ = (
    "SwissEphemerisError",
    "azalt",
    "azalt_rev",
    "calc",
    "calc_pctr",
    "calc_ut",
    "close",
    "constants",
    "cotrans",
    "cotrans_sp",
    "cs2degstr",
    "cs2lonlatstr",
    "cs2timestr",
    "csnorm",
    "csroundsec",
    "d2l",
    "date_conversion",
    "day_of_week",
    "deg_midp",
    "degnorm",
    "deltat",
    "deltat_ex",
    "difcs2n",
    "difcsn",
    "difdeg2n",
    "difdegn",
    "difrad2n",
    "fixstar",
    "fixstar2",
    "fixstar2_mag",
    "fixstar2_ut",
    "fixstar_mag",
    "fixstar_ut",
    "gauquelin_sector",
    "get_astro_models",
    "get_ayanamsa",
    "get_ayanamsa_ex",
    "get_ayanamsa_ex_ut",
    "get_ayanamsa_name",
    "get_ayanamsa_ut",
    "get_current_file_data",
    "get_denum",
    "get_library_path",
    "get_orbital_elements",
    "get_planet_name",
    "get_tid_acc",
    "heliacal_angle",
    "heliacal_pheno_ut",
    "heliacal_ut",
    "helio_cross",
    "helio_cross_ut",
    "house_name",
    "house_pos",
    "houses",
    "houses_armc",
    "houses_armc_ex2",
    "houses_ex",
    "houses_ex2",
    "jdet_to_utc",
    "jdut1_to_utc",
    "julday",
    "lat_to_lmt",
    "lmt_to_lat",
    "lun_eclipse_how",
    "lun_eclipse_when",
    "lun_eclipse_when_loc",
    "lun_occult_when_glob",
    "lun_occult_when_loc",
    "lun_occult_where",
    "mooncross",
    "mooncross_node",
    "mooncross_node_ut",
    "mooncross_ut",
    "nod_aps",
    "nod_aps_ut",
    "orbit_max_min_true_distance",
    "pheno",
    "pheno_ut",
    "rad_midp",
    "radnorm",
    "refrac",
    "refrac_extended",
    "revjul",
    "rise_trans",
    "rise_trans_true_hor",
    "set_astro_models",
    "set_delta_t_userdef",
    "set_ephe_path",
    "set_interpolate_nut",
    "set_jpl_file",
    "set_lapse_rate",
    "set_sid_mode",
    "set_tid_acc",
    "set_topo",
    "sidtime",
    "sidtime0",
    "sol_eclipse_how",
    "sol_eclipse_when_glob",
    "sol_eclipse_when_loc",
    "sol_eclipse_where",
    "solcross",
    "solcross_ut",
    "split_deg",
    "time_equ",
    "topo_arcus_visionis",
    "types",
    "utc_time_zone",
    "utc_to_jd",
    "version",
    "vis_limit_mag",
)


def _use_package_module(obj: object) -> None:
    # The public objects are defined in private modules. Report the package
    # as their module, so that tracebacks, pickle and pydoc keep the public
    # path (swisseph.calc_ut, swisseph.SwissEphemerisError). pydoc also
    # compares the module of each method with the module of its class.
    if isinstance(obj, type):
        for member in vars(obj).values():
            if getattr(member, "__module__", None) == obj.__module__:
                member.__module__ = __name__
    obj.__module__ = __name__


for _name in __all__:
    if _name not in ("constants", "types"):
        _use_package_module(globals()[_name])
del _name, _use_package_module
