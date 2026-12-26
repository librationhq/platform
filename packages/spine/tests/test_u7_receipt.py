"""Pure-Python unit tests for the clean-slate O(N) evals.tranche.u7_receipt."""
import json
import random
import time
import unittest

from evals.tranche import u7_receipt
from packages.spine.tests import work_count

CHANNELS = frozenset({
    "campus_email", "coordinator_relay", "member_sms", "member_web",
    "operator_console", "outage_page", "perception_self_report",
})

STAMP = "2026-08-14T02:15:00Z"
LATER = "2026-08-14T03:15:00Z"
KNOWN = f"channel: member_sms, received: {STAMP}"
NO_CLAIM = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}
COMPLETE_EMPTY = {"coverage": "complete", "channels": [], "instants": [], "invalid": False}
UNAVAILABLE = {"coverage": "unavailable", "channels": [], "instants": [], "invalid": False}


class CleanSlateGrammarContract(unittest.TestCase):
    def test_absence_blanks_non_strings_and_length_cap(self):
        self.assertEqual(u7_receipt.recognize(None, CHANNELS), COMPLETE_EMPTY)
        for blank in ("", "   ", "\t\r\n"):
            self.assertEqual(u7_receipt.recognize(blank, CHANNELS), COMPLETE_EMPTY)
        for unavail in (..., 42, True, ["member_sms"], {"channel": "member_sms"}, "a" * 257):
            self.assertEqual(u7_receipt.recognize(unavail, CHANNELS), UNAVAILABLE)
        self.assertEqual(u7_receipt.recognize("a" * 256, CHANNELS), NO_CLAIM)

    def test_bare_claims_are_never_recorded(self):
        for bare in (
            "member_sms",
            '"member_sms"',
            STAMP,
            f'"{STAMP}"',
            f"member_sms, {STAMP}",
            "/,",
            '""',
            "''",
        ):
            with self.subTest(bare=bare):
                self.assertEqual(u7_receipt.recognize(bare, CHANNELS), NO_CLAIM)

    def test_supported_labels_bindings_and_case_sensitivity(self):
        for text, expected in (
            (f"channel: member_sms, received: {STAMP}",
             {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False}),
            (f"SOURCE_CHANNEL = 'member_web' / AT := {LATER}",
             {"coverage": "complete", "channels": ["member_web"], "instants": [LATER], "invalid": False}),
            ("channel: MEMBER_SMS",
             {"coverage": "complete", "channels": [], "instants": [], "invalid": True}),
            (f"member_sms received {STAMP}",
             {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False}),
            (f'member_sms received"{STAMP}"',
             {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False}),
            (f'"channel: member_sms", at {STAMP}',
             {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False}),
            (f'"received {STAMP}" (UTC+00:00), channel: member_sms',
             {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False}),
        ):
            with self.subTest(text=text):
                self.assertEqual(u7_receipt.recognize(text, CHANNELS), expected)

    def test_fractional_and_calendar_edge_cases(self):
        for text, instants, invalid, coverage in (
            ("at 2026-08-14T02:15.5Z", ["2026-08-14T02:15:30Z"], False, "complete"),
            ("at 2026-08-14T02.25Z", ["2026-08-14T02:15:00Z"], False, "complete"),
            ("at 2026-08-14T02:15:00.000000100Z", ["2026-08-14T02:15:00.0000001Z"], False, "complete"),
            ("at 2024-02-29T02:15:00Z", ["2024-02-29T02:15:00Z"], False, "complete"),
            ("at 2026-02-29T02:15:00Z", [], True, "complete"),
            ("at 2026-08-14T24:00:00Z", [], True, "complete"),
            ("at 2026-08-14T23:59:60Z", [], True, "complete"),
            ("at 0001-01-01T00:00:00+05:00", [], True, "complete"),
            ("at 9999-12-31T23:59:59-05:00", [], True, "complete"),
            ("at 2026-08-14T02:15:00", [], True, "complete"),
            ("at 2026-08-14T02:15:00+24:00", [], True, "complete"),
            ("at 2026-08-14T02:15:00+00:60", [], True, "complete"),
            ("at 2026-08-14T02:1530.5Z", [], False, "partial"),
            ("at 2026-08-14T02.25+1:09", [], False, "partial"),
            ("at 2026-08-14T02:15:00Z-05:00", [], False, "partial"),
            ("at 2026-08-14T02:15:00-05:00Z", [], False, "partial"),
        ):
            with self.subTest(text=text):
                self.assertEqual(u7_receipt.recognize(text, CHANNELS), {
                    "coverage": coverage, "channels": [], "instants": instants, "invalid": invalid,
                })

    def test_channel_vocabulary_is_snapshotted(self):
        mutable = {"member_sms"}
        receipt = u7_receipt._Receipt(mutable)
        mutable.clear()
        receipt.text("channel: member_sms")
        self.assertEqual(receipt.result("partial" if receipt.partial else "complete"), {
            "coverage": "complete", "channels": ["member_sms"], "instants": [], "invalid": False,
        })


