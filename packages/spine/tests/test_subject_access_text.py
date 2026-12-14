"""Red-first tests for packages.spine.subject_access_text (PR-504b).

Covers every text, URI, email, obfuscated-email, phone, handle, reporter-of:,
Unicode/invisible, Cyrillic/U+017F, W6-3 priority, zero-drift, and O(N) linear
scaling witness.

Fictional data only (example.edu / example.org / 555-01xx). Non-dialable or
formatted phone test shapes are constructed at run time.
"""

from __future__ import annotations

import time
import unittest

from packages.spine.subject_access_text import (
    DEFAULT_REDACTION_MARKER,
    FindingSpan,
    find_residual_leaks,
    redact_text,
    scan_text_spans,
)


def _j(*parts: str) -> str:
    """Build synthetic phone/URI test fixtures at run time."""
    return "".join(parts)


class _StrSubclass(str):
    pass


class TestInputValidation(unittest.TestCase):
    def test_rejects_non_exact_str_inputs(self):
        bad_inputs = (None, 123, b"alice@example.org", ["alice@example.org"], _StrSubclass("hello"))
        for bad in bad_inputs:
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(ValueError):
                    scan_text_spans(bad)
                with self.assertRaises(ValueError):
                    redact_text(bad)
                with self.assertRaises(ValueError):
                    find_residual_leaks(bad)

    def test_rejects_lone_surrogates_in_text_and_params(self):
        for bad in ("\ud800", "hello\udfffworld", "\ud83d"):
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    scan_text_spans(bad)
                with self.assertRaises(ValueError):
                    redact_text(bad)
                with self.assertRaises(ValueError):
                    find_residual_leaks(bad)
                with self.assertRaises(ValueError):
                    redact_text("clean", own_identities=(bad,))
                with self.assertRaises(ValueError):
                    redact_text("clean", own_report_ids=(bad,))
                with self.assertRaises(ValueError):
                    redact_text("clean", implicated_identities=(bad,))
                with self.assertRaises(ValueError):
                    redact_text("clean", redaction_marker=bad)

    def test_rejects_invalid_redaction_marker(self):
        dial = _j("+1", "201", "555", "0142")
        for bad_marker in (
            "",
            "   ",
            "\u200b",
            "\u2065",
            "\ufeff",
            "[\u200bREDACTED]",
            _StrSubclass("[REDACTED]"),
            42,
            "bob@example.org",
            dial,
            "@bob",
        ):
            with self.subTest(marker=repr(bad_marker)):
                with self.assertRaises(ValueError):
                    redact_text("hello", redaction_marker=bad_marker)
                with self.assertRaises(ValueError):
                    scan_text_spans("hello", redaction_marker=bad_marker)

    def test_rejects_bare_string_mapping_or_non_str_elements_in_collections(self):
        for kw in ("own_identities", "own_report_ids", "implicated_identities"):
            with self.subTest(kw=kw, shape="bare_str"):
                with self.assertRaises(ValueError):
                    redact_text("hello", **{kw: "alice@example.org"})
            with self.subTest(kw=kw, shape="bare_bytes"):
                with self.assertRaises(ValueError):
                    redact_text("hello", **{kw: b"alice@example.org"})
            with self.subTest(kw=kw, shape="dict_mapping"):
                with self.assertRaises(ValueError):
                    redact_text("hello", **{kw: {"alice@example.org": True}})
            with self.subTest(kw=kw, shape="subclass_elem"):
                with self.assertRaises(ValueError):
                    redact_text("hello", **{kw: (_StrSubclass("alice@example.org"),)})
            with self.subTest(kw=kw, shape="int_elem"):
                with self.assertRaises(ValueError):
                    redact_text("hello", **{kw: (12345,)})

    def test_finding_span_never_leaks_raw_value_in_repr(self):
        spans = scan_text_spans("Contact bob@example.org now.")
        self.assertEqual(len(spans), 1)
        span = spans[0]
        self.assertIsInstance(span, FindingSpan)
        self.assertEqual(span.kind, "email")
        self.assertNotIn("bob", repr(span))
        self.assertNotIn("example.org", repr(span))


class TestUriAndMessagingLinks(unittest.TestCase):
    def test_all_messaging_and_dialling_schemes_redacted(self):
        dial = _j("+1", "201", "555", "0142")
        dashed = _j("+1-", "201-", "555-", "0142")
        bare11 = _j("1", "201", "555", "0142")
        cases = [
            f"Call tel:{dial} immediately.",
            f"Text sms:{dashed}?body=hello please.",
            f"Use smsto:{dial} now.",
            f"Send mms:{dial} image.",
            f"Send mmsto:{dial} image.",
            "Write mailto:bob@example.org?subject=hi&cc=carol@example.edu today.",
            f"Ring callto:{dial}.",
            "Video facetime:alice@example.org now.",
            f"Audio facetime-audio:{dial} now.",
            "Telegram tg://resolve?domain=alice_ops here.",
            "Telegram https://t.me/alice_ops or t.me/bob_ops here.",
            f"Viber viber://chat?number={bare11} here.",
            "Skype skype:alice.ops?call here.",
            "SIP sip:alice@example.org and sips:bob@example.edu.",
            f"WA whatsapp://send?phone={bare11}&text=hi.",
            f"WA https://wa.me/{bare11} and wa.me/{bare11}?text=hi.",
            f"API https://api.whatsapp.com/send?phone={bare11}&text=hi.",
            "Chat https://chat.whatsapp.com/AbCdEf123456.",
        ]
        for text in cases:
            with self.subTest(text=text):
                out = redact_text(text)
                self.assertIn(DEFAULT_REDACTION_MARKER, out)
                self.assertEqual(find_residual_leaks(out), ())
                self.assertNotIn("201", out)
                self.assertNotIn("alice", out)
                self.assertNotIn("bob", out)

    def test_whatsapp_query_order_empty_param_bare_host_and_long_query(self):
        bare11 = _j("1", "201", "555", "0142")
        long_text = "x" * 400
        cases = [
            f"See whatsapp.com?phone={bare11}",
            f"See whatsapp.com/send?text=hi&phone={bare11}",
            f"See whatsapp.com/help?&phone={bare11}",
            f"See https://api.whatsapp.com/send?text={long_text}&phone=%2B{bare11}",
            f"See whatsapp.com/send?text={long_text}&phone={bare11}&app_absent=0",
            f"See https://www.whatsapp.com/help?&foo=bar&phone=%2B{bare11}",
        ]
        for text in cases:
            with self.subTest(text=text[:60]):
                out = redact_text(text)
                self.assertEqual(out, f"See {DEFAULT_REDACTION_MARKER}")
                self.assertEqual(find_residual_leaks(out), ())

    def test_cyrillic_greek_and_invisible_obfuscated_schemes(self):
        dial = _j("+1", "201", "555", "0142")
        bare11 = _j("1", "201", "555", "0142")
        cases = [
            f"t\u0435l:{dial}",          # Cyrillic е
            f"sm\u0455:{dial}",          # Cyrillic ѕ
            f"w\u0430.me/{bare11}",      # Cyrillic а
            "t.m\u0435/alice_ops",       # Cyrillic е
            "m\u0430ilto:bob@example.org",  # Cyrillic а
            f"\u03c4el:{dial}",          # Greek τ
            f"t\u200bel:{dial}",         # ZWSP inside tel:
            f"w\u200ba.me/{bare11}",     # ZWSP inside wa.me/
            f"sm\ufeffs:{dial}",         # BOM inside sms:
            f"wh\u00adatsapp.com?phone={bare11}",  # soft hyphen
        ]
        for text in cases:
            with self.subTest(text=repr(text)):
                out = redact_text(text)
                self.assertEqual(out, DEFAULT_REDACTION_MARKER)
                self.assertEqual(find_residual_leaks(out), ())

    def test_cyrillic_scheme_never_granted_own_allowlist(self):
        dial = _j("+1", "201", "555", "0142")
        out = redact_text(
            f"t\u0435l:{dial}",
            own_identities=(f"tel:{dial}", dial),
        )
        self.assertEqual(out, DEFAULT_REDACTION_MARKER)
        self.assertEqual(find_residual_leaks(out, own_identities=(f"tel:{dial}", dial)), ())

    def test_long_s_u017f_never_casefolds_into_sms_scheme_grant(self):
        dial = _j("+1", "201", "555", "0142")
        # Even if own_identities allows "sms:+12015550142", "\u017fm\u017f:+12015550142"
        # must NOT be granted as matching "sms:" via str.casefold().
        own = (f"sms:{dial}",)
        text = f"\u017fm\u017f:{dial}"
        out = redact_text(text, own_identities=own)
        self.assertNotIn(dial, out)
        self.assertIn(DEFAULT_REDACTION_MARKER, out)
        self.assertEqual(find_residual_leaks(out, own_identities=own), ())

        # Non-contact prose using U+017F before colon is not misclassified as sms: scheme.
        harmless = "\u017fm\u017f:historical_note"
        self.assertEqual(scan_text_spans(harmless), [])
        self.assertEqual(redact_text(harmless), harmless)


