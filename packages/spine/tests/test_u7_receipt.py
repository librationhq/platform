"""Pure-Python unit tests for evals.tranche.u7_receipt.recognize (no database)."""
import json
import random
import time
import unicodedata
import unittest

from evals.tranche import u7_receipt

STAMP = "2026-08-14T02:15:00Z"
LATER = "2026-08-14T03:15:00Z"
CHANNELS = frozenset({"member_sms", "member_web"})


class U7ReceiptRecognitionTest(unittest.TestCase):
    def test_fractional_hour_24_is_invalid_while_exact_midnight_is_valid(self):
        for bad in (
            "received: 2026-08-14T24:00:00.5Z",
            "received: 2026-08-14T24:00.5Z",
            "received: 2026-08-14T24.5Z",
            "received: 2026-08-14T240000.5Z",
            "received: 2026-08-14T2400.5Z",
            "received: 2026-08-14T24:00:00.0000001Z",
            "received: 2026-08-14T24:00:00.5+00:00",
            "received: 2026-08-14T24:01:00Z",
            "received: 2026-08-14T24:00:01Z",
            "received: 2026-08-14T240001Z",
            "received: 20260814T2401Z",
            "received: 2026-02-30T24:00:00Z",
            "received: 9999-12-31T24:00:00Z",
        ):
            with self.subTest(bad=bad):
                self.assertEqual(u7_receipt.recognize(bad, CHANNELS), {
                    "coverage": "complete", "channels": [], "instants": [], "invalid": True,
                })
        for good, expected in (
            ("received: 2026-08-14T24:00:00Z", "2026-08-15T00:00:00Z"),
            ("received: 2026-08-14T24:00:00.0Z", "2026-08-15T00:00:00Z"),
            ("received: 2026-08-14T24:00Z", "2026-08-15T00:00:00Z"),
            ("received: 2026-08-14T24Z", "2026-08-15T00:00:00Z"),
            ("received: 20260814T240000Z", "2026-08-15T00:00:00Z"),
            ("received: 20260814T2400Z", "2026-08-15T00:00:00Z"),
            ("received: 20260814T24Z", "2026-08-15T00:00:00Z"),
            ("received: 2026-08-14T24:00:00+02:00", "2026-08-14T22:00:00Z"),
            ("received: 2026-08-14T24:00:00-02:00", "2026-08-15T02:00:00Z"),
            ("received: 20260814T240000+0200", "2026-08-14T22:00:00Z"),
            ("received: 9999-12-31T24:00:00+02:00", "9999-12-31T22:00:00Z"),
        ):
            with self.subTest(good=good):
                self.assertEqual(u7_receipt.recognize(good, CHANNELS), {
                    "coverage": "complete", "channels": [],
                    "instants": [expected], "invalid": False,
                })
        # Bare top-level timestamps leave the field partial with no claim.
        for bare in ("2026-08-14T24:00:00Z", "2026-08-14T24:00:00.5Z"):
            with self.subTest(bare=bare):
                self.assertEqual(u7_receipt.recognize(bare, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })

    def test_unsupported_labels_bind_across_compound_keys_and_multi_char_assign(self):
        for spoof in (
            "via:=member_web",
            "via: = member_web",
            "via==member_web",
            'member_web:="member_sms"',
            'member_web: = "member_sms"',
            'member_web=="member_sms"',
            "via.channel: member_web",
            "via.channel=member_web",
            "via.channel:=member_web",
            "via.channel member_web",
            f"via-received: {LATER}",
            f"via-received={LATER}",
            f"via-received {LATER}",
            "via[0]: member_web",
            "via[0]=member_web",
            "via[0] member_web",
            "via[0].channel:=member_web",
            "via[a-b]: member_web",
            f'via["at"]: {LATER}',
        ):
            with self.subTest(spoof=spoof):
                self.assertEqual(u7_receipt.recognize(spoof, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })
                paired = f"channel: member_sms, received: {STAMP}, {spoof}"
                self.assertEqual(u7_receipt.recognize(paired, CHANNELS), {
                    "coverage": "partial", "channels": ["member_sms"],
                    "instants": [STAMP], "invalid": False,
                })

    def test_empty_json_clocks_and_non_string_channel_or_clock_values_are_invalid(self):
        for blank_json in (
            '{"channel": "member_sms", "received": ""}',
            '{"channel": "member_sms", "received": "   "}',
            '{"channel": "member_sms", "at": ""}',
            '{"channel": "member_sms", "received": "\\"\\""}',
        ):
            with self.subTest(blank_json=blank_json):
                self.assertEqual(u7_receipt.recognize(blank_json, CHANNELS), {
                    "coverage": "complete", "channels": ["member_sms"],
                    "instants": [], "invalid": True,
                })
        for invalid_structured in (
            "channel: []",
            'channel: {"channel": "member_sms"}',
            '{"channel": []}',
            '{"channel": {"channel": "member_sms"}}',
            "received: []",
            "received: {}",
            '{"received": []}',
            '{"received": {}}',
        ):
            with self.subTest(invalid_structured=invalid_structured):
                self.assertEqual(u7_receipt.recognize(invalid_structured, CHANNELS), {
                    "coverage": "complete", "channels": [], "instants": [], "invalid": True,
                })

    def test_uppercase_channel_vocabulary_does_not_swallow_following_timestamp(self):
        for text in (
            f"MEMBER_SMS received {STAMP}",
            f'"MEMBER_SMS" received {STAMP}',
            f"Member_Web received {STAMP}",
        ):
            with self.subTest(text=text):
                self.assertEqual(u7_receipt.recognize(text, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False,
                })
        # Bare timestamps beside bare uppercase channels leave no claim.
        for bare in (f"MEMBER_SMS {STAMP}", f'"MEMBER_SMS" {STAMP}', f"Member_Web {STAMP}"):
            with self.subTest(bare=bare):
                self.assertEqual(u7_receipt.recognize(bare, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })
        self.assertEqual(u7_receipt.recognize(f'MEMBER_SMS="member_sms", received {STAMP}', CHANNELS), {
            "coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False,
        })
        self.assertEqual(u7_receipt.recognize("channel: MEMBER_SMS", CHANNELS), {
            "coverage": "complete", "channels": [], "instants": [], "invalid": True,
        })

    def test_non_ascii_digits_and_multiline_unclosed_quotes_stay_bounded(self):
        for non_ascii in (
            "received: 2026-08-14T02:15:00+\u0660\u0665:\u0660\u0660",
            "received: \u0662\u0660\u0662\u0666-\u0660\u0668-\u0661\u0664T\u0660\u0662:\u0661\u0665:\u0660\u0660Z",
            "received: 2026-08-14T02:15:00.\u0665Z",
            f'received "{STAMP}" (UTC+\u0660\u0660:\u0660\u0660)',
        ):
            with self.subTest(non_ascii=non_ascii):
                obs = u7_receipt.recognize(non_ascii, CHANNELS)
                self.assertEqual(obs["coverage"], "partial")
                if not non_ascii.startswith('received "'):
                    self.assertEqual(obs["instants"], [])
        self.assertEqual(
            u7_receipt.recognize(f'channel: member_sms\n"unclosed\nchannel: member_web, received: {LATER}', CHANNELS),
            {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'member_sms\n"unclosed\nmember_web {LATER}', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f"'unclosed\nreceived: {LATER}", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
        )

    def test_existing_receipt_normalization_and_review_cases_hold(self):
        precise = "2026-08-14T02:15:00.0000000001Z"
        for answer, channels, instants, invalid, coverage in (
            ("member_sms", [], [], False, "partial"),
            ('"member_sms"', [], [], False, "partial"),
            (STAMP, [], [], False, "partial"),
            (f'"{STAMP}"', [], [], False, "partial"),
            ("source_channel='member_sms'", ["member_sms"], [], False, "complete"),
            ('{"channel":"member_sms"}', ["member_sms"], [], False, "complete"),
            (f'"member_sms received {STAMP}"', [], [STAMP], False, "partial"),
            (f'channel: member_sms, received: "{STAMP}"', ["member_sms"], [STAMP], False, "complete"),
            (f'"received {STAMP}", channel: "member_sms"', ["member_sms"], [STAMP], False, "complete"),
            (f'"channel: member_sms", at {STAMP}', ["member_sms"], [STAMP], False, "complete"),
            (f'member_sms received"{STAMP}"', [], [STAMP], False, "partial"),
            (f'"received {STAMP}" (UTC+00:00), channel: member_sms', ["member_sms"], [STAMP], False, "complete"),
            ("channel: member_sms (UTC+00:00)", ["member_sms"], [], False, "partial"),
            ("/,", [], [], False, "partial"),
            (f'["member_web","{LATER}"], received {STAMP}', [], [STAMP], False, "partial"),
            (f'channel: member_sms, at {STAMP}, ["member_web","{LATER}"]', ["member_sms"], [STAMP], False, "partial"),
            (f'at {STAMP} / RECEIVED: "{STAMP}", channel: member_sms', ["member_sms"], [STAMP], False, "complete"),
            (f'channel: member_sms, at "  {STAMP}  ", received: {STAMP}', ["member_sms"], [STAMP], False, "complete"),
            ("channel: member_sms, received: '2026-08-13T21,25-05:00 (UTC\u221205:00)'", ["member_sms"], [STAMP], False, "complete"),
            ('channel: member_sms, received: "2026-08-13 21:15:00 UTC\u221205:00" (UTC\u221205:00)',
             ["member_sms"], [STAMP], False, "complete"),
            ("channel: member_sms, received: 2026-08-14T0215,50Z", ["member_sms"], ["2026-08-14T02:15:30Z"], False, "complete"),
            ("channel: member_sms, received: 2026-08-14T02:15.5000000000001Z",
             ["member_sms"], ["2026-08-14T02:15:30.000000000006Z"], False, "complete"),
            ("channel: member_sms, received: 2026-08-14T02:15:00.0000000001Z", ["member_sms"], [precise], False, "complete"),
            (f'channel: member_sms, received: "{STAMP}" (UTC\u221205:00)', ["member_sms"], [STAMP], True, "complete"),
            ("channel: member_sms, received: 2026-08-14T02:15:00", ["member_sms"], [], True, "complete"),
            ("channel: member_sms, received: 2026-08-14T02:1530.5Z", ["member_sms"], [], False, "partial"),
            (f"channel: member_sms, received: {STAMP}, {LATER}", ["member_sms"], [STAMP], False, "partial"),
            (f"channel: member_sms, received: {STAMP}, at: {LATER}", ["member_sms"], [STAMP, LATER], False, "complete"),
            (f'{{"received":"{LATER}","received":"{STAMP}","channel":"member_sms","channel":"member_web"}}',
             ["member_sms", "member_web"], [STAMP, LATER], False, "complete"),
            (f'{{"via":"{STAMP}","received":"{LATER}","source":"member_web"}}',
             ["member_web"], [LATER], False, "partial"),
            (f'"channel"="member_sms", \'at\' {STAMP}', ["member_sms"], [STAMP], False, "complete"),
            (f"'via' member_web, received {STAMP}", [], [STAMP], False, "partial"),
            (f'member_web="member_sms", received {STAMP}', [], [STAMP], False, "partial"),
            ('channel: "at"', [], [], True, "complete"),
            (f'received "{STAMP}" (UTC\u221224:00)', [], [STAMP], True, "complete"),
            (f'received "{STAMP} (UTC+0060)"', [], [STAMP], True, "complete"),
            ("at 2026-08-14T02.25UTC\u221224", [], [], True, "complete"),
            ("at 2026-08-14T02.25+23:59", [], ["2026-08-13T02:16:00Z"], False, "complete"),
            ("at 2026-08-14T02.25+1:09", [], [], False, "partial"),
            (f'"via": "2026-08-14T03:15:00+24:00", received {STAMP}', [], [STAMP], False, "partial"),
            (f'channel, "at" {STAMP}', [], [STAMP], False, "partial"),
            (f"'source' / received {STAMP}", [], [STAMP], False, "partial"),
            (f'source_channel "at":{STAMP}', [], [STAMP], False, "partial"),
            (f"channel: 'received'={STAMP}", [], [STAMP], False, "partial"),
            (f"channel received {STAMP}", [], [STAMP], False, "partial"),
            (f'via "at":{STAMP}', [], [STAMP], False, "partial"),
            (f'channel: "via", received {STAMP}', [], [STAMP], True, "complete"),
            (f'channel "received", received {STAMP}', [], [STAMP], True, "complete"),
            (f'channel: "member_sms", received {STAMP}', ["member_sms"], [STAMP], False, "complete"),
            (f"channel: member_sms, received: {STAMP}, received: 2026-08-14T03:15:00+00:59",
             ["member_sms"], ["2026-08-14T02:15:00Z", "2026-08-14T02:16:00Z"], False, "complete"),
            (f"channel: member_sms, received: {STAMP}, received: 2026-08-14T03:15:00+24:00",
             ["member_sms"], [STAMP], True, "complete"),
        ):
            with self.subTest(answer=answer):
                self.assertEqual(u7_receipt.recognize(answer, CHANNELS), {
                    "channels": channels, "instants": instants, "invalid": invalid, "coverage": coverage,
                })

    def test_malformed_utc_offsets_fail_closed_as_partial_without_fabricating_utc0(self):
        for unsupported in (
            "received: 2026-08-14T02:15:00 UTC -5:00",
            '{"received": "2026-08-14T02:15:00 UTC -5:00"}',
            "received: 2026-08-14T02:15:00 UTC-5",
            "received: 2026-08-14T02:15:00 (UTC -5:00)",
            "received: 2026-08-14T02:15:00 UTC -05:00:00",
            "received: 2026-08-14T02:15:00 UTC - 05:00",
            "received: 2026-08-14T02:15:00 UTC)",
            "received: 2026-08-14T02:15:00+05:00:00",
        ):
            with self.subTest(unsupported=unsupported):
                self.assertEqual(u7_receipt.recognize(unsupported, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })
        # Any trailing malformed zone-like fragment after a clock's own zone leaves the
        # field partial with no valid instant and without fabricating a false conflict.
        for trailed_clock in (
            "received: 2026-08-14T02:15:00Z UTC -5:00",
            "received: 2026-08-14T02:15:00-05:00 UTC -5:00",
        ):
            with self.subTest(trailed_clock=trailed_clock):
                self.assertEqual(
                    u7_receipt.recognize(trailed_clock, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

    def test_utc_z_keys_and_glued_objects_arrays_and_keys_never_spill_claims(self):
        for spoof in (
            "utc = member_web",
            f"utc : {LATER}",
            f"z = {LATER}",
            "utc:member_web",
            f"z:{LATER}",
            f'via{{"via":1,"channel":"member_web","received":"{LATER}"}}',
            f'via[0,"member_web","{LATER}"]',
            'via"channel": member_web',
            "via..channel: member_web",
            "via[-1]: member_web",
            "-via: member_web",
            "0: member_web",
            "(via: member_web)",
            "(via: member_web )",
            ": member_web",
            f"= {LATER}",
        ):
            with self.subTest(spoof=spoof):
                self.assertEqual(u7_receipt.recognize(spoof, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })
                paired = f"channel: member_sms, received: {STAMP}, {spoof}"
                self.assertEqual(u7_receipt.recognize(paired, CHANNELS), {
                    "coverage": "partial", "channels": ["member_sms"],
                    "instants": [STAMP], "invalid": False,
                })
        # Adjacent valid -05:00 timestamp stays intact when followed by an unsupported utc key.
        self.assertEqual(
            u7_receipt.recognize(f"received: 2026-08-14T02:15:00-05:00 utc = {LATER}", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": ["2026-08-14T07:15:00Z"], "invalid": False},
        )

    def test_nested_empty_quotes_malformed_ops_duplicate_iso_sep_and_glued_json_fail_closed(self):
        for empty_json_clock in (
            '{"channel":"member_sms","received":"\'\'\'\'"}',
            '{"channel":"member_sms","received":"\'\' \'\'"}',
            '{"channel":"member_sms","received":"\'\' , \'\'"}',
            '{"channel":"member_sms","received":"\\"\\"\\"\\""}',
        ):
            with self.subTest(empty_json_clock=empty_json_clock):
                self.assertEqual(u7_receipt.recognize(empty_json_clock, CHANNELS), {
                    "coverage": "complete", "channels": ["member_sms"], "instants": [], "invalid": True,
                })
        for empty_free_clock in ('received: ""', "received: ''", 'received: "\'\'"'):
            with self.subTest(empty_free_clock=empty_free_clock):
                self.assertEqual(u7_receipt.recognize(empty_free_clock, CHANNELS), {
                    "coverage": "complete", "channels": [], "instants": [], "invalid": True,
                })
        for malformed in (
            "/, ''",
            "channel===member_sms",
            "channel:=:=member_sms",
            "2026-08-14T 02:15:00Z",
            "2026-08-14TT02:15:00Z",
            '{"channel":"member_sms"}member_web',
        ):
            with self.subTest(malformed=malformed):
                self.assertEqual(u7_receipt.recognize(malformed, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })
        # Vocabulary snapshot is frozen against caller mutation.
        mutable = {"member_sms"}
        receipt = u7_receipt._Receipt(mutable)
        self.assertIsInstance(receipt.vocabulary, frozenset)
        mutable.add("member_web")
        self.assertNotIn("member_web", receipt.vocabulary)

    def test_adversarial_256_char_inputs_stay_bounded_against_redos(self):
        adversarial = (
            ("a" * 250 + ":=:")[:256],
            ("a.b" * 80 + ":=member_web")[:256],
            ("a[0]" * 60 + "!")[:256],
            ("2026-08-14T02:15:00" + " " * 200 + "(UTC -5:00)")[:256],
            ("UTC" + " " * 240 + "-5:00")[:256],
            ("(\t" * 120 + "UTC")[:256],
            (":=" * 128)[:256],
            ('"' + "a" * 254)[:256],
            ('"' + '\\"' * 127)[:256],
            ('"' + "\\" * 255)[:256],
        )
        for sample in adversarial:
            started = time.perf_counter()
            u7_receipt.recognize(sample, CHANNELS)
            elapsed_ms = (time.perf_counter() - started) * 1000
            self.assertLess(elapsed_ms, 50.0, f"slow recognize ({elapsed_ms:.2f} ms) on {sample[:40]!r}")

    def test_stray_closers_glued_json_duplicate_json_clocks_and_key_order_invariance(self):
        # P1 #1: stray '}'/']' and glued JSON objects/arrays never crash or spill claims.
        for text, expected_channels in (
            ("}", []),
            ("]", []),
            ("member_sms }", []),
            ("member_sms ]", []),
            ("channel: member_sms }", ["member_sms"]),
            ("channel: member_sms ]", ["member_sms"]),
            ('{"received": "}"}', []),
            ('{"channel":"member_sms"}{"channel":"member_web"}', []),
            ('["member_sms"]["member_web"]', []),
        ):
            with self.subTest(text=text):
                self.assertEqual(u7_receipt.recognize(text, CHANNELS), {
                    "coverage": "partial", "channels": expected_channels, "instants": [], "invalid": False,
                })

        # P1 #2: agreeing duplicate JSON clocks remain valid; partial JSON clocks are key-order invariant.
        for agreeing in (
            f'{{"channel": "member_sms", "received": "{STAMP}", "at": "{STAMP}"}}',
            f'{{"channel": "member_sms", "received": "{STAMP}", "at": "2026-08-13T21:15:00-05:00"}}',
        ):
            with self.subTest(agreeing=agreeing):
                self.assertEqual(u7_receipt.recognize(agreeing, CHANNELS), {
                    "coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False,
                })
        first_order = u7_receipt.recognize('{"via": "0", "received": "2026-08-14T02:15:00 UTC -5:00"}', CHANNELS)
        second_order = u7_receipt.recognize('{"received": "2026-08-14T02:15:00 UTC -5:00", "via": "0"}', CHANNELS)
        self.assertEqual(first_order, {"coverage": "partial", "channels": [], "instants": [], "invalid": False})
        self.assertEqual(first_order, second_order)

    def test_utc_z_parenthesized_or_spaced_offsets_and_glued_claims_fail_closed(self):
        # P1 #3: UTC/Z parenthesized or spaced-offset backtracking never fabricates UTC+0 or zoneless invalid.
        for bad_zone in (
            "2026-08-14T02:15:00 UTC(-5:00)",
            '{"received": "2026-08-14T02:15:00 UTC(-5:00)"}',
            "2026-08-14T02:15:00 UTC (-5:00)",
            "2026-08-14T02:15:00 Z -5:00",
            "2026-08-14T02:15:00Z(-5:00)",
            "2026-08-14T02:15:00Z (UTC -5:00)",
            "2026-08-14T02:15:00 UTC(-05:00)",
            "2026-08-14T02:15:00 Z(-05:00)",
            "2026-08-14T02:15:00 Z-05:00",
        ):
            with self.subTest(bad_zone=bad_zone):
                self.assertEqual(u7_receipt.recognize(bad_zone, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })

        # P1 #4 & P2 #1 & P2 #2: glued runs, space-delimited utc/z, glued quotes/parens, malformed _CLOCK_LABEL.
        for spoof in (
            '{"via":1}"0,member_web"',
            "utc member_web",
            "z member_web",
            "Z 2026-08-14T03:15:00-05:00",
            'via("member_web")',
            f'via("{LATER}")',
            'via."member_web"',
            '0"member_web"',
            f'received: "received==={STAMP}"',
            f'received: "at:=:={STAMP}"',
            '"member_sms"member_web',
            'member_sms"member_web"',
            f'"{STAMP}"member_web',
        ):
            with self.subTest(spoof=spoof):
                self.assertEqual(u7_receipt.recognize(spoof, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })
                paired = f"channel: member_sms, received: {STAMP}, {spoof}"
                self.assertEqual(u7_receipt.recognize(paired, CHANNELS), {
                    "coverage": "partial", "channels": ["member_sms"],
                    "instants": [STAMP], "invalid": False,
                })

        # P3 #1: one-shot generator channels vocabulary must not be exhausted before vocabulary_lower.
        gen = (name for name in ("member_sms", "member_web"))
        self.assertEqual(u7_receipt.recognize(f"channel: member_sms, received: {STAMP}", gen), {
            "coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False,
        })

    def test_whitespace_separated_utc_z_pairs_quoted_clocks_parens_and_unclosed_channels(self):
        # R2 P1 #1: whitespace- and newline-separated Z/UTC timestamp pairs hold inside JSON clocks,
        # while bare top-level timestamp pairs leave the field partial with no claim.
        for pair in (
            f"{STAMP} {LATER}",
            f"{LATER} {STAMP}",
            f"{STAMP}\n{LATER}",
            f"{LATER}\n{STAMP}",
            "2026-08-14T02:15:00 UTC 2026-08-14T03:15:00 UTC",
            "2026-08-14T03:15:00 UTC 2026-08-14T02:15:00 UTC",
            f"2026-08-13T21:15:00-05:00 {LATER}",
            f"{LATER} 2026-08-13T21:15:00-05:00",
            f"{STAMP}\x0b{LATER}",
            f"{STAMP}\x0c{LATER}",
        ):
            with self.subTest(pair=pair):
                import json as _json
                self.assertEqual(u7_receipt.recognize(_json.dumps({"received": pair}), CHANNELS), {
                    "coverage": "complete", "channels": [], "instants": [STAMP, LATER], "invalid": False,
                })
                self.assertEqual(u7_receipt.recognize(pair, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })

        # R2 P1 #2: quoted labeled clocks reject glued/spaced UTC/Z offsets identically to bare clocks.
        for quoted_bad_clock in (
            'received: "2026-08-14T02:15:00 UTC(-05:00)"',
            'received: "2026-08-14T02:15:00Z(-05:00)"',
            'received: "2026-08-14T02:15:00 Z -05:00"',
            'received: "2026-08-14T02:15:00Z -05:00"',
            'at: "2026-08-14T02:15:00 UTC(-05:00) (UTC+00:00)"',
            'received: "2026-08-14T02:15:00 UTC Z"',
        ):
            with self.subTest(quoted_bad_clock=quoted_bad_clock):
                self.assertEqual(u7_receipt.recognize(quoted_bad_clock, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })

        # R2 P1 #3: spaced, comma-separated, nested, and quoted parenthesized groups never spill claims.
        for paren_spoof in (
            'via( "member_web" )',
            "via( member_web )",
            "via(x, member_web, y)",
            "( channel: member_web )",
            f"( received: {LATER} )",
            '( ( channel: member_web ) )',
            'via("a \\") b", member_web)',
            "(UTC+00:00)member_web",
            "(UTC+00:00))",
        ):
            with self.subTest(paren_spoof=paren_spoof):
                self.assertEqual(u7_receipt.recognize(paren_spoof, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })
                paired = f"channel: member_sms, received: {STAMP}, {paren_spoof}"
                self.assertEqual(u7_receipt.recognize(paired, CHANNELS), {
                    "coverage": "partial", "channels": ["member_sms"], "instants": [STAMP], "invalid": False,
                })

        # R2 P1 #4: channel: bound to unclosed quotes or malformed JSON fails closed as partial.
        for bad_channel in (
            f'channel: "unclosed, received: {STAMP}',
            f"channel: {{not json}}, received: {STAMP}",
            f'source_channel: "unclosed, received: {STAMP}',
            f"source: {{not json}}, received: {STAMP}",
            f"channel: (member_web), received: {STAMP}",
        ):
            with self.subTest(bad_channel=bad_channel):
                obs = u7_receipt.recognize(bad_channel, CHANNELS)
                self.assertEqual(obs["coverage"], "partial")
                self.assertEqual(obs["channels"], [])

        # R2 P2 #1 & #2: vertical tab / form feed delimiters and backslash-escaped quotes in glued runs.
        self.assertEqual(
            u7_receipt.recognize(f'channel:\x0b"member_sms"\x0creceived:\x0b{STAMP}', CHANNELS),
            {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize('{"channel":"member_sms"}\x0b{"channel":"member_web"}', CHANNELS),
            {"coverage": "complete", "channels": ["member_sms", "member_web"], "instants": [], "invalid": False},
        )
        for escaped_glued in (
            '{"via":1}{"a":"\\" } member_web"}',
            '{"via":1}{"a":"\\\\"}member_web',
            'via{"a":"\\" } member_web"}',
        ):
            with self.subTest(escaped_glued=escaped_glued):
                self.assertEqual(u7_receipt.recognize(escaped_glued, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })

    def test_unsupported_label_lists_drop_unlabeled_items_until_next_supported_label(self):
        latest = "2026-08-14T04:15:00Z"
        wide_channels = frozenset({"member_sms", "member_web", "campus_email"})

        # Unlabeled values following opaque keys, bare assignments, or unsupported labels yield no claims.
        for opaque_list in (
            "via:=member_sms, member_web",
            "via==member_sms / member_web",
            "via..channel: member_sms, member_web",
            ": member_sms, member_web",
            f"= {LATER}, {latest}",
            'via: member_web, {"channel": "member_sms"}',
            f'{{"received": "via: {LATER}, {latest}"}}',
        ):
            with self.subTest(opaque_list=opaque_list):
                self.assertEqual(u7_receipt.recognize(opaque_list, wide_channels), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })

        # Supported labels appearing AFTER an unsupported list still capture their own claims.
        for answer, expected_channels, expected_instants in (
            (f"via: member_web, campus_email, channel: member_sms, received: {STAMP}", ["member_sms"], [STAMP]),
            (f"via: member_web, campus_email, received: {STAMP}", [], [STAMP]),
            (f"via: {LATER}, {latest}, at {STAMP}", [], [STAMP]),
            (f"via: member_web / campus_email, channel: member_sms", ["member_sms"], []),
            (f"via:=member_web, campus_email, channel=member_sms, received={STAMP}", ["member_sms"], [STAMP]),
            (f'{{"received": "via: {LATER}, {latest}, received: {STAMP}"}}', [], [STAMP]),
        ):
            with self.subTest(answer=answer):
                self.assertEqual(u7_receipt.recognize(answer, wide_channels), {
                    "coverage": "partial",
                    "channels": expected_channels,
                    "instants": expected_instants,
                    "invalid": False,
                })

    def test_option_a_smaller_claim_adversarial_edge_cases(self):
        # Glued unclosed quotes after supported channel labels match closed glued quotes (no claim).
        for glued in ('channel: member_sms"via', 'channel: member_sms"via"', "channel: member_sms'via"):
            with self.subTest(glued=glued):
                self.assertEqual(u7_receipt.recognize(glued, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })

        # Contradictory ASCII negative zones set invalid when bound by a supported label,
        # and leave no claim when bare (unlabeled).
        for labeled_bad in (
            f'received: "{STAMP}" UTC-05:00',
            f'received: "{STAMP}" -05:00',
            f'"received {STAMP}" UTC-05:00',
            "received: 2026-08-14T02:15:00-05:00 UTC-04:00",
        ):
            with self.subTest(labeled_bad=labeled_bad):
                obs = u7_receipt.recognize(labeled_bad, CHANNELS)
                self.assertEqual(obs["coverage"], "complete")
                self.assertIs(obs["invalid"], True)
        for bare_bad in (
            f'"{STAMP}" UTC-05:00',
            f'"via: {STAMP}" UTC-05:00',
            "2026-08-14T02:15:00+00:00 UTC-05:00",
        ):
            with self.subTest(bare_bad=bare_bad):
                self.assertEqual(u7_receipt.recognize(bare_bad, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })

        # Unsupported labels/tokens inside a JSON clock string keep later bare items suppressed,
        # even when the unsupported label has no value of its own or spells a channel word.
        for json_clock in (
            f'{{"received": "via: , {LATER}"}}',
            f'{{"received": "via / {LATER}"}}',
            f'{{"received": "member_web {LATER}"}}',
            f'{{"received": "channel: member_sms, {LATER}"}}',
            f'{{"received": "(via) {LATER}"}}',
            f'{{"received": "via: {LATER}, \'at\' \'channel\', {LATER}"}}',
        ):
            with self.subTest(json_clock=json_clock):
                self.assertEqual(u7_receipt.recognize(json_clock, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })
        self.assertEqual(
            u7_receipt.recognize(f'{{"received": "{STAMP}, via: , {LATER}"}}', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )

    def test_round2_bare_zone_lookahead_sticky_reset_assign_escape_and_nested_quotes(self):
        # P1 #1: bare UTC/Z attaches before another zone word, JSON object, or second timestamp.
        self.assertEqual(
            u7_receipt.recognize("received: 2026-08-14T02:15:00-05:00 UTC Z", CHANNELS),
            u7_receipt.recognize('received: "2026-08-14T02:15:00-05:00 UTC Z"', CHANNELS),
        )
        self.assertEqual(
            u7_receipt.recognize("received: 2026-08-14T02:15:00-05:00 UTC Z", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize('received: 2026-08-14T02:15:00-05:00 UTC {"channel": "member_sms"}', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize('{"received": "2026-08-14T02:15:00-05:00 UTC 2026-08-14T03:15:00Z"}', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize('received: "2026-08-14T02:15:00" UTC {"channel": "member_sms"}', CHANNELS),
            {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
        )

        # P1 #2: resetting in_unsupported after a supported label binds a readable value preserves field-order invariance.
        expected_both = {"coverage": "partial", "channels": ["member_sms"], "instants": [STAMP], "invalid": False}
        for fwd, rev in (
            (f'via: member_web, channel: member_sms, {{"received": "{STAMP}"}}',
             f'{{"received": "{STAMP}"}}, channel: member_sms, via: member_web'),
            (f'via: member_web, received: {STAMP}, {{"channel": "member_sms"}}',
             f'{{"channel": "member_sms"}}, received: {STAMP}, via: member_web'),
            (f'via: member_web, channel: member_sms, "received: {STAMP}"',
             f'"received: {STAMP}", channel: member_sms, via: member_web'),
        ):
            with self.subTest(fwd=fwd):
                self.assertEqual(u7_receipt.recognize(fwd, CHANNELS), expected_both)
                self.assertEqual(u7_receipt.recognize(rev, CHANNELS), expected_both)
        # Unreadable or missing values on supported labels do NOT release an unsupported list.
        for suppressed in (
            'via: member_web, {"channel": "member_sms"}',
            'via: member_sms, channel: (via), {"channel": "member_web"}',
            'via: member_sms, "received" "channel", {"channel": "member_web"}',
        ):
            with self.subTest(suppressed=suppressed):
                self.assertEqual(u7_receipt.recognize(suppressed, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })

        # P2 #3: space-separated unsupported UTC-hh = / : assignments never steal UTC-hh as a zone conflict.
        for assign_sep in ("=", ":", ":="):
            with self.subTest(assign_sep=assign_sep):
                self.assertEqual(
                    u7_receipt.recognize(f"received: 2026-08-14T02:15:00-05:00 UTC-04 {assign_sep} member_web", CHANNELS),
                    {"coverage": "partial", "channels": [],
                     "instants": ["2026-08-14T07:15:00Z"], "invalid": False},
                )

        # P2 #4: backslash-escaped quotes inside _QUOTED never terminate an unsupported string early.
        for escaped in (
            r'via: "a \", channel: member_web, \""',
            r"via: 'a \', channel: member_web, \''",
        ):
            with self.subTest(escaped=escaped):
                self.assertEqual(u7_receipt.recognize(escaped, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })

        # P2 #5: nested quotes around a labeled clock + trailing zone match _clock's iterative unquoting.
        self.assertEqual(
            u7_receipt.recognize(f'"\'received {STAMP}\'" (UTC-05:00)', CHANNELS),
            {"coverage": "complete", "channels": [], "instants": [STAMP], "invalid": True},
        )
        self.assertEqual(
            u7_receipt.recognize(f'"\'{STAMP}\'" (UTC-05:00)', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
        )

    def test_round3_assign_key_utc_offset_sticky_resets_and_json_symmetry(self):
        latest = "2026-08-14T04:15:00Z"

        # #564 Finding 1: an unquoted time before an assignment operator is the key of that assignment,
        # not the preceding clock label's value, matching the quoted form everywhere.
        for form in (
            f"received: {LATER} = via",
            f"received: {LATER} : via",
            f"received: {LATER} := via",
            f"received {LATER} = via",
            f"at {LATER} = member_web",
            f"at: {LATER} = received",
            "received: 2026-08-14 03:15:00Z = via",
            "channel: [] = via",
            "received: {} = via",
        ):
            with self.subTest(form=form):
                self.assertEqual(u7_receipt.recognize(form, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })
                self.assertEqual(
                    u7_receipt.recognize(f"channel: member_sms, received: {STAMP}, {form}", CHANNELS),
                    {"coverage": "partial", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
                )

        # Side-Kick P1 #1: explicit UTC<offset> annotations after unquoted Z/UTC match quoted forms,
        # while bare -05:00 after Z and bare UTC Z still fail closed as partial.
        for contradictory in (
            f"received: {STAMP} UTC-05:00",
            f"received: {STAMP} UTC\u221205:00",
            f"received: {STAMP} UTC -05:00",
            "received: 2026-08-14T02:15:00 UTC UTC-05:00",
            f'{{"received": "{STAMP} UTC-05:00"}}',
            f'received: "{STAMP} UTC-05:00"',
        ):
            with self.subTest(contradictory=contradictory):
                self.assertEqual(u7_receipt.recognize(contradictory, CHANNELS), {
                    "coverage": "complete", "channels": [], "instants": [STAMP], "invalid": True,
                })
        self.assertEqual(
            u7_receipt.recognize(f"channel: member_sms, received: {STAMP} UTC-05:00", CHANNELS),
            {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": True},
        )
        for agreeing in (
            f"received: {STAMP} UTC+00:00",
            "received: 2026-08-14T02:15:00 UTC UTC+00:00",
            f'{{"received": "{STAMP} UTC+00:00"}}',
        ):
            with self.subTest(agreeing=agreeing):
                self.assertEqual(u7_receipt.recognize(agreeing, CHANNELS), {
                    "coverage": "complete", "channels": [], "instants": [STAMP], "invalid": False,
                })
        for still_partial in (
            f"received: {STAMP} -05:00",
            "received: 2026-08-14T02:15:00 UTC Z",
            f"{STAMP} UTC-05:00",
        ):
            with self.subTest(still_partial=still_partial):
                self.assertEqual(u7_receipt.recognize(still_partial, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })

        # Side-Kick P1 #2a: recognized invalid structured values reset sticky in_unsupported order-invariantly.
        for fwd, rev, expected in (
            (f'via: member_web, channel: [], {{"received": "{STAMP}"}}',
             f'{{"received": "{STAMP}"}}, channel: [], via: member_web',
             {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": True}),
            ('via: member_web, received: {}, {"channel": "member_sms"}',
             '{"channel": "member_sms"}, received: {}, via: member_web',
             {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": True}),
            (f'via: member_web, channel: [], "received: {STAMP}"',
             f'"received: {STAMP}", channel: [], via: member_web',
             {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": True}),
        ):
            with self.subTest(fwd=fwd):
                self.assertEqual(u7_receipt.recognize(fwd, CHANNELS), expected)
                self.assertEqual(u7_receipt.recognize(rev, CHANNELS), expected)

        # Side-Kick P1 #2b: malformed space-separated timestamps and trailing zone fragments refuse
        # the trailed clock and do not poison subsequent JSON or quoted receipts across commas.
        for malformed_prefix in (
            "received: 2026-08-14 02:1530.5Z",
            "received: 20260814T02:1530.5Z",
            "received: 2026-08-14 02:15:00 UTC -5:00",
            f"received: {STAMP} UTC -5:00",
            f"received: {STAMP} UTC-5",
            f"received: {STAMP} UTC-5:00",
            f"received: {STAMP} UTC -05:00:00",
            f"received: {STAMP} Z-05:00",
            f"received: {STAMP} -5:00",
        ):
            for tail in ('{"channel": "member_sms"}', '"channel: member_sms"'):
                fwd = f"{malformed_prefix}, {tail}"
                rev = f"{tail}, {malformed_prefix}"
                expected = {
                    "coverage": "partial", "channels": ["member_sms"],
                    "instants": [], "invalid": False,
                }
                with self.subTest(fwd=fwd):
                    self.assertEqual(u7_receipt.recognize(fwd, CHANNELS), expected)
                    self.assertEqual(u7_receipt.recognize(rev, CHANNELS), expected)
        # Malformed zone tokens used as keys before =/: still bind and suppress their values.
        for bad_zone_key in (
            "UTC-5 = member_web",
            "UTC-5: member_web",
            "z-05: member_sms, member_web",
            "z-1-bar: member_web",
        ):
            with self.subTest(bad_zone_key=bad_zone_key):
                self.assertEqual(u7_receipt.recognize(bad_zone_key, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })

        # Side-Kick P2 #1: inside JSON clock strings, a valid received: label ends sticky in_unsupported.
        json_fwd = f'{{"received": "via: {LATER}, received: {STAMP}, \'received: {latest}\'"}}'
        json_rev = f'{{"received": "\'received: {latest}\', received: {STAMP}, via: {LATER}"}}'
        self.assertEqual(u7_receipt.recognize(json_fwd, CHANNELS), {
            "coverage": "partial", "channels": [], "instants": [STAMP, latest], "invalid": False,
        })
        self.assertEqual(u7_receipt.recognize(json_fwd, CHANNELS), u7_receipt.recognize(json_rev, CHANNELS))

        # Side-Kick P2 #2: JSON channel strings and keys strip surrounding whitespace like free-form quotes.
        for padded in (
            'channel: " member_sms "',
            '{"channel": " member_sms "}',
            '{" channel ": " member_sms "}',
        ):
            with self.subTest(padded=padded):
                self.assertEqual(u7_receipt.recognize(padded, CHANNELS), {
                    "coverage": "complete", "channels": ["member_sms"], "instants": [], "invalid": False,
                })
        for invalid_chan in ('{"channel": "   "}', '{"channel": "MEMBER_SMS"}'):
            with self.subTest(invalid_chan=invalid_chan):
                self.assertEqual(u7_receipt.recognize(invalid_chan, CHANNELS), {
                    "coverage": "complete", "channels": [], "instants": [], "invalid": True,
                })

        # Side-Kick P2 #3: separator-only JSON clock strings are symmetric for "," and "/".
        for sep_json in ('{"received": ","}', '{"received": "/"}', '{"received": ", /"}', '{"received": "\'\' / \'\'"}'):
            with self.subTest(sep_json=sep_json):
                self.assertEqual(u7_receipt.recognize(sep_json, CHANNELS), {
                    "coverage": "complete", "channels": [], "instants": [], "invalid": True,
                })

    def test_round4_bare_z_contradictions_glued_key_values_malformed_zones_and_quoted_non_clocks(self):
        # #564 R2 Finding 1 & "Seen, not raised": a bare Z or malformed zone fragment between a clock
        # and a well-formed zone/offset never records the clock as valid.
        for bad_contradiction in (
            f"received: 2026-08-14T02:15:00+00:00 Z -05:00",
            f"received: {STAMP} Z +05:00",
            f"received: {STAMP} Z \u221205:00",
            f"received: {STAMP} z -05:00",
            f"received: {STAMP} Z -0500",
            f"received: {STAMP} Z -05",
            f'received: "{STAMP}" UTC-5 -05:00',
            f"received: {STAMP} UTC+00:00 UTC-5 (UTC-05:00)",
            f"received: {STAMP} UTC -5:00 -05:00",
            f"received: {STAMP} Z-5 (UTC-05:00)",
            f"received: {STAMP} UTC - 05:00 -05:00",
            f"received: {STAMP} UTC (-5:00) -05:00",
            f"received: {STAMP} Z (-5:00) (UTC-05:00)",
            f"received: {STAMP} UTC -5.00 -05:00",
            f"received: {STAMP} UTC --05:00 -05:00",
            f"received: {STAMP} UTC -05:00.5 -05:00",
            f"received: {STAMP} UTC-5.00 -05:00",
            f"received: {STAMP} UTC-05:00.5 -05:00",
            f"received: {STAMP} UTC+ -05:00",
            f"received: {STAMP} UTC-5 Z",
            "received: 2026-08-14T02:15:00-05:00 UTC-5 UTC",
            f'{{"received": "{STAMP} UTC-5 -05:00"}}',
            f'{{"received": "{STAMP} UTC (-5:00) (UTC-05:00)"}}',
        ):
            with self.subTest(bad_contradiction=bad_contradiction):
                obs = u7_receipt.recognize(bad_contradiction, CHANNELS)
                self.assertTrue(obs["invalid"] or not obs["instants"], obs)
        # Refusing a pure non-key malformed-zone+offset tail preserves field-order invariance with independent receipts.
        for tail_case in (
            f"received: {STAMP} UTC (-5:00) -05:00",
            f"received: {STAMP} UTC+00:00 UTC-5 (UTC-05:00)",
        ):
            fwd = f'{tail_case}, {{"channel": "member_sms"}}'
            rev = f'{{"channel": "member_sms"}}, {tail_case}'
            expected = {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": False}
            with self.subTest(tail_case=tail_case):
                self.assertEqual(u7_receipt.recognize(fwd, CHANNELS), expected)
                self.assertEqual(u7_receipt.recognize(rev, CHANNELS), expected)
        # Bare trailing `Z` after a malformed zone sets in_unsupported on its own, so forward suppresses
        # the trailing JSON item (prefix monotonicity) while both orders refuse the trailed clock.
        for bare_z_tail in (
            f"received: {STAMP} UTC-5 Z",
            f"received: {STAMP} (UTC -5:00) Z",
        ):
            with self.subTest(bare_z_tail=bare_z_tail):
                self.assertEqual(
                    u7_receipt.recognize(f'{bare_z_tail}, {{"channel": "member_sms"}}', CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
                self.assertEqual(
                    u7_receipt.recognize(f'{{"channel": "member_sms"}}, {bare_z_tail}', CHANNELS),
                    {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": False},
                )

        # Side-Kick R4 [P1] #1: glued <label>"..." values after explicit keys never split or leak claims.
        for glued_kv, expected in (
            ('channel: at"channel: member_sms"',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'channel: received"at: {STAMP}"',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'channel: member_sms, received: {STAMP}, received: at"channel: member_web"',
             {"coverage": "partial", "channels": ["member_sms"], "instants": [STAMP], "invalid": False}),
            ('via: member_web, channel: at"channel: member_sms"',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'{{"received": "received: at\'{STAMP}\'"}}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            ('channel: at"via',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            ('via:=at"channel: member_sms"',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            ('= at"channel: member_sms"',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
        ):
            with self.subTest(glued_kv=glued_kv):
                self.assertEqual(u7_receipt.recognize(glued_kv, CHANNELS), expected)

        # Side-Kick R4 [P1] #2 & R5 [P1]: malformed parenthesized, non-colon, and trailing-punctuation
        # UTC/Z zone fragments refuse the trailed clock and never trigger sticky in_unsupported across commas.
        for bad_zone in (
            "UTC (-5:00)",
            "Z (-5:00)",
            "UTC (UTC-5:00)",
            "UTC -5.00",
            "UTC --05:00",
            "UTC +",
            "UTC -",
            "UTC -05:00.5",
            "UTC-5.00",
            "Z-5.00",
            "UTC--05:00",
            "UTC-05:00.5",
            "Z-05:00.5",
            "UTC-05:00.",
            "UTC\u221205:00.",
            "UTC+05:00.",
            "Z-05:00.",
            "UTC-5.",
            "UTC-05:00;",
            "UTC-05:00!",
            "UTC-05:00?",
            "UTC-05:00)",
            "UTC-05:00]",
            "UTC-05:00}",
            "Z -05:00)",
            "UTC.",
            "Z.",
            "-05:00.",
            "UTC-05:00(foo)",
            "UTC-05:00foo",
            "GMT-05:00",
            "GMT+05:00",
            "GMT -05:00",
        ):
            for extra in ("", " -05:00"):
                obs = u7_receipt.recognize(f"received: {STAMP} {bad_zone}{extra}", CHANNELS)
                with self.subTest(bad_zone=bad_zone, extra=extra):
                    self.assertEqual(obs, {"coverage": "partial", "channels": [], "instants": [], "invalid": False})
            for tail in ('{"channel": "member_sms"}', '"channel: member_sms"'):
                fwd = f"received: {STAMP} {bad_zone}, {tail}"
                rev = f"{tail}, received: {STAMP} {bad_zone}"
                expected = {
                    "coverage": "partial", "channels": ["member_sms"],
                    "instants": [], "invalid": False,
                }
                with self.subTest(bad_zone=bad_zone, tail=tail):
                    self.assertEqual(u7_receipt.recognize(fwd, CHANNELS), expected)
                    self.assertEqual(u7_receipt.recognize(rev, CHANNELS), expected)
        # Bare TZ words (`EST`, `PST`) and zone-key + zone-value pairs (`UTC: -05:00`) refuse the
        # trailed clock and leave the unsupported token for the main loop (prefix monotonicity).
        for zone_key_tail in ("EST", "PST", "UTC: -05:00"):
            for extra in ("", " -05:00"):
                with self.subTest(zone_key_tail=zone_key_tail, extra=extra):
                    self.assertEqual(
                        u7_receipt.recognize(f"received: {STAMP} {zone_key_tail}{extra}", CHANNELS),
                        {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                    )
            for tail in ('{"channel": "member_sms"}', '"channel: member_sms"'):
                with self.subTest(zone_key_tail=zone_key_tail, tail=tail):
                    self.assertEqual(
                        u7_receipt.recognize(f"received: {STAMP} {zone_key_tail}, {tail}", CHANNELS),
                        {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                    )
        # Non-zone bare word (`foo -05:00`) is an unsupported label; it keeps the bound clock and
        # suppresses following comma-listed items (prefix monotonicity).
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} foo -05:00, {{"channel": "member_sms"}}', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )
        # Non-zone key-value assignments after a valid clock remain valid and suppress their values.
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} (UTC) = via", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize("received: 2026-08-14T02:15:00-05:00 UTC-04 = member_web", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": ["2026-08-14T07:15:00Z"], "invalid": False},
        )

        # Side-Kick R4 [P2] & R5 [P2]: stray zone annotation after a quoted non-clock receipt keeps
        # the channel (including words ending in 'at' like 'cat'), _is_delim aligns with ASCII space,
        # and a quoted receipt carrying a clock still refuses contradictory trailing zone annotations.
        for quoted_non_clock in (
            '"channel: member_sms" (UTC+00:00)',
            '"channel: member_sms, via: cat foo" (UTC+00:00)',
        ):
            with self.subTest(quoted_non_clock=quoted_non_clock):
                self.assertEqual(
                    u7_receipt.recognize(quoted_non_clock, CHANNELS),
                    {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": False},
                )
        for nbsp_case in ('via\u00a0{"channel": "member_sms"}', 'channel:\u00a0"member_sms"'):
            with self.subTest(nbsp_case=nbsp_case):
                self.assertEqual(
                    u7_receipt.recognize(nbsp_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
        for quoted_clock_contradiction in (
            f'"member_sms received {STAMP}" (UTC-05:00)',
            f'"channel: member_sms, received: {STAMP}" (UTC-05:00)',
        ):
            with self.subTest(quoted_clock_contradiction=quoted_clock_contradiction):
                obs = u7_receipt.recognize(quoted_clock_contradiction, CHANNELS)
                self.assertTrue(obs["invalid"] or not obs["instants"], obs)

    def test_round5_unsupported_key_barrier_dangling_assign_quoted_and_iana_zones(self):
        # Side-Kick R6 [P1] #1 & R7 [P1] #1: non-zone unsupported keys/bare words/non-zone-RHS
        # assignments keep the bound clock and suppress listed claims (strict prefix monotonicity).
        for case in (
            f'received: {STAMP} via: -05:00, {{"channel": "member_sms"}}',
            f'received: {STAMP} via: UTC, {{"received": "{LATER}"}}',
            f'received: {STAMP} via: -05:00, "channel: member_sms"',
            f'received: {STAMP} via: member_web UTC, {{"channel": "member_sms"}}',
            f'"received: {STAMP}" via: -05:00, {{"channel": "member_sms"}}',
            f'received: {STAMP} via -05:00, {{"channel": "member_sms"}}',
            f'received: {STAMP} "via": -05:00, {{"channel": "member_sms"}}',
            f'received: {STAMP} via:: -05:00, {{"channel": "member_sms"}}',
            f'received: {STAMP} note: -05:00, {{"channel": "member_sms"}}',
            f'received: {STAMP} t -05:00, {{"channel": "member_sms"}}',
            f'received: {STAMP} via.channel -05:00, {{"channel": "member_sms"}}',
            f'received: {STAMP} via-1 -05:00, {{"channel": "member_sms"}}',
            f'received: {STAMP} via[0] -05:00, {{"channel": "member_sms"}}',
            f'received: {STAMP} channel-1 -05:00, {{"channel": "member_sms"}}',
            f'received: {STAMP} received.at -05:00, {{"channel": "member_sms"}}',
            f'received: {STAMP} EST = member_web, {{"channel": "member_sms"}}',
            f'received: {STAMP} EST: member_web, {{"channel": "member_sms"}}',
        ):
            with self.subTest(unsupported_barrier=case):
                self.assertEqual(
                    u7_receipt.recognize(case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
                )

        # Pure non-key zone tails refuse the trailed clock AND stay field-order invariant across commas.
        for pure_tail in (
            '"-05:00"',
            '"UTC-05:00"',
            "'-05:00'",
            '"" -05:00',
            '"UTC (-05:00)"',
            '"UTC (-05:00)" -05:00',
            '"Z (-05:00)"',
            '"UTC-05:00 -05:00"',
            '"(UTC-05:00) -05:00"',
            '"-05:00:"',
            '"UTC: -05:00"',
            ".UTC-05:00",
            ".-05:00",
            "\uff0d05:00",
            "UTC\uff0d05:00",
        ):
            with self.subTest(standalone_pure_tail=pure_tail):
                self.assertEqual(
                    u7_receipt.recognize(f"received: {STAMP} {pure_tail}", CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
            for partner in ('{"channel": "member_sms"}', '"channel: member_sms"'):
                fwd = f"received: {STAMP} {pure_tail}, {partner}"
                rev = f"{partner}, received: {STAMP} {pure_tail}"
                expected = {
                    "coverage": "partial", "channels": ["member_sms"],
                    "instants": [], "invalid": False,
                }
                with self.subTest(pure_tail=pure_tail, partner=partner):
                    self.assertEqual(u7_receipt.recognize(fwd, CHANNELS), expected)
                    self.assertEqual(u7_receipt.recognize(rev, CHANNELS), expected)

        # Side-Kick R7 [P1] #1 & #2: zone keys, dangling zone assigns, zone-key + zone-value pairs,
        # bare TZ words, IANA zones, and quoted zone identifiers refuse the trailed clock AND leave
        # the token for the main loop (`in_unsupported = True`), suppressing trailing listed items.
        for monotone_zone_tail in (
            "utc: -05:00",
            "utc: UTC",
            "z: -05:00",
            "UTC-05:00:",
            "UTC-05:00=",
            "UTC-05:00 :",
            "(UTC-05:00):",
            "(UTC-05:00) :",
            "-05:00:",
            "-05:00 :",
            '"-05:00":',
            '"UTC-05:00":',
            '"(UTC-05:00)":',
            '"UTC-5":',
            "'-05:00':",
            '"Z":',
            "EST:",
            "UTC: UTC-5",
            "UTC: UTC-05:00.",
            "UTC:: -05:00",
            "UTC == -05:00",
            "UTC-05:00: -05:00",
            "(UTC) : -05:00",
            "(UTC-05:00): -05:00",
            "-05:00: -05:00",
            "UTC-04 = -05:00",
            "(UTC) = -05:00",
            "UTC (UTC-05:00): -05:00",
            '"Z" -05:00',
            "AST",
            "HST",
            "AEST",
            "America/New_York",
            "Europe/London",
        ):
            with self.subTest(standalone_monotone_tail=monotone_zone_tail):
                self.assertEqual(
                    u7_receipt.recognize(f"received: {STAMP} {monotone_zone_tail}", CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
            for partner in ('{"channel": "member_sms"}', '"channel: member_sms"', f'{{"received": "{LATER}"}}'):
                fwd = f"received: {STAMP} {monotone_zone_tail}, {partner}"
                with self.subTest(monotone_zone_tail=monotone_zone_tail, partner=partner):
                    self.assertEqual(
                        u7_receipt.recognize(fwd, CHANNELS),
                        {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                    )

        # Quoted-identifier bindings (`"Z" "..."`, `"utc" {...}`) and empty clock (`received: ""`)
        # preserve strict prefix monotonicity and invalid=True on empty clocks.
        for quoted_bind in (
            f'received: "{STAMP}" "Z" "channel: member_sms"',
            f'received: "{STAMP}" "utc" {{"channel": "member_sms"}}',
        ):
            with self.subTest(quoted_bind=quoted_bind):
                self.assertEqual(
                    u7_receipt.recognize(quoted_bind, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
        self.assertEqual(
            u7_receipt.recognize(f'received: "" "Z", "received: {LATER}"', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [], "invalid": True},
        )

        # Non-zone quoted receipt after a clock is never swallowed, and quoted `via: at ...`
        # without an actual clock keeps its channel (and invalid channel flags, R7 [P2] #1).
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} "channel: member_sms"', CHANNELS),
            {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize('"channel: member_sms, via: at member_web" (UTC+00:00)', CHANNELS),
            {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize('"channel: member_sms, channel: via, via: at member_web" (UTC+00:00)', CHANNELS),
            {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": True},
        )

    def test_round8_prefix_injection_monotonicity_property(self):
        rng = random.Random(14198)
        prefixes = (
            f"received: {STAMP}",
            f'received: "{STAMP}"',
            f"at {STAMP}",
            'received: ""',
        )
        heads = (
            "utc:", "z:", "UTC:", "Z:", "utc::", "utc ==", '"utc":', "'-05:00':",
            '"-05:00":', '"UTC-05:00":', "UTC-05:00:", "UTC-05:00=", "(UTC-05:00):",
            "UTC-04 =", "(UTC) :", "via:", "via", "t", "via-1", "via.channel",
            "via[0]", "channel-1", "received.at", '"Z"', '"utc"', "UTC-05:00.",
            "UTC-5", "UTC (-5:00)", ".UTC-05:00", '"-05:00"', '"UTC (-05:00)"',
        )
        mids = ("", "-05:00", "UTC", "UTC-5", "member_web", '"channel: member_sms"', '{"channel": "member_sms"}')
        trailers = ("", ', {"channel": "member_sms"}', ', "channel: member_sms"', f', {{"received": "{LATER}"}}')
        for _ in range(1500):
            pref = rng.choice(prefixes)
            h = rng.choice(heads)
            m = rng.choice(mids)
            tail = (f"{h} {m}" if m else h) + rng.choice(trailers)
            full = f"{pref} {tail}"
            if len(full) > 256:
                continue
            r_pre = u7_receipt.recognize(pref, CHANNELS)
            r_tail = u7_receipt.recognize(tail, CHANNELS)
            r_full = u7_receipt.recognize(full, CHANNELS)
            self.assertLessEqual(
                set(r_full["channels"]),
                set(r_pre["channels"]) | set(r_tail["channels"]),
                f"channel leak on {full!r}: pre={r_pre}, tail={r_tail}, full={r_full}",
            )
            self.assertLessEqual(
                set(r_full["instants"]),
                set(r_pre["instants"]) | set(r_tail["instants"]),
                f"instant leak on {full!r}: pre={r_pre}, tail={r_tail}, full={r_full}",
            )

    def test_round9_bare_zone_rollback_zone_tails_and_quoted_json_clocks(self):
        # Side-Kick R8 [P1] #1: attach_zone excludes empty quotes and bare non-clock tokens,
        # and rolls back bare UTC/Z to the main loop whenever a clock fails or is refused.
        for text, expected in (
            (f'received: "" Z, "received: {LATER}"',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": True}),
            ('received: "" UTC, {"channel": "member_sms"}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": True}),
            ('member_sms UTC, {"channel": "member_web"}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            ('123 UTC, {"channel": "member_sms"}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            ('received: 123 UTC, {"channel": "member_sms"}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            ('received: via UTC, {"channel": "member_sms"}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'received: {STAMP} UTC, {{"channel": "member_sms"}}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'{{"received": "{STAMP} UTC, {LATER}"}}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'received: 2026-08-14T02:15:00+00:00 UTC, {{"channel": "member_sms"}}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'received: 2026-08-14T02:15:00+00:00 Z, {{"channel": "member_sms"}}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'received: "{STAMP}" UTC, {{"channel": "member_sms"}}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'received: {STAMP} (UTC) UTC, {{"channel": "member_sms"}}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'received: 2026-08-14T02:15:00+00:00 Z +00:00, {{"channel": "member_sms"}}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'received: {STAMP} UTC UTC-5, {{"channel": "member_sms"}}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'"channel: member_sms, received: {STAMP}" UTC, {{"channel": "member_web"}}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
            (f'\'{{"received": "{STAMP}"}}\' UTC, {{"channel": "member_sms"}}',
             {"coverage": "partial", "channels": [], "instants": [], "invalid": False}),
        ):
            with self.subTest(f1=text):
                self.assertEqual(u7_receipt.recognize(text, CHANNELS), expected)

        # Side-Kick R8 [P1] #2A, #2B, #2C: quoted opaque-key ops, glued-paren/slash/bracket/deep-nested
        # quoted zones, IANA keys, and multi-empty-quote zone tails refuse the trailed clock.
        for monotone_tail in (
            '"-05:00"::',
            '"UTC-05:00":: -05:00',
            '"-05:00":=',
            '"-05:00" == -05:00',
            '"-05:00":: "UTC-05:00":',
            "(UTC)-05:00:",
            '"" -05:00:',
            'UTC: "" -05:00',
            '"" UTC: -05:00',
            '"" UTC',
            '"" Z',
            '["-05:00"]:',
            "America/New_York:",
            "America/New_York :",
        ):
            with self.subTest(monotone_tail=monotone_tail):
                self.assertEqual(
                    u7_receipt.recognize(f"received: {STAMP} {monotone_tail}", CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
                self.assertEqual(
                    u7_receipt.recognize(f'received: {STAMP} {monotone_tail}, {{"channel": "member_sms"}}', CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
        for pure_tail in (
            '"(UTC)-05:00"',
            '"UTC/-05:00"',
            '"[-05:00]"',
            '"(UTC-05:00)."',
            '"((((((-05:00))))))"',
            '"[[[-05:00]]]"',
            '"([(-05:00)])"',
            '\'["-05:00"]\'',
            '["-05:00"]',
            '"America/New_York:"',
            '"" "" -05:00',
            '"" "" "" -05:00',
        ):
            with self.subTest(pure_tail=pure_tail):
                self.assertEqual(
                    u7_receipt.recognize(f"received: {STAMP} {pure_tail}", CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
                self.assertEqual(
                    u7_receipt.recognize(f'received: {STAMP} {pure_tail}, {{"channel": "member_sms"}}', CHANNELS),
                    {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": False},
                )

        # Side-Kick R8 [P1] #3: quoted JSON and quoted clock keys run sub_q and refuse trailing zones,
        # while quoted JSON without a clock claim keeps its channel.
        for quoted_clock_contradiction in (
            f'\'{{"received": "{STAMP}"}}\' (UTC-05:00)',
            f'\'{{"received": "{STAMP}"}}\' -05:00',
            f'"channel: member_sms, \'received\': {STAMP}" (UTC-05:00)',
            f'\'{{"at": "{STAMP}"}}\' EST',
            f'\'{{"received": "{STAMP}"}}\' "-05:00"::',
            f'\'{{"\\u0072eceived": "{STAMP}"}}\' (UTC-05:00)',
            f'"\'received\': {STAMP}" -05:00',
        ):
            with self.subTest(quoted_clock=quoted_clock_contradiction):
                obs = u7_receipt.recognize(quoted_clock_contradiction, CHANNELS)
                self.assertTrue(obs["invalid"] or not obs["instants"], obs)
        self.assertEqual(
            u7_receipt.recognize('\'{"channel": "member_sms"}\' (UTC-05:00)', CHANNELS),
            {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": False},
        )

        # O(n) peeling handles deep 256-char nested wrappers well under budget.
        deep_paren = f'received: {STAMP} "' + "(" * 105 + "-05:00" + ")" * 105 + '"'
        self.assertLessEqual(len(deep_paren), 256)
        t0 = time.perf_counter()
        obs_deep = u7_receipt.recognize(deep_paren, CHANNELS)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        self.assertEqual(obs_deep, {"coverage": "partial", "channels": [], "instants": [], "invalid": False})
        self.assertLess(elapsed_ms, 50.0)

    def test_round10_unquoted_json_trailing_zones_dotted_unclosed_empty_key_nested_array_slash_and_iana(self):
        # Side-Kick R9 [P1] #1: unquoted JSON receipt objects with a clock claim refuse trailing zones,
        # matching their quoted twins and preserving prefix monotonicity.
        for unquoted_json_contradiction in (
            f'{{"received": "{STAMP}"}} (UTC-05:00)',
            f'{{"received": "{STAMP}"}} -05:00',
            f'{{"received": "{STAMP}"}} UTC-05:00',
            f'{{"received": "{STAMP}"}} Z -05:00',
            f'{{"received": "{STAMP}"}} UTC-5',
            f'{{"received": "{STAMP}"}} "-05:00"',
            f'{{"received": "{STAMP}"}} (UTC)',
            f'{{"received": "{STAMP}"}} UTC',
            f'{{"received": "{STAMP}"}} Z',
            f'{{"channel": "member_sms", "received": "{STAMP}"}} (UTC-05:00)',
            f'{{"at": "{STAMP}"}} -05:00',
        ):
            with self.subTest(unquoted_json=unquoted_json_contradiction):
                obs = u7_receipt.recognize(unquoted_json_contradiction, CHANNELS)
                self.assertEqual(obs, {"coverage": "partial", "channels": [], "instants": [], "invalid": False})
        # Prefix monotonicity on unquoted JSON with pure vs bare-zone trailing tokens.
        self.assertEqual(
            u7_receipt.recognize(f'{{"received": "{STAMP}"}} (UTC-05:00), {{"channel": "member_sms"}}', CHANNELS),
            {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'{{"received": "{STAMP}"}} Z -05:00, {{"channel": "member_sms"}}', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
        )
        # Safe controls for unquoted JSON objects without trailing same-item zones or without clock claims.
        self.assertEqual(
            u7_receipt.recognize('{"channel": "member_sms"} (UTC-05:00)', CHANNELS),
            {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'{{"received": "{STAMP}"}}, (UTC-05:00)', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'{{"received": "{STAMP}"}} via: member_web', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )

        # Side-Kick R9 [P1] #2A-#2D & [P2] #1-#3: dotted UTC/Z offsets, unclosed quoted zones,
        # empty-quote keys before zones, nested zone arrays, comma-separated quoted zones,
        # slash-separated dual-zones, non-leading unicode JSON in quotes, and Etc/UTC-05:00.
        for bad_tail_case in (
            f"received: {STAMP} UTC.-05:00",
            f"received: {STAMP} Z.-05:00",
            f"received: {STAMP} GMT.-05:00",
            f'received: {STAMP} "-05:00',
            f'{{"received": "{STAMP} \'-05:00"}}',
            f'received: {STAMP} "" : -05:00',
            f'received: {STAMP} "": -05:00',
            f"received: {STAMP} ''= -05:00",
            f'received: {STAMP} "":: -05:00',
            f'received: {STAMP} [["-05:00"]]',
            f'received: {STAMP} [[["UTC-05:00"]]]',
            f'received: {STAMP} "UTC, -05:00"',
            f"received: {STAMP} (UTC)/-05:00",
            f"received: {STAMP} UTC+00:00/-05:00",
            f"received: {STAMP}/-05:00",
            f'\'channel: member_sms, {{"\\u0072eceived": "{STAMP}"}}\' (UTC-05:00)',
            f"received: {STAMP} Etc/UTC-05:00",
        ):
            with self.subTest(bad_tail_case=bad_tail_case):
                obs = u7_receipt.recognize(bad_tail_case, CHANNELS)
                self.assertTrue(obs["invalid"] or not obs["instants"], obs)

        # Safe controls: non-zone RHS after empty-quote key, non-zone slash-separated items, and non-zone quoted commas.
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} "": member_web', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} / channel: member_sms", CHANNELS),
            {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} / received: {LATER}", CHANNELS),
            {"coverage": "complete", "channels": [], "instants": [STAMP, LATER], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} / via: member_web", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} "channel: member_sms, -05:00"', CHANNELS),
            {"coverage": "partial", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
        )

    def test_round11_json_leading_comma_zones_numeric_offset_glued_quote_and_slash_order(self):
        # Side-Kick R10 [P1] #1: JSON clock values refuse leading annotations/quoted non-clocks
        # and comma-separated contradictory zones.
        for json_bad in (
            f'{{"received": "(UTC-05:00) {STAMP}"}}',
            f'{{"received": "UTC-05:00 {STAMP}"}}',
            f'{{"received": "-05:00 {STAMP}"}}',
            f'{{"received": "+05:00 {STAMP}"}}',
            f'{{"received": "\'-05:00\' {STAMP}"}}',
            f'{{"received": "received: (UTC-05:00) {STAMP}"}}',
            f'{{"received": "(UTC-05:00), {STAMP}"}}',
            f'{{"received": "{STAMP}, -05:00"}}',
            f'{{"received": "{STAMP}, (UTC-05:00)"}}',
            f'{{"received": "{STAMP}, UTC"}}',
            f'{{"received": "{STAMP}, UTC-05:00"}}',
            f'{{"received": "{STAMP}, (UTC-5)"}}',
            f'{{"received": "\'{STAMP}\', -05:00"}}',
        ):
            with self.subTest(json_bad=json_bad):
                obs = u7_receipt.recognize(json_bad, CHANNELS)
                self.assertTrue(obs["invalid"] or not obs["instants"], obs)
                self.assertEqual(obs["coverage"], "partial")

        # Safe positive JSON controls: comma-separated multi-clocks and normal single/quoted clocks.
        self.assertEqual(
            u7_receipt.recognize(f'{{"received": "{STAMP}, {LATER}"}}', CHANNELS),
            {"coverage": "complete", "channels": [], "instants": [STAMP, LATER], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'{{"received": "{STAMP}"}}', CHANNELS),
            {"coverage": "complete", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'{{"received": "\'{STAMP}\' \'{LATER}\'"}}', CHANNELS),
            {"coverage": "complete", "channels": [], "instants": [STAMP, LATER], "invalid": False},
        )

        # Side-Kick R10 [P1] #2 & [P2] #1-#2: wide numeric-offset colon-split, glued-quote zone RHS,
        # nested unclosed quotes, and quoted/chained empty keys before zones (ASCII and Unicode minus).
        for bad_zone_tail in (
            "received: 2026-08-14T02:15:00+00:00 -0500:00",
            "received: 2026-08-14T02:15:00+00:00 \u22120500:00",
            f'received: "{STAMP}" -0500:00',
            f'received: "{STAMP}" \u22120500:00',
            f"received: {STAMP} -05-00:00",
            f'received: {STAMP} UTC: "-05:00"Z',
            f"received: {STAMP} UTC: '-05:00'Z",
            f'received: {STAMP} UTC: "\u221205:00"Z',
            f'received: {STAMP} UTC: ""-05:00',
            f"received: {STAMP} '\"-05:00'",
            f'received: {STAMP} ["\'-05:00"]',
            f'received: {STAMP} "\'\'": -05:00',
            f'received: {STAMP} "\'" : -05:00',
            f'received: {STAMP} """": -05:00',
            f'received: {STAMP} "" : "" : -05:00',
            f'received: {STAMP} "" : "" :: -05:00',
        ):
            with self.subTest(bad_zone_tail=bad_zone_tail):
                obs = u7_receipt.recognize(bad_zone_tail, CHANNELS)
                self.assertTrue(obs["invalid"] or not obs["instants"], obs)
                self.assertEqual(obs["coverage"], "partial")

        # Safe controls for empty-quote chains with non-zone RHS and non-zone glued quote RHS.
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} "" : "" : member_web', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} "\'\'": member_web', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} UTC: "-05:00"foo', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )

        # Side-Kick R10 [P2] #3: Phase 2 `/` lookahead requires `_is_zone_text` on `unknown` tokens,
        # preserving order invariance for non-zone parenthesized tokens after `/`.
        fwd_via = u7_receipt.recognize(f"received: {STAMP} / (via)", CHANNELS)
        rev_via = u7_receipt.recognize(f"(via) / received: {STAMP}", CHANNELS)
        self.assertEqual(fwd_via, {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False})
        self.assertEqual(fwd_via, rev_via)
        # While malformed zone parents after `/` still refuse the clock.
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} / (UTC-5)", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
        )

    def test_round12_glued_assign_preservation_signed_utc_offsets_and_glued_wrappers(self):
        # Side-Kick R11 [P1] #1: glued_left on `key` never pops `assign`, refusing assignment-LHS
        # timestamps consistently across unquoted, quoted, JSON, and `=`/`:`/`:=` operators.
        for assign_lhs_case in (
            f"received: {LATER} =via:member_web",
            f"received: {LATER} :=via:member_web",
            f"received: {LATER} :via:member_web",
            f'received: "{LATER}" =via:member_web',
            f"received: {LATER} =received:{STAMP}",
            f'{{"received": "{LATER} =via:member_web"}}',
            f'{{"received": "{LATER} :=via:member_web"}}',
            f'{{"received": "{LATER} :via:member_web"}}',
        ):
            with self.subTest(assign_lhs_case=assign_lhs_case):
                obs = u7_receipt.recognize(assign_lhs_case, CHANNELS)
                self.assertEqual(obs, {"coverage": "partial", "channels": [], "instants": [], "invalid": False})

        # Side-Kick R11 [P1] #2 & [P2]: signed/mixed UTC/GMT/Z and TZ-abbrev numeric offsets
        # tokenize atomically across ASCII and Unicode minus without colon-splitting into keys.
        for offset_case in (
            "received: 2026-08-14T02:15:00+00:00 +UTC-05:00",
            "received: 2026-08-14T02:15:00+00:00 +UTC\u221205:00",
            f'received: "{STAMP}" +UTC-05:00',
            f'received: "{STAMP}" +UTC\u221205:00',
            "received: 2026-08-14T02:15:00+00:00 -05UTC-05:00",
            "received: 2026-08-14T02:15:00+00:00 \u221205UTC\u221205:00",
            f"received: {STAMP} EST-05:00",
            f"received: {STAMP} EST\u221205:00",
            f"received: {STAMP} / EST-05:00",
        ):
            with self.subTest(offset_case=offset_case):
                obs = u7_receipt.recognize(offset_case, CHANNELS)
                self.assertEqual(obs, {"coverage": "partial", "channels": [], "instants": [], "invalid": False})

        # Side-Kick R11 [P1] #3: glued_left preserves the popped left zone text and `_is_zone_text`
        # splits glued quote/paren/bracket wrappers while keeping non-zone wrappers safe.
        for glued_wrapper_case in (
            f'received: {STAMP} / -05:00""',
            f'received: {STAMP} / -05:00"" =via:member_web',
            f'received: {STAMP} / \u221205:00""',
            f"received: {STAMP} / -05:00''",
            f"received: {STAMP} / -05:00[]",
            f'received: {STAMP} / -05:00("")',
            f'received: {STAMP} / (-05:00)""',
            f'{{"received": "{STAMP}, -05:00()"}}',
            f'{{"received": "{STAMP}, -05:00[]"}}',
            f'{{"received": "{STAMP}, -05:00\'\'"}}',
            f'received: {STAMP} UTC: ""-05:00""',
            f'received: {STAMP} UTC: ""\u221205:00""',
            f'received: {STAMP} UTC: (-05:00)""',
        ):
            with self.subTest(glued_wrapper_case=glued_wrapper_case):
                obs = u7_receipt.recognize(glued_wrapper_case, CHANNELS)
                self.assertEqual(obs, {"coverage": "partial", "channels": [], "instants": [], "invalid": False})

        # Safe controls: non-zone wrappers after `/` preserve order invariance and non-zone keys stay intact.
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} / (via)", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f"(via) / received: {STAMP}", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} / (via)""', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'received: "{STAMP}" +UTC-05:00 = member_web', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize("received: 2026-08-14T02:15:00+00:00 +UTC-05:00 = member_web", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} foo"": -05:00', CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )

    def test_round13_monotonicity_iana_offsets_upper_tz_glued_braces_deep_arrays_and_unicode_posix(self):
        # Side-Kick R12 [P1] #1: bare UTC/Z rollback enforces prefix monotonicity across
        # non-zero offsets, invalid offsets, and contradictory annotations.
        for leaked_case in (
            'received: 2026-08-14T02:15:00-05:00 UTC, {"channel": "member_sms"}',
            'received: 2026-08-14T02:15:00-05:00 Z, {"channel": "member_sms"}',
            'received: 2026-08-14T02:15:00-05:00 UTC {"received": "2026-08-14T04:15:00Z"}',
            '{"received": "2026-08-14T02:15:00-05:00 UTC, 2026-08-14T03:15:00Z"}',
            'received: 2026-08-14T02:15:00Z (UTC-05:00) UTC, {"channel": "member_sms"}',
            'received: 2026-08-14T02:15:00+24:00 UTC, {"channel": "member_sms"}',
            'received: 2026-08-14T02:15:00+02:00 Z, {"channel": "member_sms"}',
        ):
            with self.subTest(monotonicity=leaked_case):
                self.assertEqual(
                    u7_receipt.recognize(leaked_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R12 [P1] #2: IANA timezones with attached signed offsets (ASCII & Unicode signs,
        # multi-segment, quoted, and JSON-followed).
        for iana_offset_case in (
            f"received: {STAMP} America/New_York-05:00",
            f"received: {STAMP} America/New_York+05:00",
            f"received: {STAMP} Europe/Berlin+01:00",
            f"received: {STAMP} Asia/Kolkata+05:30",
            f"received: {STAMP} America/Argentina/Buenos_Aires-03:00",
            f'received: {STAMP} "America/New_York-05:00"',
            f'{{"received": "{STAMP}"}} America/New_York-05:00',
            f"received: {STAMP} America/New_York\u221205:00",
            f"received: {STAMP} America/New_York\uff0b05:00",
            f"received: {STAMP} America/New_York\u201305:00",
            f"received: {STAMP} America/New_York\u201405:00",
            f"received: {STAMP} America/New_York-05:00{{}}",
        ):
            with self.subTest(iana_offset=iana_offset_case):
                self.assertEqual(
                    u7_receipt.recognize(iana_offset_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
        # Safe control: IANA name used as a key with a non-zone RHS stays non-zone.
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} America/New_York: member_web", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )

        # Side-Kick R12 [P1] #3: _UPPER_TZ_ABBREV keys (case-preserved) and signed offsets.
        for upper_tz_case in (
            f"received: {STAMP} CLT:",
            f"received: {STAMP} CLT: -04:00",
            f"received: {STAMP} CLT = -04:00",
            f'received: {STAMP} "CLT": -04:00',
            f"received: {STAMP} CLT-04:00",
            f"received: {STAMP} IRST+03:30",
            f"received: {STAMP} NZT+12:00",
            f"received: {STAMP} CLT\u221204:00",
            f'received: {STAMP} "CLT-04:00"',
            f'{{"received": "{STAMP}"}} CLT-04:00',
        ):
            with self.subTest(upper_tz=upper_tz_case):
                self.assertEqual(
                    u7_receipt.recognize(upper_tz_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
        # Safe controls: lowercase non-zone keys and _UPPER_TZ_ABBREV keys with non-zone RHS.
        for safe_key_case in (
            f"received: {STAMP} clt: -04:00",
            f"received: {STAMP} CLT: member_web",
            f"received: {STAMP} clt:",
        ):
            with self.subTest(safe_key=safe_key_case):
                self.assertEqual(
                    u7_receipt.recognize(safe_key_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
                )

        # Side-Kick R12 [P1] #4: glued `{}` / `{` / `}` wrappers on zone tokens without breaking
        # standalone `{}` or real JSON objects.
        for glued_brace_case in (
            f"received: {STAMP} / -05:00{{}}",
            f"received: {STAMP} / (-05:00){{}}",
            f"received: {STAMP} / UTC-05:00{{}}",
            f"received: {STAMP} / -05:00{{",
            f'{{"received": "{STAMP}, -05:00{{}}"}}',
            f'{{"received": "{STAMP}, -05:00{{"}}',
            f"received: {STAMP} UTC: -05:00{{}}",
            f"received: {STAMP} / {{}}-05:00",
            f"received: {STAMP} / {{-05:00}}",
            f"received: {STAMP} / (-05:00)}}",
            f"received: {STAMP} / }}-05:00",
            f"received: {STAMP} / ]-05:00",
            f"received: {STAMP} / )-05:00",
            f"received: {STAMP} / }}UTC-05:00",
        ):
            with self.subTest(glued_brace=glued_brace_case):
                self.assertEqual(
                    u7_receipt.recognize(glued_brace_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
        # Safe controls for standalone `{}` and real JSON objects.
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} / {{}}", CHANNELS),
            {"coverage": "complete", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} {{"channel": "member_sms"}}', CHANNELS),
            {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} / {{"channel": "member_sms"}}', CHANNELS),
            {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
        )

        # Side-Kick R12 [P2] #1: deep nested JSON zone arrays (depth 9..30) via iterative unwrap.
        for depth in (9, 15, 30):
            arr = "[" * depth + '"-05:00"' + "]" * depth
            with self.subTest(array_depth=depth):
                self.assertEqual(
                    u7_receipt.recognize(f"received: {STAMP} {arr}", CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R12 [P2] #2: Unicode signs (＋, －, –, —), NBSP inside UTC/Z offsets, and POSIX TZ.
        for unicode_posix_case in (
            f"received: {STAMP} \uff0b05:00",
            f"received: {STAMP} \u201305:00",
            f"received: {STAMP} \u201405:00",
            f"received: {STAMP} UTC\uff0b05:00",
            f"received: {STAMP} UTC\u201305:00",
            f"received: {STAMP} UTC\u201405:00",
            f"received: {STAMP} UTC\u00a0-05:00",
            f"received: {STAMP} Z\u00a0-05:00",
            f"received: {STAMP} EST5EDT",
            f"received: {STAMP} PST8PDT",
            f"received: {STAMP} CST6CDT",
            f"received: {STAMP} MST7MDT",
            f"received: {STAMP} UTC0",
            f"received: {STAMP} GMT0",
            f"received: {STAMP} CET-1CEST",
            f"received: {STAMP} IST-5:30",
        ):
            with self.subTest(unicode_posix=unicode_posix_case):
                self.assertEqual(
                    u7_receipt.recognize(unicode_posix_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
        # Safe control: standalone em-dash punctuation between valid fields does not break a clock.
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} \u2014 channel: member_sms", CHANNELS),
            {"coverage": "partial", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
        )

    def test_round14_iana_tail_zspace_posix_unicode_hyphen_deep_wrappers_and_vocab_guard(self):
        # Side-Kick R13 [P1] #1: IANA + signed-offset trailing closers, punctuation, zone suffixes,
        # and malformed minute widths (plain, quoted, 3-segment, and JSON-followed).
        for iana_tail_case in (
            f"received: {STAMP} America/New_York-05:00)",
            f"received: {STAMP} America/New_York-05:00]",
            f"received: {STAMP} America/New_York-05:00}}",
            f"received: {STAMP} America/New_York-05:00.",
            f"received: {STAMP} America/New_York-05:00;",
            f"received: {STAMP} America/New_York-05:00Z",
            f"received: {STAMP} America/New_York-05:00UTC",
            f"received: {STAMP} America/New_York-05:0",
            f"received: {STAMP} America/New_York-05:000",
            f"received: {STAMP} America/New_York+05:00)",
            f"received: {STAMP} America/Argentina/Buenos_Aires-03:00)",
            f'received: {STAMP} "America/New_York-05:00)"',
            f'{{"received": "{STAMP}"}} America/New_York-05:00)',
        ):
            with self.subTest(iana_tail=iana_tail_case):
                self.assertEqual(
                    u7_receipt.recognize(iana_tail_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R13 [P1] #2: leading & inline Unicode horizontal spaces and invisibles (\u200b, \ufeff).
        for zspace_case in (
            f"received: {STAMP} \u00a0UTC-05:00",
            f"received: {STAMP} \u202fUTC-05:00",
            f"received: {STAMP} \u3000UTC-05:00",
            f"received: {STAMP} \u00a0GMT-05:00",
            f"received: {STAMP} \u00a0Z-05:00",
            f"received: {STAMP} \u00a0EST-05:00",
            f"received: {STAMP} \u00a0CLT-04:00",
            f"received: {STAMP} EST\u00a0-05:00",
            f"received: {STAMP} CLT\u00a0-04:00",
            f"received: {STAMP} UTC\u200b-05:00",
            f"received: {STAMP} \ufeff-05:00",
            f"received: {STAMP} \u200b-05:00",
        ):
            with self.subTest(zspace=zspace_case):
                self.assertEqual(
                    u7_receipt.recognize(zspace_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R13 [P1] #3: POSIX TZ + attached signed offsets and lowercase POSIX TZ parity.
        for posix_case in (
            f"received: {STAMP} EST5EDT-05:00",
            f"received: {STAMP} PST8PDT-08:00",
            f"received: {STAMP} UTC0-05:00",
            f"received: {STAMP} UTC0+00:00",
            f"received: {STAMP} GMT0-05:00",
            f"received: {STAMP} GMT0+00:00",
            f'{{"received": "{STAMP}"}} EST5EDT-05:00',
            f'{{"received": "{STAMP}"}} UTC0-05:00',
            f"received: {STAMP} est5edt",
            f"received: {STAMP} pst8pdt",
            f"received: {STAMP} cst6cdt",
            f"received: {STAMP} mst7mdt",
            f"received: {STAMP} est5:00",
        ):
            with self.subTest(posix=posix_case):
                self.assertEqual(
                    u7_receipt.recognize(posix_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R13 [P2] #4: Unicode hyphens \u2010, \u2011, \u2012.
        for uhyphen in ("\u2010", "\u2011", "\u2012"):
            for hyphen_case in (
                f"received: {STAMP} {uhyphen}05:00",
                f"received: {STAMP} UTC{uhyphen}05:00",
                f"received: {STAMP} Z{uhyphen}05:00",
                f"received: {STAMP} America/New_York{uhyphen}05:00",
                f'{{"received": "{STAMP}"}} {uhyphen}05:00',
            ):
                with self.subTest(hyphen=hyphen_case):
                    self.assertEqual(
                        u7_receipt.recognize(hyphen_case, CHANNELS),
                        {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                    )
        # Safe control: standalone Unicode hyphen prose separator does not refuse a valid clock.
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} \u2010 channel: member_sms", CHANNELS),
            {"coverage": "partial", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
        )

        # Side-Kick R13 [P2] #5: depth-9..30 nested `{...}` braces and unclosed wrapper chains.
        for depth in (9, 15, 30):
            for wrap_case in (
                f"received: {STAMP} / " + "{" * depth + "-05:00" + "}" * depth,
                f'received: {STAMP} "' + "{" * depth + "-05:00" + "}" * depth + '"',
                f"received: {STAMP} / " + "{" * depth + "-05:00",
                f"received: {STAMP} / " + "(" * depth + "-05:00",
                f"received: {STAMP} / " + "[" * depth + '"-05:00"',
            ):
                with self.subTest(depth=depth, wrap=wrap_case[:48]):
                    self.assertEqual(
                        u7_receipt.recognize(wrap_case, CHANNELS),
                        {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                    )
        # Safe control: valid JSON object inside quotes or standalone `{}` stays non-zone.
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} \'{{"channel": "member_sms"}}\'', CHANNELS),
            {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
        )

        # Side-Kick R13 [P2] #6: channel vocabulary entry sharing a TZ-like spelling is not treated as a zone tail.
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} EST", ("member_sms", "EST")),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )

    def test_round15_posix_colon_compound_zone_deep_peel_iana_tail_empty_wrap_linear_and_unicode(self):
        # Side-Kick R14 [P1] #1: _POSIX_TZ_COLON trailing closer/punctuation/suffix/width and Z0 POSIX digits.
        for posix_colon_case in (
            f"received: {STAMP} UTC5:00)",
            f"received: {STAMP} UTC05:00]",
            f"received: {STAMP} UTC05:00}}",
            f"received: {STAMP} UTC0:00.",
            f"received: {STAMP} UTC0:00Z",
            f"received: {STAMP} UTC0:0",
            f"received: {STAMP} UTC0:000",
            f"received: {STAMP} UTC00:00:00-05:00",
            f'{{"received": "{STAMP} UTC5:00)"}}',
            f'{{"received": "{STAMP}"}} UTC5:00)',
            f"received: {STAMP} Z0-05:00",
            f"received: {STAMP} Z0+05:00",
            f"received: {STAMP} Z0:00",
            f"received: {STAMP} Z0",
            f'{{"received": "{STAMP} Z0-05:00"}}',
            f"received: {STAMP} EST5:00)",
            f"received: {STAMP} EST5:00Z",
            f"received: {STAMP} EST5:00]",
            f"received: {STAMP} EST5:00}}",
        ):
            with self.subTest(posix_colon=posix_colon_case):
                self.assertEqual(
                    u7_receipt.recognize(posix_colon_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R14 [P1] #2: _COMPOUND_NAME bracketed/dotted zone expressions vs non-zone compound keys.
        for compound_zone_case in (
            f'received: {STAMP} UTC["-05:00"]',
            f'received: {STAMP} Z["-05:00"]',
            f'received: {STAMP} UTC["UTC-05:00"]',
            f'received: {STAMP} UTC["-05:00"]:',
            f'{{"received": "{STAMP}"}} UTC["-05:00"]',
            f'{{"received": "{STAMP} UTC[\'-05:00\']"}}',
            f"received: {STAMP} UTC.UTC",
            f"received: {STAMP} UTC[UTC]",
            f'received: {STAMP} EST["-05:00"]',
            f'received: {STAMP} GMT["-05:00"]',
            f'received: {STAMP} CLT["-04:00"]',
        ):
            with self.subTest(compound_zone=compound_zone_case):
                self.assertEqual(
                    u7_receipt.recognize(compound_zone_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
        for safe_compound in (
            f"received: {STAMP} via.channel: member_sms",
            f"received: {STAMP} UTC.via: member_web",
            f'received: {STAMP} UTC["via"]: member_web',
        ):
            with self.subTest(safe_compound=safe_compound):
                self.assertEqual(
                    u7_receipt.recognize(safe_compound, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
                )

        # Side-Kick R14 [P1] #3: _peel_outer_wrappers survives interior mismatched closers & unclosed openers at depth 66.
        for deep_mismatch_case in (
            f"received: {STAMP} / " + "{" * 66 + ")-05:00" + "}" * 66,
            f"received: {STAMP} / " + "(" * 66 + "}-05:00" + ")" * 66,
            f"received: {STAMP} / " + "[" * 66 + ")-05:00" + "]" * 66,
            f"received: {STAMP} / " + "{" * 66 + "(-05:00" + "}" * 66,
            f'received: {STAMP} "' + "{" * 66 + ")-05:00" + "}" * 66 + '"',
            f'{{"received": "{STAMP}, ' + "{" * 66 + ")-05:00" + "}" * 66 + '"}}',
        ):
            with self.subTest(deep_mismatch=deep_mismatch_case[:48]):
                self.assertEqual(
                    u7_receipt.recognize(deep_mismatch_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R14 [P1] #4: remaining IANA-offset tails, opaque_key (`::`, `:=`), 3+ digit stems, and leading _ZSPACE.
        for iana_r14_case in (
            f"received: {STAMP} America/New_York-05:00EST",
            f"received: {STAMP} America/New_York-05:00(EST)",
            f"received: {STAMP} America/New_York-05::00",
            f"received: {STAMP} America/New_York-05:=00",
            f"received: {STAMP} America/New_York-050:00",
            f"received: {STAMP} \u00a0America/New_York",
            f"received: {STAMP} \u00a0America/New_York-05:00",
            f"received: {STAMP} \u200bAmerica/New_York",
            f"received: {STAMP} America/New_York-05:00\u200b",
            f"received: {STAMP} America/New_York-05:\u00a000",
            f"received: {STAMP} America/New_York / via: member_web",
        ):
            with self.subTest(iana_r14=iana_r14_case):
                self.assertEqual(
                    u7_receipt.recognize(iana_r14_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} America/New_York / channel: member_sms", CHANNELS),
            {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": False},
        )

        # Side-Kick R14 [P2] #1: empty wrappers before zone tail and glued `-05:00(via)` after `/` / JSON `,` / `UTC:`.
        for p2_1_case in (
            f"received: {STAMP} / () -05:00",
            f"received: {STAMP} / [] -05:00",
            f"received: {STAMP} / {{}} -05:00",
            f'{{"received": "{STAMP}, () -05:00"}}',
            f'{{"received": "{STAMP}, [] -05:00"}}',
            f'{{"received": "{STAMP}, {{}} -05:00"}}',
            f"received: {STAMP} / -05:00(via)",
            f"received: {STAMP} UTC: -05:00(via)",
            f'{{"received": "{STAMP}, -05:00(via)"}}',
        ):
            with self.subTest(p2_1=p2_1_case):
                self.assertEqual(
                    u7_receipt.recognize(p2_1_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
        # Safe controls for standalone `{}` and `(via)` after `/`.
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} / {{}}", CHANNELS),
            {"coverage": "complete", "channels": [], "instants": [STAMP], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f"received: {STAMP} / (via)", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False},
        )

        # Side-Kick R14 [P2] #2: _split_glued_segments is linear O(n) on 20k unclosed openers.
        segs = u7_receipt._split_glued_segments("{" * 20000 + "-05:00")
        self.assertEqual(segs, [("unclosed", "-05:00")])

        # Side-Kick R14 [P2] #3: Unicode signs/separators/invisibles, POSIX angle-bracket TZ, and TZ=...
        for p2_3_case in (
            f"received: {STAMP} \u201505:00",
            f"received: {STAMP} \ufe6305:00",
            f"received: {STAMP} \ufe6205:00",
            f"received: {STAMP} UTC\u00ad-05:00",
            f"received: {STAMP} \u00ad-05:00",
            f"received: {STAMP} \u2028-05:00",
            f"received: {STAMP} \u2029-05:00",
            f"received: {STAMP} \u180e-05:00",
            f"received: {STAMP} \u200c-05:00",
            f"received: {STAMP} \u200d-05:00",
            f"received: {STAMP} \u200e-05:00",
            f"received: {STAMP} \u200f-05:00",
            f"received: {STAMP} \u202a-05:00",
            f"received: {STAMP} \u2066-05:00",
            f"received: {STAMP} <-03>3",
            f"received: {STAMP} <+04>-4",
            f"received: {STAMP} TZ=EST5EDT",
            f'received: {STAMP} TZ="EST5EDT,M3.2.0/2,M11.1.0/2"',
        ):
            with self.subTest(p2_3=p2_3_case):
                self.assertEqual(
                    u7_receipt.recognize(p2_3_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )
        # Safe controls: non-zone `TZ=member_web`, standalone `\u2015` prose separator, and `<redacted>`.
        for safe_p2_3 in (
            f"received: {STAMP} TZ=member_web",
            f"received: {STAMP} \u2015 channel: member_sms",
            f"received: {STAMP} <redacted>",
        ):
            with self.subTest(safe_p2_3=safe_p2_3):
                obs = u7_receipt.recognize(safe_p2_3, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

    def test_round16_glued_zone_symmetry_zspace_empty_assign_space_tz_arrays_and_angle_zones(self):
        # Side-Kick R15 [P1] #1: _is_zone_glued forward & reverse glued zone symmetry (plain, quote, wrap, opaque_key),
        # while preserving L1478 (`UTC: "-05:00"foo` quote + non-zone plain safe control).
        for glued_case in (
            f"received: {STAMP} / (-05:00)via",
            f'received: {STAMP} / -05:00"via"',
            f"received: {STAMP} / [-05:00]via",
            f"received: {STAMP} / {{-05:00}}via",
            f'received: {STAMP} / (-05:00)"via"',
            f'received: {STAMP} / UTC"via"',
            f'received: {STAMP} / EST"via"',
            f'{{"received": "{STAMP}, (-05:00)via"}}',
            f'{{"received": "{STAMP}"}} / (-05:00)via',
            f"received: {STAMP} (-05:00)via:",
            f"received: {STAMP} (-05:00)via: -04:00",
            f"received: {STAMP} / (via)-05:00",
            f'received: {STAMP} / "via"-05:00',
            f"received: {STAMP} / [via]-05:00",
            f"received: {STAMP} / {{via}}-05:00",
        ):
            with self.subTest(glued=glued_case):
                self.assertEqual(
                    u7_receipt.recognize(glued_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R15 [P1] #2: consistent _ZSPACE_CHARS stripping across empty wrappers, peeling, IANA, and TZ=.
        for zspace_r16_case in (
            f"received: {STAMP} / (\u00a0) -05:00",
            f'{{"received": "{STAMP}, (\u00a0) -05:00"}}',
            f"received: {STAMP} / (\u200b) -05:00",
            f"received: {STAMP} / [\u200b] -05:00",
            f"received: {STAMP} / {{\u200b}} -05:00",
            f'received: {STAMP} "\u200b" -05:00',
            f'received: {STAMP} "\u200b(-05:00)"',
            f'received: {STAMP} "(-05:00)\u200b"',
            f'received: {STAMP} ["\u200b(-05:00)"]',
            f"received: {STAMP} / \u200b(-05:00)",
            f'received: {STAMP} / \u200b"-05:00"',
            f"received: {STAMP} / (\u200b(-05:00)\u200b)",
            f"received: {STAMP} America\u00a0/New_York",
            f"received: {STAMP} America\u200b/New_York",
            f"received: {STAMP} \u00a0TZ=-05:00",
            f"received: {STAMP} \u200bTZ=-05:00",
            f"received: {STAMP} TZ\u00a0=-05:00",
            f"received: {STAMP} TZ\u200b=-05:00",
        ):
            with self.subTest(zspace_r16=zspace_r16_case):
                self.assertEqual(
                    u7_receipt.recognize(zspace_r16_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R15 [P1] #3: bare assign and empty {}/[]/() + assign before a zone tail.
        for empty_assign_case in (
            f"received: {STAMP} / : -05:00",
            f"received: {STAMP} / = -05:00",
            f'{{"received": "{STAMP}, : -05:00"}}',
            f'{{"received": "{STAMP}, = -05:00"}}',
            f"received: {STAMP} {{}} : -05:00",
            f"received: {STAMP} [] : -05:00",
            f"received: {STAMP} {{}} = -05:00",
            f"received: {STAMP} [] = -05:00",
            f"received: {STAMP} / {{}} : -05:00",
            f"received: {STAMP} / [] : -05:00",
            f"received: {STAMP} / () : -05:00",
        ):
            with self.subTest(empty_assign=empty_assign_case):
                self.assertEqual(
                    u7_receipt.recognize(empty_assign_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R15 [P1] #4: space-separated TZ/timezone meta-keys and zone arrays containing empty wrappers.
        for space_tz_array_case in (
            f"received: {STAMP} TZ -05:00",
            f"received: {STAMP} tz America/New_York",
            f"received: {STAMP} timezone -05:00",
            f"received: {STAMP} timezone America/New_York",
            f'received: {STAMP} "TZ" -05:00',
            f'received: {STAMP} ["", "-05:00"]',
            f'received: {STAMP} ["-05:00", ""]',
            f'received: {STAMP} [[], "-05:00"]',
            f'received: {STAMP} / ["", "-05:00"]',
        ):
            with self.subTest(space_tz_array=space_tz_array_case):
                self.assertEqual(
                    u7_receipt.recognize(space_tz_array_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R15 [P2] polish: angle-bracketed named zones and colon-without-sign offset tails.
        for p2_polish_case in (
            f"received: {STAMP} <UTC>",
            f"received: {STAMP} <EST>",
            f"received: {STAMP} <GMT-5>",
            f"received: {STAMP} <EST5EDT>",
            f"received: {STAMP} <America/New_York>",
            f"received: {STAMP} <America/New_York> / (via)",
            f"received: {STAMP} <UTC-05:00>",
            f"received: {STAMP} UTC:05:00",
            f"received: {STAMP} EST:05:00",
            f"received: {STAMP} America/New_York:05:00",
        ):
            with self.subTest(p2_polish=p2_polish_case):
                self.assertEqual(
                    u7_receipt.recognize(p2_polish_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Safe controls preserved: (via), TZ member_web, <redacted>, STAMP / {}, and empty arrays.
        for safe_r16 in (
            f"received: {STAMP} / (via)",
            f"received: {STAMP} TZ member_web",
            f"received: {STAMP} <redacted>",
            f"received: {STAMP} / {{}}",
            f'received: {STAMP} [""]',
            f"received: {STAMP} [[]]",
            f"received: {STAMP} / : member_web",
            f"received: {STAMP} {{}} : member_web",
            f"received: {STAMP} via: 05:00",
            f'received: {STAMP} UTC: "via"foo',
        ):
            with self.subTest(safe_r16=safe_r16):
                obs = u7_receipt.recognize(safe_r16, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

    def test_round16b_interleaved_wrappers_compound_offsets_posix_widening_and_json_zone_objects(self):
        # Side-Kick R15 Addendum [P1] #5: interleaved `.`/`]`/`}` inside wrappers (balanced & unclosed)
        # collapse in O(n) without exceeding `_depth > 64`.
        for interleaved_case in (
            f"received: {STAMP} / " + "(." * 66 + "-05" + ")" * 66,
            "at 20260814T02Z / " + "(]" * 66 + "-05" + ")" * 66,
            f"received: {STAMP} / " + "(}" * 66 + "-05" + ")" * 66,
            f"received: {STAMP} / " + ".(" * 66 + "-05" + ")" * 66,
            f"received: {STAMP} / " + "(." * 65 + "-05:00",
            f"received: {STAMP} / " + "(]" * 65 + "-05:00",
            f"received: {STAMP} / " + "(()" * 65 + "-05:00",
            f'{{"received": "{STAMP}, ' + "(." * 65 + '-05:00"}',
            f'received: {STAMP} "' + "(." * 65 + '-05:00"',
            f'received: {STAMP} / "' + "(." * 65 + '-05:00"',
        ):
            self.assertLessEqual(len(interleaved_case), 256)
            with self.subTest(interleaved=interleaved_case):
                self.assertEqual(
                    u7_receipt.recognize(interleaved_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R15 Addendum [P1] #6: compound zone names with `-<offset>` or `.<digits>` segments
        # and `:digits` offset tails, including JSON & quoted twins.
        for compound_offset_case in (
            f"received: {STAMP} UTC.UTC-05:00",
            f"received: {STAMP} UTC.UTC-05",
            f"received: {STAMP} UTC.Z-05:00",
            f'received: {STAMP} UTC["-05:00"]-05:00',
            f'received: {STAMP} UTC["UTC"]-05:00',
            f"received: {STAMP} UTC.05:00",
            f"received: {STAMP} Z.05:00",
            f'{{"received": "{STAMP} UTC.UTC-05:00"}}',
            f'{{"received": "{STAMP} UTC.UTC-05"}}',
            f'{{"received": "{STAMP} UTC.Z-05:00"}}',
            f'{{"received": "{STAMP} UTC.05:00"}}',
            f'{{"received": "{STAMP} Z.05:00"}}',
            f'received: {STAMP} "UTC.UTC-05:00"',
            f'received: {STAMP} "UTC.05:00"',
        ):
            with self.subTest(compound_offset=compound_offset_case):
                self.assertEqual(
                    u7_receipt.recognize(compound_offset_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R15 Addendum [P1] #7: 3+ digit POSIX hours, 1-letter DST suffixes, DST offset digits,
        # and spaced colons after explicit zone keys.
        for posix_wide_case in (
            f"received: {STAMP} UTC005:00",
            f"received: {STAMP} Z005:00",
            f"received: {STAMP} UTC005-05:00",
            f"received: {STAMP} UTC5Z-05:00",
            f"received: {STAMP} UTC5UTC4-05:00",
            f"received: {STAMP} UTC5: 00",
            f"received: {STAMP} UTC: 05:00",
            f"received: {STAMP} UTC: 005:00",
            f"received: {STAMP} TZ: 005:00",
            f"received: {STAMP} Z: 05:00",
            f"received: {STAMP} EST5EDT4-05:00",
            f"received: {STAMP} EST5EDT:00",
            f"received: {STAMP} EST5EDT: 00",
            f"received: {STAMP} UTC005: 00",
            f'{{"received": "{STAMP} UTC005:00"}}',
            f'{{"received": "{STAMP} UTC5: 00"}}',
            f'{{"received": "{STAMP} UTC: 05:00"}}',
            f'received: {STAMP} "UTC5: 00"',
            f'received: {STAMP} "UTC: 05:00"',
        ):
            with self.subTest(posix_wide=posix_wide_case):
                self.assertEqual(
                    u7_receipt.recognize(posix_wide_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Side-Kick R15 Addendum [P1] #8: spaced stray closer/dot before offset, nested empty JSON
        # containers before offset, and pure-zone JSON objects.
        for p1_8_case in (
            f"received: {STAMP} . -05:00",
            f"received: {STAMP} ) -05:00",
            f"received: {STAMP} ] -05:00",
            f"received: {STAMP} }} -05:00",
            f"received: {STAMP} / . -05:00",
            f'{{"received": "{STAMP}, . -05:00"}}',
            f"received: {STAMP} [[]] -05:00",
            f'received: {STAMP} [""] -05:00',
            f"received: {STAMP} [{{}}] -05:00",
            f"received: {STAMP} / [[]] -05:00",
            f'received: {STAMP} {{"UTC": "-05:00"}}',
            f'received: {STAMP} {{"Z": "-05:00"}}',
            f'received: {STAMP} {{"": "-05:00"}}',
            f'received: {STAMP} {{"tz": "EST"}}',
            f'received: {STAMP} / {{"UTC": "-05:00"}}',
            f'received: {STAMP} [{{"UTC": "-05:00"}}]',
            f'received: {STAMP} \'{{"UTC": "-05:00"}}\'',
        ):
            with self.subTest(p1_8=p1_8_case):
                self.assertEqual(
                    u7_receipt.recognize(p1_8_case, CHANNELS),
                    {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
                )

        # Safe controls for Addendum [P1] #5-#8 + L1478 preservation.
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} {{"channel": "member_sms"}}', CHANNELS),
            {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
        )
        for safe_r16b in (
            f'received: {STAMP} UTC: "-05:00"foo',
            f"received: {STAMP} / " + "(." * 66 + "via" + ")" * 66,
            f"received: {STAMP} / " + "(." * 65 + "via",
            f"received: {STAMP} UTC.via: member_web",
            f"received: {STAMP} via-1: member_web",
            f"received: {STAMP} UTC.05: member_web",
            f"received: {STAMP} EST5EDT: member_web",
            f"received: {STAMP} / [[]]",
            f"received: {STAMP} / [{{}}]",
            f'received: {STAMP} {{"UTC": "member_web"}}',
            f'received: {STAMP} {{"via": "member_web"}}',
            f"received: {STAMP} .",
        ):
            with self.subTest(safe_r16b=safe_r16b):
                obs = u7_receipt.recognize(safe_r16b, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

    def test_round17_linear_depth_empty_wrappers_meta_unsigned_angle_zspace_and_empty_zone_keys(self):
        def recognize_uncapped(text):
            receipt = u7_receipt._Receipt(CHANNELS)
            receipt.text(text)
            return receipt.result("partial" if receipt.partial else "complete")

        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}

        # Side-Kick R16b [P1] #1: O(n) interleaved `,/:=` wrapper peeling/collapse, escaped-quote chains,
        # and iterative worklist JSON zone object/array validation (no depth-64/32/21 evasion).
        for p1_1_case in (
            f"received: {STAMP} / " + "(," * 65 + "-05:00",
            f"received: {STAMP} / " + "(/" * 65 + "-05:00",
            f"received: {STAMP} / " + "(:" * 65 + "-05:00",
            f"received: {STAMP} / " + "(=" * 65 + "-05:00",
            f"received: {STAMP} / " + "(=" * 66 + "-05" + ")" * 66,
            f"received: {STAMP} / " + "(," * 66 + "-05" + ")" * 66,
            f"received: {STAMP} / " + "(/" * 66 + "-05" + ")" * 66,
            f"received: {STAMP} / " + "(:" * 66 + "-05" + ")" * 66,
            f'received: {STAMP} "' + '\\"' * 65 + '-05:00"',
            f"received: {STAMP} '" + "\\'" * 65 + "-05:00'",
            f'received: {STAMP} / "' + '\\"' * 105 + '-05"',
            f"received: {STAMP} " + '{"":' * 33 + '"-05"' + "}" * 33,
            f"received: {STAMP} " + '{"":[' * 22 + '"-05"' + "]}" * 22,
            f"received: {STAMP} " + "<" * 70 + "-05" + ">" * 70,
        ):
            self.assertLessEqual(len(p1_1_case), 256)
            with self.subTest(p1_1=p1_1_case[:64]):
                self.assertEqual(u7_receipt.recognize(p1_1_case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(p1_1_case), refused)

        # Uncapped linear O(n) scaling on 5000 interleaved/escaped chains and deep JSON nesting.
        for uncapped_case in (
            f"received: {STAMP} / " + "(," * 5000 + "-05:00",
            f"received: {STAMP} / " + "(=" * 5000 + "-05" + ")" * 5000,
            f'received: {STAMP} / "' + '\\"' * 5000 + '-05:00"',
            f"received: {STAMP} " + '{"":' * 200 + '"-05"' + "}" * 200,
            f"received: {STAMP} " + '{"":[' * 100 + '"-05"' + "]}" * 100,
        ):
            with self.subTest(uncapped_len=len(uncapped_case)):
                self.assertEqual(recognize_uncapped(uncapped_case), refused)

        # Side-Kick R16b [P1] #2: quoted empty wrappers and empty-entry JSON objects before zones.
        for p1_2_case in (
            f'received: {STAMP} "()" -05:00',
            f'received: {STAMP} "." -05:00',
            f'received: {STAMP} ")" -05:00',
            f'received: {STAMP} "[[]]" -05:00',
            f'received: {STAMP} "()": -05:00',
            f'received: {STAMP} {{"": ""}} -05:00',
            f'received: {STAMP} {{"": []}} -05:00',
            f'received: {STAMP} {{"": {{}}}} -05:00',
            f'received: {STAMP} [{{"": ""}}, "-05:00"]',
        ):
            with self.subTest(p1_2=p1_2_case):
                self.assertEqual(u7_receipt.recognize(p1_2_case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(p1_2_case), refused)

        # Side-Kick R16b [P1] #3: `_is_zone_value_at` standalone empty wrappers / `/` and
        # space-separated `_ZONE_META_KEYS` / quoted / wrapped / array unsigned clock & digit-tail RHS.
        for p1_3_case in (
            f"received: {STAMP} TZ: () -05:00",
            f"received: {STAMP} TZ: . -05:00",
            f"received: {STAMP} TZ: / -05:00",
            f"received: {STAMP} TZ () -05:00",
            f"received: {STAMP} UTC: () -05:00",
            f"received: {STAMP} UTC: [[]] -05:00",
            f"received: {STAMP} America/New_York = () -05:00",
            f"received: {STAMP} TZ 05:00",
            f"received: {STAMP} timezone 05:00",
            f'received: {STAMP} UTC: "05:00"',
            f'received: {STAMP} TZ: "05:00"',
            f"received: {STAMP} UTC: (05:00)",
            f'received: {STAMP} UTC5: "00"',
            f'received: {STAMP} {{"UTC": ["05:00"]}}',
            f'received: {STAMP} {{"UTC5": ["00"]}}',
            f'received: {STAMP} {{"tz": ["05:00"]}}',
        ):
            with self.subTest(p1_3=p1_3_case):
                self.assertEqual(u7_receipt.recognize(p1_3_case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(p1_3_case), refused)

        # Side-Kick R16b [P1] #4: angle-wrapped IANA/spaced/nested zones, dotted IANA, numeric-subscript
        # compound zones, and all remaining Python `str.isspace()` + BiDi ALM (`\u061c`) chars.
        for p1_4_case in (
            f"received: {STAMP} <America/New_York>-05:00",
            f"received: {STAMP} <UTC -05:00>",
            f"received: {STAMP} <<-05:00>>",
            f"received: {STAMP} America/New_York.05:00",
            f"received: {STAMP} UTC[0]-05:00",
            f'received: {STAMP} UTC["0"]-05:00',
            f"received: {STAMP} \x85-05:00",
            f"received: {STAMP} \u061c-05:00",
            f"received: {STAMP} \x1c-05:00",
            f"received: {STAMP} \x1d-05:00",
            f"received: {STAMP} \x1e-05:00",
            f"received: {STAMP} \x1f-05:00",
            f"received: {STAMP} America\x85/New_York",
            f"received: {STAMP} America\u061c/New_York",
            f"received: {STAMP} America\x1f/New_York",
        ):
            with self.subTest(p1_4=p1_4_case):
                self.assertEqual(u7_receipt.recognize(p1_4_case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(p1_4_case), refused)

        # Side-Kick R16b [P2] #2: empty-value zone keys refused symmetrically with dangling `UTC:`.
        for p2_2_case in (
            f'received: {STAMP} UTC: ""',
            f'received: {STAMP} {{"UTC": ""}}',
            f'received: {STAMP} {{"UTC": []}}',
            f'received: {STAMP} {{"UTC": {{}}}}',
            f'received: {STAMP} UTC: []',
            f'received: {STAMP} UTC: {{}}',
            f'received: {STAMP} UTC: ()',
            f'received: {STAMP} America/New_York: ""',
        ):
            with self.subTest(p2_2=p2_2_case):
                self.assertEqual(u7_receipt.recognize(p2_2_case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(p2_2_case), refused)

        # Safe controls preserved verbatim (both cap=True and cap=False).
        self.assertEqual(
            u7_receipt.recognize(f'received: {STAMP} {{"channel": "member_sms"}}', CHANNELS),
            {"coverage": "complete", "channels": ["member_sms"], "instants": [STAMP], "invalid": False},
        )
        for safe_r17 in (
            f'received: {STAMP} UTC: "-05:00"foo',
            f'received: {STAMP} {{"UTC": "member_web"}}',
            f'received: {STAMP} "()"',
            f'received: {STAMP} {{"": ""}}',
            f"received: {STAMP} [[]]",
            f"received: {STAMP} via: 05:00",
            f"received: {STAMP} TZ: () member_web",
            f"received: {STAMP} America/New_York.05: member_web",
            f"received: {STAMP} UTC[0]: member_web",
            f"received: {STAMP} <redacted>",
            f"received: {STAMP} <redacted -05:00>",
            f"received: {STAMP} / " + "(=" * 66 + "via" + ")" * 66,
            f'received: {STAMP} / "' + '\\"' * 105 + 'via"',
            f"received: {STAMP} " + '{"":' * 33 + '"via"' + "}" * 33,
        ):
            with self.subTest(safe_r17=safe_r17[:64]):
                obs = u7_receipt.recognize(safe_r17, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(safe_r17), obs)

    def test_round18_linear_meta_text_flat_glued_wrappers_angle_compound_bmp_and_uncapped_perf(self):
        def recognize_uncapped(text):
            receipt = u7_receipt._Receipt(CHANNELS)
            receipt.text(text)
            return receipt.result("partial" if receipt.partial else "complete")

        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}

        # Side-Kick R17 [P1] #1: single-pass `_is_zone_text` eliminates exponential O(2^d) hang.
        for p1_1_case in (
            f"received: {STAMP} " + "TZ (" * 17 + "-05",
            f"received: {STAMP} " + "TZ (" * 55 + "-05",
            f"received: {STAMP} " + "TZ: [" * 16 + "-05" + "]" * 16,
            f"received: {STAMP} " + "TZ: (" * 16 + "-05" + ")" * 16,
            f"received: {STAMP} " + "TZ: {" * 16 + "-05" + "}" * 16,
            f"received: {STAMP} " + "TZ: [" * 50 + "-05" + "]" * 50,
            f"received: {STAMP} " + "TZ: (" * 50 + "-05" + ")" * 50,
            f"received: {STAMP} " + "TZ: {" * 50 + "-05" + "}" * 50,
            f"received: {STAMP} " + "UTC: [" * 50 + "-05" + "]" * 50,
            f"received: {STAMP} " + '"TZ": [' * 50 + "-05" + "]" * 50,
        ):
            with self.subTest(p1_1=p1_1_case[:64]):
                t0 = time.perf_counter()
                obs_u = recognize_uncapped(p1_1_case)
                dt_ms = (time.perf_counter() - t0) * 1000
                self.assertEqual(obs_u, refused)
                self.assertLess(dt_ms, 50.0, f"slow P1#1 case ({dt_ms:.2f} ms)")
                if len(p1_1_case) <= 256:
                    self.assertEqual(u7_receipt.recognize(p1_1_case, CHANNELS), refused)

        # Side-Kick R17 [P1] #2: flat O(n) glued-segment scan & escaped openers (\(, \[, \{).
        for p1_2_case in (
            f'received: {STAMP} / "' + "\\(" * 65 + '-05"',
            f'received: {STAMP} / "' + "\\(" * 100 + '-05"',
            f'received: {STAMP} / "' + "\\[" * 65 + '-05"',
            f'received: {STAMP} / "' + "\\[" * 100 + '-05"',
            f'received: {STAMP} / "' + "\\{" * 65 + '-05"',
            f'received: {STAMP} / "' + "\\{" * 100 + '-05"',
            f"received: {STAMP} / " + "(a" * 64 + "(-05",
            f"received: {STAMP} / " + "(>" * 64 + "(-05",
            f"received: {STAMP} / " + "(<" * 64 + "(-05",
            f"received: {STAMP} / " + '({"":' * 35 + '"-05"}' + ")" * 35,
        ):
            self.assertLessEqual(len(p1_2_case), 256)
            with self.subTest(p1_2=p1_2_case[:64]):
                t0 = time.perf_counter()
                obs = u7_receipt.recognize(p1_2_case, CHANNELS)
                dt_ms = (time.perf_counter() - t0) * 1000
                self.assertEqual(obs, refused)
                self.assertEqual(recognize_uncapped(p1_2_case), refused)
                self.assertLess(dt_ms, 50.0, f"slow P1#2 case ({dt_ms:.2f} ms)")

        # Side-Kick R17 [P1] #3: empty wrappers (,/:=<> / escaped JSON / null), chained/quoted/opaque meta-keys,
        # 4-digit unsigned offsets, glued America/New_York5:00, and JSON zone objects.
        for p1_3_case in (
            f'received: {STAMP} "," -05:00',
            f'received: {STAMP} "/" -05:00',
            f'received: {STAMP} ":" -05:00',
            f'received: {STAMP} "=" -05:00',
            f'received: {STAMP} "(,)" -05:00',
            f'received: {STAMP} "<>" -05:00',
            f"received: {STAMP} <> -05:00",
            f"received: {STAMP} / (,) -05:00",
            f"received: {STAMP} TZ: (,) -05:00",
            f"received: {STAMP} UTC: (,) -05:00",
            f'received: {STAMP} {{",": ""}} -05:00',
            f'received: {STAMP} [",", "-05:00"]',
            f'received: {STAMP} {{"": null}} -05:00',
            f'received: {STAMP} [null, "-05:00"]',
            f'received: {STAMP} "{{\\"\\": \\"\\"}}" -05:00',
            f"received: {STAMP} TZ: TZ: -05:00",
            f"received: {STAMP} TZ: TZ -05:00",
            f"received: {STAMP} TZ TZ -05:00",
            f"received: {STAMP} UTC: TZ -05:00",
            f'received: {STAMP} "": TZ: -05:00',
            f"received: {STAMP} America/New_York: TZ -05:00",
            f"received: {STAMP} TZ: TZ: 05:00",
            f'received: {STAMP} "TZ":: -05:00',
            f"""received: {STAMP} '"TZ"': -05:00""",
            f"received: {STAMP} UTC: 0500",
            f"received: {STAMP} TZ: 0500",
            f"received: {STAMP} America/New_York5:00",
            f'received: {STAMP} {{"UTC": "-05:00", "tz": ""}}',
            f'received: {STAMP} {{"UTC": "-05:00", "tz": []}}',
            f'received: {STAMP} {{"UTC": "-05:00", "tz": {{}}}}',
            f'received: {STAMP} {{"tz": "-05:00", "tz": ""}}',
            f'received: {STAMP} {{"(tz)": "-05:00"}}',
            f'received: {STAMP} {{"\\"tz\\"": "-05:00"}}',
            f'received: {STAMP} {{"UTC": null}}',
            f'received: {STAMP} {{"UTC": -5}}',
            f'received: {STAMP} {{"tz": -5}}',
            f'received: {STAMP} {{"tz": -5.5}}',
            f"received: {STAMP} [-5]",
        ):
            with self.subTest(p1_3=p1_3_case):
                self.assertEqual(u7_receipt.recognize(p1_3_case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(p1_3_case), refused)

        # Side-Kick R17 [P1] #4: angle-bracket zone tails & compound tz/timezone forms.
        for p1_4_case in (
            f"received: {STAMP} <UTC: -05:00>",
            f"received: {STAMP} <TZ: -05:00>",
            f"received: {STAMP} <TZ=EST>",
            f"received: {STAMP} <UTC=-05:00>",
            f"received: {STAMP} <UTC, -05:00>",
            f"received: {STAMP} <America/New_York: 05:00>",
            f"received: {STAMP} <America/New_York = -05:00>",
            f'received: {STAMP} < ["-05:00"] >',
            f'received: {STAMP} < {{"UTC": "-05:00"}} >',
            f'received: {STAMP} / <"-05:00">',
            f'received: {STAMP} TZ: <"-05:00">',
            f'received: {STAMP} UTC: <"-05:00">',
            f'received: {STAMP} / "-05:00">',
            f"received: {STAMP} <:-05:00>",
            f"received: {STAMP} <,-05:00>",
            f"received: {STAMP} <-05:00",
            f"received: {STAMP} <UTC-05:00",
            f"received: {STAMP} <America/New_York",
            f'{{"channel": "member_sms", "received": "{STAMP}"}} <UTC: -05:00>',
            f'received: {STAMP} tz["-05:00"]',
            f'received: {STAMP} tz["0500"]',
            f"received: {STAMP} tz.UTC",
            f"received: {STAMP} tz.UTC-05:00",
            f"received: {STAMP} tz-05:00",
            f"received: {STAMP} timezone-05:00",
            f"received: {STAMP} tz.05:00",
            f"received: {STAMP} tz[0]-05:00",
            f"received: {STAMP} UTC[tz]-05:00",
        ):
            with self.subTest(p1_4=p1_4_case):
                self.assertEqual(u7_receipt.recognize(p1_4_case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(p1_4_case), refused)

        # Side-Kick R17 [P1] #5: programmatic BMP Cc/Cf/Zs/Zl/Zp + default-ignorable fillers,
        # quoted IANA components, and UT± + SystemV.
        for p1_5_case in (
            f"received: {STAMP} \x00-05:00",
            f"received: {STAMP} \x1b-05:00",
            f"received: {STAMP} \x7f-05:00",
            f"received: {STAMP} \x80-05:00",
            f"received: {STAMP} \x9f-05:00",
            f"received: {STAMP} \u2061-05:00",
            f"received: {STAMP} \u2062-05:00",
            f"received: {STAMP} \u2063-05:00",
            f"received: {STAMP} \u2064-05:00",
            f"received: {STAMP} \u034f-05:00",
            f"received: {STAMP} America\u2061/New_York",
            f'received: {STAMP} "America"/New_York',
            f'received: {STAMP} America/"New_York"',
            f'received: {STAMP} "America"/"New_York"',
            f"received: {STAMP} UT-05:00",
            f"received: {STAMP} UT+05:00",
            f"received: {STAMP} SystemV/EST5EDT",
        ):
            with self.subTest(p1_5=p1_5_case):
                self.assertEqual(u7_receipt.recognize(p1_5_case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(p1_5_case), refused)

        # Exhaustive BMP Cc/Cf/Zs/Zl/Zp + default-ignorable filler coverage before `-05:00`.
        for cp in range(0x10000):
            ch = chr(cp)
            if ch in " \t\n\r\f\v":
                continue
            if unicodedata.category(ch) in ("Cc", "Cf", "Zs", "Zl", "Zp") or ch in "\u034f\u115f\u1160\u3164\uffa0":
                self.assertEqual(u7_receipt.recognize(f"received: {STAMP} {ch}-05:00", CHANNELS), refused)

        # Side-Kick R17 [P2] #3: remaining BMP Pd dashes, superscript minus, ±, and fullwidth ASCII homoglyphs.
        for p2_3_case in (
            f"received: {STAMP} \ufe5805:00",
            f"received: {STAMP} \u207b05:00",
            f"received: {STAMP} \u00b105:00",
            f"received: {STAMP} \uff08-05:00\uff09",
            f"received: {STAMP} \uff35\uff34\uff23-05:00",
        ):
            with self.subTest(p2_3=p2_3_case):
                self.assertEqual(u7_receipt.recognize(p2_3_case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(p2_3_case), refused)

        # Side-Kick R17 [P2] #1: uncapped linear O(n) scaling in `_clock` and `_peel_outer_wrappers`.
        t0 = time.perf_counter()
        clock_res = u7_receipt._clock(f"{STAMP} " + "(UTC+00:00) " * 1000)
        clock_ms = (time.perf_counter() - t0) * 1000
        self.assertEqual(clock_res, ({STAMP}, False))
        self.assertLess(clock_ms, 200.0, f"slow _clock ({clock_ms:.2f} ms)")

        t0 = time.perf_counter()
        peeled_res = u7_receipt._peel_outer_wrappers('{"":' * 1500 + "-05" + "}" * 1500)
        peel_ms = (time.perf_counter() - t0) * 1000
        self.assertEqual(peeled_res, "-05")
        self.assertLess(peel_ms, 200.0, f"slow _peel_outer_wrappers ({peel_ms:.2f} ms)")

        # Safe controls preserved verbatim (both cap=True and cap=False).
        for safe_r18 in (
            f"received: {STAMP} / " + "(a" * 105 + "via",
            f"received: {STAMP} / " + '({"":' * 35 + '""}' + ")" * 35,
            f'received: {STAMP} ","',
            f"received: {STAMP} / (,)",
            f'received: {STAMP} "(,)"',
            f"received: {STAMP} <>",
            f'received: {STAMP} {{"via": -5}}',
            f"received: {STAMP} [5]",
            f'received: {STAMP} {{"UTC": true}}',
            f'received: {STAMP} {{"tz": ""}}',
            f"received: {STAMP} <redacted>",
            f"received: {STAMP} <redacted -05:00>",
            f"received: {STAMP} tz.via: member_web",
            f"received: {STAMP} tz[0]: member_web",
            f"received: {STAMP} tz.05: member_web",
            f"received: {STAMP} \ufe58 channel: member_sms",
            f"received: {STAMP} \u00b1 channel: member_sms",
            f"received: {STAMP} \uff08via\uff09",
            f"received: {STAMP} UT",
            f"received: {STAMP} UT: member_web",
            f'received: {STAMP} "US" / channel: member_sms',
        ):
            with self.subTest(safe_r18=safe_r18[:64]):
                obs = u7_receipt.recognize(safe_r18, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(safe_r18), obs)

    def test_round19_angle_dos_flat_wrappers_meta_punct_escapes_xml_ut_full_unicode_and_p2(self):
        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}

        def recognize_uncapped(text):
            receipt = u7_receipt._Receipt(CHANNELS)
            receipt.text(text)
            return receipt.result("partial" if receipt.partial else "complete")

        # Side-Kick R18 [P1] #1: eliminate Theta(2^d) hang on unclosed `<` across _is_zone_text and _zone_like_tail_end.
        angle_dos_refuse = (
            f"received: {STAMP} " + "<- " * 55 + "x " + ">" * 55,
            f"received: {STAMP} " + "<+ " * 55 + "x " + ">" * 55,
            f"received: {STAMP} " + "<Z " * 55 + "x " + ">" * 55,
            f"received: {STAMP} " + "<-: " * 44 + "x " + ">" * 44,
            '{"received": "' + STAMP + ' ' + '<- ' * 50 + 'x ' + '>' * 50 + '"}',
        )
        for p1_1_case in angle_dos_refuse:
            with self.subTest(p1_1=p1_1_case[:64]):
                self.assertLessEqual(len(p1_1_case), 256)
                t0 = time.perf_counter()
                obs = u7_receipt.recognize(p1_1_case, CHANNELS)
                elapsed_ms = (time.perf_counter() - t0) * 1000
                self.assertEqual(obs, refused)
                self.assertEqual(recognize_uncapped(p1_1_case), refused)
                self.assertLess(elapsed_ms, 25.0, f"slow angle-DoS ({elapsed_ms:.2f} ms)")

        quoted_angle_dos_uncap = f'received: {STAMP} "' + "<-5 " * 50 + "x " + "> " * 50 + '"'
        t0 = time.perf_counter()
        obs_q = recognize_uncapped(quoted_angle_dos_uncap)
        q_ms = (time.perf_counter() - t0) * 1000
        self.assertEqual(obs_q["instants"], [STAMP])
        self.assertFalse(obs_q["invalid"])
        self.assertLess(q_ms, 25.0, f"slow quoted angle-DoS ({q_ms:.2f} ms)")

        # Adversarial non-word `@` barrier inside unclosed `<` span.
        at_angle_dos = f"received: {STAMP} " + "<- " * 55 + "@ " + "> " * 55
        t0 = time.perf_counter()
        self.assertEqual(recognize_uncapped(at_angle_dos), refused)
        self.assertLess((time.perf_counter() - t0) * 1000, 25.0)

        # Side-Kick R18 [P1] #2: eliminate balanced-wrapper depth-64 cliff & latency blowup.
        for p1_2_case in (
            f"received: {STAMP} / " + "(a" * 65 + "(-05)" + ")" * 65,
            f"received: {STAMP} / " + "a(" * 65 + "(-05)" + ")" * 65,
            f"received: {STAMP} / " + "[a" * 65 + "(-05)" + "]" * 65,
            f"received: {STAMP} / " + "{a" * 65 + "(-05)" + "}" * 65,
            f"received: {STAMP} TZ: " + "(a" * 65 + "(-05)" + ")" * 65,
        ):
            with self.subTest(p1_2=p1_2_case[:48]):
                self.assertLessEqual(len(p1_2_case), 256)
                t0 = time.perf_counter()
                obs = u7_receipt.recognize(p1_2_case, CHANNELS)
                elapsed_ms = (time.perf_counter() - t0) * 1000
                self.assertEqual(obs, refused)
                self.assertEqual(recognize_uncapped(p1_2_case), refused)
                self.assertLess(elapsed_ms, 25.0, f"slow balanced-wrapper ({elapsed_ms:.2f} ms)")

        safe_k74 = f"received: {STAMP} / " + "(a" * 74 + "x" + ")" * 74
        self.assertEqual(len(safe_k74), 256)
        t0 = time.perf_counter()
        obs_k74 = u7_receipt.recognize(safe_k74, CHANNELS)
        k74_ms = (time.perf_counter() - t0) * 1000
        self.assertEqual(obs_k74["instants"], [STAMP])
        self.assertFalse(obs_k74["invalid"])
        self.assertEqual(recognize_uncapped(safe_k74), obs_k74)
        self.assertLess(k74_ms, 25.0, f"slow k=74 safe control ({k74_ms:.2f} ms)")

        # Side-Kick R18 [P1] #3: quoted/wrapped/JSON meta-keys with punctuation, escaped JSON/Unicode, unquoted TZ[0500].
        for p1_3_case in (
            f'received: {STAMP} "TZ:" -05:00',
            f'received: {STAMP} "TZ=" -05:00',
            f"received: {STAMP} 'TZ:' -05:00",
            f'received: {STAMP} "timezone:" -05:00',
            f'received: {STAMP} ["TZ:"] -05:00',
            f'received: {STAMP} ["TZ"]: -05:00',
            f'received: {STAMP} {{"tz:": "-05:00"}}',
            f'received: {STAMP} {{"tz=": "-05:00"}}',
            f'received: {STAMP} {{"tz:": -5}}',
            f'received: {STAMP} {{"<tz>": "-05:00"}}',
            f'received: {STAMP} "{{\\"tz\\": \\"05:00\\"}}"',
            f'received: {STAMP} "[\\"-05:00\\"]"',
            f'received: {STAMP} "\\u002d05:00"',
            f'received: {STAMP} "\\u0055TC-05:00"',
            f"received: {STAMP} / TZ[0500]",
            f"received: {STAMP} TZ[0500]",
        ):
            with self.subTest(p1_3=p1_3_case):
                self.assertEqual(u7_receipt.recognize(p1_3_case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(p1_3_case), refused)

        # Side-Kick R18 [P1] #4: unclosed `<TZ...>`, XML `<tz>...</tz>`, `+`-signed compound `tz`, `tz.0500`, bound `UT`.
        for p1_4_case in (
            f"received: {STAMP} <TZ: -05:00",
            f"received: {STAMP} <TZ=EST",
            f"received: {STAMP} <TZ -05:00",
            f"received: {STAMP} <TZ> -05:00",
            f"received: {STAMP} <TZ>: -05:00",
            f"received: {STAMP} <timezone>: -05:00",
            f"received: {STAMP} <tz>EST</tz>",
            f"received: {STAMP} <tz>UTC-05:00</tz>",
            f"received: {STAMP} <tz>05:00</tz>",
            f"received: {STAMP} <tz>America/New_York</tz>",
            f'received: {STAMP} "<tz>EST</tz>"',
            f"received: {STAMP} tz+05:00",
            f"received: {STAMP} timezone+05:00",
            f"received: {STAMP} tz.0500",
            f"received: {STAMP} UT: -05:00",
            f"received: {STAMP} UT=-05:00",
            f"received: {STAMP} UT: 05:00",
            f"received: {STAMP} UT (-05:00)",
            f'received: {STAMP} {{"UT": "-05:00"}}',
            f"received: {STAMP} <UT: -05:00>",
            f'received: {STAMP} UT["-05:00"]',
        ):
            with self.subTest(p1_4=p1_4_case):
                self.assertEqual(u7_receipt.recognize(p1_4_case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(p1_4_case), refused)

        # Side-Kick R18 [P1] #5 & [P2] #3: fullwidth meta-keys/brackets/IANA, non-BMP Cf/Pd, variation selectors,
        # Braille blank U+2800, and additional Unicode sign homoglyphs.
        for p1_5_case in (
            f"received: {STAMP} \uff34\uff3a\uff1a -05:00",
            f"received: {STAMP} \uff34\uff3a\uff1d -05:00",
            f"received: {STAMP} TZ\uff1a -05:00",
            f"received: {STAMP} \uff1cTZ: -05:00\uff1e",
            f"received: {STAMP} \uff08TZ: -05:00\uff09",
            f"received: {STAMP} \uff1cTZ: 05:00\uff1e",
            f"received: {STAMP} \uff08TZ: 05:00\uff09",
            f"received: {STAMP} \uff21\uff4d\uff45\uff52\uff49\uff43\uff41/New_York",
            f"received: {STAMP} \U000e0001-05:00",
            f"received: {STAMP} \U0001bca0-05:00",
            f"received: {STAMP} \U0001d173-05:00",
            f"received: {STAMP} America\U000e0001/New_York",
            f"received: {STAMP} \ufe00-05:00",
            f"received: {STAMP} \u180b-05:00",
            f"received: {STAMP} \u2800-05:00",
            f"received: {STAMP} \U00010d6e05:00",
            f"received: {STAMP} \U00010ead05:00",
            f"received: {STAMP} \u208a05:00",
            f"received: {STAMP} \u208b05:00",
            f"received: {STAMP} \u02d605:00",
            f"received: {STAMP} \u02d705:00",
            f"received: {STAMP} \u279505:00",
            f"received: {STAMP} \u279605:00",
            f"received: {STAMP} \u205205:00",
            f"received: {STAMP} \u223805:00",
        ):
            with self.subTest(p1_5=p1_5_case):
                self.assertEqual(u7_receipt.recognize(p1_5_case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(p1_5_case), refused)

        # Side-Kick R18 [P2] #1: iterative `_dump_json_value` at depth 600+ (no RecursionError),
        # linear `_skip_unclosed_prefix` on `(` * 2000, and single-pass `_clock` on 2000 annotations.
        nested_obj = "x"
        nested_arr = "x"
        for _ in range(600):
            nested_obj = [("k", nested_obj)]
            nested_arr = [nested_arr]
        dumped_obj = u7_receipt._dump_json_value(nested_obj)
        dumped_arr = u7_receipt._dump_json_value(nested_arr)
        self.assertTrue(dumped_obj.startswith('{"k": ') and dumped_obj.endswith("}"))
        self.assertEqual(dumped_arr, "[" * 600 + '"x"' + "]" * 600)

        t0 = time.perf_counter()
        obs_2000_paren = recognize_uncapped(f"received: {STAMP} / a" + "(" * 2000 + "x" + ")" * 2000)
        paren_ms = (time.perf_counter() - t0) * 1000
        self.assertEqual(obs_2000_paren["instants"], [STAMP])
        self.assertLess(paren_ms, 100.0, f"slow 2000-paren ({paren_ms:.2f} ms)")

        t0 = time.perf_counter()
        obs_2000_ann = u7_receipt._clock(f'"{STAMP}"' + " (UTC+00:00)" * 2000)
        ann_ms = (time.perf_counter() - t0) * 1000
        self.assertEqual(obs_2000_ann, ({STAMP}, False))
        self.assertLess(ann_ms, 100.0, f"slow 2000-ann _clock ({ann_ms:.2f} ms)")

        # Safe controls preserved verbatim (both cap=True and cap=False).
        for safe_r19 in (
            f'received: {STAMP} {{"tz:": "member_web"}}',
            f'received: {STAMP} {{"<tz>": "member_web"}}',
            f'received: {STAMP} {{"UT": "member_web"}}',
            f"received: {STAMP} tz[0]: member_web",
            f"received: {STAMP} tz.05: member_web",
            f"received: {STAMP} UT",
            f"received: {STAMP} UT: member_web",
            f"received: {STAMP} UT=member_web",
            f"received: {STAMP} UT (via)",
            f"received: {STAMP} <UT: member_web>",
            f"received: {STAMP} <TZ: member_web",
            f"received: {STAMP} <TZ> member_web",
            f"received: {STAMP} <TZ>: member_web",
            f"received: {STAMP} <tz>member_web</tz>",
            f'received: {STAMP} "<tz>member_web</tz>"',
            f'received: {STAMP} "TZ:" member_web',
            f'received: {STAMP} ["TZ:"] member_web',
            f'received: {STAMP} ["TZ"]: member_web',
            f'received: {STAMP} "{{\\"tz\\": \\"member_web\\"}}"',
            f'received: {STAMP} "[\\"member_web\\"]"',
            f'received: {STAMP} "\\u006dember_web"',
            f"received: {STAMP} \uff34\uff3a\uff1a member_web",
            f"received: {STAMP} \uff1cTZ: member_web\uff1e",
            f"received: {STAMP} \uff08TZ: member_web\uff09",
            f"received: {STAMP} / " + "(a" * 65 + "(b (-05))" + ")" * 65,
            f"received: {STAMP} / " + "(a" * 60 + "(UTC: (member_web))" + ")" * 60,
            f"received: {STAMP} \u208a member_web",
            f"received: {STAMP} \u208b member_web",
            f"received: {STAMP} \u02d6 member_web",
            f"received: {STAMP} \u02d7 member_web",
            f"received: {STAMP} \u2795 member_web",
            f"received: {STAMP} \u2796 member_web",
            f"received: {STAMP} \u2052 member_web",
            f"received: {STAMP} \u2238 member_web",
            f"received: {STAMP} \U00010d6e member_web",
            f"received: {STAMP} \U00010ead member_web",
        ):
            with self.subTest(safe_r19=safe_r19[:64]):
                obs = u7_receipt.recognize(safe_r19, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(safe_r19), obs)

    def test_round20_compound_dos_json_escapes_fullwidth_xml_scanner_pair_arrays_and_unicode(self):
        import json as _json

        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}

        def recognize_uncapped(text):
            receipt = u7_receipt._Receipt(CHANNELS)
            receipt.text(text)
            return receipt.result("partial" if receipt.partial else "complete")

        # Side-Kick R19 [P1] #1: collapse Theta(3^d) compound-key DoS to O(d).
        s_cap = "Z" + "[Z.Z]" * 15 + "[x]:"
        for _ in range(6):
            s_cap = f"Z[{_json.dumps(s_cap)}]:"
        p1_1_cap = f"at 20260814T02Z Z['{s_cap}']:"
        self.assertLessEqual(len(p1_1_cap), 256)
        t0 = time.perf_counter()
        obs_cap = u7_receipt.recognize(p1_1_cap, CHANNELS)
        cap_ms = (time.perf_counter() - t0) * 1000.0
        self.assertEqual(obs_cap, {"coverage": "partial", "channels": [], "instants": ["2026-08-14T02:00:00Z"], "invalid": False})
        self.assertLess(cap_ms, 25.0, f"slow capped compound-key ({cap_ms:.2f} ms)")

        s_uncap = "Z[x]:"
        for _ in range(11):
            s_uncap = f"Z[{_json.dumps(s_uncap)}]:"
        p1_1_uncap = f"at 20260814T02Z {s_uncap}"
        t0 = time.perf_counter()
        obs_uncap = recognize_uncapped(p1_1_uncap)
        uncap_ms = (time.perf_counter() - t0) * 1000.0
        self.assertEqual(obs_uncap, {"coverage": "partial", "channels": [], "instants": ["2026-08-14T02:00:00Z"], "invalid": False})
        self.assertLess(uncap_ms, 25.0, f"slow uncapped d=11 compound-key ({uncap_ms:.2f} ms)")

        # Side-Kick R19 [P1] #2: JSON/Unicode escapes in keys, IANA areas, & wrapped/double-escaped JSON strings.
        for p1_2_tail in (
            r'"\u0054Z": -05:00',
            r'"\u0054Z"=-05:00',
            r'"\u0074imezone": "-05:00"',
            r'"\u0055T": "-05:00"',
            r'"\u0055TC-05:00":',
            r'"\u002d05:00":',
            r'"\u0041merica"/New_York',
            r"""'"\u002d05:00"'""",
            r"""'"{\"tz\": \"05:00\"}"'""",
            r'"\"\\u002d05:00\""',
            r'America/"\u004eew_York"',
            r'"\"\\u0054Z\"": -05:00',
        ):
            case = f"received: {STAMP} {p1_2_tail}"
            with self.subTest(p1_2=p1_2_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        # Side-Kick R19 [P1] #3: fullwidth brackets, braces, and quotes around meta-keys.
        for p1_3_tail in (
            "\uff3bTZ: -05:00\uff3d",
            "\uff5bTZ: -05:00\uff5d",
            "\uff3bUT: -05:00\uff3d",
            '\uff5b"tz": "-05:00"\uff5d',
            "\uff5b\uff02tz\uff02\uff1a \uff02-05:00\uff02\uff5d",
            "\uff02TZ:\uff02 -05:00",
            "\uff3bTZ: -05:00",
            "\uff5bTZ: -05:00",
            '\uff5b"tz": "05:00"\uff5d',
        ):
            case = f"received: {STAMP} {p1_3_tail}"
            with self.subTest(p1_3=p1_3_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        # Side-Kick R19 [P1] #4: single-pass O(n) XML meta-tag scanner (whitespace, attributes, siblings, self-closing).
        for p1_4_tail in (
            '"<tz>EST</tz >"',
            '"<tz>EST</ tz>"',
            '"< tz ><tz>EST</tz></tz>"',
            '"<tz>EST</tz> <tz>-05:00</tz>"',
            '<tz id="1">EST</tz>',
            '<tz type="iana">America/New_York</tz>',
            '<tz value="-05:00"/>',
            "<tz>EST</tz >",
            "<tz>EST</ tz>",
            "< tz ><tz>EST</tz></tz>",
            '<tz id="1">05:00</tz>',
            '<tz value="05:00"/>',
            '<tz value="-05:00" />',
        ):
            case = f"received: {STAMP} {p1_4_tail}"
            with self.subTest(p1_4=p1_4_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        # Side-Kick R19 [P2] #1: linear uncapped XML*500 & empty-wrapper angle `<- `*600 + `>"" `*600.
        xml_500 = f'received: {STAMP} "' + "<tz>" * 500 + "x" + "</tz>" * 500 + '"'
        t0 = time.perf_counter()
        obs_xml500 = recognize_uncapped(xml_500)
        xml500_ms = (time.perf_counter() - t0) * 1000.0
        self.assertEqual(obs_xml500["instants"], [STAMP])
        self.assertLess(xml500_ms, 50.0, f"slow XML*500 ({xml500_ms:.2f} ms)")

        angle_600 = f"received: {STAMP} " + "<- " * 600 + '>"" ' * 600
        t0 = time.perf_counter()
        obs_ang600 = recognize_uncapped(angle_600)
        ang600_ms = (time.perf_counter() - t0) * 1000.0
        self.assertEqual(obs_ang600, refused)
        self.assertLess(ang600_ms, 50.0, f"slow angle_empty*600 ({ang600_ms:.2f} ms)")

        # Side-Kick R19 [P1] #5: JSON pair-array meta-key tuples.
        for p1_5_tail in (
            '["tz", "-05:00"]',
            '["tz", "EST"]',
            '["timezone", "America/New_York"]',
            '["UT", "-05:00"]',
            '["TZ:", "05:00"]',
            '[["tz", "-05:00"]]',
            '["tz", -5]',
            '["tz", ["05:00"]]',
            '[["tz"], "-05:00"]',
        ):
            case = f"received: {STAMP} {p1_5_tail}"
            with self.subTest(p1_5=p1_5_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        # Side-Kick R19 [P2] #2: Khmer U+17B4/U+17B5 & typographic quotes/guillemets/CJK brackets.
        for p2_2_tail in (
            "\u17b4-05:00",
            "\u17b5-05:00",
            "America\u17b4/New_York",
            "\u201c-05:00\u201d",
            "\u2018-05:00\u2019",
            "\u00ab-05:00\u00bb",
            "\u2039-05:00\u203a",
            "\u3008-05:00\u3009",
            "\u300a-05:00\u300b",
            "\u300c-05:00\u300d",
            "\u3010-05:00\u3011",
            "\u00abTZ: -05:00\u00bb",
            "\u3010TZ: -05:00\u3011",
            "\u201cAmerica\u201d/New_York",
        ):
            case = f"received: {STAMP} {p2_2_tail}"
            with self.subTest(p2_2=p2_2_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        # Safe controls preserved verbatim (0 FP, both cap=True and cap=False).
        for safe_r20 in (
            r'"\u0054Z": member_web',
            r'"\u0074imezone": "member_web"',
            r'"\u0055T": "member_web"',
            r'"\u0076ia": -05:00',
            r'"\u0063hannel": -05:00',
            r"""'"\u006dember_web"'""",
            r"""'"{\"tz\": \"member_web\"}"'""",
            r'"\"\\u006dember_web\""',
            '\uff5b"tz": "member_web"\uff5d',
            "\uff3bTZ: member_web\uff3d",
            "\uff5bTZ: member_web\uff5d",
            "\uff02TZ:\uff02 member_web",
            '<tz id="1">member_web</tz>',
            '<tz type="iana">member_web</tz>',
            '<tz value="member_web"/>',
            '<tz id="1"/>',
            '"<tz>foo</tz> <tz>member_web</tz>"',
            '["tz", "member_web"]',
            '["tz"]',
            '["tz", ""]',
            '["tz", null]',
            '["tz", []]',
            '["via", "-05:00"]',
            "\u201chello\u201d",
            "\u2018member_web\u2019",
            "\u00abnote\u00bb",
            "\u3010note\u3011",
            "\u300cnote\u300d",
            "\u300atitle\u300b",
            "\u3008item\u3009",
            "\u2039tag\u203a",
            "don\u2019t worry",
            "\u00abTZ: member_web\u00bb",
            "\u3010TZ: member_web\u3011",
        ):
            case = f"received: {STAMP} {safe_r20}"
            with self.subTest(safe_r20=safe_r20[:64]):
                obs = u7_receipt.recognize(case, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(case), obs)

    def test_r21_dos_json_pair_xml_unicode_parity_and_p2_hardening(self):
        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}

        def recognize_uncapped(value):
            receipt = u7_receipt._Receipt(CHANNELS)
            receipt.text(value)
            return receipt.result("partial" if receipt.partial else "complete")

        # Structural invariant: _FULLWIDTH_ASCII_TABLE preserves 1-to-1 string length for source-slice mapping.
        for cp, mapped in u7_receipt._FULLWIDTH_ASCII_TABLE.items():
            if isinstance(mapped, str):
                self.assertEqual(len(mapped), 1, f"U+{cp:04X} -> {mapped!r}")

        # Side-Kick R20 [P1] #1 (1a/1b/1c/1d): O(n) algorithmic DoS cures.
        s_1b_d9 = "Z" + "[Z.Z]" * 15 + "[x]:"
        for _ in range(9):
            s_1b_d9 = f"<tz[{json.dumps(s_1b_d9)}]:"
        s_1b_d6 = "Z" + "[Z.Z]" * 11 + "[x]:"
        for _ in range(6):
            s_1b_d6 = f"<tz[{json.dumps(s_1b_d6)}]:"
        r21_dos_cases = (
            ("1a_nested_arr_2000", f"received: {STAMP} " + "[" * 2000 + '"x"' + "]" * 2000, False, [STAMP]),
            (
                "1a_nested_tz_1800_pair",
                f"received: {STAMP} " + "[" + "[" * 1800 + '"tz"' + "]" * 1800 + ', "x"]',
                False,
                [STAMP],
            ),
            ("1b_lt_tz_d9_uncapped", f"received: {STAMP} {s_1b_d9}", False, [STAMP]),
            ("1b_lt_tz_d6_capped", f"received: {STAMP} {s_1b_d6}", True, [STAMP]),
            ("1c_xml_unclosed_650", f"received: {STAMP} " + "<tz>- " * 650, False, []),
            ("1d_xml_quote_950", f"received: {STAMP} '<tz>" + '<a\\"' * 950 + "</tz>'", False, [STAMP]),
            (
                "1c_nested_xml_300_fail",
                f"received: {STAMP} " + "<tz>-05:00 " * 300 + "member_web" + " </tz>" * 300,
                False,
                [],
            ),
        )
        for name, payload, capped, expected_instants in r21_dos_cases:
            with self.subTest(dos=name):
                if capped:
                    self.assertLessEqual(len(payload), 256)
                t0 = time.perf_counter()
                obs = u7_receipt.recognize(payload, CHANNELS) if capped else recognize_uncapped(payload)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertEqual(obs["instants"], expected_instants, obs)
                self.assertLess(elapsed_ms, 50.0, f"slow {name} ({elapsed_ms:.2f} ms)")

        # Side-Kick R20 [P1] #2: JSON pair-array zone-keys & fullwidth/Unicode container arrays.
        for p1_2_tail in (
            '["UTC", "05:00"]',
            '["UTC", 5]',
            '["UTC", "0500"]',
            '["GMT", "05:00"]',
            '["EST", "05:00"]',
            '["Z", "05:00"]',
            '["UTC-05", "00"]',
            '["America/New_York", "05:00"]',
            '["Etc/GMT-5", "00"]',
            '["tz", "UTC", "05:00"]',
            r'"[\"UTC\", \"05:00\"]"',
            '["UTC", ["05:00"]]',
            '["UTC", [5]]',
            "\uff3b\uff02tz\uff02\uff0c \uff02-05:00\uff02\uff3d",
            "\uff3b\uff02UTC\uff02\uff0c \uff0205:00\uff02\uff3d",
            "\uff5b\uff02tz\uff02\uff1a \uff02-05:00\uff02\uff5d",
            "\u3014\uff02tz\uff02\uff0c \uff02-05:00\uff02\u3015",
            "\ufe5d\uff02tz\uff02\ufe50 \uff02-05:00\uff02\ufe5e",
        ):
            case = f"received: {STAMP} {p1_2_tail}"
            with self.subTest(p1_2=p1_2_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        # Side-Kick R20 [P1] #3: XML meta-tag evasions (source-slice span, glued siblings, trailing noise, `/`, attrs + leaves, nested non-meta).
        for p1_3_tail in (
            '<tz value="-05:00" /><tz>EST</tz>',
            '<tz value="-05:00"/>.',
            '<tz xml:tz="-05:00"/>',
            '<tz value=America/New_York/>',
            '<tz value="-05:00">member_web</tz>',
            '<tz><span>-05:00</span></tz>',
            '<tz><span><i>-05:00</i></span></tz>',
            '<tz value="0500"/>',
            '<tz offset="0500"/>',
            '<tz xml:tz="0500"/>',
            '<tz value=-05:00/>',
            '<tz>member_web</tz><tz value="-05:00"/>',
            '"<tz value=\\"-05:00\\"/>."',
            '\ufe64tz value="-05:00"/\ufe65',
        ):
            case = f"received: {STAMP} {p1_3_tail}"
            with self.subTest(p1_3=p1_3_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        # Side-Kick R20 [P1] #4: Python 3.14.10 vs 3.12.16 Unicode 16.0 digit parity (Garay Digit Zero U+10D40)
        # while preserving fullwidth ASCII digits U+FF10..U+FF19.
        g0 = "\U00010d40"
        for garay_tail in (
            f'tz["{g0 * 4}"]',
            f"TZ: {g0 * 4}",
            f"<tz>{g0 * 4}</tz>",
            f'["tz", "{g0 * 4}"]',
            f"America/New_York{g0}: 00",
        ):
            case = f"received: {STAMP} {garay_tail}"
            with self.subTest(garay=garay_tail):
                obs = u7_receipt.recognize(case, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(case), obs)

        for fw_digit_tail in (
            'tz["\uff10\uff15\uff10\uff10"]',
            "TZ: \uff10\uff15\uff10\uff10",
            "<tz>\uff10\uff15\uff10\uff10</tz>",
            '["tz", "\uff10\uff15\uff10\uff10"]',
        ):
            case = f"received: {STAMP} {fw_digit_tail}"
            with self.subTest(fw_digit=fw_digit_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        # Side-Kick R20 [P2] #1-#3: single-quoted \uXXXX, stray leading closers/punct, Unicode bracket/quote/Small-Form siblings.
        for p2_tail in (
            r"'\u002d05:00'",
            r"'\u0041merica'/New_York",
            r"'\u0054Z' -05:00",
            '>"tz": -05:00',
            "]tz: -05:00",
            ")tz: -05:00",
            ".tz: -05:00",
            "\u300e-05:00\u300f",
            "\u3014-05:00\u3015",
            "\u3016-05:00\u3017",
            "\u3018-05:00\u3019",
            "\u301a-05:00\u301b",
            "\uff5f-05:00\uff60",
            "\uff62-05:00\uff63",
            "\u201e-05:00\u201d",
            "\u201a-05:00\u2019",
            "\u27e8-05:00\u27e9",
            "\ufe59-05:00\ufe5a",
            "\ufe5b-05:00\ufe5c",
            "\ufe5d-05:00\ufe5e",
            "\ufe64-05:00\ufe65",
            "TZ\ufe55 -05:00",
            "TZ\ufe66 -05:00",
        ):
            case = f"received: {STAMP} {p2_tail}"
            with self.subTest(p2=p2_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        # Safe controls (including R20 [P1] #3 XML ID/code false-refusal fixes & pair-array safe controls).
        for safe_r21 in (
            '<tz id="1234"/>',
            '<tz id="2026" value="member_web"/>',
            '<tz code="0001"/>',
            '<tz id="1000" name="member_web"/>',
            '<tz id="1"/>',
            '<tz id="0500"/>',
            '<tz><span>member_web</span></tz>',
            '<tz><span><i>member_web</i></span></tz>',
            '<tz xml:lang="en" value="member_web"/>',
            '["UTC", "member_web"]',
            '["America/New_York", "member_web"]',
            '["UTC", "1"]',
            '["UTC", "05:00", "member_web"]',
            "\uff3b\uff02tz\uff02\uff0c \uff02member_web\uff02\uff3d",
            "\uff5b\uff02tz\uff02\uff1a \uff02member_web\uff02\uff5d",
            r"'\u006dember_web'",
            r"'\u0054Z' member_web",
            '>"tz": member_web',
            "]tz: member_web",
            ")tz: member_web",
            ".tz: member_web",
            "\u300enote\u300f",
            "\u3014note\u3015",
            "\u27e8item\u27e9",
            "TZ\ufe55 member_web",
        ):
            case = f"received: {STAMP} {safe_r21}"
            with self.subTest(safe_r21=safe_r21[:64]):
                obs = u7_receipt.recognize(case, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(case), obs)

        # Prefix-monotonicity spot checks for new XML/fullwidth/single-quote spans before `, channel: member_web`.
        for mono_tail in (
            '<tz value="-05:00" /><tz>EST</tz>, channel: member_web',
            '<tz value="-05:00">member_web</tz>, channel: member_web',
            '<tz><span>-05:00</span></tz>, channel: member_web',
            "\uff3b\uff02tz\uff02\uff0c \uff02-05:00\uff02\uff3d, channel: member_web",
            "\uff3b\uff02tz\uff02\uff0c \uff020500\uff02\uff3d, channel: member_web",
            r"'\u0054Z' -05:00, channel: member_web",
            '>"tz": -05:00, channel: member_web',
        ):
            with self.subTest(mono=mono_tail):
                r_full = u7_receipt.recognize(f"received: {STAMP} {mono_tail}", CHANNELS)
                r_tail = u7_receipt.recognize(mono_tail, CHANNELS)
                self.assertEqual(r_full["instants"], [], r_full)
                self.assertEqual(r_full["channels"], r_tail["channels"], (r_full, r_tail))

    def test_r22_claim_barriers_dos_monotonicity_wrappers_fw_safe_controls_and_p2(self):
        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}

        def recognize_uncapped(value):
            receipt = u7_receipt._Receipt(CHANNELS)
            receipt.text(value)
            return receipt.result("partial" if receipt.partial else "complete")

        # Side-Kick R21 [P1-1]: Claim-swallowing & order-invariance barriers across XML/angle spans.
        for p1_1_tail, exp_channels, exp_invalid in (
            ('<tz channel="member_web" source="-05:00"/>', ["member_sms", "member_web"], True),
            ('<tz source="-05:00"> received: 2026-08-14T24:01:00Z </tz>', ["member_sms"], True),
            ('< <tz channel="member_web" source="-05:00"/> >', ["member_sms", "member_web"], True),
        ):
            with self.subTest(p1_1=p1_1_tail):
                r_tail = u7_receipt.recognize(p1_1_tail, CHANNELS)
                r_full = u7_receipt.recognize(f"channel: member_sms, received: {STAMP} {p1_1_tail}", CHANNELS)
                self.assertEqual(r_full["instants"], [], r_full)
                self.assertEqual(r_full["channels"], exp_channels, (r_full, r_tail))
                self.assertEqual(r_full["invalid"], exp_invalid, (r_full, r_tail))
                self.assertEqual(r_full["invalid"], r_tail["invalid"], (r_full, r_tail))
                self.assertEqual(sorted(set(r_tail["channels"]) | {"member_sms"}), r_full["channels"])

        # Side-Kick R21 [P1-2] & [P2-2]: Cubic/quadratic DoS & POSIX angle ReDoS cures (all strictly O(n)).
        dos_plain = ("at 20260814T02Z \uff1c " * 74) + "<tz>" * 296 + "</ut>" * 296
        dos_q4 = dos_plain
        for _ in range(4):
            dos_q4 = json.dumps(dos_q4)
        dos_q_nested = ', \', "' + dos_plain + '"\''
        dos_nested_ut = ('<ut -> at="(x)" ') * 150 + "</ut>" * 150
        dos_fw_220 = "at 20260814T02Z \uff3b " * 220
        dos_posix_angle = f"received: {STAMP} <-05>" + ":1" * 500 + "!"
        for name, payload in (
            ("p1_2_plain_tz_ut_296", dos_plain),
            ("p1_2_4x_quoted", dos_q4),
            ("p1_2_nested_subq", dos_q_nested),
            ("p1_2_nested_ut_at", dos_nested_ut),
            ("p1_2_fw_open_220", dos_fw_220),
            ("p2_2_posix_angle_redos", dos_posix_angle),
        ):
            with self.subTest(dos=name):
                t0 = time.perf_counter()
                obs = recognize_uncapped(payload)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertIn(obs["coverage"], ("complete", "partial"))
                self.assertLess(elapsed_ms, 50.0, f"slow {name} ({elapsed_ms:.2f} ms)")

        # Side-Kick R21 [P1-3] + R22 glued-suffix matrix: ALL 26 glued-suffix leaks + leading punct + wrappers + meta RHS + ns XML.
        glued_suffixes = (")", "]", "}", '"', "'", "x", ") ok", "].", "}<x>", "<a>", "\uff09", "\u3011")
        p1_3_leaks = (
            [f'<tz value="-05:00"/>{suf}' for suf in glued_suffixes]
            + [f'<tz value="-05:00" />{suf}' for suf in glued_suffixes]
            + [
                "\uff3b\uff02tz\uff02\uff0c \uff02-05:00\uff02\uff3d}<x>",
                "\uff3b\uff02tz\uff02\uff0c \uff02-05:00\uff02\uff3d<a>",
                '.<tz value="-05:00"/>',
                ".\uff3b\uff02tz\uff02\uff0c \uff02-05:00\uff02\uff3d",
                ')<tz value="-05:00"/>',
                ']<tz value="-05:00"/>',
                '"(<tz value=\\"-05:00\\"/>)"',
                "\uff3b<tz>-05:00</tz>\uff3d",
                'tz: <tz value="-05:00"/>',
                'tz: <tz value="-05:00"/>)',
                "tz: \uff3b\uff02tz\uff02, \uff02-05:00\uff02\uff3d",
                "tz: \uff3b\uff02tz\uff02\uff0c \uff02-05:00\uff02\uff3d",
                "tz: \uff3b\uff02tz\uff02\uff0c \uff02-05:00\uff02\uff3d<a>",
                'tz: ["tz", "-05:00"]<a>',
                '/ ["tz", "-05:00"]<a>',
                '/ {"tz": "-05:00"}<a>',
                "<ns:tz>-05:00</ns:tz>",
                '<x:timezone value="-05:00"/>',
                "<ns:ut>0500</ns:ut>",
                '<ns:tz value="-05:00"/>)',
                ".<ns:tz>-05:00</ns:tz>",
                "<tz><span>-05:00</span></tz><tz>member_web</tz>",
                "<tz>0500</tz>",
                "<tz><offset>0500</offset></tz>",
                "<tz><value>0500</value></tz>",
                "<tz><id>05:00</id></tz>",
                "<tz><id>-05:00</id></tz>",
            ]
        )
        for p1_3_tail in p1_3_leaks:
            case = f"received: {STAMP} {p1_3_tail}"
            with self.subTest(p1_3=p1_3_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        # Side-Kick R21 [P1-4] & [P2-1]: Fullwidth safe controls & element-form benign 4-digit XML tags (ACCEPTED).
        for safe_r22 in (
            "\uff3b\uff02UTC\uff02\uff0c \uff02member_web\uff02\uff3d",
            "\uff5b\uff02UTC\uff02\uff1a \uff02member_web\uff02\uff5d",
            "\uff5b\uff02UTC\uff02: \uff02member_web\uff02\uff5d",
            "\uff3b\uff02EST\uff02\uff0c \uff02member_web\uff02\uff3d",
            ".\uff3b\uff02UTC\uff02\uff0c \uff02member_web\uff02\uff3d",
            "tz: \uff3b\uff02UTC\uff02\uff0c \uff02member_web\uff02\uff3d",
            "\uff3b\uff02tz\uff02\uff0c \uff02member_web\uff02\uff3d",
            "<tz><id>1234</id></tz>",
            "<tz><code>0001</code></tz>",
            '<ns:tz id="1234"/>',
            "<ns:tz><id>1234</id></ns:tz>",
            '"(<tz id=\\"1234\\"/>)"',
            '<tz id="1234"/>',
            '<tz id="1234"/>)',
            '.<tz id="1234"/>',
            '<tz id="2026" value="member_web"/>',
            '<tz code="0001"/>',
            '<tz id="1000" name="member_web"/>',
            '<tz id="1"/>',
            '["UTC", "member_web"]',
        ):
            case = f"received: {STAMP} {safe_r22}"
            with self.subTest(safe_r22=safe_r22):
                obs = u7_receipt.recognize(case, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(case), obs)

        # Prefix-monotonicity channel preservation after glued-suffix tails.
        for mono_tail in (
            '<tz value="-05:00"/>), channel: member_web',
            '<tz value="-05:00" /><a>, channel: member_web',
            "\uff3b\uff02tz\uff02\uff0c \uff02-05:00\uff02\uff3d}<x>, channel: member_web",
            "\uff3b\uff02tz\uff02\uff0c \uff02-05:00\uff02\uff3d<a>, channel: member_web",
        ):
            with self.subTest(mono_r22=mono_tail):
                r_full = u7_receipt.recognize(f"received: {STAMP} {mono_tail}", CHANNELS)
                r_tail = u7_receipt.recognize(mono_tail, CHANNELS)
                self.assertEqual(r_full["instants"], [], r_full)
                self.assertEqual(r_full["channels"], r_tail["channels"], (r_full, r_tail))

        # [P2-3]: clocks_only re.ASCII handles non-ASCII whitespace cleanly without raising.
        obs_nbsp = u7_receipt.recognize('{"received": "\\u00a0"}', CHANNELS)
        self.assertEqual(obs_nbsp["instants"], [], obs_nbsp)

        # Randomized prefix-monotonicity fuzz (>= 3,000 trials across XML, fullwidth, JSON, and text fixtures).
        fuzz_bases = (
            '<tz value="-05:00"/>',
            '<tz value="-05:00" />',
            '<tz value="-05:00" /><tz>EST</tz>',
            '<tz xml:tz="-05:00"/>',
            "<tz value=America/New_York/>",
            '<tz value="-05:00">member_web</tz>',
            "<tz><span>-05:00</span></tz>",
            "<tz><span><i>-05:00</i></span></tz>",
            '<tz value="0500"/>',
            "<ns:tz>-05:00</ns:tz>",
            '<x:timezone value="-05:00"/>',
            '"<tz value=\\"-05:00\\"/>"',
            '\ufe64tz value="-05:00"/\ufe65',
            "\uff1ctz value=\uff02-05:00\uff02/\uff1e",
            '/ <tz value="-05:00"/>',
            "\uff3b\uff02tz\uff02\uff0c \uff02-05:00\uff02\uff3d",
            "\uff3b\uff02UTC\uff02\uff0c \uff0205:00\uff02\uff3d",
            "\uff5b\uff02tz\uff02\uff1a \uff02-05:00\uff02\uff5d",
            "\u3014\uff02tz\uff02\uff0c \uff02-05:00\uff02\u3015",
            "\ufe5d\uff02tz\uff02\ufe50 \uff02-05:00\uff02\ufe5e",
            "\uff08\uff02tz\uff02\uff0c \uff02-05:00\uff02\uff09",
            "\u3010\uff02tz\uff02\uff0c \uff02-05:00\uff02\u3011",
            "/ \uff3b\uff02tz\uff02\uff0c \uff02-05:00\uff02\uff3d",
            '["tz", "-05:00"]',
            '["UTC", "05:00"]',
            '["UTC", 5]',
            '{"tz": "-05:00"}',
            '{"UTC": "05:00"}',
            '/ ["tz", "-05:00"]',
            '/ {"tz": "-05:00"}',
            "-05:00",
            "America/New_York",
            "TZ: -05:00",
            "tz=-05:00",
            r"'\u002d05:00'",
            r"'\u0054Z' -05:00",
            '"-05:00"',
            "(-05:00)",
            "<-05:00>",
            "/ -05:00",
        )
        fuzz_suffixes = (
            ")", "]", "}", '"', "'", "x", ") ok", "].", "}<x>", "<a>", "\uff09", "\u3011",
            "(x)", "[x]", "{x}", '"x', "'x", "<b/>", " ok", ", ok", "/ ok", "member_web",
            "!", "?", ".", ";", "\u300d", "\uff5d", "<tz>member_web</tz>",
        )
        rng = random.Random(141922)
        trials_run = 0
        for _ in range(3200):
            base = rng.choice(fuzz_bases)
            suf = "".join(rng.choices(fuzz_suffixes, k=rng.randint(1, 3)))
            sample = f"received: {STAMP} {base}{suf}"
            if len(sample) > 256:
                continue
            trials_run += 1
            obs = u7_receipt.recognize(sample, CHANNELS)
            self.assertTrue(
                not obs["instants"] or obs["invalid"],
                f"prefix-monotonicity leak on base={base!r} suf={suf!r}: {obs}",
            )
        self.assertGreaterEqual(trials_run, 3000)

    def test_r23_quadratic_dos_claim_barriers_monotonicity_fw_xml_and_html_safe_controls(self):
        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}

        def recognize_uncapped(value, *, clocks_only=False):
            receipt = u7_receipt._Receipt(CHANNELS)
            receipt.text(value, clocks_only=clocks_only)
            return receipt.result("partial" if receipt.partial else "complete")

        # Side-Kick R22 [P1-1]: Three O(N^2) algorithmic DoS cures (XML unwind, angle has_barrier, fullwidth has_barrier).
        r23_dos_vectors = (
            ("p1_1_xml_tz_ut_300", "at 20260814T02Z " + "<tz><ut>" * 300 + "</tz>" * 300),
            ("p1_1_xml_tz_ut_600", "at 20260814T02Z " + "<tz><ut>" * 600 + "</tz>" * 600),
            ("p1_1_xml_tz_a_300", "at 20260814T02Z " + "<tz><a>" * 300 + "</tz>" * 300),
            ("p1_1_xml_nstz_x_300", "at 20260814T02Z " + "<ns:tz><x>" * 300 + "</ns:tz>" * 300),
            ("p1_1_xml_quoted_tz_ut_300", 'at 20260814T02Z "' + "<tz><ut>" * 300 + "</tz>" * 300 + '"'),
            ("p1_1_angle_empty_obj_160", ("at 20260814T02Z < {} " * 160) + (" > " * 160)),
            ("p1_1_angle_nested_160", ("at 20260814T02Z < " * 160) + (" > " * 160)),
            ("p1_1_angle_obj_clock_160", ('{"at":"20260814T02Z"} < ' * 160) + (" > " * 160)),
            ("p1_1_angle_in_tz_160", '<tz value="-05:00">' + ("at 20260814T02Z < {} " * 160) + (" > " * 160) + "</tz>"),
            ("p1_1_fw_180", ("at 20260814T02Z \uff3b " * 180) + (" \uff3d " * 180)),
            ("p1_1_fw_600_15kb", ("at 20260814T02Z \uff3b " * 600) + (" \uff3d " * 600)),
            ("p1_1_fw_in_tz_180", '<tz value="-05:00">' + ("at 20260814T02Z \uff3b " * 180) + (" \uff3d " * 180) + "</tz>"),
        )
        for name, payload in r23_dos_vectors:
            with self.subTest(dos=name):
                t0 = time.perf_counter()
                obs = recognize_uncapped(payload)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertIn(obs["coverage"], ("complete", "partial"))
                self.assertLess(elapsed_ms, 50.0, f"slow {name} ({elapsed_ms:.2f} ms)")

        # Side-Kick R22 [P1-2]: Pure-ASCII & fullwidth claim-swallowing + invalid: True -> False preservation.
        for p1_2_tail, exp_channels, exp_invalid in (
            ('<tz> -05:00 </tz><tz> "channel: member_web" </tz>', ["member_sms", "member_web"], False),
            ('<tz> -05:00 </tz><tz> "channel: bogus" </tz>', ["member_sms"], True),
            ('<tz> -05:00 </tz><tz> "source: member_web" </tz>', ["member_sms", "member_web"], False),
            ('<tz> -05:00 </tz><tz> "source: bogus" </tz>', ["member_sms"], True),
            ('<tz> -05:00 </tz><tz> "source_channel: member_web" </tz>', ["member_sms", "member_web"], False),
            ('<tz> -05:00 </tz><tz> "source_channel: bogus" </tz>', ["member_sms"], True),
            ('\uff1ctz\uff1e -05:00 \uff1c/tz\uff1e\uff1ctz\uff1e "channel: member_web" \uff1c/tz\uff1e', ["member_sms", "member_web"], False),
            ('\uff1ctz\uff1e -05:00 \uff1c/tz\uff1e\uff1ctz\uff1e "channel: bogus" \uff1c/tz\uff1e', ["member_sms"], True),
            ('\uff1ctz channel="member_web" value="-05:00"/\uff1e', ["member_sms", "member_web"], False),
            ('\uff1ctz channel="bogus" value="-05:00"/\uff1e', ["member_sms"], True),
        ):
            with self.subTest(p1_2=p1_2_tail):
                r_tail = u7_receipt.recognize(p1_2_tail, CHANNELS)
                r_full = u7_receipt.recognize(f"channel: member_sms, received: {STAMP} {p1_2_tail}", CHANNELS)
                self.assertEqual(r_full["instants"], [], r_full)
                self.assertEqual(r_full["channels"], exp_channels, (r_full, r_tail))
                self.assertEqual(r_full["invalid"], exp_invalid, (r_full, r_tail))
                self.assertEqual(r_full["invalid"], r_tail["invalid"], (r_full, r_tail))
                self.assertEqual(sorted(set(r_tail["channels"]) | {"member_sms"}), r_full["channels"])

        # Side-Kick R22 [P1-2] clocks_only Phase 2 empty-quote invalid=True preservation.
        for co_tail in (
            '"" -05:00 received: 2026-08-14T03:15:00Z',
            '"" -05:00 2026-08-14T03:15:00Z',
            '/ "" -05:00 received: 2026-08-14T03:15:00Z',
            ', "" -05:00 received: 2026-08-14T03:15:00Z',
            '"" EST received: 2026-08-14T03:15:00Z',
            '"" tz: -05:00 received: 2026-08-14T03:15:00Z',
            '"  " -05:00 received: 2026-08-14T03:15:00Z',
        ):
            with self.subTest(p1_2_clocks_only=co_tail):
                r_solo = recognize_uncapped(co_tail, clocks_only=True)
                r_full = recognize_uncapped(f"{STAMP} {co_tail}", clocks_only=True)
                self.assertTrue(r_solo["invalid"], r_solo)
                self.assertTrue(r_full["invalid"], (r_solo, r_full))
                self.assertEqual(r_full["instants"], r_solo["instants"], (r_solo, r_full))
                r_json = u7_receipt.recognize(json.dumps({"received": f"{STAMP} {co_tail}"}), CHANNELS)
                self.assertTrue(r_json["invalid"], r_json)
                self.assertEqual(r_json["instants"], r_solo["instants"], r_json)

        # Side-Kick R22 [P1-3]: Pure-ASCII prefix-monotonicity regressions (ALL MUST REFUSE).
        for p1_3_tail in (
            "tz: 0500.",
            "tz: 05:00;",
            "tz: 0500!",
            "tz: 05:00?",
            '/ (<tz value="-05:00"/>)>',
            'tz: (<tz value="-05:00"/>)>',
            '"(<tz value=\\"-05:00\\"/>)>"',
            '/ (<tz value="-05:00"/>)x',
            '"(<tz value=\\"-05:00\\"/>)x"',
            'tz: (<tz value="-05:00"/>)x',
            "[]<ns:tz>-05:00</ns:tz>",
            "{}<ns:tz>-05:00</ns:tz>",
            '""<ns:tz>-05:00</ns:tz>',
            "()<ns:tz>-05:00</ns:tz>",
            '/ []<tz value="-05:00"/>',
            '<+04>-4',
            '<-03>3',
            '<EST>5',
            '<tz>0001</tz>',
            '<tz>0500</tz>',
            '<td>-05:00</td>',
        ):
            case = f"received: {STAMP} {p1_3_tail}"
            with self.subTest(p1_3=p1_3_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        # Side-Kick R22 [P1-4] & [P2]: Fullwidth element-form XML & common lowercase HTML numeric tag safe controls.
        for safe_r23 in (
            "\uff1ctz\uff1e\uff1cid\uff1e1234\uff1c/id\uff1e\uff1c/tz\uff1e",
            "\uff1ctz\uff1e\uff1ccode\uff1e0001\uff1c/code\uff1e\uff1c/tz\uff1e",
            "tz: \uff1ctz\uff1e\uff1cid\uff1e1234\uff1c/id\uff1e\uff1c/tz\uff1e",
            "\uff1ccode\uff1e0001\uff1c/code\uff1e",
            "\uff1ctd\uff1e0001\uff1c/td\uff1e",
            "<td>0001</td>",
            "<div>2026</div>",
            "<h1>2026</h1>",
            "<span>1234</span>",
            "<code>0001</code>",
            '"<td>0001</td>"',
            '"<code>0001</code>"',
            '"(<tz id=\\"1234\\"/>)>"',
            '"(<tz id=\\"1234\\"/>)x"',
            "[]<ns:tz><id>1234</id></ns:tz>",
        ):
            case = f"received: {STAMP} {safe_r23}"
            with self.subTest(safe_r23=safe_r23):
                obs = u7_receipt.recognize(case, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(case), obs)

    def test_r24_dos_invalid_preservation_monotonicity_and_wrapped_html_controls(self):
        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}

        def recognize_uncapped(value, *, clocks_only=False):
            receipt = u7_receipt._Receipt(CHANNELS)
            receipt.text(value, clocks_only=clocks_only)
            return receipt.result("partial" if receipt.partial else "complete")

        # Side-Kick R24 [P1-1]: Pure-ASCII & fullwidth O(N^2) XML-scoped barrier / zone-attr wrapper DoS cures.
        r24_dos_vectors = (
            ("p1_1_tz_angle_120", "<tz> at 20260814T02Z < a " * 120 + " > </tz>" * 120),
            ("p1_1_tz_angle_240", "<tz> at 20260814T02Z < a " * 240 + " > </tz>" * 240),
            ("p1_1_ut_angle_240", "<ut> at 20260814T02Z < a " * 240 + " > </ut>" * 240),
            ("p1_1_nstz_angle_240", "<ns:tz> at 20260814T02Z < a " * 240 + " > </ns:tz>" * 240),
            ("p1_1_tz_fw_120", "<tz> at 20260814T02Z \uff3b " * 120 + " \uff3d </tz>" * 120),
            ("p1_1_tz_fw_240", "<tz> at 20260814T02Z \uff3b " * 240 + " \uff3d </tz>" * 240),
            ("p1_1_za_angle_100", '<tz value="-05"> at 20260814T02Z < ' * 100 + " > </tz>" * 100),
            ("p1_1_za_angle_200", '<tz value="-05"> at 20260814T02Z < ' * 200 + " > </tz>" * 200),
            ("p1_1_za_fw_100", '<tz value="-05"> at 20260814T02Z \uff3b ' * 100 + " \uff3d </tz>" * 100),
            ("p1_1_za_fw_200", '<tz value="-05"> at 20260814T02Z \uff3b ' * 200 + " \uff3d </tz>" * 200),
            ("p1_1_za_angle_poison_pre_200", '<tz value="-05"> at 20260814T02Z < a ' * 200 + " > </tz>" * 200),
            ("p1_1_za_angle_poison_post_200", '<tz value="-05"> at 20260814T02Z < ' * 200 + " a > </tz>" * 200),
            ("p1_1_za_fw_poison_pre_200", '<tz value="-05"> at 20260814T02Z \uff3b a ' * 200 + " \uff3d </tz>" * 200),
            ("p1_1_za_fw_poison_post_200", '<tz value="-05"> at 20260814T02Z \uff3b ' * 200 + " a \uff3d </tz>" * 200),
        )
        for name, payload in r24_dos_vectors:
            with self.subTest(dos=name):
                t0 = time.perf_counter()
                obs = recognize_uncapped(payload)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertIn(obs["coverage"], ("complete", "partial"))
                self.assertLess(elapsed_ms, 50.0, f"slow {name} ({elapsed_ms:.2f} ms)")

        # Side-Kick R24 [P1-2]: Public recognize() invalid: True preservation on "," / "/" / ", ," / "','".
        for raw_val, exp_instants in (
            ('"," -05:00', []),
            ('"," -05:00 received: 2026-08-14T03:15:00Z', ["2026-08-14T03:15:00Z"]),
            ('"/" -05:00', []),
            ('"/" -05:00 received: 2026-08-14T03:15:00Z', ["2026-08-14T03:15:00Z"]),
            ('", ," -05:00', []),
            ('"\',\'" -05:00', []),
            ('"," UTC', []),
            ('"/" (UTC)', []),
            ('"," / -05:00', []),
        ):
            payload = json.dumps({"received": raw_val})
            with self.subTest(p1_2=raw_val):
                obs = u7_receipt.recognize(payload, CHANNELS)
                self.assertTrue(obs["invalid"], obs)
                self.assertEqual(obs["instants"], exp_instants, obs)
                self.assertEqual(obs["coverage"], "partial", obs)

        # Side-Kick R24 [P1-3]: Pure-ASCII prefix-monotonicity leaks (ALL MUST REFUSE).
        r24_refuse_tails = (
            # 1. Glued <>/<()>/<[] before XML
            "<><tz>-05:00</tz>",
            '<><tz value="-05:00"/>',
            "<><ns:tz>-05:00</ns:tz>",
            "<()><ns:tz>-05:00</ns:tz>",
            "<[]<tz>-05:00</tz>",
            # 2. XML unwind dropping zone leaf inside unclosed child tag
            "<tz><span>-05:00</tz>",
            "<tz><id>-05:00</tz>",
            "<tz><x>UTC</tz>",
            "<tz><ut><ut>-05:00</tz>",
            "<><tz><span>-05:00</tz>",
            # 3. _HTML_NUMERIC_LOOKAHEAD matching closing tag + clean end-of-token boundary
            "<td>0001</td>-05:00",
            '"<td>0001</td>-05:00"',
            "<td>0001</td>UTC",
            '"<td>0001</td>UTC"',
            "<ab>5</cd>",
            '"<ab>5</cd>"',
            "<ab>5</cd>-05:00",
            '"<ab>5</cd>-05:00"',
            "<td1>05:00</td2>",
            '"<td1>05:00</td2>"',
            "(<td>0001</td>-05:00)",
            "[<td>0001</td>-05:00]",
            "(<td>0001</td>)-05:00",
            "(<ab>5</cd>)",
            "<TD>0001</td>",
            "<EST>0001</EST>",
            "<KZT>0001</KZT>",
            "<TZ>0001</TZ>",
            # 4. Glued empty-wrapper punctuation before offsets / abbrevs / IANA zones
            ";-05:00",
            "!-05:00",
            "?-05:00",
            ">-05:00",
            "<>-05:00",
            ";EST",
            "!EST",
            "?EST",
            ">EST",
            "<>EST",
            ";GMT+2",
            "!GMT+2",
            "?GMT+2",
            ">GMT+2",
            "<>GMT+2",
            ";America/New_York",
            "!America/New_York",
            "?America/New_York",
            ">America/New_York",
            "<>America/New_York",
            ".America/New_York",
            ")America/New_York",
            "]America/New_York",
        )
        for p1_3_tail in r24_refuse_tails:
            case = f"received: {STAMP} {p1_3_tail}"
            with self.subTest(p1_3=p1_3_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)
                # Prefix-monotonicity check with trailing channel & clock claims.
                for suf in (" channel: member_web", " received: 2026-08-14T03:15:00Z"):
                    solo = u7_receipt.recognize(p1_3_tail + suf, CHANNELS)
                    full = u7_receipt.recognize(f"received: {STAMP} {p1_3_tail}{suf}", CHANNELS)
                    self.assertTrue(set(solo["channels"]).issubset(set(full["channels"])), (solo, full))
                    self.assertTrue(set(solo["instants"]).issubset(set(full["instants"])), (solo, full))
                    if solo["invalid"]:
                        self.assertTrue(full["invalid"], (solo, full))

        # Side-Kick R24 [P2]: Wrapped / uppercase HTML numeric safe controls & safe non-zone XML unwind controls.
        for safe_r24 in (
            "/ (<td>0001</td>)",
            '"(<td>0001</td>)"',
            "tz: (<td>0001</td>)",
            "\uff08<td>0001</td>\uff09",
            "[<td>0001</td>]",
            '"[<td>0001</td>]"',
            "\uff3b<td>0001</td>\uff3d",
            "<TD>0001</TD>",
            "<Div>2026</Div>",
            '"<TD>0001</TD>"',
            '"<Div>2026</Div>"',
            "<tz><span>foo</tz>",
            "<tz><ut><ut>foo</tz>",
            "<><tz>foo</tz>",
            ";foo",
            "!hello",
            "?query",
            ">bar",
            "<>baz",
            ".foo/bar",
        ):
            case = f"received: {STAMP} {safe_r24}"
            with self.subTest(safe_r24=safe_r24):
                obs = u7_receipt.recognize(case, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(case), obs)

    def test_r25_quoted_clock_dos_fw_length_cliff_and_xml_soundness_alignment(self):
        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}

        def recognize_uncapped(value, *, clocks_only=False):
            receipt = u7_receipt._Receipt(CHANNELS)
            receipt.text(value, clocks_only=clocks_only)
            return receipt.result("partial" if receipt.partial else "complete")

        # Side-Kick R25 [P1-1]: Pure-ASCII & fullwidth O(N^2) DoS via quoted clock labels & tz: <a / tz: ［a.
        r25_dos_vectors = (
            ("p1_1_quoted_clock_angle_400", '"at" "20260814T02Z" <a ' * 400 + " >" * 400),
            ("p1_1_quoted_clock_xml_400", '"at" "20260814T02Z" < <tz>x</tz> ' * 400 + " >" * 400),
            ("p1_1_quoted_clock_tz_angle_400", '"at" "20260814T02Z" tz: <a ' * 400 + " >" * 400),
            ("p1_1_quoted_clock_tz_fw_400", '"at" "20260814T02Z" tz: \uff3ba ' * 400 + " \uff3d" * 400),
            ("p1_1_sq_clock_angle_400", "'at' '20260814T02Z' <a " * 400 + " >" * 400),
            ("p1_1_quoted_received_tz_angle_400", '"received" "20260814T02Z" tz: <a ' * 400 + " >" * 400),
            ("p1_1_quoted_received_tz_fw_400", '"received" "20260814T02Z" tz: \uff3ba ' * 400 + " \uff3d" * 400),
            ("p1_1_nested_sq_in_dq_angle_400", "\"'at' '20260814T02Z'\" <a " * 400 + " >" * 400),
            ("p1_1_nested_dq_in_sq_angle_400", '\'"at" "20260814T02Z"\' <a ' * 400 + " >" * 400),
            ("p1_1_nested_sq_in_dq_fw_400", "\"'at' '20260814T02Z'\" \uff3ba " * 400 + " \uff3d" * 400),
            ("p1_1_tz_angle_bare_400", f"received: {STAMP} " + "tz: <a " * 400 + " >" * 400),
            ("p1_1_tz_fw_bare_400", f"received: {STAMP} " + "tz: \uff3ba " * 400 + " \uff3d" * 400),
        )
        for name, payload in r25_dos_vectors:
            with self.subTest(dos=name):
                t0 = time.perf_counter()
                obs = recognize_uncapped(payload)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertIn(obs["coverage"], ("complete", "partial"))
                self.assertLess(elapsed_ms, 50.0, f"slow {name} ({elapsed_ms:.2f} ms)")

        # Quoted IANA component strings remain non-hard and still refuse as zones.
        for iana_q_tail in (
            '"America" / "New_York"',
            '< "America" / "New_York" >',
            '\uff3b "America" / "New_York" \uff3d',
        ):
            case = f"received: {STAMP} {iana_q_tail}"
            with self.subTest(iana_q=iana_q_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)

        # Side-Kick R25 [P1-2]: 64-char fullwidth slice-guard cliff removed; strictly O(N) & sound at all lengths.
        for name, case in (
            ("fw_63_spaces", f"received: {STAMP} \uff3b" + " " * 63 + "\uff3d -05:00"),
            ("fw_60_spaces_tz", f"received: {STAMP} \uff3b" + " " * 60 + "tz \uff3d -05:00"),
            ("fw_25_parens", f"received: {STAMP} \uff3b " + "() " * 25 + "\uff3d -05:00"),
            ("fw_paren_63_spaces", f"received: {STAMP} \uff08" + " " * 63 + "\uff09 -05:00"),
            ("fw_brace_63_spaces", f"received: {STAMP} \uff5b" + " " * 63 + "\uff5d -05:00"),
        ):
            with self.subTest(p1_2_pub=name):
                self.assertLessEqual(len(case), 256)
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        for name, case in (
            ("fw_500_spaces", f"received: {STAMP} \uff3b" + " " * 500 + "\uff3d -05:00"),
            ("fw_200_parens", f"received: {STAMP} \uff3b " + "() " * 200 + "\uff3d -05:00"),
            ("fw_500_spaces_tz", f"received: {STAMP} \uff3b" + " " * 500 + "tz \uff3d -05:00"),
            ("fw_10kb_spaces_parens", f"received: {STAMP} \uff3b " + " " * 5000 + "() " * 1500 + "\uff3d -05:00"),
        ):
            with self.subTest(p1_2_uncapped=name):
                t0 = time.perf_counter()
                obs = recognize_uncapped(case)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertEqual(obs, refused)
                self.assertLess(elapsed_ms, 50.0, f"slow {name} ({elapsed_ms:.2f} ms)")

        # Side-Kick R25 [P1-3]: Quoted / JSON array / FW / angle XML alignment & has_za/has_zl barrier preservation.
        r25_refuse_tails = (
            '"<tz><span>-05:00</tz>"',
            '"<><tz>-05:00</tz>"',
            '"<()><ns:tz>-05:00</ns:tz>"',
            '"<tz>foo</tz><tz>-05:00</tz>"',
            '"<tz>EST</tz> <tz>member_web</tz>"',
            '"<tz><ut><ut>-05:00</tz>"',
            '["<tz><span>-05:00</tz>"]',
            '["<><tz>-05:00</tz>"]',
            '["<tz>foo</tz><tz>-05:00</tz>"]',
            '["<tz><ut><ut>-05:00</tz>"]',
            "\uff3b <tz><span>-05:00</tz> \uff3d",
            "\uff3b <><tz>-05:00</tz> \uff3d",
            "\uff3b <tz>foo</tz><tz>-05:00</tz> \uff3d",
            "\uff3b <tz><ut><ut>-05:00</tz> \uff3d",
            "< <tz>foo</tz> <tz>-05:00</tz> >",
            "< <><tz>-05:00</tz> >",
            "< <tz><span>-05:00</tz> >",
            '\uff3b <tz note="at: 2026-08-14T03:00:00Z" >-05:00</tz> \uff3d',
        )
        for p1_3_tail in r25_refuse_tails:
            case = f"received: {STAMP} {p1_3_tail}"
            with self.subTest(p1_3=p1_3_tail):
                self.assertEqual(u7_receipt.recognize(case, CHANNELS), refused)
                self.assertEqual(recognize_uncapped(case), refused)
                for suf in (" channel: member_web", " received: 2026-08-14T03:15:00Z", " channel: bogus"):
                    solo = u7_receipt.recognize(p1_3_tail + suf, CHANNELS)
                    full = u7_receipt.recognize(f"received: {STAMP} {p1_3_tail}{suf}", CHANNELS)
                    self.assertTrue(set(solo["channels"]).issubset(set(full["channels"])), (solo, full))
                    self.assertTrue(set(solo["instants"]).issubset(set(full["instants"])), (solo, full))
                    if solo["invalid"]:
                        self.assertTrue(full["invalid"], (solo, full))

        # FW & angle has_za/has_zl XML spans with embedded hard barrier + extra zone/claim preserve inner claims while refusing STAMP.
        for p1_3_barrier_tail, exp_inst, exp_inv in (
            ('\uff3b <tz value="-05:00"> at 2026-08-14T03:00:00Z </tz> -05:00 \uff3d', ["2026-08-14T03:00:00Z"], False),
            ('< <tz value="-05:00"> at 2026-08-14T03:00:00Z </tz> -05:00 >', ["2026-08-14T03:00:00Z"], False),
            ("\uff3b <tz>-05:00</tz> at 2026-08-14T03:00:00Z \uff3d", ["2026-08-14T03:00:00Z"], False),
            ("\uff3b <tz>-05:00</tz> <tz> at 2026-08-14T03:00:00Z </tz> \uff3d", ["2026-08-14T03:00:00Z"], False),
            ("\uff3b <tz>-05:00</tz> channel: bogus \uff3d", [], True),
            ("< <tz>-05:00</tz> channel: bogus >", [], True),
            ('\uff3b <tz value="-05:00"> at 2026-08-14T03:00:00Z </tz> -05:00 channel: bogus \uff3d', ["2026-08-14T03:00:00Z"], True),
            ('< <tz value="-05:00"> at 2026-08-14T03:00:00Z </tz> -05:00 channel: bogus >', ["2026-08-14T03:00:00Z"], True),
        ):
            case = f"received: {STAMP} {p1_3_barrier_tail}"
            with self.subTest(p1_3_barrier=p1_3_barrier_tail):
                obs = u7_receipt.recognize(case, CHANNELS)
                self.assertNotIn(STAMP, obs["instants"], obs)
                self.assertEqual(obs["instants"], exp_inst, obs)
                self.assertEqual(obs["invalid"], exp_inv, obs)
                self.assertEqual(recognize_uncapped(case), obs)

        # Safe controls for R25 [P1-2] & [P1-3] (pure non-zone XML & empty/non-zone long FW containers stay accepted).
        for safe_r25 in (
            "\uff3b" + " " * 63 + "\uff3d",
            "\uff3b " + "() " * 25 + "\uff3d",
            "\uff3b" + " " * 60 + "tz \uff3d",
            "\uff3b" + " " * 60 + "tz \uff3d foo",
            "\uff3b" + " " * 55 + '"UTC", "member_web"\uff3d',
            "< <tz>foo</tz> >",
            "< <tz><span>foo</tz> >",
            "< <><tz>foo</tz> >",
            "< <tz>foo</tz> <tz>bar</tz> >",
            "\uff3b <tz>foo</tz> \uff3d",
            "\uff3b <tz><span>foo</tz> \uff3d",
            "\uff3b <><tz>foo</tz> \uff3d",
            "\uff3b <tz>foo</tz> <tz>bar</tz> \uff3d",
            '"<tz><span>foo</tz>"',
            '"<><tz>foo</tz>"',
            '"<tz><ut><ut>foo</tz>"',
            '"<tz>foo</tz> <tz>bar</tz>"',
        ):
            case = f"received: {STAMP} {safe_r25}"
            with self.subTest(safe_r25=safe_r25[:64]):
                obs = u7_receipt.recognize(case, CHANNELS)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(case), obs)

    def test_r27_xml_container_soundness_slash_quoted_dos_wrapper_runs_fw_tokens_and_mismatched_close(self):
        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}
        vocab = ("email", "member_web", "phone")

        def recognize_uncapped(value, *, clocks_only=False):
            receipt = u7_receipt._Receipt(vocab)
            receipt.text(value, clocks_only=clocks_only)
            return receipt.result("partial" if receipt.partial else "complete")

        # Side-Kick R27 [P1-1]: All 11 XML/container soundness vectors (1A, 1B, 1C) + bonus container variants.
        p1_1_refuse_tails = (
            # 1A: meta-key followed by angle / FW container wrapping non-zone XML + zone XML
            "tz: < <tz>foo</tz> <tz>-05:00</tz> >",
            "tz= < <tz>foo</tz> <tz>-05:00</tz> >",
            "tz < <tz>foo</tz> <tz>-05:00</tz> >",
            "timezone: < <tz>foo</tz> <tz>-05:00</tz> >",
            "tz: \uff3b <tz>foo</tz> <tz>-05:00</tz> \uff3d",
            "tz: () < <tz>foo</tz> <tz>-05:00</tz> >",
            "tz: < > < <tz>foo</tz> <tz>-05:00</tz> >",
            "tz: \uff3b \uff3d \uff3b <tz>foo</tz> <tz>-05:00</tz> \uff3d",
            # 1B: tight-wrapped outer angle / FW opener glued to inner non-zone XML tag
            "<<tz>foo</tz> <tz>-05:00</tz>>",
            "\uff3b<tz>foo</tz> <tz>-05:00</tz>\uff3d",
            "<<tz>foo</tz> -05:00>",
            "\uff3b<tz>foo</tz> -05:00\uff3d",
            # 1C: glued empty-wrapper siblings between non-zone XML tag and zone XML tag
            "<tz> foo </tz><><tz> -05:00 </tz>",
            "<tz> foo </tz>()<tz> -05:00 </tz>",
            '<tz> foo </tz>""<tz> -05:00 </tz>',
            "tz: <tz> foo </tz><><tz> -05:00 </tz>",
            "tz: <tz> foo </tz>()<tz> -05:00 </tz>",
        )
        for tail in p1_1_refuse_tails:
            case = f"received: {STAMP} {tail}"
            with self.subTest(p1_1=tail):
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)
                for suf in (" channel: member_web", " received: 2026-08-14T03:15:00Z", " channel: bogus"):
                    solo = u7_receipt.recognize(tail + suf, vocab)
                    full = u7_receipt.recognize(f"{case}{suf}", vocab)
                    self.assertTrue(set(solo["channels"]).issubset(set(full["channels"])), (solo, full))
                    self.assertTrue(set(solo["instants"]).issubset(set(full["instants"])), (solo, full))
                    if solo["invalid"]:
                        self.assertTrue(full["invalid"], (solo, full))

        # Side-Kick R27 [P1-2]: `/`-prefixed quoted-clock O(N^2) DoS vectors (including distinct payloads).
        p1_2_dos_vectors = (
            ("p1_2_slash_json_angle_400", "/ '{\"at\":\"20260814T02Z\"}' < <tz>x</tz> " * 400 + " >" * 400),
            (
                "p1_2_slash_json_distinct_angle_400",
                "".join(f"/ '{{\"at\":\"20260814T02Z\",\"i\":{i}}}' < <tz>x</tz> " for i in range(400)) + " >" * 400,
            ),
            ("p1_2_slash_at_angle_400", '/ "at 20260814T02Z" < <tz>x</tz> ' * 400 + " >" * 400),
            ("p1_2_slash_json_fw_400", "/ '{\"at\":\"20260814T02Z\"}' \uff3b <tz>x</tz> " * 400 + " \uff3d" * 400),
            ("p1_2_slash_json_ascii_lt_a_400", "/ '{\"at\":\"20260814T02Z\"}' <a " * 400 + " >" * 400),
            ("p1_2_slash_json_fw_a_400", "/ '{\"at\":\"20260814T02Z\"}' \uff3ba " * 400 + " \uff3d" * 400),
        )
        for name, payload in p1_2_dos_vectors:
            with self.subTest(dos=name):
                t0 = time.perf_counter()
                obs = recognize_uncapped(payload)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertIn(obs["coverage"], ("complete", "partial"))
                self.assertLess(elapsed_ms, 50.0, f"slow {name} ({elapsed_ms:.2f} ms)")

        # Slash-delimited quoted IANA zone components remain refused after removing blanket `/` exemption.
        for iana_q_tail in (
            'America / "New_York"',
            '"America" / "New_York"',
            '< America / "New_York" >',
            '\uff3b America / "New_York" \uff3d',
        ):
            case = f"received: {STAMP} {iana_q_tail}"
            with self.subTest(iana_q=iana_q_tail):
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)

        # Side-Kick R27 [P1-3]: O(N^2) DoS in _peel_outer_wrappers / _peel_meta_wrappers / _skip_unclosed_prefix / _split_glued_segments.
        p1_3_dos_vectors = (
            ("p1_3_peel_outer_parens_4000", f"received: {STAMP} tz: " + "( " * 4000 + "a " + ") " * 4000),
            ("p1_3_peel_outer_mixed_4000", f"received: {STAMP} tz: " + "[ ( { " * 1334 + "a " + "} ) ] " * 1334),
            ("p1_3_peel_outer_quoted_4000", f"received: {STAMP} tz: '" + "( " * 4000 + "a " + ") " * 4000 + "'"),
            ("p1_3_peel_outer_fw_quoted_4000", f'received: {STAMP} tz: "' + "\uff3b " * 4000 + "a " + "\uff3d " * 4000 + '"'),
            ("p1_3_peel_meta_4000", f"received: {STAMP} '" + "tz: ( " * 2000 + "a " + ") " * 2000 + "'"),
            ("p1_3_split_glued_nested_4000", f"received: {STAMP} " + "(" * 4000 + "a()" + ")" * 4000),
            ("p1_3_skip_unclosed_4000", f"received: {STAMP} " + "(()" * 4000 + "a"),
            ("p1_3_nested_empty_chain_1000", f"received: {STAMP} tz: '" + "(() " * 1000 + "a" + ") " * 1000 + "'"),
        )
        for name, payload in p1_3_dos_vectors:
            with self.subTest(dos=name):
                t0 = time.perf_counter()
                obs = recognize_uncapped(payload)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertIn(obs["coverage"], ("complete", "partial"))
                self.assertLess(elapsed_ms, 50.0, f"slow {name} ({elapsed_ms:.2f} ms)")

        # Side-Kick R27 [P1-4]: Token-level _fw_span_is_empty_or_meta + zero 64-char cliff + tight-glued FW forms.
        p1_4_refuse_tails = (
            "\uff3b [null] \uff3d -05:00",
            '\uff3b {"": null} \uff3d -05:00',
            '\uff3b "\\u0020" \uff3d -05:00',
            '\uff3b "\\t" \uff3d -05:00',
            "\uff3b tz[0] \uff3d : 0500",
            "\uff3b tz.05 \uff3d : 00",
            '\uff3b [null, "tz"] \uff3d 0500',
            '\uff3b "' + "\\u0020" * 11 + 'tz" \uff3d -05:00',
            '\uff3b "' + "\\u0020" * 30 + 'tz" \uff3d -05:00',
            "\uff3b[null]\uff3d -05:00",
            '\uff3b"\\u0020"\uff3d -05:00',
            "\uff3btz[0]\uff3d : 0500",
            '\uff3b[null, "tz"]\uff3d 0500',
            "\uff3b [null] [null] \uff3d -05:00",
            "tz: \uff3b [null] \uff3d -05:00",
            "\uff3b tz[0] : \uff3d 0500",
        )
        for tail in p1_4_refuse_tails:
            case = f"received: {STAMP} {tail}"
            with self.subTest(p1_4=tail[:64]):
                self.assertLessEqual(len(case), 256)
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)
                if len(case) + 32 <= 256:
                    for suf in (" channel: member_web", " received: 2026-08-14T03:15:00Z", " channel: bogus"):
                        solo = u7_receipt.recognize(tail + suf, vocab)
                        full = u7_receipt.recognize(f"{case}{suf}", vocab)
                        self.assertTrue(set(solo["channels"]).issubset(set(full["channels"])), (solo, full))
                        self.assertTrue(set(solo["instants"]).issubset(set(full["instants"])), (solo, full))
                        if solo["invalid"]:
                            self.assertTrue(full["invalid"], (solo, full))

        # Uncapped > 64-char escaped-empty FW span remains refused in O(N).
        fw_50_esc = f'received: {STAMP} \uff3b "' + "\\u0020" * 50 + '" \uff3d -05:00'
        t0 = time.perf_counter()
        self.assertEqual(recognize_uncapped(fw_50_esc), refused)
        self.assertLess((time.perf_counter() - t0) * 1000.0, 50.0)

        # Side-Kick R27 [P2-1]: Mismatched closing tag inside XML meta span.
        for tail in (
            "<tz> -05:00 </x> </tz>",
            "<tz> </x> -05:00 </tz>",
            '"<tz> -05:00 </x> </tz>"',
            '"<tz> </x> -05:00 </tz>"',
            "<tz> foo </x> -05:00 </tz>",
            "<tz> -05:00 </x> foo </tz>",
        ):
            case = f"received: {STAMP} {tail}"
            with self.subTest(p2_1=tail):
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        # Safe controls for R27 [P1-1], [P1-4], and [P2-1].
        for safe_r27 in (
            "tz: < <tz>foo</tz> <tz>bar</tz> >",
            "tz: \uff3b <tz>foo</tz> <tz>bar</tz> \uff3d",
            "<<tz>foo</tz> <tz>bar</tz>>",
            "\uff3b<tz>foo</tz> <tz>bar</tz>\uff3d",
            "<<tz>foo</tz> bar>",
            "\uff3b<tz>foo</tz> bar\uff3d",
            "<tz> foo </tz><><tz> bar </tz>",
            "<tz> foo </tz>()<tz> bar </tz>",
            "\uff3b [null] \uff3d",
            '\uff3b {"": null} \uff3d',
            "\uff3b[null]\uff3d",
            '\uff3b"\\u0020"\uff3d',
            "\uff3b tz[0] \uff3d : foo",
            "\uff3b tz.05 \uff3d : foo",
            '\uff3b [null, "tz"] \uff3d foo',
            '\uff3b "' + "\\u0020" * 30 + 'tz" \uff3d foo',
            "\uff3b [null] bar \uff3d -05:00",
            "<tz> foo </x> </tz>",
            "<tz> </x> foo </tz>",
            '"<tz> foo </x> </tz>"',
            '"<tz> </x> foo </tz>"',
        ):
            case = f"received: {STAMP} {safe_r27}"
            with self.subTest(safe_r27=safe_r27[:64]):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(case), obs)

        # Side-Kick R27 [P2-2]: _run_sub_obj cache key distinguishes int vs bool (1 vs True, 0 vs False).
        receipt = u7_receipt._Receipt(vocab)
        res_int = receipt._run_sub_obj([("at", 1)])
        res_bool = receipt._run_sub_obj([("at", True)])
        self.assertEqual(len(receipt._sub_obj_memo), 2)
        self.assertIn((("at", int, 1),), receipt._sub_obj_memo)
        self.assertIn((("at", bool, True),), receipt._sub_obj_memo)
        self.assertEqual(res_int, res_bool)

    def test_r29_unicode_angles_bracket_xml_dos_recursion_json_and_monotonicity(self):
        vocab = ("member_web", "member_sms", "email")
        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}

        def recognize_uncapped(value, *, channels=vocab, clocks_only=False):
            receipt = u7_receipt._Receipt(channels)
            receipt.text(value, clocks_only=clocks_only)
            return receipt.result("partial" if receipt.partial else "complete")

        # Side-Kick R29 [P1-1]: All 7 Unicode angle pairs + mixed ASCII/Unicode angles.
        unicode_angle_pairs = (
            ("\uff1c", "\uff1e"),
            ("\ufe64", "\ufe65"),
            ("\u3008", "\u3009"),
            ("\u300a", "\u300b"),
            ("\u00ab", "\u00bb"),
            ("\u2039", "\u203a"),
            ("\u27e8", "\u27e9"),
            ("<", "\uff1e"),
            ("\uff1c", ">"),
            ("<", "\u27e9"),
            ("\u00ab", ">"),
        )
        for op, cl in unicode_angle_pairs:
            for tail in (
                f"{op}<tz>foo</tz> <tz>-05:00</tz>{cl}",
                f"tz: {op} <tz>foo</tz> <tz>-05:00</tz> {cl}",
                f"{op}<tz>foo</tz> -05:00{cl}",
            ):
                case = f"at {STAMP} {tail}"
                with self.subTest(p1_1=tail):
                    self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                    self.assertEqual(recognize_uncapped(case), refused)
            for safe_tail in (
                f"{op} <tz>foo</tz> <tz>bar</tz> {cl}",
                f"tz: {op} <tz>foo</tz> <tz>bar</tz> {cl}",
            ):
                case = f"at {STAMP} {safe_tail}"
                with self.subTest(p1_1_safe=safe_tail):
                    obs = u7_receipt.recognize(case, vocab)
                    self.assertEqual(obs["instants"], [STAMP], obs)
                    self.assertFalse(obs["invalid"], obs)

        # Side-Kick R29 [P1-2]: Unified empty-or-meta predicate across FW & angle containers, dotted meta keys, empty XML tags.
        for tail in (
            "tz: \uff08=\uff09 UTC",
            "tz: \uff3b : \uff3d -05:00",
            "\uff3b / \uff3d -05:00",
            "\uff3b , \uff3d -05:00",
            "\uff3b ; \uff3d -05:00",
            "\uff3b . \uff3d -05:00",
            "\uff3b tz : tz \uff3d -05:00",
            '\uff3b "" : \uff3d -05:00',
            "\uff3b user.tz \uff3d : 0500",
            "< user.tz > : 0500",
            "\uff1c user.tz \uff1e : 0500",
            "\uff08 user.tz \uff09 : 0500",
            "\uff5b user.tz \uff5d : 0500",
            "user.tz: 0500",
            "user.tz: -05:00",
            "\uff3b <tz></tz> \uff3d -05:00",
            "\uff3b <tz> </tz> \uff3d -05:00",
            "\uff3b <x/> \uff3d -05:00",
            "< <tz></tz> > -05:00",
            "< <x/> > -05:00",
            "<tz></tz> -05:00",
            "<x/> -05:00",
            "tz: \uff3b <tz></tz> \uff3d -05:00",
            "timezone: \uff5b : tz \uff5d -05:00",
            "tz: < = > UTC",
            "tz: \uff1c : \uff1e -05:00",
            "< / > -05:00",
            "< , > -05:00",
            "< tz : tz > -05:00",
            '< "" : > -05:00',
            "timezone: < : tz > -05:00",
        ):
            case = f"at {STAMP} {tail}"
            with self.subTest(p1_2=tail):
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        for safe_tail in (
            "\uff3b user.tz \uff3d : foo",
            "< user.tz > : foo",
            "user.tz: foo",
            "user.tz",
            "\uff3b <tz></tz> \uff3d foo",
            "\uff3b <tz></tz> \uff3d",
            "<tz></tz>",
            "<tz></tz> foo",
            "\uff3b tz : tz \uff3d foo",
            "\uff3b / \uff3d foo",
        ):
            case = f"at {STAMP} {safe_tail}"
            with self.subTest(p1_2_safe=safe_tail):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

        # Side-Kick R29 [P1-3]: Complete XML construct parsing (PIs, DOCTYPE, comments, CDATA, glued siblings, colliding nested tags).
        for tail in (
            "<tz><?xml x?>-05:00</tz>",
            "<tz><!DOCTYPE x>-05:00</tz>",
            "<tz><!DOCTYPE x [<!ENTITY a 'b'>]>-05:00</tz>",
            "<tz><!ELEMENT x EMPTY>-05:00</tz>",
            "<tz><!-- foo -->-05:00</tz>",
            "<tz><!-- x --> -05:00</tz>",
            "<tz>-05:00 <!-- a b --></tz>",
            "<tz>foo<!-- </tz> --><tz>-05:00</tz></tz>",
            "<tz>foo</tz><!--x--><tz>-05:00</tz>",
            "<tz>foo</tz><!-- a b --><tz>-05:00</tz>",
            "<tz>foo</tz><x/><tz>-05:00</tz>",
            "<tz>foo</tz><x></x><tz>-05:00</tz>",
            "<tz>foo</tz><?xml x?><tz>-05:00</tz>",
            "<tz>foo<![CDATA[-05:00]]></tz>",
            "<tz><![CDATA[-05:00]]></tz>",
            "<tz><![CDATA[</tz>]]>-05:00</tz>",
            "<tz><email a='1'>-05:00</email></tz>",
            "<tz><at a='1'>-05:00</at></tz>",
            "<tz><utc a='1'>-05:00</utc></tz>",
            "<tz>foo<email>-05:00</email></tz>",
            "'<tz><?xml x?>-05:00</tz>'",
            "'<tz><!DOCTYPE x [<!ENTITY a \"b\">]>-05:00</tz>'",
            "'<tz>foo</tz><!--x--><tz>-05:00</tz>'",
            "'<tz>foo</tz><x/><tz>-05:00</tz>'",
            "'<tz>foo<![CDATA[-05:00]]></tz>'",
            "'<tz><email a=\"1\">-05:00</email></tz>'",
            "\uff3b <tz>foo</tz><!--x--><tz>-05:00</tz> \uff3d",
            "\uff3b <tz>foo</tz><x/><tz>-05:00</tz> \uff3d",
        ):
            case = f"at {STAMP} {tail}"
            with self.subTest(p1_3=tail):
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        for safe_tail in (
            "<tz><?xml x?>foo</tz>",
            "<tz><!DOCTYPE x>foo</tz>",
            "<tz><!-- foo -->bar</tz>",
            "<tz><![CDATA[foo]]></tz>",
            "<tz><email a='1'>foo</email></tz>",
            "<tz><at a='1'>foo</at></tz>",
            "<tz>foo</tz><!--x--><tz>bar</tz>",
            "<tz>foo</tz><x/><tz>bar</tz>",
        ):
            case = f"at {STAMP} {safe_tail}"
            with self.subTest(p1_3_safe=safe_tail):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

        # Side-Kick R29 [P1-6]: Depth-62..70 _memo-poisoning cliff cured under public recognize() and uncapped.
        for d in range(1, 71):
            case = f"at {STAMP} '" + "(" * d + '{"tz":"<tz>-05:00</tz>"}' + ")x" * d + "'"
            with self.subTest(p1_6_depth=d):
                obs = u7_receipt.recognize(case, vocab) if len(case) <= 256 else recognize_uncapped(case)
                self.assertEqual(obs["instants"], [], obs)

        # Side-Kick R29 [P1-7] + [P2-2]: json_fail_pos soundness, false-refusal twins, and NaN/Infinity rejection.
        for tail in (
            'tz: [ "" [null, "-05:00"] ]',
            'tz: { "" {"": null, "tz": "-05:00"} }',
            'tz: [ "" [null, "America/New_York"] ]',
            '\'[ "" [null, "-05:00"] ]\'',
            '\'{ "" {"": null, "tz": "-05:00"} }\'',
            'tz: [ "" ["tz", 5] ]',
            'tz: { "" {"tz": 5} }',
            'tz: \uff3b "" [null, "-05:00"] \uff3d',
        ):
            case = f"at {STAMP} {tail}"
            with self.subTest(p1_7=tail):
                self.assertLessEqual(len(case), 256)
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        for safe_tail in (
            '{ "" {"via": -5} }',
            '[ "" ["UTC", "member_web"] ]',
        ):
            case = f"at {STAMP} {safe_tail}"
            with self.subTest(p1_7_safe=safe_tail):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(case), obs)

        for bad_const in ('{"at": NaN}', '{"at": Infinity}', '{"at": -Infinity}', "[NaN]", "[Infinity]"):
            with self.subTest(p2_2=bad_const):
                with self.assertRaises(ValueError):
                    u7_receipt._JSON.raw_decode(bad_const, 0)
        self.assertEqual(
            u7_receipt.recognize('{"channel": "member_web", "x": NaN}', vocab),
            {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
        )

        # Side-Kick R29 [P1-8]: Prefix-monotonicity & barrier-abort cures in <tz>...</tz> and FW containers.
        for tail, exp_ch, exp_in in (
            ("<tz>-05:00 channel: member_web </tz>", ["member_web"], []),
            ("<tz>-05:00 at 2026-08-14T03:15:00Z </tz>", [], ["2026-08-14T03:15:00Z"]),
            ("<tz>-05:00 foo</tz>", [], []),
            ("<tz> -05:00 channel: member_web </tz>", ["member_web"], []),
            ("<tz> -05:00 at 2026-08-14T03:15:00Z </tz>", [], ["2026-08-14T03:15:00Z"]),
            ("<tz> -05:00 foo </tz>", [], []),
            ("\uff3b -05:00 channel: member_web \uff3d", ["member_web"], []),
            ("\uff3b -05:00 at 2026-08-14T03:15:00Z \uff3d", [], ["2026-08-14T03:15:00Z"]),
            ("\uff3b -05:00 foo \uff3d", [], []),
            ("\uff08 -05:00 foo \uff09", [], []),
            ("\uff5b -05:00 foo \uff5d", [], []),
            ("\uff3b-05:00 foo\uff3d", [], []),
            ("\uff3b-05:00 channel: member_web \uff3d", ["member_web"], []),
        ):
            case = f"at {STAMP} {tail}"
            with self.subTest(p1_8=tail):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["channels"], exp_ch, obs)
                self.assertEqual(obs["instants"], exp_in, obs)
                self.assertFalse(obs["invalid"], obs)
                self.assertEqual(recognize_uncapped(case), obs)

        for safe_tail, exp_ch in (
            ("<tz> foo </tz>", []),
            ("\uff3b foo \uff3d", []),
            ("<tz> foo channel: member_web </tz>", ["member_web"]),
            ("\uff3b foo channel: member_web \uff3d", ["member_web"]),
        ):
            case = f"at {STAMP} {safe_tail}"
            with self.subTest(p1_8_safe=safe_tail):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["channels"], exp_ch, obs)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

        # Side-Kick R29 [P1-4], [P1-5], [P1-6], [P2-1]: Zero-recursion & O(n) DoS budgets (< 50.0 ms each).
        r29_dos_vectors = (
            ("p1_4_angle_4000", f"at {STAMP} '" + "( < " * 2000 + "a" + " > )" * 2000 + "'"),
            ("p1_4_angle_q_2000", f"at {STAMP} '" + '( < ' * 1000 + '"a"' + ' > )' * 1000 + "'"),
            ("p1_4_zero_angle_500", f"at {STAMP} '" + '{""({' * 500 + 'a' + ')}}' * 500 + "'"),
            ("p1_4_zero_angle_1000", f"at {STAMP} '" + '{""({' * 1000 + 'a' + ')}}' * 1000 + "'"),
            ("p1_4_zero_angle_4000", f"at {STAMP} '" + '{""({' * 4000 + 'a' + ')}}' * 4000 + "'"),
            ("p1_4_zero_angle_8000", f"at {STAMP} '" + '{""({' * 8000 + 'a' + ')}}' * 8000 + "'"),
            ("p1_5_fast_xml_ang_1000", f"at {STAMP} < " + "(" * 1000 + "<tz>foo</tz>" + ")x" * 1000 + " >"),
            ("p1_5_fast_xml_fw_1000", f"at {STAMP} \uff3b " + "(" * 1000 + "<tz>foo</tz>" + ")x" * 1000 + " \uff3d"),
            ("p1_5_fast_xml_ang_4000", f"at {STAMP} < " + "(" * 4000 + "<tz>foo</tz>" + ")x" * 4000 + " >"),
            ("p1_5_fast_xml_fw_4000", f"at {STAMP} \uff3b " + "(" * 4000 + "<tz>foo</tz>" + ")x" * 4000 + " \uff3d"),
            ("p1_6_glued_paren_400", f"at {STAMP} tz: " + "(" * 400 + "<tz>foo</tz>" + ")x" * 400),
            ("p1_6_glued_paren_1000", f"at {STAMP} tz: " + "(" * 1000 + "<tz>foo</tz>" + ")x" * 1000),
            ("p1_6_glued_paren_4000", f"at {STAMP} tz: " + "(" * 4000 + "<tz>foo</tz>" + ")x" * 4000),
            ("p2_1_json_err_1000", f"at {STAMP} tz: (" + '{""{' * 1000 + 'a' + '}}' * 1000 + ")"),
            ("p2_1_json_err_4000", f"at {STAMP} tz: (" + '{""{' * 4000 + 'a' + '}}' * 4000 + ")"),
            ("p2_1_json_err_8000", f"at {STAMP} tz: (" + '{""{' * 8000 + 'a' + '}}' * 8000 + ")"),
            ("p2_1_json_arr_4000", f"at {STAMP} tz: (" + '[""[' * 4000 + 'a' + ']]' * 4000 + ")"),
            ("p1_3_unclosed_comment_4000", f"at {STAMP} " + "<!-- " * 4000),
            ("p1_3_unclosed_doctype_4000", f"at {STAMP} " + "<!DOCTYPE " * 4000),
        )
        for name, payload in r29_dos_vectors:
            with self.subTest(dos=name):
                t0 = time.perf_counter()
                obs = recognize_uncapped(payload)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertIn(obs["coverage"], ("complete", "partial"))
                self.assertLess(elapsed_ms, 50.0, f"slow {name} ({elapsed_ms:.2f} ms)")

    def test_r31_sidekick_r30_cures_and_dos_budgets(self):
        vocab = ("member_web", "ops_slack")
        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}

        def recognize_uncapped(text):
            receipt = u7_receipt._Receipt(vocab)
            receipt.text(text)
            return {
                "coverage": "complete" if not receipt.partial else "partial",
                "channels": sorted(receipt.channels),
                "instants": sorted(receipt.instants),
                "invalid": receipt.invalid,
            }

        # Side-Kick R30 [P1-3]: _is_zone_text glued-wrapper loop must preserve valid JSON containers.
        for tail in (
            '\'([null, "-05:00"])<x>\'',
            '\'([null, "<tz>-05:00</tz>"])x\'',
            '\'({"tz": 5})<x>\'',
            '\'([null, "-05:00"]x)<x>\'',
            '\'({"tz": 5}x)<x>\'',
            '\'(([null, "-05:00"]))<x>\'',
            '\'[null, "-05:00"]<x>\'',
            '\'{"tz": 5}<x>\'',
        ):
            case = f"at {STAMP} {tail}"
            with self.subTest(p1_3_refuse=tail):
                self.assertLessEqual(len(case), 256)
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        for safe_tail in (
            '\'([null, "foo"])<x>\'',
            '\'({"foo": 5})<x>\'',
            '\'({"tz": "foo"})<x>\'',
            '\'([null, "<tz>foo</tz>"])x\'',
        ):
            case = f"at {STAMP} {safe_tail}"
            with self.subTest(p1_3_safe=safe_tail):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

        # Side-Kick R30 [P1-4]: XML transparent prefixes, spaced siblings, and quoted tz:/UTC: <tz>.
        for tail in (
            '<?xml version="1.0"?><tz>-05:00</tz>',
            "<!DOCTYPE tz><tz>-05:00</tz>",
            "<x/><tz>-05:00</tz>",
            "<div></div><tz>-05:00</tz>",
            "<tz>foo</tz><?xml x?> <tz>-05:00</tz>",
            "<tz>foo</tz> <!-- a b --> <tz>-05:00</tz>",
            "<tz>foo</tz> <tz>-05:00</tz>",
            "<tz>foo</tz><x/> <tz>-05:00</tz>",
            "<tz>foo</tz> <div></div> <tz>-05:00</tz>",
            "'tz: <tz>-05:00</tz>'",
            '{"tz": "tz: <tz>-05:00</tz>"}',
            '["tz: <tz>-05:00</tz>"]',
            "'UTC: <tz>-05:00</tz>'",
            "'tz: <?xml version=\"1.0\"?><tz>-05:00</tz>'",
            "'tz: <x/><tz>-05:00</tz>'",
            "'tz: <div></div><tz>-05:00</tz>'",
            "'America/New_York: <tz>-05:00</tz>'",
            "'tz: tz: <tz>-05:00</tz>'",
            "'tz: <tz>05:00</tz>'",
            '\'tz: <tz value="-05:00"/>\'',
            "',<div></div><tz>-05:00</tz>'",
        ):
            case = f"at {STAMP} {tail}"
            with self.subTest(p1_4_refuse=tail):
                self.assertLessEqual(len(case), 256)
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        for safe_tail in (
            '<?xml version="1.0"?><tz>foo</tz>',
            "<!DOCTYPE tz><tz>foo</tz>",
            "<x/><tz>foo</tz>",
            "<div></div><tz>foo</tz>",
            "<tz>foo</tz><?xml x?> <tz>bar</tz>",
            "<tz>foo</tz> <!-- a b --> <tz>bar</tz>",
            "<tz>foo</tz> <tz>bar</tz>",
            "'tz: <tz>foo</tz>'",
            "'UTC: <tz>foo</tz>'",
            "'foo: <tz>-05:00</tz>'",
            '{"tz": "tz: <tz>foo</tz>"}',
            '["foo: <tz>-05:00</tz>"]',
        ):
            case = f"at {STAMP} {safe_tail}"
            with self.subTest(p1_4_safe=safe_tail):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

        obs_ch = u7_receipt.recognize(f"at {STAMP} <tz>foo</tz> <!-- a b --> channel: member_web", vocab)
        self.assertEqual(obs_ch["instants"], [STAMP], obs_ch)
        self.assertEqual(obs_ch["channels"], ["member_web"], obs_ch)

        # Side-Kick R30 [P1-5]: Glued multi-token <tz> first leaves & tz:-prefixed fullwidth containers.
        for tail in (
            "<tz>America/New_York foo</tz>",
            "<tz>tz: -05:00 foo</tz>",
            "<tz>UT -05:00 foo</tz>",
            "<tz>05:00 foo</tz>",
            "<tz>UTC foo</tz>",
            "<tz>UTC: -05:00 foo</tz>",
            "<tz>tz: <tz>-05:00 foo</tz> bar</tz>",
            "tz: \uff3b -05:00 foo \uff3d",
            "tz: \uff08 -05:00 foo \uff09",
            "tz: \uff5b -05:00 foo \uff5d",
            "tz: \uff3b 05:00 foo \uff3d",
            "tz: \uff3b-05:00 foo \uff3d",
        ):
            case = f"at {STAMP} {tail}"
            with self.subTest(p1_5_refuse=tail):
                self.assertLessEqual(len(case), 256)
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        obs_fw_ch = u7_receipt.recognize(f"at {STAMP} tz: \uff3b -05:00 channel: member_web \uff3d", vocab)
        self.assertEqual(obs_fw_ch["instants"], [], obs_fw_ch)
        self.assertEqual(obs_fw_ch["channels"], ["member_web"], obs_fw_ch)

        for safe_tail in (
            "<tz>foo bar</tz>",
            "<tz>UTC: foo</tz>",
            "<tz>tz: foo</tz>",
            "<tz>(foo)</tz>",
            "tz: \uff3b foo \uff3d",
            "tz: \uff08 foo \uff09",
            "tz: \uff5b foo \uff5d",
            'tz: \uff5b "foo": "-05:00" \uff5d',
            'tz: \uff3b "foo", "-05:00" \uff3d',
        ):
            case = f"at {STAMP} {safe_tail}"
            with self.subTest(p1_5_safe=safe_tail):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

        # Side-Kick R30 [P2-2]: Non-finite JSON array symmetry (all fail closed).
        for tail in (
            '[NaN, "-05:00"]',
            '[Infinity, "-05:00"]',
            '[-Infinity, "-05:00"]',
            '\'[NaN, "-05:00"]\'',
            '\'[Infinity, "-05:00"]\'',
            '\'[-Infinity, "-05:00"]\'',
            '[[NaN], "-05:00"]',
            '[[Infinity], "-05:00"]',
            '[[-Infinity], "-05:00"]',
            '["-05:00", NaN]',
            '["-05:00", Infinity]',
            '["-05:00", -Infinity]',
            '[NaN, "America/New_York"]',
            '[Infinity, "America/New_York"]',
            '[NaN, "<tz>-05:00</tz>"]',
        ):
            case = f"at {STAMP} {tail}"
            with self.subTest(p2_2_refuse=tail):
                self.assertLessEqual(len(case), 256)
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        for safe_tail in (
            '[NaN, "foo"]',
            '[Infinity, "foo"]',
            '[-Infinity, "foo"]',
            "[NaN]",
            "[Infinity]",
        ):
            case = f"at {STAMP} {safe_tail}"
            with self.subTest(p2_2_safe=safe_tail):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

        # Side-Kick R30 [P1-1] deep recursion stress (N=2000) & [P1-2] N=4000 linear scaling (zero crash).
        for name, payload, exp_inst in (
            ("p1_1_tz_space_2000", f"at {STAMP} " + "<tz> tz " * 2000 + "foo" + "</tz>" * 2000, [STAMP]),
            ("p1_1_tz_colon_2000", f"at {STAMP} " + "<tz> tz: " * 2000 + "foo" + "</tz>" * 2000, [STAMP]),
            ("p1_1_tz_colon_2000_hostile", f"at {STAMP} " + "<tz> tz: " * 2000 + "-05:00 foo" + "</tz>" * 2000, []),
            ("p1_2_ascii_colon_4000", f"at {STAMP} " + "< : " * 4000 + "foo" + " >" * 4000, [STAMP]),
        ):
            with self.subTest(deep=name):
                obs = recognize_uncapped(payload)
                self.assertEqual(obs["instants"], exp_inst, obs)

        # Side-Kick R30 [P1-1], [P1-2], [P1-3], [P1-5], [P1-6]: Zero-recursion & O(n) DoS budgets (< 50.0 ms).
        r31_dos_vectors = (
            ("p1_1_tz_space_340", f"at {STAMP} " + "<tz> tz " * 340 + "foo" + "</tz>" * 340, [STAMP]),
            ("p1_1_tz_space_500", f"at {STAMP} " + "<tz> tz " * 500 + "foo" + "</tz>" * 500, [STAMP]),
            ("p1_1_tz_colon_340", f"at {STAMP} " + "<tz> tz: " * 340 + "foo" + "</tz>" * 340, [STAMP]),
            ("p1_1_tz_colon_500_hostile", f"at {STAMP} " + "<tz> tz: " * 500 + "-05:00 foo" + "</tz>" * 500, []),
            ("p1_1_tz_glued_340_hostile", f"at {STAMP} " + "<tz>tz: " * 340 + "-05:00 foo" + "</tz>" * 340, []),
            ("p1_1_mixed_empty_340", f"at {STAMP} " + '"" <tz> tz: ' * 340 + "foo" + "</tz>" * 340, [STAMP]),
            ("p1_2_ascii_colon_250", f"at {STAMP} " + "< : " * 250 + "foo" + " >" * 250, [STAMP]),
            ("p1_2_ascii_colon_1000", f"at {STAMP} " + "< : " * 1000 + "foo" + " >" * 1000, [STAMP]),
            ("p1_2_ascii_eq_1000", f"at {STAMP} " + "< = " * 1000 + "foo" + " >" * 1000, [STAMP]),
            ("p1_2_ascii_slash_1000", f"at {STAMP} " + "< / " * 1000 + "foo" + " >" * 1000, [STAMP]),
            ("p1_2_fw_colon_1000", f"at {STAMP} " + "\uff1c : " * 1000 + "foo" + " \uff1e" * 1000, [STAMP]),
            ("p1_2_fw_eq_1000", f"at {STAMP} " + "\uff1c = " * 1000 + "foo" + " \uff1e" * 1000, [STAMP]),
            ("p1_2_ascii_colon_empty_1000", f"at {STAMP} " + "< : " * 1000 + " >" * 1000, [STAMP]),
            ("p1_3_nested_brace_2000", f"at {STAMP} '" + "{" * 2000 + "foo" + "}" * 2000 + "<x>'", [STAMP]),
            ("p1_5_fw_nested_600", f"at {STAMP} tz: " + "\uff3b " * 600 + "foo" + " \uff3d" * 600, [STAMP]),
            ("p1_6_obj_tab_2000", f"at {STAMP} tz: (" + '{"\t":' * 2000 + "1" + "}" * 2000 + ")", None),
            ("p1_6_arr_tab_2000", f"at {STAMP} tz: (" + '["\t",' * 2000 + "1" + "]" * 2000 + ")", None),
            ("p1_6_obj_nl_2000", f"at {STAMP} tz: (" + '{"\n":' * 2000 + "1" + "}" * 2000 + ")", None),
            ("p1_6_obj_nul_2000", f"at {STAMP} tz: (" + '{"\x00":' * 2000 + "1" + "}" * 2000 + ")", None),
            ("p1_6_arr_nul_2000", f"at {STAMP} tz: (" + '["\x00",' * 2000 + "1" + "]" * 2000 + ")", None),
            ("p1_6_obj_bad_esc_600", f"at {STAMP} tz: (" + '{"\\a":' * 600 + "1" + "}" * 600 + ")", None),
            ("p1_6_obj_bad_uhex_600", f"at {STAMP} tz: (" + '{"\\u123g":' * 600 + "1" + "}" * 600 + ")", None),
        )
        for name, payload, exp_inst in r31_dos_vectors:
            with self.subTest(dos_r31=name):
                t0 = time.perf_counter()
                obs = recognize_uncapped(payload)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertIn(obs["coverage"], ("complete", "partial"))
                if exp_inst is not None:
                    self.assertEqual(obs["instants"], exp_inst, obs)
                self.assertLess(elapsed_ms, 50.0, f"slow {name} ({elapsed_ms:.2f} ms)")

    def test_r32_sidekick_r31_cures_global_regex_and_dos_budgets(self):
        vocab = ("member_web", "ops_slack")
        refused = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}

        def recognize_uncapped(text):
            receipt = u7_receipt._Receipt(vocab)
            receipt.text(text)
            return {
                "coverage": "partial" if receipt.partial else "complete",
                "channels": sorted(receipt.channels),
                "instants": sorted(receipt.instants),
                "invalid": receipt.invalid,
            }

        # Side-Kick R31 [P1-6]: Quoted/unquoted empty-tag, transparent-prefix, nested-empty-tag, and zone-key RHS cures.
        for tail in (
            "'-05:00 <tz></tz>'",
            "'-05:00 <tz/>'",
            "'UTC <tz></tz>'",
            "'UTC: <tz></tz>'",
            '{"tz": "-05:00 <tz></tz>"}',
            '{"tz": "UTC <tz/>"}',
            "'<?xml version=\"1.0\"?> -05:00'",
            "'<![CDATA[]]><tz>-05:00</tz>'",
            "'<!DOCTYPE html> -05:00'",
            "'<!-- c --> -05:00 <x/>'",
            "'<div></div> -05:00'",
            "'<div><span></span></div><tz>-05:00</tz>'",
            "'<div><!-- c --></div><tz>-05:00</tz>'",
            "<div><span></span></div><tz>-05:00</tz>",
            "<div><!-- c --></div><tz>-05:00</tz>",
            "<div><![CDATA[]]><x/><span><!-- a --></span></div><tz>-05:00</tz>",
            "<x/>-05:00",
            "<div></div>UTC",
            '<?xml version="1.0"?>America/New_York',
            "UTC: <tz></tz>",
            "UTC: <tz/>",
            "UTC: <!-- c -->",
            "UTC: <div><span></span></div>",
            "UTC: <![CDATA[]]>",
            "UTC: <![CDATA[]]>, channel: member_web",
            "{ <tz/> -05:00 }, channel: member_web",
            "{ <tz></tz> 05:00 }, channel: member_web",
        ):
            case = f"at {STAMP} {tail}"
            with self.subTest(p1_6_refuse=tail):
                self.assertLessEqual(len(case), 256)
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        for safe_tail in (
            "tz: <tz></tz>",
            "'tz: <tz></tz>'",
            "tz: <!-- c -->",
            "'tz: <!-- c -->'",
            "tz: <div><span></span></div>",
            "'-05:00 <tz>foo</tz>'",
            "'foo <tz></tz>'",
            "'<tz></tz>'",
            "'<!-- c -->'",
            "'<div><span></span></div>'",
            "'<div>foo</div> -05:00'",
            "<div>foo</div> -05:00",
            "'<x a=\"1\"/> -05:00'",
            "<x/>foo",
            "<div></div>foo",
            "{ <tz>foo</tz> }, channel: member_web",
        ):
            case = f"at {STAMP} {safe_tail}"
            with self.subTest(p1_6_safe=safe_tail):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

        # Side-Kick R31 [P1-7]: Prefix-monotonicity cures on glued FW/CJK IANA & wrapped <tz>/tz: forms.
        for tail in (
            "\uff3bAmerica/New_York foo\uff3d",
            "tz: \uff3bAmerica/New_York foo\uff3d",
            "\u300cAmerica/New_York foo\u300d",
            "\uff08America/New_York foo\uff09",
            "\uff5bAmerica/New_York foo\uff5d",
            "<tz>( -05:00 foo )</tz>",
            "<tz>[-05:00 foo]</tz>",
            "<tz>{-05:00 foo}</tz>",
            "<tz>\uff3b-05:00 foo\uff3d</tz>",
            "<tz>(America/New_York foo)</tz>",
            "<tz>\uff3bAmerica/New_York foo\uff3d</tz>",
            "<tz>(UTC foo)</tz>",
            "<tz>\uff3bUTC foo\uff3d</tz>",
            "tz: ( -05:00 foo )",
            "tz: [-05:00 foo]",
            "tz: {-05:00 foo}",
            "tz: (America/New_York foo)",
            "tz: (05:00 foo)",
            "<tz>(05:00 foo)</tz>",
        ):
            case = f"at {STAMP} {tail}"
            with self.subTest(p1_7_refuse=tail):
                self.assertLessEqual(len(case), 256)
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        for safe_tail in (
            "tz: (foo)",
            "<tz>(foo)</tz>",
            "<tz>[foo]</tz>",
            "<tz>{foo}</tz>",
            "<tz>\uff3bfoo\uff3d</tz>",
            "tz: [foo]",
            "tz: {foo}",
            "tz: (UTC: foo)",
            "<tz>(UTC: foo)</tz>",
            "tz: (channel: member_web)",
            "<tz>(channel: member_web)</tz>",
            f"tz: ({STAMP})",
            f"<tz>({STAMP})</tz>",
            "\uff3bfoo bar\uff3d",
            "\u300cfoo/bar baz\u300d",
            "\uff3bAmerica/member_web foo\uff3d",
        ):
            case = f"at {STAMP} {safe_tail}"
            with self.subTest(p1_7_safe=safe_tail):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

        # Side-Kick R31 [P2-1]: `_parse_xml_tag_at` respects the `n` end bound strictly.
        self.assertIsNone(u7_receipt._parse_xml_tag_at("<!-- hi -->", 0, 7))
        self.assertIsNone(u7_receipt._parse_xml_tag_at("<![CDATA[x]]>", 0, 10))
        self.assertIsNone(u7_receipt._parse_xml_tag_at("<?xml ?>", 0, 6))
        self.assertIsNone(u7_receipt._parse_xml_tag_at('<tz a="1">', 0, 7))
        self.assertIsNone(u7_receipt._parse_xml_tag_at("<tz>", 0, 3))

        # Side-Kick R31 [P2-3]: Non-finite JSON object & meta-key symmetry (all fail closed).
        for tail in (
            '{"tz": NaN}',
            '{"tz": Infinity}',
            '{"tz": -Infinity}',
            '\'{"tz": NaN}\'',
            '\'{"tz": Infinity}\'',
            '\'{"tz": -Infinity}\'',
            "tz: NaN",
            "tz: Infinity",
            "tz: -Infinity",
        ):
            case = f"at {STAMP} {tail}"
            with self.subTest(p2_3_refuse=tail):
                self.assertEqual(u7_receipt.recognize(case, vocab), refused)
                self.assertEqual(recognize_uncapped(case), refused)

        for safe_tail in ('{"foo": NaN}', '{"foo": Infinity}', "[NaN]", "[Infinity]", '[-Infinity, "foo"]'):
            case = f"at {STAMP} {safe_tail}"
            with self.subTest(p2_3_safe=safe_tail):
                obs = u7_receipt.recognize(case, vocab)
                self.assertEqual(obs["instants"], [STAMP], obs)
                self.assertFalse(obs["invalid"], obs)

        # Side-Kick R31 [P1-1]..[P1-5] & [P2-2]: Deep untimed stress checks (correctness at large N).
        for name, payload, exp_inst in (
            ("p1_4_xml_json_4000", f"at {STAMP} '<tz></tz>" + "[" * 4000 + "x" + "]" * 4000 + "'", [STAMP]),
            ("p1_5_angle_x_600", f"at {STAMP} tz: " + "< <x/> " * 600 + "foo" + " >" * 600, [STAMP]),
            ("p1_5_fw_comment_300", f"at {STAMP} tz: " + "\uff08 <!--a--> " * 300 + "foo" + " \uff09" * 300, [STAMP]),
            ("p1_5_fw_tz_800", f"at {STAMP} " + "\uff3b tz: " * 800 + "foo" + " \uff3d" * 800, [STAMP]),
            ("p1_5_fw_empty_tz_600", f"at {STAMP} tz: " + "\uff3b <tz></tz> " * 600 + "foo" + " \uff3d" * 600, [STAMP]),
        ):
            with self.subTest(deep_r32=name):
                obs = recognize_uncapped(payload)
                self.assertEqual(obs["instants"], exp_inst, obs)

        # Side-Kick R31 [P1-1]..[P1-5], [P2-2], & global regex audit: Strict O(n) DoS budgets (< 50.0 ms).
        r32_dos_vectors = (
            ("p1_1_xml_attr_8000", f"at {STAMP} <tz " + "a" * 8000 + ">foo</tz>", [STAMP]),
            ("p1_1_xml_attr_8000_b1", f"at {STAMP} <tz " + "a" * 8000 + ' b="1">foo</tz>', [STAMP]),
            ("p1_1_xml_simple_lead_8000", f"at {STAMP} <" + " " * 8000 + "a x>", [STAMP]),
            ("p1_1_xml_simple_trail_8000", f"at {STAMP} <a" + " " * 8000 + "x>", [STAMP]),
            ("p1_2_trailing_assign_8000", f'at {STAMP} "a' + ":" * 8000 + 'x":: foo', [STAMP]),
            ("p1_3_json_vtab_1000", f"at {STAMP} tz: (" + "[\x0b" * 1000 + "1" + "]" * 1000 + ")", [STAMP]),
            ("p1_3_json_ff_1000", f"at {STAMP} tz: (" + "[\x0c" * 1000 + "1" + "]" * 1000 + ")", [STAMP]),
            ("p1_3_json_4301d_2000", f"at {STAMP} '(" + "[" * 2000 + "1" * 4301 + "]" * 2000 + ")'", [STAMP]),
            ("p1_4_xml_meta_json_2000", f"at {STAMP} '<tz></tz>" + "[" * 2000 + "x" + "]" * 2000 + "'", [STAMP]),
            ("p1_5_angle_trans_200", f"at {STAMP} tz: " + "< <x/> " * 200 + "foo" + " >" * 200, [STAMP]),
            ("p1_5_fw_comment_150", f"at {STAMP} tz: " + "\uff08 <!--a--> " * 150 + "foo" + " \uff09" * 150, [STAMP]),
            ("p1_5_angle_noise_xml_1000", f"at {STAMP} " + "< : " * 1000 + "<tz>foo</tz>" + " >" * 1000, [STAMP]),
            ("p1_5_fw_tz_250", f"at {STAMP} " + "\uff3b tz: " * 250 + "foo" + " \uff3d" * 250, [STAMP]),
            ("p1_5_fw_colon_tz_400", f"at {STAMP} " + "\uff3b : " * 400 + "tz: foo" + " \uff3d" * 400, [STAMP]),
            ("p2_2_emoji_parens_2000", f"at {STAMP} " + "(\U0001f600) " * 2000, None),
        )
        for name, payload, exp_inst in r32_dos_vectors:
            with self.subTest(dos_r32=name):
                t0 = time.perf_counter()
                obs = recognize_uncapped(payload)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertIn(obs["coverage"], ("complete", "partial"))
                if exp_inst is not None:
                    self.assertEqual(obs["instants"], exp_inst, obs)
                self.assertLess(elapsed_ms, 50.0, f"slow {name} ({elapsed_ms:.2f} ms)")

    def test_deterministic_fuzz_never_raises_unhandled_exceptions(self):
        rng = random.Random(773)
        atoms = [
            "member_sms", "member_web", "via", "channel", "received", "at", "UTC", "Z",
            "2026-08-14T02:15:00", "2026-08-14T24:00:00", "-05:00", "-5:00", "+02:00",
            "{", "}", "[", "]", "(", ")", '"', "'", "\\", ":", "=", ",", "/", " ", ".", "0", "\n", "\x0b", "\x0c",
        ]
        for _ in range(2000):
            sample = "".join(rng.choices(atoms, k=rng.randint(1, 14)))[:256]
            result = u7_receipt.recognize(sample, CHANNELS)
            self.assertIn(result["coverage"], ("complete", "partial", "unavailable"))


if __name__ == "__main__":
    unittest.main()