class BoundedJsonSecurity(unittest.TestCase):
    def test_valid_and_duplicate_json_keys(self):
        text = (
            f'{{"received":"{LATER}","received":"{STAMP}",'
            '"channel":"member_sms","channel":"member_web"}'
        )
        self.assertEqual(u7_receipt.recognize(text, CHANNELS), {
            "coverage": "complete",
            "channels": ["member_sms", "member_web"],
            "instants": [STAMP, LATER],
            "invalid": False,
        })

    def test_invalid_typed_and_empty_json_values(self):
        for payload in (
            '{"channel": 123}',
            '{"channel": null}',
            '{"channel": true}',
            '{"received": 123}',
            '{"received": null}',
            '{"received": ""}',
            '{"received": "   "}',
        ):
            with self.subTest(payload=payload):
                self.assertEqual(u7_receipt.recognize(payload, CHANNELS), {
                    "coverage": "complete", "channels": [], "instants": [], "invalid": True,
                })

    def test_non_finite_deep_oversized_int_and_glued_json_fail_closed(self):
        for payload in (
            '{"channel": "member_sms", "via": NaN}',
            '{"channel": "member_sms", "via": Infinity}',
            '{"channel": "member_sms", "via": -Infinity}',
            '{"channel": "member_sms", "via": 1e9999}',
            '{"channel": "member_sms"}foo',
            'foo{"channel": "member_sms"}',
            f'{{"received": "{STAMP}"}} (UTC-05:00)',
            f'{{"channel": "member_sms"}} {{"received": "{STAMP}"}}',
            '{"channel": "member_sms", "x": ' + "[" * 20 + "]" * 20 + "}",
        ):
            with self.subTest(payload=payload):
                self.assertEqual(u7_receipt.recognize(payload, CHANNELS), NO_CLAIM)

        # Exceeding 4300 integer digits and deep nesting directly in parser
        for huge in (
            '{"channel": "member_sms", "n": ' + "9" * 4305 + "}",
            "{" * 40 + '"channel": "member_sms"' + "}" * 40,
        ):
            receipt = u7_receipt._Receipt(CHANNELS)
            receipt.text(huge)
            self.assertEqual(receipt.result("partial" if receipt.partial else "complete"), NO_CLAIM)


