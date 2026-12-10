# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Characterize safe native behavior independently of wrapper regressions."""

import math
import os
import re
from pathlib import Path
import unittest

from swisseph import capi


J2000 = 2451545.0
VERSION = capi.swe_version()


class KnownIssuesTests(unittest.TestCase):
    def setUp(self):
        capi.swe_close()
        self.addCleanup(capi.swe_close)

    def reset_ephemeris(self, path=None):
        capi.swe_close()
        capi.swe_set_ephe_path(path)

    def report(self, issue, outcome, detail):
        print(f"{issue} [libswe {VERSION}] {outcome}: {detail}", flush=True)

    def unexpected(self, issue, detail):
        self.fail(f"{issue} [libswe {VERSION}] unexpected: {detail}")

    def occultation_backend(self):
        """Check that both bodies actually use the requested ephemeris."""
        swiss = getattr(capi, "SEFLG_SWIEPH", 0)
        moshier = getattr(capi, "SEFLG_MOSEPH", 0)
        jpl = getattr(capi, "SEFLG_JPLEPH", 0)
        mask = swiss | moshier | jpl
        candidates = [(swiss, "Swiss Ephemeris", None)]
        system_path = Path("/usr/share/libswe/ephe")
        if not os.environ.get("SE_EPHE_PATH") and system_path.is_dir():
            candidates.append((swiss, "Swiss Ephemeris", str(system_path)))
        candidates.append((moshier, "Moshier", None))
        reasons = []
        for flag, name, path in candidates:
            if not flag:
                reasons.append(f"{name} flag unavailable")
                continue
            backend = f"{name} ({path or 'configured/default'})"
            self.reset_ephemeris(path)
            for body in (capi.SE_SUN, capi.SE_MOON):
                status, values, message = capi.swe_calc_ut(J2000, body, flag)
                detail = (f"{backend}, flags={flag:#x}, body={body}: "
                          f"status={status}, values={values!r}, message={message!r}")
                if not all(map(math.isfinite, values)):
                    self.unexpected("SWE-005", f"non-finite ephemeris probe: {detail}")
                if status >= 0 and status & mask == flag:
                    continue
                missing_file = (
                    flag == swiss and "SwissEph file '" in message
                    and "' not found in PATH '" in message
                )
                # A diagnostic must name the unavailable engine itself.
                # Errors about particular modes or dates do not qualify.
                engine_names = (name, "Moshier ephemeris") if flag == moshier else (name,)
                diagnostic = message.strip().lower().rstrip(".")
                engine_unavailable = status < 0 and any(
                    diagnostic == f"{engine.lower()} is {reason}"
                    for engine in engine_names
                    for reason in ("not supported", "not available")
                )
                if missing_file or engine_unavailable:
                    reasons.append(detail)
                    break
                self.unexpected("SWE-005", f"ephemeris probe failed: {detail}")
            else:
                return flag, backend
        self.skipTest(f"SWE-005 [libswe {VERSION}] no usable ephemeris: "
                      + "; ".join(reasons))

    def test_swe_005_occultation_centrality(self):
        """A central-only search must skip a verified earlier noncentral event."""
        issue = "SWE-005"
        backend, name = self.occultation_backend()
        central, noncentral = capi.SE_ECL_CENTRAL, capi.SE_ECL_NONCENTRAL
        centrality_mask = central | noncentral
        types = capi.SE_ECL_TOTAL | capi.SE_ECL_PARTIAL
        restricted = types | central
        context = f"{name}, ephemeris flags={backend:#x}, start={J2000!r}"

        def occultation(mask):
            status, _, dates, message = capi.swe_lun_occult_when_glob(
                J2000, capi.SE_SUN, "", backend, mask, 0
            )
            return status, dates[0], message

        def classification_at(date):
            status, _, _, _, message = capi.swe_lun_occult_where(
                date, capi.SE_SUN, "", backend
            )
            return status, message

        broad = occultation(types)
        solar_code, solar_dates, solar_message = capi.swe_sol_eclipse_when_glob(
            J2000, backend, restricted, 0
        )
        solar_jd = solar_dates[0]
        controls = (f"broad occultation mask={types:#x}, result={broad!r}; "
                    f"solar control mask={restricted:#x}, "
                    f"result={(solar_code, solar_jd, solar_message)!r}")
        if (broad[0] <= 0 or solar_code <= 0
                or not math.isfinite(broad[1]) or not math.isfinite(solar_jd)
                or not J2000 < broad[1] < solar_jd
                or not broad[0] & types or not solar_code & types
                or broad[0] & centrality_mask != noncentral
                or solar_code & centrality_mask != central):
            self.unexpected(issue, f"{context}; search controls disagree with "
                            f"the expected fixture: {controls}")
        broad_where = classification_at(broad[1])
        solar_where = classification_at(solar_jd)
        controls += f"; classifications at maxima={broad_where!r}, {solar_where!r}"
        if (broad_where[0] <= 0 or solar_where[0] <= 0
                or broad_where[0] & centrality_mask != noncentral
                or solar_where[0] & centrality_mask != central):
            self.unexpected(issue, f"{context}; control classifications do "
                            f"not agree at their maxima: {controls}")

        status, jd, message = occultation(restricted)
        detail = (f"{context}, central-only mask={restricted:#x}, "
                  f"result={(status, jd, message)!r}; {controls}")
        if status <= 0 or not math.isfinite(jd) or jd <= J2000 or not status & types:
            self.unexpected(issue, detail)
        claimed = status & centrality_mask
        where_status, where_message = classification_at(jd)
        actual = where_status & centrality_mask if where_status > 0 else 0
        if (claimed == actual == noncentral
                and math.isclose(jd, broad[1], rel_tol=0.0, abs_tol=1 / 1440)):
            self.report(issue, "defect reproduced", detail)
        elif (claimed == actual == central
              and math.isclose(jd, solar_jd, rel_tol=0.0, abs_tol=1 / 1440)):
            self.report(issue, "correct for this case", detail)
        else:
            self.unexpected(issue, f"{detail}; status at maximum={where_status}, "
                            f"diagnostic={where_message!r}")

    def ephemeris_end(self, flag):
        """Return the last day on which the Sun and Moon can be calculated.

        The end depends on the backend and installed files: Moshier ends near
        AD 3000 in libswe 2, while libswe 3 has no Moshier and its built-in
        data end in AD 2400. Coverage is assumed contiguous from J2000.
        """
        def available(jd):
            return all(capi.swe_calc_ut(jd, body, flag)[0] >= 0
                       for body in (capi.SE_SUN, capi.SE_MOON))
        low, high = J2000, J2000 + 20000 * 365.25
        if not available(low) or available(high):
            return None
        while high - low > 1:
            middle = (low + high) / 2
            if available(middle):
                low = middle
            else:
                high = middle
        return low

    @staticmethod
    def message_template(message):
        """Strip dates and file numbers so range errors can be compared."""
        return re.sub(r"[-+]?\d+(\.\d+)?", "#", message).strip()

    def test_swe_020_unmatchable_eclipse_masks(self):
        """A mask no event can satisfy scans to the end of the ephemeris."""
        issue = "SWE-020"
        flag = capi.SEFLG_SWIEPH
        self.reset_ephemeris()
        end = self.ephemeris_end(flag)
        if end is None:
            self.skipTest(f"{issue} [libswe {VERSION}] no ephemeris with a "
                          "finite end after J2000")
        # Start a few years before the end so each scan is short whatever
        # the backend; mask zero must still find an event in that window.
        start = end - 5 * 365.25
        beyond = {self.message_template(capi.swe_calc_ut(end + days, body, flag)[2])
                  for body in (capi.SE_SUN, capi.SE_MOON)
                  for days in (2, 400)}
        def occultation(mask):
            status, _, times, message = capi.swe_lun_occult_when_glob(
                start, capi.SE_SUN, "", flag, mask, 0)
            return status, times, message

        cases = (
            ("swe_sol_eclipse_when_glob", capi.SE_ECL_TOTAL | capi.SE_ECL_PARTIAL,
             lambda mask: capi.swe_sol_eclipse_when_glob(start, flag, mask, 0)),
            ("swe_lun_eclipse_when", capi.SE_ECL_VISIBLE,
             lambda mask: capi.swe_lun_eclipse_when(start, flag, mask, 0)),
            ("swe_lun_occult_when_glob", capi.SE_ECL_CENTRAL,
             occultation),
        )
        for name, mask, call in cases:
            with self.subTest(function=name, mask=mask):
                control = call(0)
                context = (f"{name}, start={start!r}, end={end!r}, "
                           f"control={control[0]}, {control[1][0]!r}, "
                           f"{control[2]!r}")
                if not (control[0] > 0 and start < control[1][0] < end):
                    self.unexpected(issue, f"control search failed: {context}")
                status, times, message = call(mask)
                detail = (f"{context}; mask={mask:#x}, status={status}, "
                          f"max={times[0]!r}, message={message!r}")
                if status < 0 and self.message_template(message) in beyond:
                    self.report(issue, "defect reproduced", detail)
                elif status < 0 and any(term in message.lower() for term in
                                        ("eclipse type", "ifltype", "mask")):
                    self.report(issue, "correct for this case", detail)
                elif status > 0 and status & mask and start < times[0] < end:
                    # libswe 3.00.00 gives these solar and occultation
                    # masks a meaning; an event of the requested type is
                    # then correct.
                    self.report(issue, "correct for this case", detail)
                else:
                    self.unexpected(issue, f"{detail}; range errors={beyond!r}")

    def test_swe_006_minute_boundary(self):
        issue = "SWE-006"
        expected = (2024, 1, 1, 1, 1, 0.0)
        actual = capi.swe_utc_time_zone(*expected, 0.0)
        detail = f"zero offset: input={expected!r}, output={actual!r}"
        if actual == expected:
            self.report(issue, "correct for this case", detail)
        elif (actual[:5] == (2024, 1, 1, 1, 0)
              and 0 < 60 - actual[5] <= 1e-10):
            self.report(issue, "defect reproduced", detail)
        else:
            self.unexpected(issue, detail)

    def test_swe_022_star_twilight_with_sun_ipl(self):
        """Libswe documents that ipl is ignored when a star name is given."""
        issue = "SWE-022"
        # Spica is built in, so no catalogue is needed; Moshier is built in.
        flags, site = capi.SEFLG_MOSEPH, (8.0, 47.0, 0.0)
        twilight = capi.SE_CALC_RISE | capi.SE_BIT_CIVIL_TWILIGHT
        sun = capi.swe_rise_trans(J2000, capi.SE_SUN, "Spica", flags,
                                  twilight, site, 0, 0)
        other = capi.swe_rise_trans(J2000, capi.SE_MARS, "Spica", flags,
                                    twilight, site, 0, 0)
        horizon = capi.swe_rise_trans_true_hor(
            J2000, capi.SE_MARS, "Spica", flags,
            capi.SE_CALC_RISE | capi.SE_BIT_NO_REFRACTION
            | capi.SE_BIT_DISC_CENTER, site, 0, 0, -6.0)
        detail = f"ipl SE_SUN={sun!r}, ipl SE_MARS={other!r}, -6 deg={horizon!r}"
        if other[0] != 0 or other[1] != "Spica,alVir":
            self.unexpected(issue, f"star rise failed: {detail}")
        if sun == other:
            self.report(issue, "correct for this case", detail)
        elif sun == horizon:
            self.report(issue, "defect reproduced", detail)
        else:
            self.unexpected(issue, detail)

    def rise_trans_call(self, fn, rsmi, site, jd=2460676.5):
        """Moon, Moshier (built in), no pressure; horizon 0 if needed."""
        horizon = (0.0,) if fn is capi.swe_rise_trans_true_hor else ()
        return fn(jd, capi.SE_MOON, None, capi.SEFLG_MOSEPH, rsmi, site, 0, 0,
                  *horizon)

    def test_swe_023_transit_geocentric_bit_observer(self):
        """The option bits are documented for rise and set only."""
        issue = "SWE-023"
        site, other = (10.0, 50.0, 0.0), (100.0, 50.0, 0.0)
        no_observer = "geographic position has not been set"
        # The Moon's topocentric parallax shifts a transit by at most about
        # 5 minutes; transits at meridians 90 degrees apart are about 6
        # hours apart. 10 minutes separates the two cases.
        parallax_bound = 10 / 1440
        for fn in (capi.swe_rise_trans, capi.swe_rise_trans_true_hor):
            for transit in (capi.SE_CALC_MTRANSIT, capi.SE_CALC_ITRANSIT):
                rsmi = transit | capi.SE_BIT_GEOCTR_NO_ECL_LAT
                with self.subTest(function=fn.__name__, transit=transit):
                    capi.swe_close()                 # clears the observer
                    unset = self.rise_trans_call(fn, rsmi, site)
                    capi.swe_set_topo(*other)
                    stale = self.rise_trans_call(fn, rsmi, site)
                    plain = self.rise_trans_call(fn, transit, site)
                    aligned = self.rise_trans_call(fn, rsmi, site)
                    detail = (f"{fn.__name__} rsmi={rsmi}: no observer="
                              f"{unset!r}, observer 100E={stale!r}, observer "
                              f"at site={aligned!r}, without bit={plain!r}")
                    if plain[0] != 0 or plain[3] != "" or plain[2] <= 2460676.5:
                        self.unexpected(issue, f"control transit failed: {detail}")
                    results = (unset, stale, aligned)
                    if all(r == plain for r in results):
                        self.report(issue, "correct for this case", detail)
                    elif all(r[0] == -1 and r[3] not in ("", no_observer)
                             for r in results):
                        self.report(issue, "combination rejected", detail)
                    elif (unset[0] == -1 and unset[3] == no_observer
                          and aligned == plain and stale[0] == 0
                          and 0 < abs(stale[2] - plain[2]) < parallax_bound):
                        # Meridian of site, topocentric position of 100E.
                        self.report(issue, "defect reproduced", detail)
                    else:
                        self.unexpected(issue, detail)

    def test_swe_024_several_event_bits(self):
        """The manual does not define a combination of event bits."""
        issue = "SWE-024"
        site = (10.0, 50.0, 0.0)
        both = capi.SE_CALC_RISE | capi.SE_CALC_MTRANSIT
        # Unambiguous references per function: swe_rise_trans() may use its
        # fast method for SE_CALC_RISE and its general one otherwise, so a
        # rise matches either. The two methods agree to milliseconds; rise
        # and transit are hours apart. One second separates the cases.
        tolerance = 1 / 86400
        references = {}
        for fn in (capi.swe_rise_trans, capi.swe_rise_trans_true_hor):
            references[fn] = {
                "rise": [self.rise_trans_call(fn, capi.SE_CALC_RISE, site),
                         self.rise_trans_call(
                             fn, capi.SE_CALC_RISE
                             | capi.SE_BIT_FORCE_SLOW_METHOD, site)],
                "transit": [self.rise_trans_call(fn, capi.SE_CALC_MTRANSIT,
                                                 site)],
            }
        detail = f"references={references!r}"
        for refs in references.values():
            for result in refs["rise"] + refs["transit"]:
                if result[0] != 0 or result[3] != "" or result[2] <= 2460676.5:
                    self.unexpected(issue, f"control event failed: {detail}")
            if abs(refs["rise"][0][2] - refs["transit"][0][2]) < 1 / 24:
                self.unexpected(issue, f"rise and transit too close: {detail}")

        def classify(fn, result):
            if result[0] == -1 and result[3]:
                return "rejected"
            if result[0] != 0 or result[3] != "":
                return None
            for event, refs in references[fn].items():
                if any(abs(result[2] - ref[2]) < tolerance for ref in refs):
                    return event
            return None

        results = {fn: self.rise_trans_call(fn, both, site) for fn in references}
        events = {fn: classify(fn, r) for fn, r in results.items()}
        detail = (f"SE_CALC_RISE | SE_CALC_MTRANSIT: "
                  + ", ".join(f"{fn.__name__}={results[fn]!r} ({events[fn]})"
                              for fn in references))
        fast, general = events.values()
        if None in (fast, general):
            self.unexpected(issue, detail)
        elif fast == general == "rejected":
            self.report(issue, "combination rejected", detail)
        elif fast == general:
            self.report(issue, f"consistent for this case ({fast})", detail)
        else:
            self.report(issue, "defect reproduced", detail)

    def test_swe_008_unavailable_horizon_dip(self):
        """Observe the output without assuming a correct dip outside the model."""
        for altitude, pressure, temperature, lapse_rate in (
            (-100, 1013, 15, 0.0065),
            (1000, 1010, -272, 1),
        ):
            args = (5, altitude, pressure, temperature, lapse_rate,
                    capi.SE_TRUE_TO_APP)
            with self.subTest(altitude=altitude, temperature=temperature):
                converted, details = capi.swe_refrac_extended(*args)
                self.report("SWE-008", "observation only",
                            f"inputs={args!r}, converted={converted!r}, "
                            f"dip={details[3]!r}")

    def compare_coordinate_slots(self, result, reference, previous, context):
        issue = "SWE-010"
        status, values, diagnostic = result
        detail = f"{context}: status={status}, values={values!r}, diagnostic={diagnostic!r}"
        if status < 0:
            # A rejection must diagnose the coordinate choice. A generic
            # ephemeris or calculation error does not verify a correction.
            message = diagnostic.lower()
            coordinate_choice = (
                any(term in message for term in ("xyz", "equatorial", "cartesian"))
                or ("coordinate" in message and "flag" in message)
            )
            rejection = ("unsupported", "not supported", "invalid",
                         "incompatible", "not allowed")
            if coordinate_choice and any(term in message for term in rejection):
                self.report(issue, "correct for this case", detail)
                return
        elif self.same_slots(values, reference):
            self.report(issue, "correct for this case", detail)
            return
        elif values == (0.0,) * 6 or (
                previous is not None and self.same_slots(values, previous)):
            self.report(issue, "defect reproduced", detail)
            return
        self.unexpected(issue, f"{detail}; reference={reference!r}, cache={previous!r}")

    @staticmethod
    def same_slots(left, right):
        return len(left) == len(right) and all(
            math.isclose(a, b, rel_tol=0.0, abs_tol=1e-10)
            for a, b in zip(left, right)
        )

    def test_swe_010_coordinate_slots(self):
        for fn in (capi.swe_calc, capi.swe_calc_ut):
            self.reset_ephemeris()
            code, angles, message = fn(J2000, capi.SE_ECL_NUT, 0)
            if (code < 0 or len(angles) != 6 or not 20 < angles[0] < 26
                    or not all(map(math.isfinite, angles))):
                self.unexpected("SWE-010", f"{fn.__name__} baseline: "
                                f"{(code, angles, message)!r}")
            for name in ("SEFLG_XYZ", "SEFLG_EQUATORIAL"):
                with self.subTest(function=fn.__name__, flag=name, cache="fresh"):
                    self.reset_ephemeris()
                    flag = getattr(capi, name, 0)
                    if not flag:
                        self.skipTest(f"SWE-010 [libswe {VERSION}] {name} unavailable")
                    result = fn(J2000, capi.SE_ECL_NUT, flag)
                    self.compare_coordinate_slots(result, angles, None,
                                                  f"{fn.__name__} {name}, fresh cache")

                with self.subTest(function=fn.__name__, flag=name, cache="primed"):
                    self.reset_ephemeris()
                    body = getattr(capi, "SE_FICT_OFFSET", None)
                    if not flag or body is None:
                        self.skipTest(f"SWE-010 [libswe {VERSION}] {name} or "
                                      "fictitious-body identifier unavailable")
                    # Both calculations use the same requested flags so the
                    # selected ephemeris does not invalidate the shared cache.
                    code, previous, message = fn(J2000, body, flag)
                    if (code < 0 or not all(map(math.isfinite, previous))
                            or previous[:3] == (0.0,) * 3):
                        self.unexpected("SWE-010", f"{fn.__name__} {name}: "
                                        f"unusable cache-priming result "
                                        f"{(code, previous, message)!r}")
                    result = fn(J2000, capi.SE_ECL_NUT, flag)
                    self.compare_coordinate_slots(result, angles, previous,
                                                  f"{fn.__name__} {name}, primed cache")

    def test_swe_010_nutation_with_nonut(self):
        issue = "SWE-010"
        jd = J2000 + 1
        for fn in (capi.swe_calc, capi.swe_calc_ut):
            self.reset_ephemeris()
            reference = fn(jd, capi.SE_ECL_NUT, 0)
            for flag in (capi.SEFLG_NONUT, capi.SEFLG_J2000, capi.SEFLG_SIDEREAL):
                with self.subTest(function=fn.__name__, flags=flag):
                    self.reset_ephemeris()
                    prime = fn(J2000 + 2000, capi.SE_ECL_NUT, 0)
                    result = fn(jd, capi.SE_ECL_NUT, flag)
                    detail = (f"{fn.__name__} flags={flag:#x}, jd={jd}, "
                              f"result={result!r}, reference={reference!r}, "
                              f"primed={prime!r}")
                    if (min(reference[0], prime[0]) < 0
                            or self.same_slots(reference[1][2:4], prime[1][2:4])):
                        self.unexpected(issue, f"indistinct controls; {detail}")
                    code, values, message = result
                    if code >= 0 and self.same_slots(values[:4], reference[1][:4]):
                        self.report(issue, "correct for this case", detail)
                    elif (code >= 0
                          and self.same_slots(values[1:4],
                                              reference[1][1:2] + prime[1][2:4])
                          and math.isclose(values[0], values[1] + values[3],
                                           rel_tol=0, abs_tol=1e-10)):
                        self.report(issue, "defect reproduced", detail)
                    elif (code < 0 and "nut" in message.lower()
                          and any(word in message.lower() for word
                                  in ("incompatible", "unsupported", "invalid"))):
                        self.report(issue, "call rejected with a diagnostic", detail)
                    else:
                        self.unexpected(issue, detail)

    def test_swe_010_single_point_speed_tail(self):
        issue = "SWE-010"
        body = getattr(capi, "SE_CUPIDO", None)
        if body is None:
            self.skipTest(f"{issue} [libswe {VERSION}] SE_CUPIDO unavailable")
        flags = capi.SEFLG_SPEED
        for fn in (capi.swe_calc, capi.swe_calc_ut):
            with self.subTest(function=fn.__name__):
                self.reset_ephemeris()
                reference = fn(J2000 + 1, capi.SE_ECL_NUT, 0)
                prime = fn(J2000, body, flags)
                result = fn(J2000 + 1, capi.SE_ECL_NUT, flags)
                detail = (f"{fn.__name__} flags={flags:#x}, body={body}, "
                          f"result={result!r}, reference={reference!r}, "
                          f"primed={prime!r}")
                if (min(reference[0], prime[0], result[0]) < 0
                        or not all(map(math.isfinite, prime[1]))
                        or prime[1][4:] == (0.0, 0.0)
                        or not self.same_slots(reference[1][:4], result[1][:4])):
                    self.unexpected(issue, detail)
                if result[1][4:] == (0.0, 0.0):
                    self.report(issue, "correct for this case", detail)
                elif self.same_slots(result[1][4:], prime[1][4:]):
                    self.report(issue, "defect reproduced", detail)
                else:
                    self.unexpected(issue, detail)

    def test_swe_017_remapped_positions_equal_moon(self):
        issue = "SWE-017"
        moshier = getattr(capi, "SEFLG_MOSEPH", 0)
        if not moshier:
            self.skipTest(f"{issue} [libswe {VERSION}] Moshier unavailable")
        flags = moshier | capi.SEFLG_XYZ | capi.SEFLG_EQUATORIAL | capi.SEFLG_SPEED
        code, moon, message = capi.swe_calc(J2000, capi.SE_MOON, flags)
        if code < 0 or not code & moshier or not all(map(math.isfinite, moon)):
            self.unexpected(issue, f"Moon control: {(code, moon, message)!r}")

        first = capi.SE_PLMOON_OFFSET + 100 * capi.SE_MOON
        for body in (first, first + 42, first + 99):
            with self.subTest(body=body):
                code, values, message = capi.swe_calc(J2000, body, flags)
                detail = f"body={body}, result={(code, values, message)!r}"
                if code < 0:
                    self.report(issue, "alias failed to resolve", detail)
                elif not code & moshier or not all(map(math.isfinite, values)):
                    self.unexpected(issue, detail)
                elif values == moon:
                    self.report(issue, "alias resolves to the Moon", detail)
                else:
                    self.report(issue, "alias resolves to a different state", detail)

    def test_swe_018_planetocentric_cartesian_scaling(self):
        issue = "SWE-018"
        configured = os.environ.get("SE_EPHE_PATH") or "/usr/share/libswe/ephe"
        filenames = ("sepl_18.se1", "semo_18.se1")
        directories = [Path(path).expanduser() for path in configured.split(os.pathsep)
                       if path]
        directory = next((path for path in directories
                          if all((path / name).is_file() for name in filenames)), None)
        if directory is None:
            self.skipTest(f"{issue} [libswe {VERSION}] requires Swiss files "
                          f"{', '.join(filenames)} in one ephemeris directory")
        self.reset_ephemeris(str(directory))
        flags = (capi.SEFLG_SWIEPH | capi.SEFLG_TRUEPOS | capi.SEFLG_XYZ
                 | capi.SEFLG_SPEED | capi.SEFLG_J2000 | capi.SEFLG_ICRS
                 | capi.SEFLG_EQUATORIAL)
        target, center = capi.SE_MARS, capi.SE_JUPITER
        engine_mask = (capi.SEFLG_SWIEPH | capi.SEFLG_JPLEPH
                       | getattr(capi, "SEFLG_MOSEPH", 0))

        def check_swiss_run(result, label):
            code, values, message = result
            detail = f"{label}: {result!r}"
            files = [capi.swe_get_current_file_data(slot) for slot in range(2)]
            for filename, (file, start, end, de) in zip(filenames, files):
                if (file and Path(file).name == filename and Path(file).is_file()
                        and de > 0 and start < end and not start <= J2000 <= end):
                    self.skipTest(f"{issue} [libswe {VERSION}] {file} "
                                  f"covers {start}–{end}, outside JD {J2000}")
            if code < 0 or code & engine_mask != capi.SEFLG_SWIEPH or message:
                self.unexpected(issue, f"Swiss run failed or warned: {detail}; {files!r}")
            for filename, (file, start, end, de) in zip(filenames, files):
                if (not file or Path(file).name != filename
                        or not Path(file).is_file() or de <= 0 or not start < end):
                    self.unexpected(issue, f"{detail}; invalid active file "
                                    f"{(file, start, end, de)!r}")
            if not all(map(math.isfinite, values)):
                self.unexpected(issue, detail)

        bary = flags | capi.SEFLG_BARYCTR
        a = capi.swe_calc(J2000, target, bary)
        check_swiss_run(a, "barycentric target")
        b = capi.swe_calc(J2000, center, bary)
        check_swiss_run(b, "barycentric center")
        expected = tuple(x - y for x, y in zip(a[1], b[1]))
        self.reset_ephemeris(str(directory))
        native = capi.swe_calc_pctr(J2000, target, center, flags)
        check_swiss_run(native, "planetocentric control")
        if not self.same_slots(native[1], expected):
            self.unexpected(issue, f"flags={flags:#x}, control={native!r}, "
                            f"barycentric operands={a!r}, {b!r}")
        requested = flags | capi.SEFLG_RADIANS
        self.reset_ephemeris(str(directory))
        result = capi.swe_calc_pctr(J2000, target, center, requested)
        if result[0] >= 0:
            check_swiss_run(result, "planetocentric Cartesian radians")
        detail = f"flags={requested:#x}, result={result!r}, control={native!r}"
        defect = tuple(math.radians(value) if index in (0, 1, 3, 4) else value
                       for index, value in enumerate(expected))
        code, values, message = result
        if code >= 0 and self.same_slots(values, expected):
            self.report(issue, "correct for this case", detail)
        elif code >= 0 and self.same_slots(values, defect):
            self.report(issue, "defect reproduced", detail)
        elif (code < 0 and "radian" in message.lower()
              and any(word in message.lower() for word
                      in ("incompatible", "unsupported", "invalid"))):
            self.report(issue, "call rejected with a diagnostic", detail)
        else:
            self.unexpected(issue, detail)
