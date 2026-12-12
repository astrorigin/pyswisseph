# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Characterize safe native behavior independently of wrapper regressions."""

import math
import os
import re
import subprocess
import sys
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

    def occultation_backend(self, issue, jd, target):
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
            for body in (target, capi.SE_MOON):
                status, values, message = capi.swe_calc_ut(jd, body, flag)
                detail = (f"{backend}, flags={flag:#x}, body={body}: "
                          f"status={status}, values={values!r}, message={message!r}")
                if not all(map(math.isfinite, values)):
                    self.unexpected(issue, f"non-finite ephemeris probe: {detail}")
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
                self.unexpected(issue, f"ephemeris probe failed: {detail}")
            else:
                return flag, backend
        self.skipTest(f"{issue} [libswe {VERSION}] no usable ephemeris: "
                      + "; ".join(reasons))

    def test_swe_005_occultation_centrality(self):
        """A central-only search must skip a verified earlier noncentral event."""
        issue = "SWE-005"
        backend, name = self.occultation_backend(issue, J2000, capi.SE_SUN)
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

    def test_swe_005_venus_centrality_in_both_directions(self):
        """The two successive total occultations of Venus have opposite centralities."""
        issue = "SWE-005"
        body = capi.SE_VENUS
        backend, name = self.occultation_backend(issue, J2000, body)
        central = capi.SE_ECL_TOTAL | capi.SE_ECL_CENTRAL
        noncentral = capi.SE_ECL_TOTAL | capi.SE_ECL_NONCENTRAL
        # Each maximum lies within a minute of the rounded JD on Swiss
        # and Moshier. The events are about 150 days apart.
        maxima = {central: 2451607.545, noncentral: 2451757.586}
        for start, backwards, requested, other in (
            (J2000, 0, noncentral, central),
            (2452100.0, 1, central, noncentral),
        ):
            for one_try in (False, True):
                with self.subTest(backwards=backwards, one_try=one_try):
                    direction = backwards
                    jd = start
                    if one_try:
                        direction |= capi.SE_ECL_ONE_TRY
                        jd = maxima[other] + (1 if backwards else -1)
                    code, star, times, message = capi.swe_lun_occult_when_glob(
                        jd, body, "", backend, requested, direction)
                    detail = (f"{name}, {jd=}, {direction=}, {requested=}, "
                              f"{code=}, {star=}, time={times[0]}, {message=}")
                    if star != "" or message:
                        self.unexpected(issue, detail)
                    if code == other:
                        outcome = "defect reproduced"
                    elif code == (0 if one_try else requested):
                        outcome = "correct for this case"
                    else:
                        self.unexpected(issue, detail)
                    # These one-try misses are rejected at the centrality
                    # check, where libswe returns the conjunction time.
                    event = other if one_try else code
                    if not math.isclose(times[0], maxima[event], rel_tol=0, abs_tol=1 / 1440):
                        self.unexpected(issue, detail)
                    where = capi.swe_lun_occult_where(times[0], body, "", backend)
                    if where[0] != event or where[-1]:
                        self.unexpected(issue, f"{detail}, {where=}")
                    self.report(issue, outcome, detail)

    def test_swe_016_disc_area_ratio(self):
        """Distinguish totality from the no-overlap placeholder."""
        issue = "SWE-016"
        total = capi.SE_ECL_TOTAL | capi.SE_ECL_CENTRAL
        for jd, body, expected in (
            (2460409.2620786, capi.SE_SUN, total),
            (2460027.938821, capi.SE_VENUS, total),
            (J2000, capi.SE_MARS, 0),
        ):
            with self.subTest(jd=jd, body=body):
                flag, backend = self.occultation_backend(issue, jd, body)
                code, star, _, attr, message = capi.swe_lun_occult_where(
                    jd, body, "", flag)
                magnitude, ratio, area = attr[:3]
                detail = (f"{backend}, jd={jd}, body={body}, code={code}, "
                          f"star={star!r}, attr[:3]={attr[:3]!r}, serr={message!r}")
                if (code != expected or star or not all(map(math.isfinite, attr))
                        or ratio <= 1):
                    self.unexpected(issue, detail)
                if not expected:
                    if (message != f"no solar eclipse at tjd = {jd:.6f}"
                            or magnitude >= 0 or area != 1):
                        self.unexpected(issue, detail)
                    self.report(issue, "no-overlap placeholder", detail)
                    continue
                # eclipse_how uses the full lunar radius for area. SE3
                # reduces the radius for attr[1] by MOON_UMBRA_FACTOR.
                scale = 0.99916 if VERSION.startswith("3.") else 1.
                disc_ratio = (ratio / scale) ** 2
                # Allow rounding in the two orders of division and squaring.
                if (message or magnitude <= 1 or area <= 1
                        or abs(area - disc_ratio) > 8 * math.ulp(disc_ratio)):
                    self.unexpected(issue, detail)
                self.report(issue, "total disc area ratio verified", detail)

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

    def test_swe_020_annular_only_occultation(self):
        """Bound each Mars search to a known total central conjunction."""
        issue = "SWE-020"
        start = 2451755.0
        backend, name = self.occultation_backend(issue, start, capi.SE_MARS)
        annular = capi.SE_ECL_ANNULAR
        hybrid = capi.SE_ECL_ANNULAR_TOTAL
        central = capi.SE_ECL_CENTRAL
        expected = capi.SE_ECL_TOTAL | central
        args = (start, capi.SE_MARS, "", backend)
        control = capi.swe_lun_occult_when_glob(*args, 0, capi.SE_ECL_ONE_TRY)
        code, star, times, message = control
        if ((code, star, message) != (expected, "", "")
                or not start < times[0] < start + 1):
            self.unexpected(issue, f"{name}, Mars control={control!r}")
        for mask in (annular, hybrid, hybrid | central, annular | hybrid,
                     annular | hybrid | central):
            with self.subTest(mask=mask):
                raw = capi.swe_lun_occult_when_glob(*args, mask, capi.SE_ECL_ONE_TRY)
                code, star, dates, message = raw
                detail = f"{name}, Mars, {mask=}, {code=}, max={dates[0]}, {message=}"
                if raw == control:
                    self.report(issue, "annular selection discarded", detail)
                elif (code, star, message) == (0, "", "") and start < dates[0] < start + 1:
                    self.report(issue, "no match in one try", detail)
                elif code == -1 and star == "" and "annular" in message.lower():
                    self.report(issue, "annular selection rejected", detail)
                else:
                    self.unexpected(issue, f"{detail}, {raw=}")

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

    def test_swe_025_no_event_with_sunrise_and_sunset(self):
        """Check -2 against ordinary crossings for the same Sun, site and day."""
        issue = "SWE-025"
        self.reset_ephemeris()
        flags = capi.SEFLG_MOSEPH
        rise, setting = capi.SE_CALC_RISE, capi.SE_CALC_SET
        cases = (
            (2460847.5, 62.0, setting | capi.SE_BIT_CIVIL_TWILIGHT, None),
            (2461030.5, 60.0, rise, 10.0),
        )
        for jd, lat, event, horizon in cases:
            with self.subTest(jd=jd, lat=lat, event=event, horizon=horizon):
                status, sun, message = capi.swe_calc_ut(jd, capi.SE_SUN, flags)
                if (status, message) != (flags, "") or not all(map(math.isfinite, sun)):
                    self.unexpected(issue, f"{status=}, {sun=}, {message=}")
                site = (10.0, lat, 0.0)

                def search(mask, height):
                    args = (jd, capi.SE_SUN, None, flags, mask, site, 0, 0)
                    if height is None:
                        return capi.swe_rise_trans(*args)
                    return capi.swe_rise_trans_true_hor(*args, height)

                baseline = None if horizon is None else 0.0
                dawn = search(rise, baseline)
                dusk = search(setting, baseline)
                result = search(event, horizon)
                detail = f"{jd=}, {site=}, {event=}, {horizon=}, {dawn=}, {dusk=}, {result=}"
                for code, name, time, diagnostic in (dawn, dusk):
                    if (code, name, diagnostic) != (0, None, "") or not jd < time < jd + 1:
                        self.unexpected(issue, detail)
                if not dawn[2] < dusk[2]:
                    self.unexpected(issue, detail)
                if result != (-2, None, 0.0, "rise or set not found for planet 0"):
                    self.unexpected(issue, detail)
                self.report(issue, "no event found despite ordinary rise and set", detail)

    def test_swe_026_truepos_nonut_depend_on_method(self):
        """Observe which rise and set methods apply the calculation flags."""
        issue = "SWE-026"
        site = (10.0, 50.0, 0.0)
        self.reset_ephemeris()

        def times(jd, event, extra):
            args = (jd, capi.SE_SUN, None, capi.SEFLG_MOSEPH | extra)
            slow_event = event | capi.SE_BIT_FORCE_SLOW_METHOD
            fast = capi.swe_rise_trans(*args, event, site, 0, 0)
            slow = capi.swe_rise_trans(*args, slow_event, site, 0, 0)
            zero = capi.swe_rise_trans_true_hor(*args, event, site, 0, 0, 0)
            detail = f"{args=}, {event=}, {fast=}, {slow=}, {zero=}"
            for code, star, time, message in (fast, slow, zero):
                if (code, star, message) != (0, None, "") or not jd < time < jd + 1:
                    self.unexpected(issue, detail)
            if slow != zero:
                self.unexpected(issue, detail)
            return fast[2], slow[2]

        for jd in (2460735.5, 2460919.5):  # 1 March and 1 September 2025
            status, values, message = capi.swe_calc_ut(jd, capi.SE_SUN, capi.SEFLG_MOSEPH)
            if (status, message) != (capi.SEFLG_MOSEPH, "") or not all(map(math.isfinite, values)):
                self.unexpected(issue, f"{jd=}, {status=}, {values=}, {message=}")
            for event in (capi.SE_CALC_RISE, capi.SE_CALC_SET):
                base_fast, base_slow = times(jd, event, 0)
                control = f"{jd=}, {event=}, {base_fast=}, {base_slow=}"
                # At these sites and dates the controls agree within 0.01 s.
                if abs(base_fast - base_slow) * 86400 >= 0.1:
                    self.unexpected(issue, control)
                for name in ("SEFLG_TRUEPOS", "SEFLG_NONUT"):
                    with self.subTest(jd=jd, event=event, flag=name):
                        fast, slow = times(jd, event, getattr(capi, name))
                        delta = (slow - fast) * 86400
                        detail = f"{control}, {name}, {fast=}, {slow=}, slow-fast={delta:.6f} s"
                        # Even the small March sunset NONUT shift (~0.027 s)
                        # exceeds 0.01 s, well above the JD spacing (~40 us).
                        if fast == base_fast and abs(slow - base_slow) * 86400 > 0.01:
                            self.report(issue, "method-dependent flag handling", detail)
                        elif abs(delta) < 0.01:
                            self.report(issue, "consistent for this case", detail)
                        else:
                            self.unexpected(issue, detail)

    def test_swe_027_close_settings(self):
        """Compare explicit close with reconfiguring the path alone."""
        issue = "SWE-027"
        self.reset_ephemeris()
        flags = capi.SEFLG_MOSEPH | capi.SEFLG_TOPOCTR
        args = (J2000, capi.SE_MOON, flags)
        capi.swe_set_sid_mode(capi.SE_SIDM_FAGAN_BRADLEY, 0, 0)
        fagan = capi.swe_get_ayanamsa(J2000)
        capi.swe_set_sid_mode(capi.SE_SIDM_LAHIRI, 0, 0)
        lahiri = capi.swe_get_ayanamsa(J2000)
        capi.swe_set_topo(8.55, 47.37, 400)
        before = capi.swe_calc_ut(*args)
        if before[0] != flags or before[2] or not 0 < lahiri < fagan < 360:
            self.unexpected(issue, f"{before=}, {lahiri=}, {fagan=}")
        capi.swe_set_ephe_path(None)
        control = capi.swe_calc_ut(*args), capi.swe_get_ayanamsa(J2000)
        if control != (before, lahiri):
            self.unexpected(issue, f"path alone: {control=}, {before=}, {lahiri=}")
        self.reset_ephemeris()
        after = capi.swe_calc_ut(*args), capi.swe_get_ayanamsa(J2000)
        detail = f"{after=}, {lahiri=}, {fagan=}"
        missing = (-1, (0.0,) * 6, "geographic position has not been set")
        if after == (missing, fagan):
            self.report(issue, "documentation discrepancy reproduced", detail)
        elif after == control:
            self.report(issue, "both settings retained as documented", detail)
        else:
            self.unexpected(issue, detail)

    def test_swe_028_projected_house_codes(self):
        """Compare N/n and observe whole signs and the reserved slot separately."""
        issue = "SWE-028"
        self.reset_ephemeris()
        # These four systems use sidereal time and obliquity, no planet files.
        boundaries = tuple(30.0 * i for i in range(12))
        for projection in (0, capi.SE_SIDBIT_ECL_T0, capi.SE_SIDBIT_SSY_PLANE):
            with self.subTest(projection=projection):
                capi.swe_set_sid_mode(capi.SE_SIDM_LAHIRI | projection, 0, 0)
                results = {}
                for code in ("N", "n", "W", "P"):
                    args = (J2000, capi.SEFLG_SIDEREAL, 47.0, 8.0, ord(code))
                    raw = capi.swe_houses_ex2(*args)
                    status, cusps, angles, speeds, rates, message = raw
                    plain = capi.swe_houses_ex(*args)
                    if (status != 0 or plain != raw[:3]
                            or not all(math.isfinite(x) for a in raw[1:5] for x in a)):
                        self.unexpected(issue, f"{projection=}, {code=}, {plain=}, {raw=}")
                    # Check diagnostics independently so a changed warning
                    # cannot hide a simultaneous change to the projection.
                    with self.subTest(code=code, field="serr"):
                        detail = f"{projection=}, {code=}, {message=}"
                        warning = "use of lower case letters like n for house systems is deprecated"
                        if code == "n" and message == "":
                            self.report(issue, "no lowercase warning returned", detail)
                        elif code == "n" and message == warning:
                            self.report(issue, "lowercase warning returned", detail)
                        elif message != "":
                            self.unexpected(issue, detail)
                    results[code] = (cusps[1:], speeds[1:])
                    self.report(issue, "observation",
                                f"{projection=}, {code=}, cusp1={cusps[1]}, "
                                f"speed1={speeds[1]}, asc={angles[0]}, slot8={angles[8]}")
                if results["N"] != (boundaries, (0.0,) * 12):
                    self.unexpected(issue, f"uppercase N control: {projection=}, {results=}")
                if results["n"] == results["N"]:
                    self.report(issue, "N/n agree for this case", f"{projection=}")
                elif projection:
                    self.report(issue, "N/n discrepancy reproduced",
                                f"{projection=}, n={results['n']}")
                else:
                    self.unexpected(issue, f"traditional N/n control: {results=}")

    def test_swe_029_sector_altitude_by_latitude(self):
        """Observe the fast path across the Sun cutoffs in libswe 2 and 3."""
        issue = "SWE-029"
        self.reset_ephemeris()
        jd, flags = 2460919.5, capi.SEFLG_MOSEPH
        status, values, message = capi.swe_calc_ut(jd, capi.SE_SUN, flags)
        if (status, message) != (flags, "") or not all(map(math.isfinite, values)):
            self.unexpected(issue, f"{status=}, {values=}, {message=}")
        diagnostic = "location for swe_rise_trans() must be between -500 and 25000 m above sea"
        for lat in (63, 64, 65, 66):
            for height in (-501, -500, 25000, 25001):
                with self.subTest(lat=lat, height=height):
                    site = (10, lat, height)
                    outside = height in (-501, 25001)
                    rise = capi.swe_rise_trans(
                        jd, capi.SE_SUN, None, flags, capi.SE_CALC_RISE, site, 0, 15)
                    general = capi.swe_rise_trans_true_hor(
                        jd, capi.SE_SUN, None, flags, capi.SE_CALC_RISE, site, 0, 15, 0)
                    detail = f"{site=}, {rise=}, {general=}"
                    rejected = (-1, None, 0.0, diagnostic)
                    for result in (general, rise):
                        code, name, time, message = result
                        if outside and result == rejected:
                            continue
                        if (code, name, message) != (0, None, "") or not jd < time < jd + 1:
                            self.unexpected(issue, detail)
                    if outside and general != rejected:
                        self.unexpected(issue, detail)
                    sectors = []
                    for method in range(2, 6):
                        raw = capi.swe_gauquelin_sector(
                            jd, capi.SE_SUN, None, flags, method, site, 0, 15)
                        code, name, sector, message = raw
                        if rise == rejected:
                            if raw != rejected:
                                self.unexpected(issue, f"{detail}, {method=}, {raw=}")
                        elif (code, name, message) != (0, None, "") or not 1 <= sector < 37:
                            self.unexpected(issue, f"{detail}, {method=}, {raw=}")
                        sectors.append(sector)
                    outcome = "boundary accepted"
                    if outside:
                        outcome = "altitude rejected" if rise == rejected else "bypass reproduced"
                    self.report(issue, outcome, f"{detail}, sectors 2 to 5={sectors}")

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

    def test_swe_012_apparent_altitude_at_dip(self):
        issue = "SWE-012"
        for height in (0, 1000):
            with self.subTest(height=height):
                params = (height, 1013, 15, 0.0065, capi.SE_APP_TO_TRUE)

                def convert(apparent):
                    scalar, raw = capi.swe_refrac_extended(apparent, *params)
                    return scalar, raw[:4]

                # Use this build's dip. The Earth radius differs across versions.
                _, control = convert(10.0)
                dip = control[3]
                if not math.isfinite(dip) or (height == 0 and dip != 0) or (
                        height > 0 and dip >= 0):
                    self.unexpected(issue, f"height={height}, control={control!r}")
                low = math.nextafter(dip, -math.inf)
                high = math.nextafter(dip, math.inf)
                below, at, above = convert(low), convert(dip), convert(high)
                detail = (f"height={height}, dip={dip!r}, below={below!r}, "
                          f"at={at!r}, above={above!r}")
                scalar, values = at
                true, upper = above
                correction = upper[2]
                # The correction varies smoothly over one floating-point step.
                # Allow roundoff in degrees for the adjacent inputs and subtraction.
                if (below != (low, (low, low, 0.0, dip))
                        or not all(map(math.isfinite, (scalar, true, correction)))
                        or (upper[0], upper[1], upper[3]) != (true, high, dip)
                        or correction <= 0
                        or not math.isclose(high - true, correction, abs_tol=1e-12, rel_tol=0)
                        or not math.isclose(scalar, true, abs_tol=1e-12, rel_tol=0)
                        or not scalar < dip):
                    self.unexpected(issue, detail)
                if values == (dip, dip, 0.0, dip):
                    self.report(issue, "defect reproduced", detail)
                elif ((values[0], values[1], values[3]) == (scalar, dip, dip)
                      and math.isclose(values[2], dip - scalar, abs_tol=1e-12, rel_tol=0)):
                    self.report(issue, "correct for this case", detail)
                else:
                    self.unexpected(issue, detail)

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

    _swiss_files = ("sepl_18.se1", "semo_18.se1")

    def _run_ephemeris_probe(self, issue, moshier_probe=None):
        configured = os.environ.get("SE_EPHE_PATH") or "/usr/share/libswe/ephe"
        filenames = self._swiss_files
        directories = [Path(path).expanduser() for path in configured.split(os.pathsep)
                       if path]
        directory = next((path for path in directories
                          if all((path / name).is_file() for name in filenames)), None)
        if directory is None:
            if moshier_probe and getattr(capi, "SEFLG_MOSEPH", 0):
                moshier_probe(capi.SEFLG_MOSEPH)
                return
            self.skipTest(f"{issue} [libswe {VERSION}] requires Swiss files "
                          f"{', '.join(filenames)} in one ephemeris directory")
        # SE_EPHE_PATH takes precedence over swe_set_ephe_path(). Pin the
        # complete file pair even if an earlier directory has just one file.
        child = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--" + issue.lower()],
            env=dict(os.environ, SE_EPHE_PATH=str(directory.resolve())),
            capture_output=True, text=True, timeout=30,
        )
        if child.returncode == 77:
            self.skipTest(child.stdout.strip())
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assertIn(f"{issue} [libswe {VERSION}]", child.stdout)
        print(child.stdout, end="", flush=True)

    def _check_heliacal_engine(self, issue, jd, engine, bodies):
        mask = capi.SEFLG_SWIEPH | capi.SEFLG_JPLEPH | getattr(capi, "SEFLG_MOSEPH", 0)
        self.reset_ephemeris()
        for body in bodies:
            code, xyz, message = capi.swe_calc_ut(jd, body, engine)
            if (code < 0 or code & mask != engine or message
                    or not all(map(math.isfinite, xyz))):
                self.unexpected(issue, f"engine={engine}, body={body}: {code}, {xyz}, {message}")

    def _check_heliacal_files(self, issue, when, engine, detail):
        if engine == capi.SEFLG_SWIEPH:
            directory = Path(os.environ["SE_EPHE_PATH"])
            for slot, filename in enumerate(self._swiss_files):
                file, start, end, de = capi.swe_get_current_file_data(slot)
                if (not file or Path(file).resolve() != (directory / filename).resolve()
                        or not start <= when <= end or de <= 0):
                    self.unexpected(issue, f"{detail}, file={(file, start, end, de)!r}")

    def test_swe_013_vr_estimates(self):
        self._run_ephemeris_probe("SWE-013", self._check_swe_013)

    def _check_swe_013(self, engine):
        issue = "SWE-013"
        invalid = capi.TJD_INVALID
        jd = 2452275.5
        site = (121.34, 43.57, 100.)
        self._check_heliacal_engine(issue, jd, engine,
                                     (capi.SE_SUN, capi.SE_VENUS, capi.SE_MOON, capi.SE_MARS))

        for body, event, when in (
            ("Venus", capi.SE_HELIACAL_SETTING, jd),
            ("Venus", capi.SE_HELIACAL_RISING, jd),
            ("Moon", capi.SE_EVENING_FIRST, jd),
            ("Moon", capi.SE_EVENING_FIRST, jd + 8 / 24),
            ("Venus", capi.SE_HELIACAL_SETTING, 2452330.5),
            ("Mars", capi.SE_EVENING_FIRST, jd),
        ):
            self.reset_ephemeris()
            code, d, _, _, message = capi.swe_heliacal_pheno_ut(
                when, site, (0.,) * 4, (0.,) * 6, body, event, engine)
            first, best, last = d[12:15]
            duration = d[24]
            detail = (f"engine={engine}, {body}, event={event}, JD={when}, "
                      f"code={code}, VR={d[12:15]!r}, rise/set={d[21:23]!r}, "
                      f"duration={duration}, message={message!r}")
            if code != 0 or message or not all(map(math.isfinite, d[12:15] + d[21:25])):
                self.unexpected(issue, detail)
            self._check_heliacal_files(issue, when, engine, detail)

            # Only the complete Venus control has a required positive window.
            # Signed durations and partial estimates have undocumented semantics.
            if body == "Mars":
                if d[12:15] != (invalid,) * 3 or duration != 0:
                    self.unexpected(issue, detail)
                outcome = "VR calculation skipped"
            elif when == 2452330.5:
                if not (when < first < best < last < when + 1 and duration == last - first):
                    self.unexpected(issue, detail)
                outcome = "ordered control"
            elif invalid in (first, last):
                if duration != invalid:
                    self.unexpected(issue, detail)
                outcome = "partial or unavailable estimates"
                if first == best == invalid and last == 1e-6:
                    outcome = "endpoint near JD zero"
            elif duration != last - first:
                self.unexpected(issue, detail)
            elif first > last:
                outcome = "reversed endpoints and signed duration"
            else:
                outcome = "ordered endpoints"
            self.report(issue, outcome, detail)

    def test_swe_015_lunar_no_details(self):
        self._run_ephemeris_probe("SWE-015", self._check_swe_015)

    def _check_swe_015(self, engine):
        issue = "SWE-015"
        jd = 2452275.5
        site = (121.34, 43.57, 100.)
        self._check_heliacal_engine(issue, jd, engine,
                                     (capi.SE_SUN, capi.SE_VENUS, capi.SE_MOON))
        for body, event in (
            ("Moon", capi.SE_EVENING_FIRST), ("Moon", capi.SE_MORNING_LAST),
            ("Venus", capi.SE_HELIACAL_RISING), ("Venus", capi.SE_EVENING_FIRST),
            ("Venus", capi.SE_MORNING_LAST),
        ):
            pair = []
            for extra in (0, capi.SE_HELFLAG_NO_DETAILS):
                self.reset_ephemeris()
                code, dates, _, _, message = capi.swe_heliacal_ut(
                    jd, site, (0.,) * 4, (0.,) * 6, body, event, engine | extra)
                times = dates[:3]
                detail = (f"{body}, event={event}, flags={engine | extra:#x}, "
                          f"code={code}, dates={times!r}, message={message!r}")
                if (code != 0 or message or not all(map(math.isfinite, times))
                        or capi.TJD_INVALID in times or times[0] <= jd):
                    self.unexpected(issue, detail)
                self._check_heliacal_files(issue, times[0], engine, detail)
                single = extra != 0 and times[1:] == (0., 0.)
                if not single and not times[0] < times[1] < times[2]:
                    self.unexpected(issue, detail)
                pair.append(times)
            full, requested = pair
            detail = (f"engine={engine}, {body}, event={event}, full={full!r}, "
                      f"NO_DETAILS={requested!r}, "
                      f"primary shift={(requested[0] - full[0]) * 86400:.6f} s")
            if requested[1:] == (0., 0.):
                outcome = "single date"
            elif body == "Venus":
                self.unexpected(issue, detail)
            elif requested == full:
                outcome = "lunar window unchanged"
            else:
                outcome = "lunar window retained with changed dates"
            self.report(issue, outcome, detail)

    def test_swe_018_planetocentric_cartesian_scaling(self):
        self._run_ephemeris_probe("SWE-018")

    def _check_swe_018(self):
        issue = "SWE-018"
        directory = Path(os.environ["SE_EPHE_PATH"])
        filenames = self._swiss_files
        base = (capi.SEFLG_SWIEPH | capi.SEFLG_TRUEPOS | capi.SEFLG_XYZ
                | capi.SEFLG_J2000 | capi.SEFLG_ICRS)
        target, center = capi.SE_MARS, capi.SE_JUPITER
        engine_mask = (capi.SEFLG_SWIEPH | capi.SEFLG_JPLEPH
                       | getattr(capi, "SEFLG_MOSEPH", 0))

        def check_swiss_run(result, label, required):
            code, values, message = result
            detail = f"{label}: {result!r}"
            files = [capi.swe_get_current_file_data(slot) for slot in range(2)]
            for filename, (file, start, end, de) in zip(filenames, files):
                if (file and Path(file).is_file()
                        and Path(file).resolve() == (directory / filename).resolve()
                        and de > 0 and start < end and not start <= J2000 <= end):
                    self.skipTest(f"{issue} [libswe {VERSION}] {file} "
                                  f"covers {start}–{end}, outside JD {J2000}")
            if code < 0 or code & engine_mask != capi.SEFLG_SWIEPH or message:
                self.unexpected(issue, f"Swiss run failed or warned: {detail}; {files!r}")
            for filename, (file, start, end, de) in zip(filenames, files):
                if (not file or Path(file).resolve() != (directory / filename).resolve()
                        or not Path(file).is_file() or de <= 0 or not start < end):
                    self.unexpected(issue, f"{detail}; invalid active file "
                                    f"{(file, start, end, de)!r}")
            if (code & required != required or len(values) != 6
                    or not all(map(math.isfinite, values))):
                self.unexpected(issue, detail)

        def check_frame(flags):
            self.reset_ephemeris()
            bary = flags | capi.SEFLG_BARYCTR
            a = capi.swe_calc(J2000, target, bary)
            check_swiss_run(a, "barycentric target", bary)
            b = capi.swe_calc(J2000, center, bary)
            check_swiss_run(b, "barycentric center", bary)
            expected = tuple(x - y for x, y in zip(a[1], b[1]))
            self.reset_ephemeris()
            native = capi.swe_calc_pctr(J2000, target, center, flags)
            check_swiss_run(native, "planetocentric control", flags)
            if not self.same_slots(native[1], expected):
                self.unexpected(issue, f"flags={flags:#x}, control={native!r}, "
                                f"barycentric operands={a!r}, {b!r}")
            requested = flags | capi.SEFLG_RADIANS
            self.reset_ephemeris()
            result = capi.swe_calc_pctr(J2000, target, center, requested)
            if result[0] >= 0:
                check_swiss_run(result, "planetocentric Cartesian radians", flags)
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

        for frame in (0, capi.SEFLG_EQUATORIAL):
            for speed in (0, capi.SEFLG_SPEED):
                check_frame(base | frame | speed)


if __name__ == "__main__" and sys.argv[1:] in (["--swe-013"], ["--swe-015"], ["--swe-018"]):
    try:
        if sys.argv[1] == "--swe-013":
            KnownIssuesTests()._check_swe_013(capi.SEFLG_SWIEPH)
        elif sys.argv[1] == "--swe-015":
            KnownIssuesTests()._check_swe_015(capi.SEFLG_SWIEPH)
        else:
            KnownIssuesTests()._check_swe_018()
    except unittest.SkipTest as exc:
        print(exc)
        sys.exit(77)