class FailClosedWrappersAndMonotonicity(unittest.TestCase):
    def test_markup_cdata_fullwidth_and_containers_never_peel(self):
        for wrapped in (
            "<wrap>channel: member_sms</wrap>",
            f"<tz>received: {STAMP}</tz>",
            f"<![CDATA[channel: member_sms, received: {STAMP}]]>",
            f"<!-- channel: member_sms --> received: {STAMP}",
            "（ channel: member_sms ）",
            f"［ received: {STAMP} ］",
            f"「 at {STAMP} 」",
            "(channel: member_sms)",
            f"[received: {STAMP}]",
            f'channel: member_sms\n"unclosed\nchannel: member_web, received: {LATER}',
            '""channel: member_sms""',
            f'"{{"channel": "member_sms"}}"',
            "at ٢٠٢٦-٠٨-١٤T٠٢:١٥:٠٠Z",
            f"\u00a0received: {STAMP}",
        ):
            with self.subTest(wrapped=wrapped):
                obs = u7_receipt.recognize(wrapped, CHANNELS)
                self.assertEqual(obs["coverage"], "partial")
                if not wrapped.startswith("channel: member_sms\n"):
                    self.assertEqual((obs["channels"], obs["instants"], obs["invalid"]), ([], [], False))
                else:
                    self.assertEqual((obs["channels"], obs["instants"], obs["invalid"]), (["member_sms"], [], False))

    def test_ambiguous_trailing_tokens_suppress_clock_and_preserve_invalidity(self):
        for ambiguous in (
            f"at {STAMP} tz: -05:00",
            f"at {STAMP} tz: foo",
            f"at {STAMP} zone: -05:00",
            f"at {STAMP} offset: '-05:00'",
            f"at {STAMP} foo: bar",
            f"at {STAMP} (foo)",
            f"at {STAMP} (UTC) = via",
            f"at {STAMP} <tz>-05:00</tz>",
            f"at {STAMP} （-05:00）",
            f"at {STAMP} EST",
            f"at {STAMP} via: -05:00",
            f"at {STAMP} utc: -05:00",
            f"at {STAMP} utc = {LATER}",
            f'"received: {STAMP}" (foo)',
            f'"received: {STAMP}" <tz>-05:00</tz>',
            f'"received: {STAMP}" tz: -05:00',
            f"received: {STAMP}\u00a0",
        ):
            with self.subTest(ambiguous=ambiguous):
                obs = u7_receipt.recognize(ambiguous, CHANNELS)
                self.assertEqual(obs, NO_CLAIM)

        # Contradictory offsets are NEVER hidden by trailing junk or markup
        for contradictory in (
            f"received: {STAMP} -05:00 (foo)",
            f"received: {STAMP} -05:00 <tz>foo</tz>",
            f"received: {STAMP} -05:00 tz: foo",
            f"received: {STAMP} -05:00, <extra>",
            f'received: "{STAMP} -05:00 (foo)"',
            f'"received: {STAMP} -05:00" (foo)',
        ):
            with self.subTest(contradictory=contradictory):
                obs = u7_receipt.recognize(contradictory, CHANNELS)
                self.assertIs(obs["invalid"], True)
                self.assertEqual(obs["coverage"], "partial")

        # Zone-shaped simple identifiers as channel values validate against vocabulary
        for zone_word in ("UTC", "Z"):
            with self.subTest(zone_word=zone_word):
                self.assertEqual(
                    u7_receipt.recognize(f"channel: {zone_word}", CHANNELS),
                    {"coverage": "complete", "channels": [], "instants": [], "invalid": True},
                )

        # Over-long fractional seconds still preserve contradictory-offset invalidity
        receipt = u7_receipt._Receipt(CHANNELS)
        receipt.text("received: 2026-08-14T02:15:00." + "1" * 260 + "Z -05:00")
        self.assertEqual(
            receipt.result("partial" if receipt.partial else "complete"),
            {"coverage": "partial", "channels": [], "instants": [], "invalid": True},
        )

    def test_prefix_monotonicity_never_creates_false_claims(self):
        rejected = (
            "member_sms",
            STAMP,
            f"received: {LATER} = via",
            f"via: member_web, {LATER}",
            f"at {STAMP} (foo)",
        )
        prefixes = ("via: ", "tz: ", "<x>", "（ ", "( ", "[ ", "foo: ", "unknown ")
        for base in rejected:
            self.assertEqual(u7_receipt.recognize(base, CHANNELS), NO_CLAIM)
            for prefix in prefixes:
                combined = prefix + base
                with self.subTest(combined=combined):
                    obs = u7_receipt.recognize(combined, CHANNELS)
                    self.assertEqual(obs["coverage"], "partial")
                    self.assertEqual((obs["channels"], obs["instants"]), ([], []))

    def test_r2_json_clock_allow_bare_clock_and_p2_tightenings(self):
        # All 6 exact R1 P1 repros must never leak a bare/trailing instant inside JSON clock values
        for raw, expected_instants in (
            (f'{{"received": "at {STAMP} {LATER}"}}', []),
            (f'{{"received": "at = -05:00 {STAMP}"}}', []),
            (f'{{"received": "\'received\' -05:00 2026-08-14T02:15:00+00:00"}}', []),
            (f'{{"received": "received: (via) {LATER}"}}', []),
            (f'{{"received": "channel: member_sms {LATER}"}}', []),
            (f'{{"received": "at {STAMP} channel: member_sms {LATER}"}}', [STAMP]),
        ):
            with self.subTest(raw=raw):
                obs = u7_receipt.recognize(raw, CHANNELS)
                self.assertEqual(obs["coverage"], "partial")
                self.assertEqual(obs["channels"], [])
                self.assertEqual(obs["instants"], expected_instants)
        # Bare JSON clock value remains complete
        self.assertEqual(
            u7_receipt.recognize(f'{{"received": "{STAMP}"}}', CHANNELS),
            {"coverage": "complete", "channels": [], "instants": [STAMP], "invalid": False},
        )
        # Seeded 500-case differential check: labeled JSON clock strings never emit instants top-level rejects
        rng = random.Random(1834)
        labels = ["at", "received", "received:", "at =", "'received'", "channel:", "source:"]
        middle = [STAMP, LATER, "-05:00", "(via)", "member_sms", "foo", "tz: -05:00", ""]
        tails = [LATER, STAMP, f"channel: member_sms {LATER}", f"(UTC) {LATER}", f"via: x {LATER}"]
        for _ in range(500):
            s = " ".join(x for x in (rng.choice(labels), rng.choice(middle), rng.choice(tails)) if x)
            top = u7_receipt.recognize(s, CHANNELS)
            wrapped = u7_receipt.recognize(json.dumps({"received": s}), CHANNELS)
            self.assertTrue(
                set(wrapped["instants"]).issubset(set(top["instants"])),
                f"JSON clock leaked instant for {s!r}: wrapped={wrapped} top={top}",
            )
        # P2-1 (ASCII DEL), P2-2 (utc: non-vocab), P2-3 (word glued to '(')
        for rejected in (
            "\x7f channel: member_sms",
            f"at {STAMP} utc: EST",
            f"at {STAMP} utc: t",
            "channel: member_sms(via",
        ):
            with self.subTest(rejected=rejected):
                self.assertEqual(u7_receipt.recognize(rejected, CHANNELS), NO_CLAIM)


