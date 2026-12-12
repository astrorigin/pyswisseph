# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Check the body ID before libswe can normalize negative values to zero."""

import unittest
from unittest.mock import patch

import swisseph
from swisseph import capi, legacy


class StarBodyTests(unittest.TestCase):
    def test_gauquelin_star_without_rise_or_set(self):
        # Spica is built into libswe. At 85 N its declination near -11
        # degrees keeps it below the horizon throughout the day.
        self.addCleanup(capi.swe_close)
        capi.swe_set_ephe_path(None)
        site = (8, 85, 0)
        flags = capi.SEFLG_MOSEPH
        raw = capi.swe_gauquelin_sector(2451545, -1, "Spica", flags, 2, site, 0, 15)
        code, name, sector, message = raw
        self.assertEqual((code, name, sector), (-1, "Spica,alVir", 0.0))
        self.assertIn("rise or set not found", message)
        with self.assertRaises(swisseph.SwissEphemerisError) as caught:
            swisseph.gauquelin_sector(2451545, "Spica", 2, site, flags=flags)
        error = caught.exception
        self.assertEqual((error.return_code, error.star, error.sector, error.serr), raw)
        self.assertEqual(error.xx, (sector,))
        with self.assertRaises(legacy.Error) as old:
            legacy.gauquelin_sector(2451545, "Spica", 2, site, attemp=15, flags=flags)
        self.assertEqual(str(old.exception), "swisseph.gauquelin_sector: " + message)

    def test_target_forwarding(self):
        site = (8, 47, 400)
        calls = [
            ("lun_occult_when_glob", ()),
            ("lun_occult_when_loc", (site,)),
            ("lun_occult_where", ()),
            ("rise_trans", (capi.SE_CALC_RISE, site)),
            ("rise_trans_true_hor", (capi.SE_CALC_RISE, site)),
            *(("gauquelin_sector", (method, site)) for method in range(6)),
        ]
        for layer in (swisseph, legacy):
            for name, args in calls:
                empty = None if name == "gauquelin_sector" or (
                    layer is swisseph and name.startswith("rise_trans")) else ""
                cases = [("Spica", -1, "Spica"), (capi.SE_SUN, capi.SE_SUN, empty),
                         (capi.SE_MARS, capi.SE_MARS, empty), (-1, -1, empty)]
                if layer is legacy:
                    cases.extend([("", 0, ""), ("\0tail", 0, ""), ("Spica\0tail", -1, "Spica")])
                for body, number, star in cases:
                    with self.subTest(layer=layer.__name__, name=name, args=args, body=body):
                        # Stop at the boundary even for a numeric -1.
                        with patch.object(capi, "swe_" + name, side_effect=StopIteration) as call:
                            with self.assertRaises(StopIteration):
                                getattr(layer, name)(2451545, body, *args, flags=capi.SEFLG_MOSEPH)
                            call.assert_called_once()
                            self.assertEqual(call.call_args.args[1:3], (number, star))