class TestEmailsAndObfuscatedEmails(unittest.TestCase):
    def test_plain_percent_encoded_invisible_and_glued_emails(self):
        cases = [
            "Email alice@example.org now.",
            "Email alice+bob@example.org now.",
            "Email alice%40example.org now.",
            "Email alice%40campus now.",
            "Email b\u200bob@example.org now.",
            "Email bob@\u200bexample.org now.",
            "Email bob@example\u200b.org now.",
            "Glued " + ("a@example.org" * 5) + " end.",
        ]
        for text in cases:
            with self.subTest(text=repr(text)):
                out = redact_text(text)
                self.assertIn(DEFAULT_REDACTION_MARKER, out)
                self.assertNotIn("example.org", out)
                self.assertNotIn("%40", out)
                self.assertEqual(find_residual_leaks(out), ())

    def test_plus_tag_email_has_zero_drift_with_partial_own_identity(self):
        text = "Write alice+bob@example.org for updates."
        for own in (("alice@example.org",), ("bob@example.org",)):
            with self.subTest(own=own):
                out = redact_text(text, own_identities=own)
                self.assertEqual(out, f"Write {DEFAULT_REDACTION_MARKER} for updates.")
                self.assertEqual(find_residual_leaks(out, own_identities=own), ())
        # Exact own match is preserved cleanly with zero drift.
        exact_own = ("alice+bob@example.org",)
        self.assertEqual(redact_text(text, own_identities=exact_own), text)
        self.assertEqual(find_residual_leaks(text, own_identities=exact_own), ())

    def test_obfuscated_emails_including_r2_r3_witnesses(self):
        cases = [
            "Reach bob [at] example [dot] org soon.",
            "Reach bob (at) example (dot) org soon.",
            'Reach bob [at] "example" [dot] "org" soon.',
            "Reach (bob) at (example.org) soon.",
            "Reach bob AT example DOT edu soon.",
            "Reach bob[at]example.org soon.",
            "Reach bob(at)example.org soon.",
            "Reach bob at example dot org soon.",
            "Reach bob{at}sub{dot}example{dot}edu soon.",
            "Glued " + ("bob[at]example.org" * 5) + " end.",
        ]
        for text in cases:
            with self.subTest(text=text):
                out = redact_text(text)
                self.assertIn(DEFAULT_REDACTION_MARKER, out)
                self.assertNotIn("bob", out)
                self.assertNotIn("example", out)
                self.assertEqual(find_residual_leaks(out), ())


class TestPhones(unittest.TestCase):
    def test_international_uk_trunk_zero_national_unmatched_paren_and_extensions(self):
        cases = [
            _j("Call +1 ", "201-", "555-", "0142 now."),
            _j("Call +1 (", "201) ", "555-", "0142 now."),
            _j("Call +1", "201", "555", "0142 now."),
            _j("UK +44 ", "(020) ", "555 ", "0199 now."),
            _j("UK +44 ", "(0) 20 ", "555 ", "0199 now."),
            _j("Nat (", "201) ", "555-", "0142 now."),
            _j("Dot ", "201.", "555.", "0142 now."),
            _j("Unmatched 020", ") 555", "-0142 now."),
            _j("Unmatched 201", ")555", "-0142 now."),
            _j("Local ", "555-", "0142 now."),
            _j("Office1 +1-", "201-", "555-", "0142;ext=42 now."),
            _j("Office2 ", "201-", "555-", "0142 ext. 42 now."),
            _j("Office3 ", "201-", "555-", "0142 x42 now."),
            _j("Office4 ", "201-", "555-", "0142 extension 420 now."),
        ]
        for text in cases:
            with self.subTest(text=text):
                out = redact_text(text)
                self.assertIn(DEFAULT_REDACTION_MARKER, out)
                self.assertNotIn("555", out)
                self.assertNotIn("0142", out)
                self.assertNotIn("0199", out)
                self.assertNotIn("ext", out.lower())
                self.assertNotIn("x42", out)
                self.assertEqual(find_residual_leaks(out), ())

    def test_unicode_digits_u3007_invisibles_and_exotic_separators(self):
        exotic_seps = (
            "\u02d7",  # MODIFIER LETTER MINUS SIGN
            "\u30fc",  # KATAKANA-HIRAGANA PROLONGED SOUND MARK
            "\u2500",  # BOX DRAWINGS LIGHT HORIZONTAL
            "\ua789",  # MODIFIER LETTER COLON
            "\u2e31",  # WORD SEPARATOR MIDDLE DOT
            "\u25e6",  # WHITE BULLET
            "\u2011",  # NON-BREAKING HYPHEN
            "\u2013",  # EN DASH
            "\u2014",  # EM DASH
        )
        for sep in exotic_seps:
            phone = _j("201", sep, "555", sep, "0142")
            with self.subTest(sep=hex(ord(sep))):
                out = redact_text(f"Dial {phone} now.")
                self.assertEqual(out, f"Dial {DEFAULT_REDACTION_MARKER} now.")
                self.assertEqual(find_residual_leaks(out), ())

        # U+3007 ideographic zero, fullwidth digits, Arabic-Indic digits, ZWSP split
        special_cases = [
            _j("Dial 2", "\u3007", "1-555-", "\u3007", "142 now."),
            "Dial \uff12\uff10\uff11-\uff15\uff15\uff15-\uff10\uff11\uff14\uff12 now.",
            "Dial \u0662\u0660\u0661-\u0665\u0665\u0665-\u0660\u0661\u0664\u0662 now.",
            _j("Dial 201-", "555\u200b-", "0142 now."),
        ]
        for text in special_cases:
            with self.subTest(text=repr(text)):
                out = redact_text(text)
                self.assertEqual(out, f"Dial {DEFAULT_REDACTION_MARKER} now.")
                self.assertEqual(find_residual_leaks(out), ())

    def test_adjacent_own_and_third_party_phones_separated_cleanly(self):
        own_p = _j("+1", "201", "555", "0142")
        own_fmt = _j("201-", "555-", "0142")
        other_fmt = _j("201-", "555-", "0143")
        text = f"Mine {own_fmt} theirs {other_fmt}."
        out = redact_text(text, own_identities=(own_p, own_fmt))
        self.assertEqual(out, f"Mine {own_fmt} theirs {DEFAULT_REDACTION_MARKER}.")
        self.assertEqual(find_residual_leaks(out, own_identities=(own_p, own_fmt)), ())


