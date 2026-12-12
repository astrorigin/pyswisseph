# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Legacy constant names: the CAPI constants without their C prefixes."""

from .. import capi as _capi


# A nonempty star name selects the target. Avoid the solar ID for
# rise/set twilight options (SWE-022), as in pyswisseph3.
_STAR_BODY_PLACEHOLDER = -1


__all__ = []

for _name in dir(_capi):
    if not _name.isupper():
        continue
    if _name.startswith("SEFLG_"):
        _legacy_name = "FLG_" + _name[6:]
    elif _name.startswith("SEMOD_"):
        _legacy_name = "MOD_" + _name[6:]
    elif _name.startswith("SE_"):
        _legacy_name = _name[3:]
    else:
        _legacy_name = _name
    globals()[_legacy_name] = getattr(_capi, _name)
    __all__.append(_legacy_name)

FNAME_DFT2 = _capi.SE_FNAME_DFT3
__all__.append("FNAME_DFT2")

__all__ = tuple(__all__)


del _legacy_name
del _name