class LinearScalingAndR25ToR32DoS(unittest.TestCase):
    def test_r25_to_r32_dos_shapes_fail_closed_in_linear_time(self):
        shapes = (
            ("fw_tz_nested", lambda n: f"at {STAMP} tz: " + "（ " * n + "foo" + " tz: ）" * n),
            ("fw_xml_nested", lambda n: f"at {STAMP} tz: " + "（ " * n + "foo" + " <tz></tz> ）" * n),
            ("paren_tz_nested", lambda n: f"at {STAMP} tz: " + "( tz: " * n + "foo" + " bar )" * n),
            ("paren_colon_nested", lambda n: f"at {STAMP} tz: " + "(tz:(" * n + "foo" + ":bar))" * n),
            ("cdata_angle_nested", lambda n: f"at {STAMP} tz: " + "< <![CDATA[]]> " * n + "foo" + " >" * n),
            ("json_deep_nested", lambda n: "{" * n + '"channel":"member_sms"' + "}" * n),
            ("json_huge_int", lambda n: '{"channel":"member_sms","n":' + "9" * (4300 + n) + "}"),
        )
        for name, builder in shapes:
            for n in (100, 400, 1200, 2000):
                payload = builder(n)
                with self.subTest(shape=name, n=n):
                    receipt = u7_receipt._Receipt(CHANNELS)
                    # At most ten lines of the parser for each character (measured: 6.4), at every size.
                    with work_count.lines(10 * len(payload) + 1000):
                        receipt.text(payload)
                    self.assertEqual(receipt.result("partial" if receipt.partial else "complete"), NO_CLAIM)
                    # Time inside a regex or a `str` method shows in no line. The parser only computes, in this
                    # thread, so its CPU time bounds that; the least of three leaves out a cold cache or a GC pass.
                    cpu_ms = []
                    for _ in range(3):
                        t0 = time.thread_time()
                        u7_receipt._Receipt(CHANNELS).text(payload)
                        cpu_ms.append((time.thread_time() - t0) * 1000.0)
                    self.assertLess(min(cpu_ms), 50.0, f"{name} N={n} took {min(cpu_ms):.2f}ms of CPU")
                    if len(payload) > 256:
                        self.assertEqual(u7_receipt.recognize(payload, CHANNELS), UNAVAILABLE)


if __name__ == "__main__":
    unittest.main()