class TestHandlesAndReporterRefs(unittest.TestCase):
    def test_handles_with_punctuation_possessives_and_gluing(self):
        cases = [
            ("Ask @alice.", f"Ask {DEFAULT_REDACTION_MARKER}."),
            ("Hey @alice!", f"Hey {DEFAULT_REDACTION_MARKER}!"),
            ("Who is @alice?", f"Who is {DEFAULT_REDACTION_MARKER}?"),
            ("Read @alice's note.", f"Read {DEFAULT_REDACTION_MARKER}'s note."),
            ("See @alice.smith.", f"See {DEFAULT_REDACTION_MARKER}."),
            ("Glued @alice@bob@carol here.", None),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                out = redact_text(text)
                if expected is not None:
                    self.assertEqual(out, expected)
                else:
                    self.assertNotIn("alice", out)
                    self.assertNotIn("bob", out)
                    self.assertNotIn("carol", out)
                self.assertEqual(find_residual_leaks(out), ())

    def test_own_handle_preserved_with_punctuation(self):
        text = "Read @alice's note and ask @alice. Not @bob."
        out = redact_text(text, own_identities=("@alice",))
        self.assertEqual(out, f"Read @alice's note and ask @alice. Not {DEFAULT_REDACTION_MARKER}.")
        self.assertEqual(find_residual_leaks(out, own_identities=("@alice",)), ())

    def test_reporter_of_uuid_mixed_case_glued_and_marker_bypass(self):
        own_uuid = "00000000-0000-4000-8000-000000000001"
        other_uuid = "00000000-0000-4000-8000-000000000002"

        # Clean own UUID preserved; third-party redacted
        text = f"Filed by reporter-of:{own_uuid}. Also reporter-of:{other_uuid}."
        out = redact_text(text, own_report_ids=(own_uuid,))
        self.assertEqual(out, f"Filed by reporter-of:{own_uuid}. Also {DEFAULT_REDACTION_MARKER}.")
        self.assertEqual(find_residual_leaks(out, own_report_ids=(own_uuid,)), ())

        # Mixed-case non-UUID report_id preserved with zero drift
        mixed = "Filed by REPORTER-OF:Case-Alpha-9."
        out_mixed = redact_text(mixed, own_report_ids=("case-alpha-9",))
        self.assertEqual(out_mixed, mixed)
        self.assertEqual(find_residual_leaks(out_mixed, own_report_ids=("case-alpha-9",)), ())

        # Glued own reporter-of:<OWN>alice%40campus MUST be redacted (R3 witness 5)
        glued_cases = [
            f"reporter-of:{own_uuid}alice%40campus",
            f"reporter-of:{own_uuid}bob@example.org",
            f"reporter-of:Case-Alpha-9\u200balice%40campus",
        ]
        for glued in glued_cases:
            with self.subTest(glued=repr(glued)):
                out_g = redact_text(glued, own_report_ids=(own_uuid, "case-alpha-9"))
                self.assertEqual(out_g, DEFAULT_REDACTION_MARKER)
                self.assertEqual(find_residual_leaks(out_g, own_report_ids=(own_uuid, "case-alpha-9")), ())

        # REDACTION_MARKER in own_report_ids MUST NEVER bypass reporter-of:[REDACTED] (R3 witness 6)
        bypass = f"See reporter-of:{DEFAULT_REDACTION_MARKER} here."
        out_b = redact_text(bypass, own_report_ids=(DEFAULT_REDACTION_MARKER,))
        self.assertEqual(out_b, f"See {DEFAULT_REDACTION_MARKER} here.")
        self.assertEqual(find_residual_leaks(out_b, own_report_ids=(DEFAULT_REDACTION_MARKER,)), ())


class TestAllowlistAndImplicatedPriority(unittest.TestCase):
    def test_w6_3_implicated_always_wins_over_own_identities(self):
        own_dial = _j("+1", "201", "555", "0142")
        own_fmt = _j("+1-", "201-", "555-", "0142")
        uk_canon = _j("+44", "20", "555", "0199")
        uk_trunk = _j("+44 ", "(020) ", "555 ", "0199")
        uk_trunk2 = _j("+44 ", "(0) 20 ", "555 ", "0199")
        own_uuid = "00000000-0000-4000-8000-000000000001"

        cases = [
            ("Email alice@example.org.", ("alice@example.org",), (), ("ALICE@EXAMPLE.ORG",)),
            (f"Phone {own_fmt}.", (own_dial,), (), (own_dial,)),
            (f"Phone {own_fmt};ext=42.", (own_dial,), (), (own_dial,)),
            (f"UK {uk_trunk}.", (uk_canon,), (), (uk_canon,)),
            (f"UK {uk_trunk2}.", (uk_canon,), (), (uk_trunk,)),
            ("Handle @alice's report.", ("@alice",), (), ("@ALICE",)),
            (f"Ref reporter-of:{own_uuid}.", (), (own_uuid,), (f"reporter-of:{own_uuid}",)),
            (f"Ref reporter-of:{own_uuid}.", (), (own_uuid,), (own_uuid,)),
            (f"URI mailto:alice@example.org.", ("mailto:alice@example.org",), (), ("alice@example.org",)),
            (f"URI tel:{own_dial}.", (f"tel:{own_dial}",), (), (own_dial,)),
            (
                f"WA https://api.whatsapp.com/send?text=hi&phone={own_dial[1:]}.",
                (f"https://api.whatsapp.com/send?text=hi&phone={own_dial[1:]}",),
                (),
                (own_dial,),
            ),
        ]
        for text, own_ids, own_rpts, imp_ids in cases:
            with self.subTest(text=text):
                out = redact_text(
                    text,
                    own_identities=own_ids,
                    own_report_ids=own_rpts,
                    implicated_identities=imp_ids,
                )
                self.assertIn(DEFAULT_REDACTION_MARKER, out)
                self.assertNotIn("alice", out.lower())
                self.assertNotIn("555", out)
                self.assertNotIn(own_uuid, out)
                self.assertEqual(
                    find_residual_leaks(
                        out,
                        own_identities=own_ids,
                        own_report_ids=own_rpts,
                        implicated_identities=imp_ids,
                    ),
                    (),
                )

    def test_stealth_invisibles_never_allowed_even_for_own_identity(self):
        text = "Email al\u200bice@example.org."
        out = redact_text(text, own_identities=("alice@example.org",))
        self.assertEqual(out, f"Email {DEFAULT_REDACTION_MARKER}.")
        self.assertEqual(find_residual_leaks(out, own_identities=("alice@example.org",)), ())


class TestFalsePositiveGuards(unittest.TestCase):
    def test_dates_timestamps_uuids_short_numbers_and_calm_prose_preserved(self):
        safe_texts = [
            "Incident logged on 2026-12-14 at 06:35:00 UTC.",
            "Window 2026/12/14 through 14-12-2026 closed at 14:22:09.",
            "Record 00000000-0000-4000-8000-000000000001 verified.",
            "Record a1b2c3d4-e5f6-4789-abcd-0123456789ab verified.",
            "Building 42 room 100 floor 3 capacity 2026 value 3.14159265.",
            "Host 192.168.10.20 running pkg@1.0.0 and v2.4.1.",
            "Look at index.html and check published at example.org after taking a sip: cold water.",
            "Steps: 1) inspect valve 2) log 100 items 3) confirm 2025-2026 budget.",
            "The cafeteria hallway leak was contained within 15 minutes with zero injuries.",
            "Empty string check:",
            "",
        ]
        for text in safe_texts:
            with self.subTest(text=text):
                self.assertEqual(scan_text_spans(text), [])
                self.assertEqual(redact_text(text), text)
                self.assertEqual(find_residual_leaks(text), ())


class TestZeroDriftInvariant(unittest.TestCase):
    def test_zero_drift_and_idempotency_across_100_plus_adversarial_cases(self):
        dial = _j("+1", "201", "555", "0142")
        dial2 = _j("+1", "201", "555", "0143")
        bare11 = _j("1", "201", "555", "0142")
        uk = _j("+44 ", "(020) ", "555 ", "0199")
        unmatched = _j("020", ") 555", "-0142")
        own_uuid = "00000000-0000-4000-8000-000000000001"
        other_uuid = "00000000-0000-4000-8000-000000000002"

        atoms = [
            "alice@example.org",
            "alice+bob@example.org",
            "bob%40example.org",
            "bob%40campus",
            "b\u200bob@example.org",
            'bob [at] "example" [dot] "org"',
            "(bob) at (example.org)",
            "bob AT example DOT edu",
            "bob[at]example.org",
            f"tel:{dial}",
            f"t\u0435l:{dial}",
            f"sm\u0455:{dial}",
            f"w\u0430.me/{bare11}",
            f"whatsapp.com/send?text=hi&phone={bare11}",
            f"whatsapp.com/help?&phone=%2B{bare11}",
            f"facetime-audio:{dial}",
            "tg://resolve?domain=alice_ops",
            "viber://chat?number=12345",
            "skype:alice.ops",
            "sip:alice@example.org",
            f"mailto:bob@example.org?cc=carol@example.edu",
            dial,
            uk,
            unmatched,
            _j("201-", "555-", "0142;ext=42"),
            _j("201\u02d7", "555\u30fc", "\u3007142"),
            "@alice.",
            "@alice's",
            "@bob@carol",
            f"reporter-of:{own_uuid}",
            f"reporter-of:{other_uuid}",
            f"reporter-of:{own_uuid}alice%40campus",
            f"reporter-of:{DEFAULT_REDACTION_MARKER}",
            f"\u017fm\u017f:{dial}",
        ]
        # Build >100 adversarial strings: singles, glued pairs, boundary juxtapositions
        corpus: list[str] = list(atoms)
        for idx in range(len(atoms)):
            a = atoms[idx]
            b = atoms[(idx + 7) % len(atoms)]
            corpus.append(a + b)
            corpus.append(f"({a}) {b}!")
        # Boundary synthesis probes (including phone glued to handle/URI/reporter-of:,
        # obfuscated/percent emails glued to phones/UUIDs/reporter-of:)
        corpus.extend([
            f"bob [at] {dial}.org",
            f"bob [at] ({dial}).org",
            f"mailto: {atoms[0]}",
            f"tel: {dial2}",
            f"201{atoms[0]}-555-0142",
            f"t{atoms[0]}el:{dial}",
            f"{dial}@bob@carol",
            f"{dial}wa.me/{bare11}",
            f"{dial}callto:{dial2}",
            f"{dial}reporter-of:{other_uuid}",
            f"bob[at]example.org.reporter-of:{other_uuid}",
            f"bob[at]example.org{uk}",
            f"carol%40example.org.reporter-of:{DEFAULT_REDACTION_MARKER}",
            _j("06:35:00\u202e", "201\u02d7", "555\u30fc", "\u3007142", "carol%40example.org"),
            f"bob [at] example [dot] org.{own_uuid}",
        ])
        self.assertGreaterEqual(len(corpus), 100)

        configs = [
            {"redaction_marker": DEFAULT_REDACTION_MARKER},
            {
                "redaction_marker": DEFAULT_REDACTION_MARKER,
                "own_identities": ("alice@example.org", dial, "@alice"),
                "own_report_ids": (own_uuid, DEFAULT_REDACTION_MARKER),
                "implicated_identities": ("bob@example.org", dial2),
            },
            {
                "redaction_marker": "REDACTED",
                "own_identities": ("alice@example.org",),
                "implicated_identities": ("alice@example.org",),
            },
        ]
        for cfg in configs:
            for sample in corpus:
                out = redact_text(sample, **cfg)
                leaks = find_residual_leaks(out, **cfg)
                self.assertEqual(leaks, (), f"Residual leak {leaks!r} for input={sample!r} cfg={cfg!r}")
                self.assertEqual(redact_text(out, **cfg), out)


class TestLinearTimeScaling(unittest.TestCase):
    @staticmethod
    def _min_cpu_seconds(
        payload: str,
        *,
        redaction_marker: str = DEFAULT_REDACTION_MARKER,
        repeats: int = 5,
    ) -> float:
        # Warm-up once to avoid cold-path noise; measure per-process CPU time so
        # host scheduler preemption under parallel CI load cannot stretch ratios.
        redact_text(payload[: min(len(payload), 256)], redaction_marker=redaction_marker)
        samples = []
        for _ in range(repeats):
            t0 = time.process_time()
            out = redact_text(payload, redaction_marker=redaction_marker)
            leaks = find_residual_leaks(out, redaction_marker=redaction_marker)
            t1 = time.process_time()
            if leaks:
                raise AssertionError(f"Residual leaks after redaction: {leaks!r}")
            samples.append(t1 - t0)
        return min(samples)

    def test_four_x_input_scales_linearly_under_seven_x_cpu_time(self):
        n_small = 1500
        n_large = n_small * 4
        workloads = {
            "glued_plain_emails": (
                "a@example.org" * n_small,
                "a@example.org" * n_large,
            ),
            "glued_obfuscated_emails": (
                "bob[at]example.org" * n_small,
                "bob[at]example.org" * n_large,
            ),
            "glued_phones_e164": (
                _j("+1", "201", "555", "0142") * n_small,
                _j("+1", "201", "555", "0142") * n_large,
            ),
            "glued_phones_dashed": (
                _j("201-", "555-", "0142 ") * n_small,
                _j("201-", "555-", "0142 ") * n_large,
            ),
            "glued_handles": (
                "@alice" * n_small,
                "@alice" * n_large,
            ),
            "glued_uris": (
                _j("tel:", "555", "0142 ") * n_small,
                _j("tel:", "555", "0142 ") * n_large,
            ),
            "long_whatsapp_query": (
                "https://api.whatsapp.com/send?text=" + ("a" * (n_small * 25)) + _j("&phone=1", "201", "555", "0142"),
                "https://api.whatsapp.com/send?text=" + ("a" * (n_large * 25)) + _j("&phone=1", "201", "555", "0142"),
            ),
            "dot_flood_email_domain": (
                "a@" + ("1." * (n_small * 4)) + "1",
                "a@" + ("1." * (n_large * 4)) + "1",
            ),
            "trailing_rparen_uri": (
                _j("tel:", "555", "0142") + (")" * (n_small * 4)),
                _j("tel:", "555", "0142") + (")" * (n_large * 4)),
            ),
            "unclosed_reporter_paren": (
                "reporter-of:(" * n_small,
                "reporter-of:(" * n_large,
            ),
            "nested_reporter_paren": (
                ("reporter-of:(" * n_small) + _j("(", "201) ", "555-", "0142") + (")" * n_small),
                ("reporter-of:(" * n_large) + _j("(", "201) ", "555-", "0142") + (")" * n_large),
            ),
            "glued_reporter_unquoted": (
                "reporter-of:x" * n_small,
                "reporter-of:x" * n_large,
            ),
            "glued_reporter_wrapped": (
                "reporter-of:(x" * n_small,
                "reporter-of:(x" * n_large,
            ),
            "dot_chained_phones": (
                _j("201-", "555-", "0142.") * n_small,
                _j("201-", "555-", "0142.") * n_large,
            ),
            "spaced_paren_phones": (
                _j("(   201   ) ", "555-", "0178 ") * n_small,
                _j("(   201   ) ", "555-", "0178 ") * n_large,
            ),
            "unclosed_spaced_paren_flood": (
                "(   2\u0301" * n_small,
                "(   2\u0301" * n_large,
            ),
            "plus_paren_phones": (
                _j("(+44) ", "20 ", "5550 ", "0178 ") * n_small,
                _j("(+44) ", "20 ", "5550 ", "0178 ") * n_large,
            ),
            "spaced_pct40_emails": (
                "bob %40 example.org " * n_small,
                "bob %40 example.org " * n_large,
            ),
        }
        for name, (small, large) in workloads.items():
            with self.subTest(workload=name):
                t_small = self._min_cpu_seconds(small)
                t_large = self._min_cpu_seconds(large)
                ratio = t_large / max(t_small, 1e-6)
                self.assertLess(
                    ratio,
                    7.0,
                    f"{name}: 4x input CPU ratio={ratio:.2f}x (small={t_small:.4f}s, large={t_large:.4f}s) exceeded 7.0x",
                )

    def test_nested_quoted_and_skype_convergence_scales_linearly(self):
        n_small = 400
        n_large = n_small * 4
        phone = _j("(", "201) ", "555-", "0142")
        custom_workloads = {
            "quoted_pct40_default_marker": (
                ('"x' * n_small) + "a@example.org" + ('"%40example.org' * n_small),
                ('"x' * n_large) + "a@example.org" + ('"%40example.org' * n_large),
                DEFAULT_REDACTION_MARKER,
            ),
            "quoted_pct40_right_gap_default_marker": (
                ('"x' * n_small) + "a@example.org" + ('y"%40example.org' * n_small),
                ('"x' * n_large) + "a@example.org" + ('y"%40example.org' * n_large),
                DEFAULT_REDACTION_MARKER,
            ),
            "skype_wrapped_obf_custom_marker": (
                ("skype:[x." * n_small) + phone + ("] [at] example.org" * n_small),
                ("skype:[x." * n_large) + phone + ("] [at] example.org" * n_large),
                "REDACTED",
            ),
            "handle_short_prefix_dash_custom_marker": (
                ("@a-" * 200) + "b",
                ("@a-" * 800) + "b",
                "REDACTED",
            ),
            "handle_short_prefix_dot_custom_marker": (
                ("@a." * 200) + "b",
                ("@a." * 800) + "b",
                "REDACTED",
            ),
            "handle_short_prefix_underscore_custom_marker": (
                ("@a_" * 200) + "b",
                ("@a_" * 800) + "b",
                "REDACTED",
            ),
            "handle_short_prefix_glued_custom_marker": (
                ("@a" * 200) + "b",
                ("@a" * 800) + "b",
                "REDACTED",
            ),
            "handle_short_prefix_emdash_custom_marker": (
                ("@a" * 200) + "b",
                ("@a" * 800) + "b",
                "\u2014REDACTED\u2014",
            ),
            "handle_short_prefix_multiword_custom_marker": (
                ("@a-" * 200) + "b",
                ("@a-" * 800) + "b",
                "REDACTED USER",
            ),
            "handle_short_prefix_punct_custom_marker": (
                ("@a-" * 200) + "b",
                ("@a-" * 800) + "b",
                "REDACTED!",
            ),
            "nested_quoted_obf_bracket_at_default_marker": (
                ('"x' * 50) + "a@example.org" + ('" [at] ' + ("a" * 60) + ".org") * 50,
                ('"x' * 200) + "a@example.org" + ('" [at] ' + ("a" * 60) + ".org") * 200,
                DEFAULT_REDACTION_MARKER,
            ),
            "nested_quoted_obf_spaced_at_default_marker": (
                ('"x' * 50) + "a@example.org" + ('" @ ' + ("a" * 60) + ".org") * 50,
                ('"x' * 200) + "a@example.org" + ('" @ ' + ("a" * 60) + ".org") * 200,
                DEFAULT_REDACTION_MARKER,
            ),
            "nested_quoted_obf_pct40_default_marker": (
                ('"x' * 50) + "a@example.org" + ('" %40 ' + ("a" * 60) + ".org") * 50,
                ('"x' * 200) + "a@example.org" + ('" %40 ' + ("a" * 60) + ".org") * 200,
                DEFAULT_REDACTION_MARKER,
            ),
            "nested_quoted_obf_inner_outer_plain_default_marker": (
                ('"x' * 50) + "a [at] example.org" + ('"@' + ("a" * 60) + ".org") * 50,
                ('"x' * 200) + "a [at] example.org" + ('"@' + ("a" * 60) + ".org") * 200,
                DEFAULT_REDACTION_MARKER,
            ),
            "nested_quoted_obf_multiline_bracket_at_default_marker": (
                ('"x' * 50) + "a@example.org" + ('"\n[at] ' + ("a" * 60) + ".org") * 50,
                ('"x' * 200) + "a@example.org" + ('"\n[at] ' + ("a" * 60) + ".org") * 200,
                DEFAULT_REDACTION_MARKER,
            ),
            "nested_quoted_obf_multiline_spaced_at_default_marker": (
                ('"x' * 50) + "a@example.org" + ('"\n@ ' + ("a" * 60) + ".org") * 50,
                ('"x' * 200) + "a@example.org" + ('"\n@ ' + ("a" * 60) + ".org") * 200,
                DEFAULT_REDACTION_MARKER,
            ),
            "nested_quoted_obf_multiline_pct40_default_marker": (
                ('"x' * 50) + "a@example.org" + ('"\n%40 ' + ("a" * 60) + ".org") * 50,
                ('"x' * 200) + "a@example.org" + ('"\n%40 ' + ("a" * 60) + ".org") * 200,
                DEFAULT_REDACTION_MARKER,
            ),
            "nested_quoted_obf_blank_line_flood_default_marker": (
                ('"x' * 50) + "a@example.org" + ('"\n' * 200) + ('"\n[at] ' + ("a" * 60) + ".org"),
                ('"x' * 200) + "a@example.org" + ('"\n' * 800) + ('"\n[at] ' + ("a" * 60) + ".org"),
                DEFAULT_REDACTION_MARKER,
            ),
            "escaped_quote_flood_emails": (
                ('"\\"' * n_small) + "@example.org",
                ('"\\"' * n_large) + "@example.org",
                DEFAULT_REDACTION_MARKER,
            ),
        }
        for name, (small, large, marker) in custom_workloads.items():
            with self.subTest(workload=name):
                t_small = self._min_cpu_seconds(small, redaction_marker=marker)
                t_large = self._min_cpu_seconds(large, redaction_marker=marker)
                ratio = t_large / max(t_small, 1e-6)
                self.assertLess(
                    ratio,
                    7.0,
                    f"{name}: 4x input CPU ratio={ratio:.2f}x (small={t_small:.4f}s, large={t_large:.4f}s) exceeded 7.0x",
                )


class TestRound1AttackerRegressions(unittest.TestCase):
    """Red-first regressions for all 7 blocking findings from local attacker review."""

    def test_finding2_zero_drift_wrapped_reporter_glued_phone_and_custom_markers(self):
        phone_paren = _j("(", "201) ", "555-", "0142")
        bare10 = _j("201", "555", "0142")
        cases = [
            f"reporter-of:{phone_paren}",
            f"reporter-of: {phone_paren}",
            "reporter-of:(bob) at (example.org)",
            'reporter-of:"bob" [at] "example" [dot] "org"',
            f"reporter-of:(reporter-of:{phone_paren})",
            f"reporter-of:(reporter-of:(reporter-of:(reporter-of:{phone_paren})))",
            f"alice@example.org{bare10}",
        ]
        for marker in (DEFAULT_REDACTION_MARKER, "_REDACTED_", "---REDACTED---"):
            for text in cases:
                with self.subTest(marker=marker, text=text):
                    out = redact_text(text, redaction_marker=marker)
                    self.assertNotIn("555", out)
                    self.assertNotIn("0142", out)
                    self.assertNotIn("bob", out)
                    self.assertNotIn("alice", out)
                    self.assertEqual(find_residual_leaks(out, redaction_marker=marker), ())

        # Glued third-party phone after OWN email must NOT leak silently!
        glued_own = f"bob@example.org{bare10}"
        out_own = redact_text(glued_own, own_identities=("bob@example.org",))
        self.assertNotIn(bare10, out_own)
        self.assertIn(DEFAULT_REDACTION_MARKER, out_own)
        self.assertEqual(find_residual_leaks(out_own, own_identities=("bob@example.org",)), ())

    def test_finding3_default_ignorable_code_points_dropped_across_all_detectors(self):
        ignorable_cps = (
            "\u2065",
            "\ufff0",
            "\ufff8",
            "\U000e0001",
            "\U000e0fff",
            "\U00013441",
            "\U00013442",
            "\U00016fe4",
            "\U0001bc9d",
            "\U0001d159",
        )
        dial = _j("+1", "201", "555", "0142")
        for ig in ignorable_cps:
            samples = [
                f"bo{ig}b@example.org",
                f"t{ig}el:{dial}",
                _j("201-", "555", ig, "-0142"),
                f"@al{ig}ice",
                f"re{ig}porter-of:case-99",
            ]
            for s in samples:
                with self.subTest(cp=hex(ord(ig)), s=repr(s)):
                    out = redact_text(s)
                    self.assertEqual(out, DEFAULT_REDACTION_MARKER)
                    self.assertEqual(find_residual_leaks(out), ())

            # Implicated identity containing reserved Default_Ignorable still overrides own!
            out_imp = redact_text(
                "alice@example.org",
                own_identities=("alice@example.org",),
                implicated_identities=(f"al{ig}ice@example.org",),
            )
            self.assertEqual(out_imp, DEFAULT_REDACTION_MARKER)

    def test_finding4_cyrillic_greek_homoglyphs_in_emails_obf_handles_and_extensions(self):
        cases = [
            "bob@\u0435xample.org",
            "bob [at] \u0435xample [dot] org",
            "@\u0430lice",
            _j("201-", "555-", "0142 \u0435xt 42"),
            _j("201-", "555-", "0142 \u044542"),
        ]
        for text in cases:
            with self.subTest(text=repr(text)):
                out = redact_text(text)
                self.assertEqual(out, DEFAULT_REDACTION_MARKER)
                self.assertEqual(find_residual_leaks(out), ())

    def test_finding5_third_party_bypasses_across_all_five_classes(self):
        dial = _j("+1", "201", "555", "0142")
        bare10 = _j("201", "555", "0142")
        bare11 = _j("1", "201", "555", "0142")
        cases = [
            # 1. Unicode Pd dashes in confusable
            "reporter\u2011of:case-7",
            "bob@my\u2011example.org",
            "@alice\u2011smith",
            # 2. Phones: compact parens, spaced hyphens, double spaces, 3.7 dotted, %2B, hex-letter suffix
            _j("+1(", "201)", "555-", "0142"),
            _j("+44(", "020)", "555-", "0199"),
            _j("+44(", "0)20 ", "555 ", "0199"),
            _j("201 - ", "555 - ", "0142"),
            _j("+1  ", "201  ", "555  ", "0142"),
            _j("201.", "555", "0142"),
            f"%2B{bare11}",
            _j("201-", "555-", "0142dad"),
            # 3. URIs: fragments, :port, www.t.me, telegram.me, tg:/viber:, _/- prefix, parenthesized targets
            f"whatsapp.com#phone={bare11}",
            f"wa.me#{bare11}",
            "t.me#alice_ops",
            "t.me:443/alice_ops",
            "www.t.me/alice_ops",
            "telegram.me/alice_ops",
            "tg:resolve?domain=alice_ops",
            f"viber:chat?number={bare11}",
            "foo-t.me/alice_ops",
            "foo_skype:alice.ops",
            "alice@example.org_t.me/bob_ops",
            _j("tel:(+1) ", "201-", "555-", "0142"),
            "skype:(alice.ops)",
            # 4. Emails & obfuscated emails: [@]/spaced @/[.], + in local, wrappers, quoted/non-ASCII, %2e, newline, glued digits
            "bob [@] example [.] org",
            "bob (@) example (.) org",
            "bob @ example.org",
            "bob+tag [at] example [dot] org",
            "[bob] [at] [example] [dot] [org]",
            "<bob> at <example.org>",
            '"bob.smith" [at] example.org',
            "bob [dot] smith [at] example [dot] org",
            "bob@example%2eorg",
            '"bob"@example.org',
            "jos\u00e9@example.org",
            "bob\n[at]\nexample\n[dot]\norg",
            f"bob[at]example.org{bare10}",
            # 5. Handles & reporter-of: punctuation/underscore/dash boundaries, wrapped/glued reporter-of
            "@alice.@bob",
            "foo_@bob",
            "foo-@bob",
            "alice@example.org_@bob",
            "reporter-of:(other-id)",
            'reporter-of:"other-id"',
            "reporter-of:<other-id>",
            "xreporter-of:other-id",
            "@alicereporter-of:other-id",
        ]
        for text in cases:
            with self.subTest(text=repr(text)):
                out = redact_text(text)
                self.assertIn(DEFAULT_REDACTION_MARKER, out)
                self.assertNotIn("555", out)
                self.assertNotIn("0142", out)
                self.assertNotIn("0199", out)
                self.assertNotIn("bob", out)
                self.assertNotIn("alice", out)
                self.assertNotIn("other-id", out)
                self.assertNotIn("case-7", out)
                self.assertNotIn("jos\u00e9", out)
                self.assertEqual(find_residual_leaks(out), ())

    def test_finding6_implicated_priority_bypasses_and_foreign_country_code_smuggling(self):
        us_own = _j("+1-", "201-", "555-", "0142")
        foreign_cc = _j("+20", "1-", "555-", "0142")
        uk_canon = _j("+44", "20", "555", "0199")
        uk_compact = _j("+44(", "020)", "555-", "0199")
        bare11 = _j("1", "201", "555", "0142")

        # Foreign country code (+20...) must NEVER match US own (+1-201-...)!
        out_foreign = redact_text(f"Call {foreign_cc}", own_identities=(us_own,))
        self.assertEqual(out_foreign, f"Call {DEFAULT_REDACTION_MARKER}")
        self.assertEqual(find_residual_leaks(out_foreign, own_identities=(us_own,)), ())

        # All W6-3 implicated-priority bypass witnesses MUST be redacted!
        imp_cases = [
            ("https://t.me/alice_ops", ("https://t.me/alice_ops",), ("@alice_ops",)),
            ("Visit @alice_ops", ("@alice_ops",), ("https://t.me/alice_ops",)),
            (f"https://whatsapp.com#phone={bare11}", (f"https://whatsapp.com#phone={bare11}",), (us_own,)),
            (f"https://whatsapp.com#phone%3D{bare11}", (f"https://whatsapp.com#phone%3D{bare11}",), (us_own,)),
            (f"Call {uk_compact}", (uk_canon,), (uk_canon,)),
            ("sip:alice@example.org;transport=tcp", ("sip:alice@example.org;transport=tcp",), ("alice@example.org",)),
            ("Email bob@example.org", ("bob@example.org",), ("bob%40example.org",)),
            ("Email bob@example.org", ("bob@example.org",), ("bob [at] example [dot] org",)),
            ("Reach skype:alice_ops", ("skype:alice_ops",), ("@alice_ops",)),
            ("Ping @alice_ops", ("@alice_ops",), ("skype:alice_ops",)),
        ]
        for text, own_ids, imp_ids in imp_cases:
            with self.subTest(text=text, imp=imp_ids):
                out = redact_text(text, own_identities=own_ids, implicated_identities=imp_ids)
                self.assertIn(DEFAULT_REDACTION_MARKER, out)
                self.assertNotIn("alice", out)
                self.assertNotIn("bob", out)
                self.assertNotIn("555", out)
                self.assertEqual(
                    find_residual_leaks(out, own_identities=own_ids, implicated_identities=imp_ids),
                    (),
                )


class TestRound2AttackerRegressions(unittest.TestCase):
    """Red-first regressions for Round 2 local attacker findings."""

    def test_finding2_whitespace_in_reporter_wrappers_spaced_dot_deep_labels_www_wa_me_single_quote(self):
        other_uuid = "00000000-0000-4000-8000-000000000002"
        bare11 = _j("1", "201", "555", "0142")
        cases = [
            # Whitespace inside paired reporter-of: wrappers
            (f"See reporter-of:( {other_uuid}) here.", other_uuid),
            (f'See reporter-of:" {other_uuid} " here.', other_uuid),
            (f"See reporter-of:(\n{other_uuid}) here.", other_uuid),
            # Spaced dot & >12-label domain in obfuscated emails
            ("Reach bob @ example . org soon.", "example"),
            ("Reach bob [at] a.b.c.d.e.f.g.h.i.j.k.l.example.org soon.", "example"),
            # www.wa.me subdomain
            ("Link https://www.wa.me/message/AbCdEf123456 now.", "AbCdEf123456"),
            (f"Link https://www.wa.me/{bare11} now.", "555"),
            (f"Link www.wa.me/{bare11} now.", "555"),
            # Single-quoted email local part
            ("Reach 'bob'@example.org soon.", "bob"),
        ]
        for text, secret in cases:
            with self.subTest(text=repr(text)):
                out = redact_text(text)
                self.assertIn(DEFAULT_REDACTION_MARKER, out)
                self.assertNotIn(secret, out)
                self.assertEqual(find_residual_leaks(out), ())

        # Empty whitespace-only wrapper must not swallow unrelated prose
        empty_wrap = "Note reporter-of:(   ) calm prose continues."
        out_empty = redact_text(empty_wrap)
        self.assertIn("calm prose continues.", out_empty)
        self.assertEqual(find_residual_leaks(out_empty), ())

        # Sentence period after obfuscated email must still not swallow next sentence
        sent = "Reach bob [at] example.org. Not today."
        self.assertEqual(redact_text(sent), f"Reach {DEFAULT_REDACTION_MARKER}. Not today.")

    def test_finding3_deep_nesting_with_alphanumeric_custom_marker_converges_cleanly(self):
        phone = _j("(", "201) ", "555-", "0142")
        deep = ("(" * 18) + phone + (") at (example.org)" * 18)
        out = redact_text(deep, redaction_marker="REDACTED")
        self.assertNotIn("555", out)
        self.assertNotIn("0142", out)
        self.assertEqual(find_residual_leaks(out, redaction_marker="REDACTED"), ())
        self.assertEqual(redact_text(out, redaction_marker="REDACTED"), out)


class TestSideKickRound1Regressions(unittest.TestCase):
    """Red-first regressions for all 5 Side-Kick Round 1 findings on PR #2679."""

    def test_finding1_p0_implicated_precedence_non_ascii_nfc_nfd_uuid_and_idd_00(self):
        # Non-ASCII case (email)
        out1 = redact_text(
            "Email Jos\u00c9@example.org now.",
            own_identities=("Jos\u00c9@example.org",),
            implicated_identities=("jos\u00e9@example.org",),
        )
        self.assertEqual(out1, f"Email {DEFAULT_REDACTION_MARKER} now.")
        self.assertEqual(
            find_residual_leaks(
                out1,
                own_identities=("Jos\u00c9@example.org",),
                implicated_identities=("jos\u00e9@example.org",),
            ),
            (),
        )

        # Non-ASCII case (reporter-of:)
        out2 = redact_text(
            "See reporter-of:Case-\u00c9-1.",
            own_report_ids=("Case-\u00c9-1",),
            implicated_identities=("case-\u00e9-1",),
        )
        self.assertEqual(out2, f"See {DEFAULT_REDACTION_MARKER}.")

        # NFC vs NFD
        out3 = redact_text(
            "Mail jos\u00e9@example.org now.",
            own_identities=("jos\u00e9@example.org",),
            implicated_identities=("jose\u0301@example.org",),
        )
        self.assertEqual(out3, f"Mail {DEFAULT_REDACTION_MARKER} now.")

        # Reverse NFC vs NFD (NFD in text, NFC in implicated)
        out3b = redact_text(
            "Mail jose\u0301@example.org now.",
            own_identities=("jose\u0301@example.org",),
            implicated_identities=("jos\u00e9@example.org",),
        )
        self.assertEqual(out3b, f"Mail {DEFAULT_REDACTION_MARKER} now.")

        # Greek §3.13 D145/D146 fixed-point casefold (U+1FB7)
        out_gr = redact_text(
            "See reporter-of:case-\u1fb7.",
            own_report_ids=("case-\u1fb7",),
            implicated_identities=("case-\u03b1\u0342\u03b9",),
        )
        self.assertEqual(out_gr, f"See {DEFAULT_REDACTION_MARKER}.")

        # Compact vs hyphenated UUID (both directions)
        u_compact = "550e8400e29b41d4a716446655440000"
        u_hyphen = "550e8400-e29b-41d4-a716-446655440000"
        out4a = redact_text(
            f"See reporter-of:{u_compact}.",
            own_report_ids=(u_compact,),
            implicated_identities=(u_hyphen,),
        )
        self.assertEqual(out4a, f"See {DEFAULT_REDACTION_MARKER}.")
        out4b = redact_text(
            f"See reporter-of:{u_hyphen}.",
            own_report_ids=(u_hyphen,),
            implicated_identities=(u_compact,),
        )
        self.assertEqual(out4b, f"See {DEFAULT_REDACTION_MARKER}.")

        # IDD 00<cc> vs +<cc> E.164 (both directions)
        idd_uk = _j("0044 ", "20 ", "555 ", "0199")
        plus_uk = _j("+44 ", "20 ", "555 ", "0199")
        out5a = redact_text(
            f"Dial {idd_uk} now.",
            own_identities=(idd_uk,),
            implicated_identities=(plus_uk,),
        )
        self.assertEqual(out5a, f"Dial {DEFAULT_REDACTION_MARKER} now.")
        out5b = redact_text(
            f"Dial {plus_uk} now.",
            own_identities=(plus_uk,),
            implicated_identities=(idd_uk,),
        )
        self.assertEqual(out5b, f"Dial {DEFAULT_REDACTION_MARKER} now.")

    def test_finding2_p1_non_ascii_and_combining_mark_emails_and_handles(self):
        cases = [
            ("Contact bob@ex\u0308ample.org now.", "bob"),
            ("Contact bob@a\u0308b.org now.", "bob"),
            ("Contact \u0930\u093e\u0939\u0941\u0932\u093e@example.org now.", "\u0930\u093e\u0939\u0941\u0932\u093e"),
            ("Contact an\u0308@example.org now.", "an\u0308"),
            ("Mail jose\u0301@example.org now.", "jose\u0301"),
            ("Ping @\u00e9lan today.", "\u00e9lan"),
            ("Ping @e\u0301lan today.", "e\u0301lan"),
            ("Ping @\u0438\u0432\u0430\u043d today.", "\u0438\u0432\u0430\u043d"),
            ("Ping @\u0930\u093e\u0939\u0941\u0932 today.", "\u0930\u093e\u0939\u0941\u0932"),
            ("Ping @jos\u00e9 today.", "jos\u00e9"),
            ("Ask @jos\u00e9. Not @\u00e9lan!", "jos\u00e9"),
        ]
        for text, secret in cases:
            with self.subTest(text=repr(text)):
                out = redact_text(text)
                self.assertIn(DEFAULT_REDACTION_MARKER, out)
                self.assertNotIn(secret, out)
                self.assertEqual(find_residual_leaks(out), ())

    def test_finding3_p1_phone_post_period_short_hex_suffix_and_combining_diacritic(self):
        cases = [
            _j("Call me.", "201", "555", "0142"),
            _j("Call me.", "201-", "555-", "0142"),
            _j("Call ", "201", "555", "0142", "dad"),
            _j("Call ", "201", "555", "0142", "a"),
            _j("Dial ", "201\u0301-", "555-", "0142 now."),
            _j("Dial 2\u0301", "0\u0308", "1\u0301-", "555-", "0142 now."),
        ]
        for text in cases:
            with self.subTest(text=repr(text)):
                out = redact_text(text)
                self.assertIn(DEFAULT_REDACTION_MARKER, out)
                self.assertNotIn("555", out)
                self.assertNotIn("0142", out)
                self.assertEqual(find_residual_leaks(out), ())

        # Long hex digests and decimal fractions remain preserved
        safe = [
            "Digest 2015550142deadbeef verified.",
            "Ratio 3.14159265 verified.",
        ]
        for s in safe:
            with self.subTest(safe=s):
                self.assertEqual(redact_text(s), s)
                self.assertEqual(find_residual_leaks(s), ())

    def test_finding4_p1_synthesis_capable_markers_rejected_and_deep_nesting_never_drifts(self):
        # Synthesis-capable delimiter/keyword/syntax markers rejected fail-closed
        for bad_marker in ("at", "AT", "[at]", "(at)", "dot", "[dot]", "tel", "mailto", "x", "ext", "123", "a@b", "a:b"):
            with self.subTest(bad_marker=bad_marker):
                with self.assertRaises(ValueError):
                    redact_text("hello", redaction_marker=bad_marker)
                with self.assertRaises(ValueError):
                    scan_text_spans("hello", redaction_marker=bad_marker)

        # Accepted custom markers must NEVER drift even at depth 25+
        phone = _j("(", "201) ", "555-", "0142")
        deep_cases = [
            ("@" * 25) + phone,
            ("(" * 25) + phone + (") at (example.org)" * 25),
            ("u " * 25) + phone + (" d.org" * 25),
        ]
        for marker in (DEFAULT_REDACTION_MARKER, "REDACTED", "_REDACTED_", "---REDACTED---", "<MASKED>", "(MASKED)"):
            for sample in deep_cases:
                with self.subTest(marker=marker, sample=sample[:30]):
                    out = redact_text(sample, redaction_marker=marker)
                    self.assertNotIn("555", out)
                    self.assertEqual(find_residual_leaks(out, redaction_marker=marker), ())

    def test_finding5_p2_quoted_at_dot_double_encoded_at_and_pct2e_in_obf_domain(self):
        cases = [
            ('Reach bob "at" example "dot" org soon.', "bob"),
            ("Reach bob 'at' example 'dot' org soon.", "bob"),
            ("Reach bob%2540example.org now.", "bob"),
            ("Reach bob [at] example%2eorg now.", "bob"),
        ]
        for text, secret in cases:
            with self.subTest(text=repr(text)):
                out = redact_text(text)
                self.assertIn(DEFAULT_REDACTION_MARKER, out)
                self.assertNotIn(secret, out)
                self.assertNotIn("example", out)
                self.assertEqual(find_residual_leaks(out), ())


class TestRound4LocalAttackerRegressions(unittest.TestCase):
    """Red-first regressions for Round 4 local attacker findings (pre-push R2)."""

    def test_finding1_p0_multiword_synthesis_markers_rejected(self):
        for bad in ("REDACTED at", "[MASKED] at", "REDACTED dot", "MASKED_at", "REDACTED-dot"):
            with self.subTest(marker=bad):
                with self.assertRaises(ValueError):
                    redact_text("hello", redaction_marker=bad)
                with self.assertRaises(ValueError):
                    scan_text_spans("hello", redaction_marker=bad)

    def test_finding2_p0_idd_001_vs_10digit_nanp_implicated_precedence(self):
        nanp = _j("201-", "555-", "0142")
        idd_us = _j("001-", "201-", "555-", "0142")

        # IDD 001 implicated overrides 10-digit NANP own
        out1 = redact_text(
            f"Call {nanp}",
            own_identities=(nanp,),
            implicated_identities=(idd_us,),
        )
        self.assertEqual(out1, f"Call {DEFAULT_REDACTION_MARKER}")
        self.assertEqual(
            find_residual_leaks(out1, own_identities=(nanp,), implicated_identities=(idd_us,)),
            (),
        )

        # Reverse: 10-digit NANP implicated overrides IDD 001 own
        out2 = redact_text(
            f"Call {idd_us}",
            own_identities=(idd_us,),
            implicated_identities=(nanp,),
        )
        self.assertEqual(out2, f"Call {DEFAULT_REDACTION_MARKER}")
        self.assertEqual(
            find_residual_leaks(out2, own_identities=(idd_us,), implicated_identities=(nanp,)),
            (),
        )

    def test_finding3_p1_non_ascii_combining_obf_domains_and_double_encoded_pct252e(self):
        cases = [
            ("Reach bob [at] caf\u00e9 [dot] org soon.", "bob"),
            ("Reach bob [at] example [dot] o\u0301rg soon.", "bob"),
            ("Reach bob@example%252eorg now.", "bob"),
            ("Reach bob [at] example%252eorg now.", "bob"),
        ]
        for text, secret in cases:
            with self.subTest(text=repr(text)):
                out = redact_text(text)
                self.assertIn(DEFAULT_REDACTION_MARKER, out)
                self.assertNotIn(secret, out)
                self.assertNotIn("caf\u00e9", out)
                self.assertNotIn("example", out)
                self.assertEqual(find_residual_leaks(out), ())


class TestSideKickRound2Regressions(unittest.TestCase):
    """Red-first regressions for all 5 Side-Kick Round 2 findings + :904 on PR #2679."""

    def test_finding1_p0_implicated_spaced_idd_trunk_zero_pct40_and_uuid_spellings(self):
        # 1a. Spaced European IDD + trunk zero (both directions) & spaced 00 1 <-> NANP
        uk_own = _j("+44 ", "20 ", "5550 ", "0158")
        uk_idd_spaced = _j("00 ", "44 ", "(0) ", "20 ", "5550 ", "0158")
        uk_idd_area = _j("00 ", "44 ", "(020) ", "5550 ", "0158")
        us_nanp = _j("201-", "555-", "0158")
        us_idd_spaced = _j("00 ", "1 ", "(201) ", "555-", "0158")

        for text, own, imp in (
            (f"Call {uk_own} now.", (uk_own,), (uk_idd_spaced,)),
            (f"Call {uk_own} now.", (uk_own,), (uk_idd_area,)),
            (f"Call {uk_idd_spaced} now.", (uk_idd_spaced,), (uk_own,)),
            (f"Call {us_nanp} now.", (us_nanp,), (us_idd_spaced,)),
            (f"Call {us_idd_spaced} now.", (us_idd_spaced,), (us_nanp,)),
        ):
            with self.subTest(text=text, imp=imp):
                out = redact_text(text, own_identities=own, implicated_identities=imp)
                self.assertEqual(out, f"Call {DEFAULT_REDACTION_MARKER} now.")
                self.assertEqual(
                    find_residual_leaks(out, own_identities=own, implicated_identities=imp),
                    (),
                )

        # 1b. Implicated spaced %40 / %2540 / [%40] / (%40) / U+FE6B / %61 overrides own
        for imp_email in (
            "alice %40 example.org",
            "alice %2540 example.org",
            "alice [%40] example.org",
            "alice (%40) example.org",
            "alice\ufe6bexample.org",
            "alice@ex%61mple.org",
        ):
            with self.subTest(imp_email=repr(imp_email)):
                out = redact_text(
                    "Email alice@example.org now.",
                    own_identities=("alice@example.org",),
                    implicated_identities=(imp_email,),
                )
                self.assertEqual(out, f"Email {DEFAULT_REDACTION_MARKER} now.")
                self.assertEqual(
                    find_residual_leaks(
                        out,
                        own_identities=("alice@example.org",),
                        implicated_identities=(imp_email,),
                    ),
                    (),
                )

        # Strict own_identities non-folding preserved for spaced %40 and U+FE6B
        for non_fold_own in ("alice %40 example.org", "alice\ufe6bexample.org"):
            with self.subTest(non_fold_own=repr(non_fold_own)):
                out = redact_text(
                    "Email alice@example.org now.",
                    own_identities=(non_fold_own,),
                )
                self.assertEqual(out, f"Email {DEFAULT_REDACTION_MARKER} now.")

        # 1c. {braced} and urn:uuid: report-id spellings in implicated_identities
        u = "550e8400-e29b-41d4-a716-446655440000"
        u_compact = "550e8400e29b41d4a716446655440000"
        for imp_u in (
            f"{{{u}}}",
            f"{{{u_compact}}}",
            f"urn:uuid:{u}",
            f"URN:UUID:{u.upper()}",
            f"urn:uuid:{u_compact}",
            f"urn:uuid:{{{u}}}",
        ):
            with self.subTest(imp_u=imp_u):
                out = redact_text(
                    f"See reporter-of:{u}.",
                    own_report_ids=(u,),
                    implicated_identities=(imp_u,),
                )
                self.assertEqual(out, f"See {DEFAULT_REDACTION_MARKER}.")
                self.assertEqual(
                    find_residual_leaks(out, own_report_ids=(u,), implicated_identities=(imp_u,)),
                    (),
                )

        # Reverse direction: urn:uuid: in own_report_ids & text overridden by bare UUID implicated
        out_rev = redact_text(
            f"See reporter-of:urn:uuid:{u}.",
            own_report_ids=(f"urn:uuid:{u}",),
            implicated_identities=(u,),
        )
        self.assertEqual(out_rev, f"See {DEFAULT_REDACTION_MARKER}.")

        # Strict own_report_ids non-folding preserved
        self.assertEqual(
            redact_text(f"See reporter-of:{u}.", own_report_ids=(f"urn:uuid:{u}",)),
            f"See {DEFAULT_REDACTION_MARKER}.",
        )

    def test_finding2_p1_spaced_parentheses_plus_cc_and_combining_marks_in_parens(self):
        cases = [
            _j("call ( 201 ) ", "555", "0178 now"),
            _j("call +1 ( 201 ) ", "555", "0178 now"),
            _j("call ( 201 ) ", "555-", "0178 now"),
            _j("call +1 ( 201 ) ", "555-", "0178 now"),
            _j("call (+1) ", "555", "0178 now"),
            _j("call (+44) ", "20 ", "5550 ", "0178 now"),
            _j("call ( +44 ) ", "20 ", "5550 ", "0178 now"),
            _j("call (+44) (0) ", "20 ", "5550 ", "0178 now"),
            _j("call (20\u03011) ", "555-", "0178 now"),
            _j("call +1 ( 20\u03011 ) ", "555-", "0178 now"),
        ]
        for text in cases:
            with self.subTest(text=repr(text)):
                out = redact_text(text)
                self.assertEqual(out, f"call {DEFAULT_REDACTION_MARKER} now")
                self.assertEqual(find_residual_leaks(out), ())

        # Non-PII numbered list + date remains untouched
        safe = "(1) 2024-05-01 report approved."
        self.assertEqual(redact_text(safe), safe)
        self.assertEqual(find_residual_leaks(safe), ())

    def test_finding3_p1_spaced_pct40_bare_at_spaced_dot_pct_domain_and_ufe6b(self):
        cases = [
            "reach bob %40 example.org today",
            "reach bob [%40] example.org today",
            "reach bob (%40) example [dot] org today",
            "reach bob {%40} example.org today",
            "reach bob <%40> example.org today",
            'reach bob "%40" example.org today',
            "reach bob '%40' example.org today",
            "reach bob %2540 example.org today",
            "reach bob at example . org today",
            "reach bob@ex%61mple.org today",
            "reach bob%40ex%61mple.org today",
            "reach bob\ufe6bexample.org today",
        ]
        for text in cases:
            with self.subTest(text=repr(text)):
                out = redact_text(text)
                self.assertEqual(out, f"reach {DEFAULT_REDACTION_MARKER} today")
                self.assertEqual(find_residual_leaks(out), ())

        # Normal English prose with spaced periods must NOT false-positive
        safe_cases = [
            "Look at table . org",
            "Meet at noon . Let us go.",
            "See me at noon . Let us go.",
        ]
        for safe in safe_cases:
            with self.subTest(safe=safe):
                self.assertEqual(redact_text(safe), safe)
                self.assertEqual(find_residual_leaks(safe), ())

    def test_finding4_p1_non_ascii_idn_emails_with_trailing_label_or_hyphen_suffix(self):
        out1 = redact_text("contact bob@\u043f\u0440\u0438\u043c\u0435\u0440.\u0440\u0444.123 now")
        self.assertEqual(out1, f"contact {DEFAULT_REDACTION_MARKER}.123 now")
        self.assertEqual(find_residual_leaks(out1), ())

        out2 = redact_text("contact bob@\u043f\u0440\u0438\u043c\u0435\u0440.\u0440\u0444-notes now")
        self.assertEqual(out2, f"contact {DEFAULT_REDACTION_MARKER}-notes now")
        self.assertEqual(find_residual_leaks(out2), ())

        glued = _j("contact bob@\u043f\u0440\u0438\u043c\u0435\u0440.\u0440\u0444", "201", "555", "0178 now")
        out3 = redact_text(glued)
        self.assertNotIn("bob", out3)
        self.assertNotIn("555", out3)
        self.assertEqual(find_residual_leaks(out3), ())

    def test_finding5_p1_quoted_marker_smuggling_and_scheme_marker_guard(self):
        # Quoted local-part containing marker MUST redact (default & with own @example.org!)
        for own in ((), ("@example.org",)):
            with self.subTest(own=own):
                out = redact_text(
                    'Email "alice[REDACTED]"@example.org now.',
                    own_identities=own,
                )
                self.assertEqual(out, f"Email {DEFAULT_REDACTION_MARKER} now.")
                self.assertEqual(find_residual_leaks(out, own_identities=own), ())

        out_pure = redact_text('Email "[REDACTED]"@example.org now.')
        self.assertEqual(out_pure, f"Email {DEFAULT_REDACTION_MARKER} now.")
        self.assertEqual(find_residual_leaks(out_pure), ())

        # :904 tg://[REDACTED] and viber://[REDACTED] must never strip ']' leaving '[REDACTED]]'
        for clean_uri_marker in ("tg://[REDACTED]", "viber://[REDACTED]"):
            with self.subTest(text=clean_uri_marker):
                out = redact_text(clean_uri_marker)
                self.assertEqual(out, clean_uri_marker)
                self.assertNotIn("]]", out)
                self.assertEqual(find_residual_leaks(out), ())

        # Marker smuggled inside real tg:// / viber:// target must redact cleanly without stray ']'
        for smuggled_uri in ("tg://alice[REDACTED]", "viber://bob[REDACTED]"):
            with self.subTest(text=smuggled_uri):
                out = redact_text(smuggled_uri)
                self.assertEqual(out, DEFAULT_REDACTION_MARKER)
                self.assertNotIn("]]", out)
                self.assertEqual(find_residual_leaks(out), ())


class TestRound5LocalAttackerRegressions(unittest.TestCase):
    """Red-first regressions for all 8 Round 5 local attacker findings (pre-push R3)."""

    def test_finding1_p1_spaced_timestamps_cidr_and_ipv4_port_preserved(self):
        safe_cases = [
            "2024-05-01 10:30",
            "2024-05-01 10:30:45 UTC",
            "05/01/2024 10:30",
            "01.05.2024 14:25",
            "2024-2025 10",
            "10.0.0.1/24",
            "192.168.1.1 8080",
        ]
        for text in safe_cases:
            with self.subTest(safe=text):
                self.assertEqual(scan_text_spans(text), [])
                self.assertEqual(redact_text(text), text)
                self.assertEqual(find_residual_leaks(text), ())

        # Real phone immediately after a date or IPv4 MUST still be redacted
        phone = _j("201-", "555-", "0142")
        for prefix in ("2024-05-01 ", "10.0.0.1 "):
            text = prefix + phone
            with self.subTest(text=text):
                out = redact_text(text)
                self.assertEqual(out, prefix + DEFAULT_REDACTION_MARKER)
                self.assertEqual(find_residual_leaks(out), ())

    def test_finding2_p1_glued_literal_at_with_obfuscated_dot_and_implicated_parity(self):
        cases = [
            "reach bob@example [dot] org today",
            "reach bob@example (dot) org today",
            "reach bob@example dot org today",
            "reach bob@example . org today",
        ]
        for text in cases:
            with self.subTest(text=text):
                out = redact_text(text)
                self.assertEqual(out, f"reach {DEFAULT_REDACTION_MARKER} today")
                self.assertEqual(find_residual_leaks(out), ())

        # Implicated obfuscated glued-@ email must canonicalize and override own plain email
        out_imp = redact_text(
            "Contact bob@example.org today",
            own_identities=("bob@example.org",),
            implicated_identities=("bob@example [dot] org",),
        )
        self.assertEqual(out_imp, f"Contact {DEFAULT_REDACTION_MARKER} today")
        self.assertEqual(
            find_residual_leaks(
                out_imp,
                own_identities=("bob@example.org",),
                implicated_identities=("bob@example [dot] org",),
            ),
            (),
        )

        # Own plain email MUST remain preserved (never treated as obfuscated)
        own_text = "Contact alice@example.org today"
        self.assertEqual(redact_text(own_text, own_identities=("alice@example.org",)), own_text)
        self.assertEqual(find_residual_leaks(own_text, own_identities=("alice@example.org",)), ())

        # Normal handle mention `word @handle.foo` must still redact ONLY `@handle.foo`, not `word`
        handle_text = "word @handle.foo ok"
        self.assertEqual(redact_text(handle_text), f"word {DEFAULT_REDACTION_MARKER} ok")

    def test_finding3_p1_multi_group_paren_spaced_unmatched_rparen_and_pct252b(self):
        cases = [
            _j("(+1 ", "201) ", "555", "0178"),
            _j("(+44 ", "20) ", "555", "017"),
            _j("(+1 ", "201) ", "555-", "0178"),
            _j("(+1-", "201) ", "555-", "0178"),
            _j("(00 ", "44) ", "20 ", "5550 ", "0178"),
            _j("201 ) ", "555-", "0178"),
            _j("201 ) ", "555", "0178"),
            _j("%252b1 ", "201 ", "555 ", "0178"),
            _j("%252b44 ", "20 ", "555", "017"),
        ]
        for phone in cases:
            text = f"Call {phone} now."
            with self.subTest(phone=phone):
                out = redact_text(text)
                self.assertEqual(out, f"Call {DEFAULT_REDACTION_MARKER} now.")
                self.assertNotIn("201", out)
                self.assertNotIn("44", out)
                self.assertNotIn("555", out)
                self.assertEqual(find_residual_leaks(out), ())

        # Implicated parity for %252b and (+1 201) shapes against own E.164
        own_e164 = _j("+1", "201", "555", "0178")
        for imp in (_j("%252b1 ", "201 ", "555 ", "0178"), _j("(+1 ", "201) ", "555-", "0178")):
            with self.subTest(imp=imp):
                out = redact_text(
                    f"Call {own_e164}",
                    own_identities=(own_e164,),
                    implicated_identities=(imp,),
                )
                self.assertEqual(out, f"Call {DEFAULT_REDACTION_MARKER}")
                self.assertEqual(
                    find_residual_leaks(out, own_identities=(own_e164,), implicated_identities=(imp,)),
                    (),
                )

    def test_finding4_p1_punycode_idn_tlds_and_obf_email_trailing_hyphen_suffix(self):
        puny_email = _j("bob@", "xn--e1afmkfd", ".xn--p1ai")
        out1 = redact_text(f"mail {puny_email} today")
        self.assertEqual(out1, f"mail {DEFAULT_REDACTION_MARKER} today")
        self.assertEqual(find_residual_leaks(out1), ())

        out2 = redact_text(f"mail {puny_email}.123 today")
        self.assertEqual(out2, f"mail {DEFAULT_REDACTION_MARKER}.123 today")
        self.assertEqual(find_residual_leaks(out2), ())

        out3 = redact_text("mail bob [at] example.org-notes today")
        self.assertEqual(out3, f"mail {DEFAULT_REDACTION_MARKER}-notes today")
        self.assertEqual(find_residual_leaks(out3), ())

        out4 = redact_text("mail bob [at] \u043f\u0440\u0438\u043c\u0435\u0440.\u0440\u0444-notes today")
        self.assertEqual(out4, f"mail {DEFAULT_REDACTION_MARKER}-notes today")
        self.assertEqual(find_residual_leaks(out4), ())

        # Hyphenated interior subdomain must NOT be prematurely truncated
        out5 = redact_text("mail bob [at] my.sub-domain.example.org today")
        self.assertEqual(out5, f"mail {DEFAULT_REDACTION_MARKER} today")
        self.assertEqual(find_residual_leaks(out5), ())

    def test_finding5_p1_w63_nanp_11_vs_10_and_pct_encoded_local_implicated_precedence(self):
        nanp11 = _j("1-", "201-", "555-", "0142")
        for imp_phone in (
            _j("201-", "555-", "0142"),
            _j("(201) ", "555-", "0142"),
            _j("201", "555", "0142"),
        ):
            with self.subTest(imp_phone=imp_phone):
                out = redact_text(
                    nanp11,
                    own_identities=(nanp11,),
                    implicated_identities=(imp_phone,),
                )
                self.assertEqual(out, DEFAULT_REDACTION_MARKER)
                self.assertEqual(
                    find_residual_leaks(out, own_identities=(nanp11,), implicated_identities=(imp_phone,)),
                    (),
                )

        # Own allowlist MUST stay strictly non-folding (10-digit own does NOT allow 11-digit text)
        nanp10 = _j("201-", "555-", "0142")
        self.assertEqual(redact_text(nanp11, own_identities=(nanp10,)), DEFAULT_REDACTION_MARKER)
        self.assertEqual(redact_text(nanp10, own_identities=(nanp11,)), DEFAULT_REDACTION_MARKER)

        # Percent-encoded local part in implicated_identities overrides own plain email
        for imp_email in (
            "%61lice@example.org",
            "al%2569ce@example.org",
            "%61lice [at] example.org",
        ):
            with self.subTest(imp_email=imp_email):
                out = redact_text(
                    "alice@example.org",
                    own_identities=("alice@example.org",),
                    implicated_identities=(imp_email,),
                )
                self.assertEqual(out, DEFAULT_REDACTION_MARKER)
                self.assertEqual(
                    find_residual_leaks(
                        out,
                        own_identities=("alice@example.org",),
                        implicated_identities=(imp_email,),
                    ),
                    (),
                )

        # Percent-encoded local part in text must NOT be allowlisted via own_identities
        self.assertEqual(
            redact_text("%61lice@example.org", own_identities=("%61lice@example.org",)),
            DEFAULT_REDACTION_MARKER,
        )

    def test_finding6_p1_handle_short_prefix_custom_marker_preserves_real_handles(self):
        # Short 1-char prefix before custom marker converges in 1 pass without peeling
        out_short = redact_text("@a-@a-@a-b", redaction_marker="REDACTED")
        self.assertEqual(out_short, "@a-@a-REDACTED")
        self.assertEqual(find_residual_leaks(out_short, redaction_marker="REDACTED"), ())

        # Real >=2-char handle before custom marker MUST still be redacted
        for smuggled in ("@alice-REDACTED", "@alice.REDACTED", "@alice_REDACTED", "@aliceREDACTED"):
            with self.subTest(smuggled=smuggled):
                out = redact_text(smuggled, redaction_marker="REDACTED")
                self.assertEqual(out, "REDACTED")
                self.assertEqual(find_residual_leaks(out, redaction_marker="REDACTED"), ())

        # Multi-word and punctuated custom markers converge cleanly without peeling or leaking real handles
        for marker in ("REDACTED USER", "REDACTED!", "REDACTED]", "REDACTED)", "REDACTED*", "foo bar"):
            with self.subTest(marker=marker):
                out_short = redact_text("@a-@a-@a-b", redaction_marker=marker)
                self.assertEqual(out_short, f"@a-@a-{marker}")
                self.assertEqual(find_residual_leaks(out_short, redaction_marker=marker), ())
                self.assertEqual(redact_text(f"@{marker}", redaction_marker=marker), f"@{marker}")
                out_real = redact_text(f"@alice-{marker}", redaction_marker=marker)
                self.assertNotIn("alice", out_real)
                self.assertEqual(find_residual_leaks(out_real, redaction_marker=marker), ())

        # Mixed plain + obfuscated nested quoted shells redact cleanly in one sweep
        mixed = ('"x' * 8) + "a@example.org" + ('" [at] example.org"@example.org' * 4)
        out_mixed = redact_text(mixed)
        self.assertEqual(out_mixed, DEFAULT_REDACTION_MARKER)
        self.assertEqual(find_residual_leaks(out_mixed), ())

    def test_finding7_p2_quoted_obf_emails_and_quoted_local_with_at_or_escaped_quote(self):
        cases = [
            '"alice[REDACTED]" @ example.org',
            '"alice[REDACTED]" [at] example.org',
            '"alice@inner"@example.org',
            '"alice\\"bob"@example.org',
            '"alice@inner" [at] example.org',
            '"alice\\"bob" [at] example.org',
        ]
        for text in cases:
            with self.subTest(text=text):
                out = redact_text(f"Mail {text} now.")
                self.assertEqual(out, f"Mail {DEFAULT_REDACTION_MARKER} now.")
                self.assertNotIn("alice", out)
                self.assertNotIn("bob", out)
                self.assertNotIn("inner", out)
                self.assertEqual(find_residual_leaks(out), ())

    def test_finding8_p2_own_email_followed_by_at_domain_and_non_ascii_marker_confusable(self):
        text = "Contact alice@example.org at example.org"
        out = redact_text(text, own_identities=("alice@example.org",))
        self.assertEqual(out, text)
        self.assertEqual(find_residual_leaks(out, own_identities=("alice@example.org",)), ())

        # Non-ASCII confusable marker (em-dash) must NOT corrupt `@<marker>`
        marker = "\u2014REDACTED\u2014"
        marker_text = f"@{marker}"
        out_m = redact_text(marker_text, redaction_marker=marker)
        self.assertEqual(out_m, marker_text)
        self.assertEqual(find_residual_leaks(out_m, redaction_marker=marker), ())

        # Real handle with em-dash marker still redacts cleanly
        out_real = redact_text("@alice", redaction_marker=marker)
        self.assertEqual(out_real, marker)
        self.assertEqual(find_residual_leaks(out_real, redaction_marker=marker), ())


if __name__ == "__main__":
    unittest.main()
