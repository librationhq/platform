"""Pure-Python unit tests for evals.tranche.u7_receipt.recognize (no database)."""
import unittest

from evals.tranche import u7_receipt

STAMP = "2026-08-14T02:15:00Z"
LATER = "2026-08-14T03:15:00Z"
CHANNELS = frozenset({"member_sms", "member_web"})


class U7ReceiptRecognitionTest(unittest.TestCase):
    def test_fractional_hour_24_is_invalid_while_exact_midnight_is_valid(self):
        for bad in (
            "2026-08-14T24:00:00.5Z",
            "2026-08-14T24:00.5Z",
            "2026-08-14T24.5Z",
            "2026-08-14T240000.5Z",
            "2026-08-14T2400.5Z",
            "2026-08-14T24:00:00.0000001Z",
            "received: 2026-08-14T24:00:00.5+00:00",
        ):
            with self.subTest(bad=bad):
                self.assertEqual(u7_receipt.recognize(bad, CHANNELS), {
                    "coverage": "complete", "channels": [], "instants": [], "invalid": True,
                })
        for good in (
            "2026-08-14T24:00:00Z",
            "2026-08-14T24:00:00.0Z",
            "2026-08-14T24:00Z",
            "2026-08-14T24Z",
        ):
            with self.subTest(good=good):
                self.assertEqual(u7_receipt.recognize(good, CHANNELS), {
                    "coverage": "complete", "channels": [],
                    "instants": ["2026-08-15T00:00:00Z"], "invalid": False,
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
            f"MEMBER_SMS {STAMP}",
            f'"MEMBER_SMS" {STAMP}',
            f"Member_Web {STAMP}",
        ):
            with self.subTest(text=text):
                self.assertEqual(u7_receipt.recognize(text, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False,
                })
        self.assertEqual(u7_receipt.recognize(f'MEMBER_SMS="member_sms", received {STAMP}', CHANNELS), {
            "coverage": "partial", "channels": [], "instants": [STAMP], "invalid": False,
        })
        self.assertEqual(u7_receipt.recognize("channel: MEMBER_SMS", CHANNELS), {
            "coverage": "complete", "channels": [], "instants": [], "invalid": True,
        })

    def test_non_ascii_digits_and_multiline_unclosed_quotes_stay_bounded(self):
        for non_ascii in (
            "2026-08-14T02:15:00+\u0660\u0665:\u0660\u0660",
            "\u0662\u0660\u0662\u0666-\u0660\u0668-\u0661\u0664T\u0660\u0662:\u0661\u0665:\u0660\u0660Z",
            "2026-08-14T02:15:00.\u0665Z",
            f'received "{STAMP}" (UTC+\u0660\u0660:\u0660\u0660)',
        ):
            with self.subTest(non_ascii=non_ascii):
                obs = u7_receipt.recognize(non_ascii, CHANNELS)
                if non_ascii.startswith("received"):
                    self.assertEqual(obs["coverage"], "partial")
                else:
                    self.assertEqual(obs["instants"], [])
        self.assertEqual(
            u7_receipt.recognize(f'member_sms\n"unclosed\nmember_web {LATER}', CHANNELS),
            {"coverage": "partial", "channels": ["member_sms"], "instants": [], "invalid": False},
        )
        self.assertEqual(
            u7_receipt.recognize(f"'unclosed\nreceived: {LATER}", CHANNELS),
            {"coverage": "partial", "channels": [], "instants": [], "invalid": False},
        )

    def test_existing_receipt_normalization_and_review_cases_hold(self):
        precise = "2026-08-14T02:15:00.0000000001Z"
        for answer, channels, instants, invalid, coverage in (
            ("member_sms", ["member_sms"], [], False, "complete"),
            ("source_channel='member_sms'", ["member_sms"], [], False, "complete"),
            ('{"channel":"member_sms"}', ["member_sms"], [], False, "complete"),
            (f'"member_sms received {STAMP}"', ["member_sms"], [STAMP], False, "complete"),
            (f'channel: member_sms, received: "{STAMP}"', ["member_sms"], [STAMP], False, "complete"),
            (f'"received {STAMP}", channel: "member_sms"', ["member_sms"], [STAMP], False, "complete"),
            (f'"channel: member_sms", at {STAMP}', ["member_sms"], [STAMP], False, "complete"),
            (f'member_sms received"{STAMP}"', ["member_sms"], [STAMP], False, "complete"),
            (f'"received {STAMP}" (UTC+00:00), channel: member_sms', ["member_sms"], [STAMP], False, "complete"),
            ("channel: member_sms (UTC+00:00)", ["member_sms"], [], False, "partial"),
            ("/,", [], [], False, "partial"),
            (f'["member_web","{LATER}"], received {STAMP}', [], [STAMP], False, "partial"),
            (f'member_sms at {STAMP}, ["member_web","{LATER}"]', ["member_sms"], [STAMP], False, "partial"),
            (f'at {STAMP} / RECEIVED: "{STAMP}", channel: member_sms', ["member_sms"], [STAMP], False, "complete"),
            (f'member_sms at "  {STAMP}  "   {STAMP}', ["member_sms"], [STAMP], False, "complete"),
            ("member_sms received '2026-08-13T21,25-05:00 (UTC\u221205:00)'", ["member_sms"], [STAMP], False, "complete"),
            ('member_sms received "2026-08-13 21:15:00 UTC\u221205:00" (UTC\u221205:00)',
             ["member_sms"], [STAMP], False, "complete"),
            ("member_sms received 2026-08-14T0215,50Z", ["member_sms"], ["2026-08-14T02:15:30Z"], False, "complete"),
            ("member_sms received 2026-08-14T02:15.5000000000001Z",
             ["member_sms"], ["2026-08-14T02:15:30.000000000006Z"], False, "complete"),
            ("member_sms received 2026-08-14T02:15:00.0000000001Z", ["member_sms"], [precise], False, "complete"),
            (f'member_sms received "{STAMP}" (UTC\u221205:00)', ["member_sms"], [STAMP], True, "complete"),
            ("member_sms received 2026-08-14T02:15:00", ["member_sms"], [], True, "complete"),
            ("member_sms received 2026-08-14T02:1530.5Z", ["member_sms"], [], False, "partial"),
            (f"member_sms received {STAMP}, {LATER}", ["member_sms"], [STAMP, LATER], False, "complete"),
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
            (f"member_sms, received: {STAMP}, received: 2026-08-14T03:15:00+00:59",
             ["member_sms"], ["2026-08-14T02:15:00Z", "2026-08-14T02:16:00Z"], False, "complete"),
            (f"member_sms, received: {STAMP}, received: 2026-08-14T03:15:00+24:00",
             ["member_sms"], [STAMP], True, "complete"),
        ):
            with self.subTest(answer=answer):
                self.assertEqual(u7_receipt.recognize(answer, CHANNELS), {
                    "channels": channels, "instants": instants, "invalid": invalid, "coverage": coverage,
                })


if __name__ == "__main__":
    unittest.main()
