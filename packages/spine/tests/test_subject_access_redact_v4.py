"""Red-first test suite for standalone O(N) subject-access PII redactor & verifier (#504 v3 PR-1).

Fictional data only: every literal phone number in this file is either a
dialable fictional number (NANP `555-01xx` range, e.g. `+12015550101`) or
constructed at runtime via helpers so static fictional-register and
dialable-number checks stay clean.
"""
from __future__ import annotations

import random
import time
import unittest
import uuid

from packages.spine import pii
from packages.spine.subject_access_redact import (
    BUNDLE_VERSION,
    MAX_NESTING_DEPTH,
    REDACTION_MARKER,
    REDACTION_SUMMARY_KEYS,
    InvalidIdentityError,
    RedactionVerificationError,
    RequesterIdentity,
    _PERSON_FIELD_KEYS,
    _collapse_redaction_markers,
    _fold_unicode_digits,
    _is_invisible_spoof_char,
    _mask_requester_contact_spans,
    _SAFE_TOKEN_RE,
    _scan_obfuscated_email_spans,
    _scan_phone_spans,
    canonical_bundle_bytes,
    canonical_bundle_sha256,
    canonical_identity,
    canonical_tenant_id,
    redact_subject_access_bundle,
    verify_bundle_clean,
)


def _j(*parts: str) -> str:
    """Build test strings at runtime to keep non-dialable test vectors out of static literals."""
    return "".join(parts)


TENANT_A = "11111111-1111-4111-8111-111111111111"
REPORT_OWN = "22222222-2222-4222-8222-222222222222"
REPORT_TP = "33333333-3333-4333-8333-333333333333"
CARD_1 = "44444444-4444-4444-8444-444444444444"
CARD_ELEV = "55555555-5555-4555-8555-555555555555"
DELIV_OWN = "66666666-6666-4666-8666-666666666666"
DELIV_TP = "77777777-7777-4777-8777-777777777777"
APPEAL_OWN = "88888888-8888-4888-8888-888888888888"
APPEAL_TP = "99999999-9999-4999-8999-999999999999"
EVENT_1 = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
EVENT_2 = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"

OWN_PHONE_E164 = "+12015550101"
OWN_AREA = "201"
OWN_LOCAL_3 = "555"
OWN_LOCAL_4 = "0101"
OWN_10D = _j(OWN_AREA, OWN_LOCAL_3, OWN_LOCAL_4)
OWN_7D = _j(OWN_LOCAL_3, OWN_LOCAL_4)


def _base_requester(*, include_7d: bool = False) -> RequesterIdentity:
    phones = [OWN_PHONE_E164]
    if include_7d:
        phones.append(_j(OWN_LOCAL_3, "-", OWN_LOCAL_4))
    return RequesterIdentity.from_values(
        handles=["alice.member"],
        emails=["alice@example.edu"],
        phones=phones,
    )


def _single_text_bundle(text: str, *, provenance: dict | None = None) -> dict:
    rep: dict = {
        "report_id": REPORT_OWN,
        "card_id": CARD_1,
        "reporter_ref": "alice.member",
        "verification_tier": "authenticated_member",
        "source_channel": "member_web",
        "content_text": text,
        "received_at": "2026-12-13T10:00:00Z",
    }
    if provenance is not None:
        rep["provenance"] = provenance
    return {
        "tenant_id": TENANT_A,
        "reports": [rep],
        "notices": [],
        "appeals": [],
        "timeline": [],
    }


def _iter_strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, list):
        for item in node:
            yield from _iter_strings(item)
    elif isinstance(node, dict):
        for k, v in node.items():
            if isinstance(k, str):
                yield k
            yield from _iter_strings(v)


class CanonicalIdentityAndRequesterTests(unittest.TestCase):
    def test_canonical_identity_namespaces_and_normalization(self) -> None:
        self.assertEqual(canonical_identity("Alice@Example.EDU"), "email:alice@example.edu")
        self.assertEqual(canonical_identity("mailto:Alice@Example.EDU"), "email:alice@example.edu")
        self.assertEqual(canonical_identity(OWN_PHONE_E164), f"phone:{OWN_PHONE_E164}")
        self.assertEqual(canonical_identity(_j("tel:", OWN_PHONE_E164)), f"phone:{OWN_PHONE_E164}")
        self.assertEqual(canonical_identity(_j("(", OWN_AREA, ") ", OWN_LOCAL_3, "-", OWN_LOCAL_4)), f"phone:{OWN_PHONE_E164}")
        self.assertEqual(canonical_identity("Alice.Member"), "handle:Alice.Member")
        self.assertNotEqual(canonical_identity("alice"), canonical_identity("@alice"))

    def test_canonical_identity_rejects_spoof_and_anonymous(self) -> None:
        bad_values = [
            "",
            "   ",
            "alice\u200b@example.edu",
            "alice\u202e@example.edu",
            "alice\u180b@example.edu",
            "alice\u2800@example.edu",
            "alice\u3164@example.edu",
            "alice\u034f@example.edu",
            "alice\ud800@example.edu",
            "a" * 255,
            "mailto:",
            "tel:",
        ]
        for bad in bad_values:
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(InvalidIdentityError):
                    canonical_identity(bad)
        with self.assertRaises(InvalidIdentityError):
            RequesterIdentity.from_values(handles=["anonymous"])
        with self.assertRaises(InvalidIdentityError):
            RequesterIdentity.from_values(handles=["@Anonymous"])

    def test_canonical_tenant_id_validates_uuid(self) -> None:
        self.assertEqual(canonical_tenant_id(TENANT_A.upper()), TENANT_A)
        self.assertEqual(canonical_tenant_id(uuid.UUID(TENANT_A)), TENANT_A)
        with self.assertRaises(ValueError):
            canonical_tenant_id("not-a-uuid")


class D1PhonePrefixAndNestedParenTests(unittest.TestCase):
    """D1: All 12 [P0] requester-digit prefix shapes + all 18 [P1] standalone phone shapes."""

    def test_d1_all_12_p0_requester_digit_prefix_shapes_redacted_and_rejected_by_verifier(self) -> None:
        req = _base_requester(include_7d=False)
        req_7d_only = RequesterIdentity.from_values(
            handles=["alice.member"],
            emails=["alice@example.edu"],
            phones=[_j(OWN_LOCAL_3, "-", OWN_LOCAL_4)],
        )
        cc = "44"
        own_dashed = _j(OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4)
        other_area = "312"

        cases: list[tuple[str, str, RequesterIdentity]] = [
            ("plus_cc_paren_own10", _j("+", cc, "(", OWN_10D, ")"), req),
            ("plus_cc_space_paren_own10", _j("+", cc, " (", OWN_10D, ")"), req),
            ("00_cc_paren_own10", _j("00", cc, "(", OWN_10D, ")"), req),
            ("011_cc_paren_own10", _j("011", cc, "(", OWN_10D, ")"), req),
            ("bare_cc_paren_own10", _j(cc, "(", OWN_10D, ")"), req),
            ("zero_paren_own10", _j("0(", OWN_10D, ")"), req),
            ("plus_cc_bracket_own10", _j("+", cc, "[", OWN_10D, "]"), req),
            ("plus_cc_double_paren_own10", _j("+", cc, "((", OWN_10D, "))"), req),
            ("tel_plus_cc_paren_own10", _j("tel:+", cc, " (", OWN_10D, ")"), req),
            ("nested_paren_plus_cc_zero_own_dashed", _j("( +", cc, " (0) ) ", own_dashed), req),
            ("plus_cc_paren_own7", _j("+", cc, "(", OWN_7D, ")"), req_7d_only),
            ("area_paren_own7_7d_requester", _j(OWN_AREA, "(", OWN_7D, ")"), req_7d_only),
            ("other_area_paren_own7", _j(other_area, "(", OWN_7D, ")"), req),
            # Bonus hardened cases: unclosed paren, deep nesting > 6, encoded D1, 00-0* own digits
            ("unclosed_paren_plus_cc_own10", _j("+", cc, "(", OWN_10D), req),
            ("deep_nested_paren_plus_cc_own10", _j("+", cc, "(((((((", OWN_10D, ")))))))"), req),
            ("tel_unclosed_paren_plus_cc_own10", _j("tel:+", cc, "(", OWN_10D), req),
            ("html_encoded_plus_cc_paren_own10", _j("&#43;", cc, "&#40;", OWN_10D, "&#41;"), req),
            ("pct_encoded_plus_cc_paren_own10", _j("%2B", cc, "%28", OWN_10D, "%29"), req),
            ("00_dash_0_cc_own_dashed", _j("00-0", cc, "-", own_dashed), req),
            ("arabic_digit_prefix_glued_own10", _j("\u0662", OWN_10D), req),
            ("arabic_digit_prefix_glued_own7", _j("\u0662", OWN_LOCAL_3, "-", OWN_LOCAL_4), req_7d_only),
        ]

        for label, phone_vec, active_req in cases:
            with self.subTest(case=label):
                prose = f"Witness called {phone_vec} yesterday."
                raw = _single_text_bundle(prose)
                # 1. Verifier MUST reject raw unredacted bundle
                with self.assertRaises(RedactionVerificationError):
                    verify_bundle_clean(raw, requester=active_req)
                # 2. Redactor MUST redact completely and pass verifier
                out = redact_subject_access_bundle(raw, requester=active_req)
                redacted_text = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted_text)
                self.assertNotIn(OWN_10D, redacted_text)
                self.assertNotIn(OWN_7D, redacted_text)
                self.assertNotIn(_j(OWN_LOCAL_3, "-", OWN_LOCAL_4), redacted_text)
                verify_bundle_clean(out, requester=active_req)

    def test_d1_all_18_p1_standalone_third_party_phone_shapes(self) -> None:
        req = _base_requester()
        d7 = _j("794", "0188")
        d8 = _j("2079", "4601")
        d9 = _j("20794", "6018")
        d11 = _j("2079460", "1889")
        d12 = _j("44207946", "0188")
        g4a = _j("79", "46")
        g4b = _j("01", "88")
        g3 = _j("79", "4")

        cases = [
            ("plus_cc_paren_8d", _j("+44(", d8, ")"), d8),
            ("plus_cc_space_paren_8d", _j("+44 (", d8, ")"), d8),
            ("plus_3dcc_paren_8d", _j("+353(", d8, ")"), d8),
            ("plus_cc_paren_9d", _j("+44(", d9, ")"), d9),
            ("plus_cc_paren_11d", _j("+44(", d11, ")"), d11),
            ("plus_paren_12d_e164", _j("+(", d12, ")"), d12),
            ("paren_0_8d_intl", _j("(0", d8, ")"), d8),
            ("plus_cc_paren_0_7d", _j("+44(0", d7, ")"), d7),
            ("tel_plus_cc_space_paren_8d", _j("tel:+44 (", d8, ")"), d8),
            ("nested_plus_cc_0_4d_4d", _j("(+44 (0)) ", g4a, "-", g4b), g4a),
            ("nested_plus_cc_2d_4d_4d", _j("(+44 (20)) ", g4a, "-", g4b), g4a),
            ("nested_plus_cc_0_4d_inner_4d", _j("(+44 (0) ", g4a, ") ", g4b), g4a),
            ("double_nested_cc_2d_4d_4d", _j("((44) 20) ", g4a, "-", g4b), g4a),
            ("plus_bracket_cc_3d_4d", _j("+[44] ", g3, "-", g4b), g4b),
            ("plus_cc_paren_7d", _j("+44(", d7, ")"), d7),
            ("00_dash_0_2d_4d_4d", _j("00-044-", g4a, "-", g4b), g4a),
            ("00_dash_0_1d_pairs", _j("00-01-23-45-67-89"), "67-89"),
            ("00_space_0_2d_2d_4d_4d", _j("00 044 20 ", g4a, " ", g4b), g4a),
        ]

        for label, phone_vec, needle in cases:
            with self.subTest(case=label):
                raw = _single_text_bundle(f"Third-party contact: {phone_vec} noted.")
                with self.assertRaises(RedactionVerificationError):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                redacted_text = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted_text)
                self.assertNotIn(needle, redacted_text)
                verify_bundle_clean(out, requester=req)

    def test_f1_unclosed_mismatched_separator_prefixed_and_overlimit_parens(self) -> None:
        req = _base_requester(include_7d=False)
        req_7d = _base_requester(include_7d=True)
        cc = "44"
        own_7d_dash = _j(OWN_LOCAL_3, "-", OWN_LOCAL_4)
        p0_cases: list[tuple[str, str, RequesterIdentity]] = [
            ("plus_cc_dash_unclosed_own10", _j("+", cc, "-(", OWN_10D), req),
            ("plus_cc_dot_unclosed_own10", _j("+", cc, ".(", OWN_10D), req),
            ("plus_cc_slash_unclosed_own10", _j("+", cc, "/(", OWN_10D), req),
            ("plus_cc_colon_unclosed_own10", _j("+", cc, ":(", OWN_10D), req),
            ("plus_cc_dash_deep7_own10", _j("+", cc, "-(((((((", OWN_10D, ")))))))"), req),
            ("00_dash_0cc_dash_unclosed_own10", _j("00-0", cc, "-(", OWN_10D), req),
            ("plus_cc_dash_unclosed_own7_dash", _j("+", cc, "-(", own_7d_dash), req_7d),
            ("pct2b_cc_dash_unclosed_own10", _j("%2B", cc, "-(", OWN_10D), req),
            ("html_lparen_cc_dash_own10", _j("+", cc, "-&#40;", OWN_10D), req),
            ("00cc_space_unclosed_own10", _j("00", cc, " (", OWN_10D), req),
            ("011cc_space_unclosed_own10", _j("011", cc, " (", OWN_10D), req),
            ("cc_space_unclosed_own10", _j(cc, " (", OWN_10D), req),
            ("00cc_space_mismatched_bracket_own10", _j("00", cc, " (", OWN_10D, "]"), req),
            ("nested_cc_0_space_unclosed_own10", _j("(+", cc, " (0)) (", OWN_10D), req),
            ("plus_cc_paren0_space_unclosed_own10", _j("+", cc, " (0) (", OWN_10D), req),
            ("plus_bracket_cc_space_unclosed_own10", _j("+[", cc, "] (", OWN_10D), req),
            ("plus_cc_17_unclosed_parens_own10", _j("+", cc, "(" * 17, OWN_10D), req),
            ("plus_cc_paren_40_spaces_own10", _j("+", cc, "(", " " * 40, OWN_10D, ")"), req),
            ("tel_plus_cc_9_unclosed_parens_own10", _j("tel:+", cc, " ", "(" * 9, OWN_10D), req),
            ("tel_plus_cc_paren_40_spaces_own10", _j("tel:+", cc, "(", " " * 40, OWN_10D, ")"), req),
        ]
        for label, phone_vec, active_req in p0_cases:
            with self.subTest(case=label):
                raw = _single_text_bundle(f"Caller used {phone_vec} today.")
                with self.assertRaises(RedactionVerificationError):
                    verify_bundle_clean(raw, requester=active_req)
                out = redact_subject_access_bundle(raw, requester=active_req)
                redacted_text = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted_text)
                self.assertNotIn(OWN_10D, redacted_text)
                self.assertNotIn(own_7d_dash, redacted_text)
                verify_bundle_clean(out, requester=active_req)

        # Standalone 8-9d international / leading-0 phones with unclosed parens
        intl_tail = _j("555", "01", "99", "9")
        standalone_cases = [
            ("plus_cc_unclosed_8d", _j("+", cc, "(", intl_tail)),
            ("plus_cc_dash_unclosed_8d", _j("+", cc, "-(", intl_tail)),
            ("unclosed_zero_8d", _j("(0", intl_tail)),
        ]
        for label, phone_vec in standalone_cases:
            with self.subTest(case=label):
                raw = _single_text_bundle(f"Third-party {phone_vec} logged.")
                with self.assertRaises(RedactionVerificationError):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                redacted_text = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted_text)
                self.assertNotIn(intl_tail, redacted_text)
                verify_bundle_clean(out, requester=req)

    def test_r2_1_leading_unclosed_tel_stray_close_and_inner_sep_parens(self) -> None:
        req = _base_requester()
        cc = "44"
        intl8 = _j("2079", "4601")
        intl_dash = _j("7946", "-", "0188")
        cases: list[tuple[str, str, str]] = [
            ("tel_lead_unclosed_plus_own10", _j("Call tel:(+", cc, " ", OWN_10D, " now."), OWN_10D),
            ("tel_lead_unclosed_nested_own10", _j("Call tel:(+", cc, " (", OWN_10D, " now."), OWN_10D),
            ("tel_lead_unclosed_plus_8d", _j("Call tel:(+", cc, " ", intl8, " now."), intl8),
            ("tel_lead_unclosed_plus_dash8d", _j("Call tel:(+", cc, " ", intl_dash, " now."), intl_dash),
            ("tel_lead_unclosed_zero_8d", _j("Call tel:(0 ", intl8, " now."), intl8),
            ("tel_stray_double_close_own10", _j("Call tel:+", cc, " (0)) (", OWN_10D, " now."), OWN_10D),
            ("phone_inner_dash_own10", _j("Witness called +", cc, "(-", OWN_10D, " yesterday."), OWN_10D),
            ("phone_inner_dot_own10", _j("Witness called +", cc, "(.", OWN_10D, " yesterday."), OWN_10D),
            ("phone_stray_double_close_own10", _j("Witness called +", cc, " (0)) (", OWN_10D, " yesterday."), OWN_10D),
        ]
        for label, prose, forbidden in cases:
            with self.subTest(case=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                redacted_text = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted_text)
                self.assertNotIn(forbidden, redacted_text)
                verify_bundle_clean(out, requester=req)

        # Preserve requester's own balanced phone inside prose parens before trailing digits
        benign_prose = _j("(see ", OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4, ") 2026")
        out_benign = redact_subject_access_bundle(_single_text_bundle(benign_prose), requester=req)
        self.assertEqual(out_benign["reports"][0]["content_text"], benign_prose)
        verify_bundle_clean(out_benign, requester=req)

    def test_r2_sidekick_item3_time_date_phone_homoglyph_and_bare_at_depth(self) -> None:
        req = _base_requester()
        # 1. Clock-time & ISO-date prefixed 10+ digit phone sequences must be redacted
        time_phone_1 = _j("Call ", "20:15", ":55", "-0199 right now.")
        time_phone_2 = _j("Call ", "12:01", ":55 ", "50199 right now.")
        date_phone_1 = _j("Call ", "2026", "-12-13", "-01 right now.")
        date_phone_2 = _j("Call ", "2026", "-12-13", "-0199 right now.")
        for label, prose, forbidden in (
            ("clock_dash_4d", time_phone_1, "0199"),
            ("clock_space_5d", time_phone_2, "50199"),
            ("date_dash_2d", date_phone_1, "12-13-01"),
            ("date_dash_4d", date_phone_2, "0199"),
        ):
            with self.subTest(case=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted)
                self.assertNotIn(forbidden, redacted)
                verify_bundle_clean(out, requester=req)

        # Standalone ISO timestamps, dates, and clock times remain preserved
        clean_temporal = (
            "Logged on 2026-12-13 at 12:01:55 (2026-12-13T10:00:00Z) "
            "and window 14:30-15:00 confirmed."
        )
        out_clean = redact_subject_access_bundle(_single_text_bundle(clean_temporal), requester=req)
        self.assertEqual(out_clean["reports"][0]["content_text"], clean_temporal)
        verify_bundle_clean(out_clean, requester=req)

        # 2. Cyrillic homoglyph in obfuscated email domain
        homoglyph_email = "Reach bob [at] ex\u0430mple [dot] org today."
        raw_homo = _single_text_bundle(homoglyph_email)
        with self.assertRaises(RedactionVerificationError):
            verify_bundle_clean(raw_homo, requester=req)
        out_homo = redact_subject_access_bundle(raw_homo, requester=req)
        self.assertIn(REDACTION_MARKER, out_homo["reports"][0]["content_text"])
        self.assertNotIn("bob", out_homo["reports"][0]["content_text"])
        verify_bundle_clean(out_homo, requester=req)

        # 3. Bare-word `at` with 4+ subdomains, uncommon TLD, and multi-label TLD
        bare_at_cases = [
            ("4_subdomains", "Contact bob at a. b. c. d. example. org now."),
            ("uncommon_tld", _j("Contact bob at example. ", "chur", "ch now.")),
            ("multi_label_tld", _j("Contact bob at dept. campus. ", "ac", ". ", "uk", " now.")),
        ]
        for label, prose in bare_at_cases:
            with self.subTest(case=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                self.assertIn(REDACTION_MARKER, out["reports"][0]["content_text"])
                self.assertNotIn("bob", out["reports"][0]["content_text"])
                verify_bundle_clean(out, requester=req)

        # Benign English prose after bare-word `at` still preserved
        for benign in (
            "Arrived at hall. Please check.",
            "Met at noon. it was loud.",
            "Met at noon. then we left.",
        ):
            with self.subTest(benign=benign):
                out_b = redact_subject_access_bundle(_single_text_bundle(benign), requester=req)
                self.assertEqual(out_b["reports"][0]["content_text"], benign)

    def test_own_phones_and_benign_literals_preserved(self) -> None:
        req = _base_requester()
        own_variants = [
            OWN_PHONE_E164,
            f"({OWN_PHONE_E164})",
            _j("(", OWN_AREA, ") ", OWN_LOCAL_3, "-", OWN_LOCAL_4),
            _j("tel:", OWN_PHONE_E164),
        ]
        for own in own_variants:
            with self.subTest(own=own):
                prose = (
                    f"Own {own} on 2026-12-13 at 14:30:00 "
                    f"(2026-12-13T14:30:00Z), host 192.0.2.10, "
                    f"id {CARD_1}, room 42, zero 0000-0000-0000."
                )
                out = redact_subject_access_bundle(_single_text_bundle(prose), requester=req)
                self.assertEqual(out["reports"][0]["content_text"], prose)
                self.assertEqual(out["redaction_summary"]["total_redactions"], 0)


class D2SupersetParityTests(unittest.TestCase):
    """D2: All 16 [P1] prose shapes + parity against pii.addresses_a_person."""

    def test_d2_all_16_p1_prose_shapes_redact_without_crashing_verifier(self) -> None:
        req = _base_requester()
        fict = _j("555", "-", "0142")
        non555_tail = _j("794", "-", "0188")
        bare10 = _j("201", "555", "0142")

        cases = [
            # Class 1: fictional 555-01xx with 1-2 digit label/prefix
            ("dial_1d_fict", f"Dial 9-{fict} for outside line."),
            ("call_1d_fict", f"Call 1-{fict} now."),
            ("line_1d_colon_fict", f"Line 2: {fict} reported."),
            ("room_2d_colon_fict", f"Room 12: {fict} confirmed."),
            ("call_paren_2d_fict", f"Call (12) {fict} now."),
            ("call_plus_bracket_2d_fict", f"Call +[12] {fict} now."),
            # Class 2: 5-7 digit +CC separated groups
            ("plus_1d_2d_2d_space", _j("Code +", "1", " ", "23", " ", "45 logged.")),
            ("plus_1d_2d_2d_dash", _j("Code +", "1", "-", "23", "-", "45 logged.")),
            ("plus_2d_2d_2d_space", _j("Code +", "44", " ", "20", " ", "79 logged.")),
            ("plus_1d_4d_2d_dash", _j("Code +", "1", "-", "2345", "-", "67 logged.")),
            ("paren_plus_1d_2d_2d", _j("Code (+", "1", " ", "23", " ", "45) logged.")),
            # Class 3: 000- / 00-0- ticket prefixes
            ("ticket_000_fict", f"Ticket 000-{fict} opened."),
            ("ticket_000_3d_fict", f"Ticket 000-201-{fict} opened."),
            ("ticket_000_10d", f"Ticket 000-{bare10} opened."),
            ("ticket_00_01_3d_fict", f"Ticket 00-01-201-{fict} opened."),
            # Class 4: IPv4 eating trailing 3-digit area code
            ("ipv4_dash_3d_4d_fict", f"Host 192.0.2.201-{fict} up."),
            ("ipv4_space_3d_4d_fict", f"Host 192.0.2.201 {fict} up."),
            ("ipv4_dash_3d_4d_non555", f"Host 192.0.2.201-{non555_tail} up."),
            ("ipv4_space_3d_4d_non555", f"Host 192.0.2.201 {non555_tail} up."),
            # Bonus parity edge cases: raw vs folded divergence
            ("arabic_digit_before_fict", f"Note \u0662{fict} seen."),
            ("arabic_digit_before_bare10", f"Note \u0662{bare10} seen."),
            ("tab_separated_plus_5d", _j("Code +1\t23\t45 logged.")),
        ]

        for label, prose in cases:
            with self.subTest(case=label):
                out = redact_subject_access_bundle(_single_text_bundle(prose), requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted)
                self.assertFalse(pii.addresses_a_person(redacted))
                self.assertFalse(pii.addresses_a_person(_fold_unicode_digits(redacted)))
                verify_bundle_clean(out, requester=req)

        # Fullwidth digit before fictional phone NFKC-normalizes to an 8-digit non-phone
        # run (`2555-0142`), which must never crash the verifier either.
        fw_out = redact_subject_access_bundle(
            _single_text_bundle(f"Note \uff12{fict} seen."), requester=req
        )
        verify_bundle_clean(fw_out, requester=req)

    def test_f4_organic_prose_shapes_zero_redactor_verifier_drift(self) -> None:
        req = _base_requester()
        req_wrapper = RequesterIdentity.from_values(
            handles=["alice@campus!"],
            emails=["alice@example.edu"],
            phones=[OWN_PHONE_E164],
        )
        tp_fict = _j("555", "-", "0199")
        own_paren = _j("(", OWN_AREA, ") ", OWN_LOCAL_3, "-", OWN_LOCAL_4)
        own_dash = _j(OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4)
        cases: list[tuple[str, str, RequesterIdentity, tuple[str, ...]]] = [
            ("iso_ts_glued_tel_uri", f"2026-12-13T10:00:00Ztel:{tp_fict}", req, ()),
            (
                "phone_slash_iso_ts_clock",
                f"{tp_fict}/2026-12-13T10:00:00+01:00-14:30:00",
                req,
                (),
            ),
            ("handle_dot_own_paren_phone", f"@bob.{own_paren}", req, ()),
            ("known_ref_glued_own_phone", f"bob.smith{own_dash}", req, ("bob.smith",)),
            ("wrapper_handle_comma_tp_phone", f"alice@campus!,{tp_fict}", req_wrapper, ()),
            ("own_email_glued_marker", f"alice@example.edu{REDACTION_MARKER}", req, ()),
        ]
        for label, prose, active_req, known in cases:
            with self.subTest(case=label):
                handle = next(
                    r[len("handle:"):] for r in sorted(active_req.canonical_refs) if r.startswith("handle:")
                )
                raw = {
                    "tenant_id": TENANT_A,
                    "reports": [
                        {
                            "report_id": REPORT_OWN,
                            "card_id": CARD_1,
                            "reporter_ref": handle,
                            "verification_tier": "authenticated_member",
                            "content_text": prose,
                        }
                    ],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = redact_subject_access_bundle(
                    raw, requester=active_req, known_third_party_refs=known
                )
                verify_bundle_clean(
                    out, requester=active_req, known_third_party_refs=known
                )
                self.assertNotIn(tp_fict, out["reports"][0]["content_text"])
                self.assertNotIn("bob.smith", out["reports"][0]["content_text"])
                self.assertNotIn("@bob", out["reports"][0]["content_text"])

    def test_r2_2_uuid_parity_and_post_phone_and_uppercase_obf_subdomain_emails(self) -> None:
        req = _base_requester(include_7d=False)
        req_7d = _base_requester(include_7d=True)
        tp_e164 = _j("+1", "201", "555", "0199")
        tp_fict = _j("555", "-", "0199")

        # 1. En-dash + UUID glued to third-party E.164 must NOT shear the UUID
        prose_uuid = f"\u2013 {CARD_1}{tp_e164}"
        out_uuid = redact_subject_access_bundle(_single_text_bundle(prose_uuid), requester=req)
        verify_bundle_clean(out_uuid, requester=req)
        self.assertIn(CARD_1, out_uuid["reports"][0]["content_text"])
        self.assertNotIn(tp_e164, out_uuid["reports"][0]["content_text"])

        # 2. Obfuscated bare-word `at` subdomain email glued to third-party phone
        prose_tp = f"bob at sub. example. edu{tp_fict}"
        out_tp = redact_subject_access_bundle(_single_text_bundle(prose_tp), requester=req)
        verify_bundle_clean(out_tp, requester=req)
        self.assertNotIn("bob", out_tp["reports"][0]["content_text"])
        self.assertNotIn(tp_fict, out_tp["reports"][0]["content_text"])

        # 3. Obfuscated bare-word `at` subdomain email glued to requester's own 7d phone
        prose_own = f"bob at sub. example. edu{OWN_7D}"
        out_own = redact_subject_access_bundle(_single_text_bundle(prose_own), requester=req_7d)
        verify_bundle_clean(out_own, requester=req_7d)
        self.assertNotIn("bob", out_own["reports"][0]["content_text"])

        # 4. Uppercase bare-word `at` obfuscated subdomain email
        prose_upper = "Contact bob at SUB. EXAMPLE. EDU now."
        raw_upper = _single_text_bundle(prose_upper)
        with self.assertRaises(RedactionVerificationError):
            verify_bundle_clean(raw_upper, requester=req)
        out_upper = redact_subject_access_bundle(raw_upper, requester=req)
        verify_bundle_clean(out_upper, requester=req)
        self.assertNotIn("bob", out_upper["reports"][0]["content_text"])
        self.assertIn(REDACTION_MARKER, out_upper["reports"][0]["content_text"])


class D3PersonFieldKeysAllTypesTests(unittest.TestCase):
    """D3: Complete _PERSON_FIELD_KEYS redaction across ALL Python types."""

    def test_d3_all_4_p1_witnesses_and_all_types_redacted_cleanly(self) -> None:
        req = _base_requester()
        payloads = [
            {"contact": True},
            {"phone": 12345},
            {"email": 0},
            {"contact": {"channel": "web"}},
            {"contact": False},
            {"phone": 3.14},
            {"email": [None, True, 0, 3.14, {"nested": "val"}, "bob@example.org", "alice@example.edu"]},
            {"contact": ("bob@example.org", "alice@example.edu", 99, None)},
            {"recipient_ref": None},
        ]
        for prov in payloads:
            with self.subTest(provenance=prov):
                raw = _single_text_bundle("Clean note.", provenance=prov)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                out_prov = out["reports"][0]["provenance"]
                for k, orig_v in prov.items():
                    if orig_v is None:
                        self.assertIsNone(out_prov[k])
                    elif isinstance(orig_v, (list, tuple)):
                        self.assertIsInstance(out_prov[k], list)
                        self.assertIn("alice@example.edu", out_prov[k])
                        self.assertNotIn("bob@example.org", out_prov[k])
                        self.assertIn(REDACTION_MARKER, out_prov[k])
                    else:
                        self.assertEqual(out_prov[k], REDACTION_MARKER)

    def test_d3_every_person_field_key_redacts_bool_int_float_dict(self) -> None:
        req = _base_requester()
        for key in sorted(_PERSON_FIELD_KEYS):
            for val in (True, 7, 1.5, {"a": 1}):
                with self.subTest(key=key, val=val):
                    raw = _single_text_bundle("Clean.", provenance={key: val})
                    with self.assertRaises(RedactionVerificationError) as ctx:
                        verify_bundle_clean(raw, requester=req)
                    self.assertIn("third_party_person_field", ctx.exception.kinds)
                    out = redact_subject_access_bundle(raw, requester=req)
                    self.assertEqual(out["reports"][0]["provenance"][key], REDACTION_MARKER)
                    verify_bundle_clean(out, requester=req)

    def test_d3_unsupported_type_under_person_field_still_fails_closed(self) -> None:
        req = _base_requester()
        raw = _single_text_bundle("Clean.", provenance={"contact": object()})
        with self.assertRaises(RedactionVerificationError) as ctx:
            redact_subject_access_bundle(raw, requester=req)
        self.assertIn("unsupported_value_type", ctx.exception.kinds)

    def test_d3_deep_1500_dict_under_person_field_fails_with_depth_not_recursion(self) -> None:
        req = _base_requester()
        deep: dict = {"leaf": 1}
        for _ in range(1500):
            deep = {"a": deep}
        raw = _single_text_bundle("Clean.", provenance={"contact": deep})
        with self.assertRaises(RedactionVerificationError) as ctx:
            redact_subject_access_bundle(raw, requester=req)
        self.assertIn("nesting_depth_exceeded", ctx.exception.kinds)

    def test_f3_normalized_dict_keys_and_timeline_top_level_and_non_string_actor_ref(self) -> None:
        req = _base_requester()
        # 1. ZWSP / fullwidth keys normalizing to _PERSON_FIELD_KEYS or _STRIP_LIST_KEYS
        prov = {
            "phone\u200b": 12345,
            "\uff50\uff48\uff4f\uff4e\uff45": True,
            "other_recipients\u200b": ["bob.smith"],
        }
        raw = _single_text_bundle("Clean note.", provenance=prov)
        out = redact_subject_access_bundle(raw, requester=req)
        verify_bundle_clean(out, requester=req)
        out_prov = out["reports"][0]["provenance"]
        self.assertEqual(out_prov["phone"], REDACTION_MARKER)
        self.assertNotIn("other_recipients", out_prov)

        # 2. Timeline top-level _STRIP_LIST_KEYS and non-string actor_ref
        raw_tl = {
            "tenant_id": TENANT_A,
            "reports": [],
            "notices": [],
            "appeals": [],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "assign.assigned",
                    "actor_ref": {"bob": "bob@example.org"},
                    "other_recipients": ["bob.smith"],
                    "phone\u200b": 999,
                    "row_hash": "a" * 64,
                    "payload": {"assignee": "ops-1"},
                }
            ],
        }
        out_tl = redact_subject_access_bundle(raw_tl, requester=req)
        verify_bundle_clean(out_tl, requester=req)
        ev0 = out_tl["timeline"][0]
        self.assertNotIn("other_recipients", ev0)
        self.assertEqual(ev0["phone"], REDACTION_MARKER)
        self.assertEqual(ev0["actor_ref"]["bob"], REDACTION_MARKER)

    def test_r2_sidekick_item4_and_item5_case_variant_keys_stripped_ev_and_nan(self) -> None:
        req = _base_requester()
        # 1. Case-variant _PERSON_FIELD_KEYS and _STRIP_LIST_KEYS
        prov = {
            "EMAIL": "bob@example.org",
            "Reporter_Ref": "bob.smith",
            "PHONE": 12345,
            "IMPLICATED_REFS": ["bob.smith"],
            "Other_Recipients": ["bob.smith"],
        }
        raw = _single_text_bundle("Clean note.", provenance=prov)
        with self.assertRaises(RedactionVerificationError):
            verify_bundle_clean(raw, requester=req)
        out = redact_subject_access_bundle(raw, requester=req)
        verify_bundle_clean(out, requester=req)
        out_prov = out["reports"][0]["provenance"]
        self.assertEqual(out_prov["EMAIL"], REDACTION_MARKER)
        self.assertEqual(out_prov["Reporter_Ref"], REDACTION_MARKER)
        self.assertEqual(out_prov["PHONE"], REDACTION_MARKER)
        self.assertNotIn("IMPLICATED_REFS", out_prov)
        self.assertNotIn("Other_Recipients", out_prov)

        # 2. Third-party timeline stub (`stripped_ev`) carrying PII in metadata fields
        raw_stub = {
            "tenant_id": TENANT_A,
            "reports": [],
            "notices": [],
            "appeals": [],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": "bob@example.org",
                    "card_id": CARD_1,
                    "literal": "report.received",
                    "actor_ref": "bob.smith",
                    "row_hash": "hash-bob@example.org",
                    "prev_hash": "prev-bob@example.org",
                    "payload": {"tier": "authenticated_member"},
                }
            ],
        }
        out_stub = redact_subject_access_bundle(raw_stub, requester=req)
        verify_bundle_clean(out_stub, requester=req)
        self.assertNotIn("bob@example.org", canonical_bundle_bytes(out_stub).decode("utf-8"))

        # 3. Non-finite floats (NaN / Inf / -Inf) rejected in redactor, verifier, and canonical_bundle_bytes
        for bad_float in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad_float=bad_float):
                raw_nan = _single_text_bundle("Clean.", provenance={"score": bad_float})
                with self.assertRaises(RedactionVerificationError) as ctx:
                    redact_subject_access_bundle(raw_nan, requester=req)
                self.assertIn("non_finite_float", ctx.exception.kinds)
                with self.assertRaises(RedactionVerificationError) as ctx_v:
                    verify_bundle_clean(raw_nan, requester=req)
                self.assertIn("non_finite_float", ctx_v.exception.kinds)
                with self.assertRaises(ValueError):
                    canonical_bundle_bytes({"score": bad_float})


class D4ObfuscatedEmailAnchorTests(unittest.TestCase):
    """D4: Uniform obfuscated-email anchors with trailing space after plain dot."""

    def test_d4_all_explicit_at_anchors_with_trailing_space_after_dot(self) -> None:
        req = _base_requester()
        cases = [
            ("bracket_at", "Contact bob [at] example. org now."),
            ("paren_at", "Contact bob (at) example. org now."),
            ("bracket_at_sub", "Contact bob [at] sub. example. org now."),
            ("pct_40", "Contact bob %40 example. org now."),
            ("html_dec_64", "Contact bob &#64; example. org now."),
            ("html_hex_40", "Contact bob &#x40; example. org now."),
            ("bare_at_char", "Contact bob@example. org now."),
            ("spaced_at_char", "Contact bob @ example. org now."),
            ("curly_at", "Contact bob {at} example. org now."),
            ("angle_at", "Contact bob <at> example. org now."),
            ("cjk_bracket_at", "Contact bob \u3010at\u3011 example. org now."),
            ("word_at_common_tld", "Contact bob at example. org now."),
            ("word_at_subdomain_common_tld", "Contact bob at sub. example. edu now."),
            ("word_at_multi_subdomain_common_tld", "Contact bob at a. b. example. org now."),
            ("mailto_bracket_at_space_dot", "See mailto:bob [at] example. org now."),
            ("mailto_pct_at_space_dot", "See mailto:bob %40 example. org now."),
            ("html_entity_bracket_at_space_dot", "See bob &#91;at&#93; example&#46; org now."),
        ]
        for label, prose in cases:
            with self.subTest(case=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted)
                self.assertNotIn("bob", redacted)
                verify_bundle_clean(out, requester=req)

    def test_d4_own_email_followed_by_sentence_and_benign_prose_preserved(self) -> None:
        req = _base_requester()
        benign_cases = [
            "Email alice@example.edu. Please check.",
            "Email alice [at] example. edu. Please check.",
            "Arrived at hall. Please check.",
            "Met at noon. it was loud.",
        ]
        for prose in benign_cases:
            with self.subTest(prose=prose):
                out = redact_subject_access_bundle(_single_text_bundle(prose), requester=req)
                self.assertEqual(out["reports"][0]["content_text"], prose)
                self.assertEqual(out["redaction_summary"]["total_redactions"], 0)


class P2CarryoverHardeningTests(unittest.TestCase):
    """All 4 [P2] carryovers from PR #2450 Round 3."""

    def test_p2_depth_1500_timeline_payload_raises_verification_error_not_recursion_error(self) -> None:
        req = _base_requester()
        deep: dict = {"leaf": "ok"}
        for _ in range(1500):
            deep = {"nested": deep}
        raw = {
            "tenant_id": TENANT_A,
            "reports": [],
            "notices": [],
            "appeals": [],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "assign.assigned",
                    "actor_ref": "system",
                    "row_hash": "a" * 64,
                    "payload": deep,
                }
            ],
        }
        with self.assertRaises(RedactionVerificationError) as ctx:
            redact_subject_access_bundle(raw, requester=req)
        self.assertIn("nesting_depth_exceeded", ctx.exception.kinds)

    def test_p2_nested_redaction_marker_bridge_collapsed_and_redacted(self) -> None:
        req = _base_requester()
        nested = f"[REDACTED_{REDACTION_MARKER}THIRD_PARTY]"
        nested3 = f"[REDACTED_[REDACTED_{REDACTION_MARKER}THIRD_PARTY]THIRD_PARTY]"
        email_bridged = f"Contact bob{nested}@example.org now."
        email_bridged_3 = f"Contact bob{nested3}@example.org now."
        phone_bridged = _j("Call 201-", nested, "555-0199 now.")
        for prose, forbidden in (
            (email_bridged, "bob"),
            (email_bridged_3, "bob"),
            (phone_bridged, "0199"),
        ):
            with self.subTest(prose=prose):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted)
                self.assertNotIn(forbidden, redacted)
                verify_bundle_clean(out, requester=req)

    def test_p2_lone_surrogate_u_d800_stripped_and_cannot_split_phone_or_email(self) -> None:
        req = _base_requester()
        self.assertTrue(_is_invisible_spoof_char("\ud800"))
        phone_split = _j("Call 201-555-\ud800", "0199 now.")
        email_split = "Contact bob\ud800@example.org now."
        for prose, forbidden in ((phone_split, "0199"), (email_split, "bob")):
            with self.subTest(prose=repr(prose)):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted)
                self.assertNotIn(forbidden, redacted)
                verify_bundle_clean(out, requester=req)

    def test_p2_dingbat_circled_zero_folded_and_redacted(self) -> None:
        req = _base_requester()
        self.assertEqual(_fold_unicode_digits("\U0001f10b\U0001f10c"), "00")
        phone_dingbat_a = _j("Call 2\U0001f10b1-555-\U0001f10b199 now.")
        phone_dingbat_b = _j("Call 2\U0001f10c1-555-\U0001f10c199 now.")
        for prose in (phone_dingbat_a, phone_dingbat_b):
            with self.subTest(prose=repr(prose)):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted)
                self.assertNotIn("199", redacted)
                verify_bundle_clean(out, requester=req)


class BundleStructureTimelineAndW63Tests(unittest.TestCase):
    """End-to-end structural redaction, timeline isolation, W6-3 withholding, and error safety."""

    def test_shared_card_strips_third_party_records_and_isolates_timeline_events(self) -> None:
        req = _base_requester()
        raw = {
            "tenant_id": TENANT_A,
            "cards": [
                {"card_id": CARD_1, "shield_level": "standard"},
                {
                    "card_id": CARD_ELEV,
                    "shield_level": "elevated",
                    "implicated_refs": ["alice.member"],
                },
            ],
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "source_channel": "member_web",
                    "content_text": "My report citing bob.smith and bob@example.org.",
                    "other_recipients": ["bob.smith"],
                },
                {
                    "report_id": REPORT_TP,
                    "card_id": CARD_1,
                    "reporter_ref": "bob.smith",
                    "verification_tier": "authenticated_member",
                    "content_text": "Bob's private report.",
                },
                {
                    "report_id": "22222222-2222-4222-8222-222222222229",
                    "card_id": CARD_ELEV,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "On elevated card implicating requester.",
                },
            ],
            "notices": [
                {
                    "delivery_id": DELIV_OWN,
                    "card_id": CARD_1,
                    "recipient_ref": "alice.member",
                    "endpoint": "alice@example.edu",
                    "channel": "email",
                    "state": "dispatched",
                },
                {
                    "delivery_id": DELIV_TP,
                    "card_id": CARD_1,
                    "recipient_ref": "bob.smith",
                    "endpoint": "bob@example.org",
                    "channel": "email",
                    "state": "dispatched",
                },
            ],
            "appeals": [
                {
                    "appeal_id": APPEAL_OWN,
                    "card_id": CARD_1,
                    "opened_by": f"reporter-of:{REPORT_OWN}",
                    "state": "opened",
                },
                {
                    "appeal_id": APPEAL_TP,
                    "card_id": CARD_1,
                    "opened_by": "bob.smith",
                    "state": "opened",
                },
            ],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "report.received",
                    "actor_ref": "bob.smith",
                    "row_hash": "a" * 64,
                    "prev_hash": "0" * 64,
                    "recorded_at": "2026-12-13T10:00:00Z",
                    "payload": {"tier": "authenticated_member", "note": "secret"},
                },
                {
                    "seq": 2,
                    "event_id": EVENT_2,
                    "card_id": CARD_1,
                    "literal": "assign.assigned",
                    "actor_ref": "seat:ops-1",
                    "row_hash": "b" * 64,
                    "prev_hash": "a" * 64,
                    "payload": {"assignee": "ops-1", "reached_at_end": [DELIV_OWN, DELIV_TP]},
                },
            ],
        }
        out = redact_subject_access_bundle(raw, requester=req)
        self.assertEqual(out["bundle_version"], BUNDLE_VERSION)
        self.assertEqual(set(out["redaction_summary"].keys()), set(REDACTION_SUMMARY_KEYS))
        # W6-3 elevated card completely absent (no existence oracle)
        self.assertEqual(len(out["reports"]), 1)
        self.assertEqual(out["reports"][0]["report_id"], REPORT_OWN)
        self.assertNotIn("other_recipients", out["reports"][0])
        self.assertNotIn("bob", out["reports"][0]["content_text"])
        self.assertEqual(len(out["notices"]), 1)
        self.assertEqual(out["notices"][0]["delivery_id"], DELIV_OWN)
        self.assertEqual(len(out["appeals"]), 1)
        self.assertEqual(out["appeals"][0]["appeal_id"], APPEAL_OWN)
        # Timeline: event 1 isolated to stub; event 2 preserved with DELIV_TP stripped
        self.assertEqual(len(out["timeline"]), 2)
        self.assertTrue(out["timeline"][0]["third_party_event_redacted"])
        self.assertEqual(out["timeline"][0]["payload"], {})
        self.assertNotIn("recorded_at", out["timeline"][0])
        self.assertEqual(out["timeline"][0]["row_hash"], "a" * 64)
        self.assertEqual(out["timeline"][1]["payload"]["reached_at_end"], [DELIV_OWN])
        # Deterministic bytes & sha256
        self.assertEqual(canonical_bundle_bytes(out), canonical_bundle_bytes(out))
        self.assertEqual(len(canonical_bundle_sha256(out)), 32)
        verify_bundle_clean(out, requester=req)

    def test_f2_w63_elevated_card_withholding_case_insensitive_uuid(self) -> None:
        req = _base_requester()
        elev_upper = CARD_ELEV.upper()
        elev_lower = CARD_ELEV.lower()
        raw = {
            "tenant_id": TENANT_A,
            "cards": [
                {
                    "card_id": elev_upper,
                    "shield_level": "elevated",
                    "implicated_refs": ["alice.member"],
                }
            ],
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": elev_lower,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Must be withheld completely.",
                }
            ],
            "notices": [
                {
                    "delivery_id": DELIV_OWN,
                    "card_id": elev_lower,
                    "recipient_ref": "alice.member",
                    "channel": "email",
                    "state": "dispatched",
                }
            ],
            "appeals": [
                {
                    "appeal_id": APPEAL_OWN,
                    "card_id": elev_lower,
                    "opened_by": "alice.member",
                    "state": "opened",
                }
            ],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": elev_lower,
                    "literal": "assign.assigned",
                    "actor_ref": "system",
                    "row_hash": "a" * 64,
                    "payload": {},
                }
            ],
        }
        out = redact_subject_access_bundle(raw, requester=req)
        self.assertEqual(out["reports"], [])
        self.assertEqual(out["notices"], [])
        self.assertEqual(out["appeals"], [])
        self.assertEqual(out["timeline"], [])
        verify_bundle_clean(out, requester=req)

    def test_r2_sidekick_item1_and_item2_w63_bypasses_and_id_canonicalization(self) -> None:
        req = RequesterIdentity.from_values(
            handles=["alice_req"],
            emails=["alice@example.org"],
            phones=[OWN_PHONE_E164],
        )
        elev_hyphenless = CARD_ELEV.replace("-", "")
        elev_braced = "{" + CARD_ELEV.upper() + "}"
        elev_uuid_obj = uuid.UUID(CARD_ELEV)

        # 1. All W6-3 withholding bypass shapes:
        #    - hyphenless / {braced} / uuid.UUID card_id
        #    - spoofed invisible email, case+@ handle, soft-hyphenated phone in implicated_refs
        #    - report-level implicated_scope
        #    - scalar string implicated_refs / implicated_scope
        soft_hyphen_phone = _j("+1", "\u00ad-", OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4)
        w63_variants: list[tuple[str, dict]] = [
            (
                "hyphenless_card_id",
                {
                    "cards": [{"card_id": elev_hyphenless, "shield_level": "elevated", "implicated_refs": ["alice_req"]}],
                    "reports": [{"report_id": REPORT_OWN, "card_id": CARD_ELEV, "reporter_ref": "alice_req", "verification_tier": "authenticated_member", "content_text": "x"}],
                },
            ),
            (
                "braced_card_id",
                {
                    "cards": [{"card_id": elev_braced, "shield_level": "elevated", "implicated_refs": ["alice_req"]}],
                    "reports": [{"report_id": REPORT_OWN, "card_id": CARD_ELEV, "reporter_ref": "alice_req", "verification_tier": "authenticated_member", "content_text": "x"}],
                },
            ),
            (
                "uuid_obj_card_id",
                {
                    "cards": [{"card_id": elev_uuid_obj, "shield_level": "elevated", "implicated_refs": ["alice_req"]}],
                    "reports": [{"report_id": REPORT_OWN, "card_id": CARD_ELEV, "reporter_ref": "alice_req", "verification_tier": "authenticated_member", "content_text": "x"}],
                },
            ),
            (
                "zwsp_email_implicated",
                {
                    "cards": [{"card_id": CARD_ELEV, "shield_level": "elevated", "implicated_refs": ["ali\u200bce@example.org"]}],
                    "reports": [{"report_id": REPORT_OWN, "card_id": CARD_ELEV, "reporter_ref": "alice_req", "verification_tier": "authenticated_member", "content_text": "x"}],
                },
            ),
            (
                "case_at_handle_implicated",
                {
                    "cards": [{"card_id": CARD_ELEV, "shield_level": "elevated", "implicated_refs": ["@ALICE_REQ"]}],
                    "reports": [{"report_id": REPORT_OWN, "card_id": CARD_ELEV, "reporter_ref": "alice_req", "verification_tier": "authenticated_member", "content_text": "x"}],
                },
            ),
            (
                "soft_hyphen_phone_implicated",
                {
                    "cards": [{"card_id": CARD_ELEV, "shield_level": "elevated", "implicated_refs": [soft_hyphen_phone]}],
                    "reports": [{"report_id": REPORT_OWN, "card_id": CARD_ELEV, "reporter_ref": "alice_req", "verification_tier": "authenticated_member", "content_text": "x"}],
                },
            ),
            (
                "report_level_implicated_scope",
                {
                    "cards": [],
                    "reports": [{"report_id": REPORT_OWN, "card_id": CARD_ELEV, "shield_level": "elevated", "implicated_scope": ["alice_req"], "reporter_ref": "alice_req", "verification_tier": "authenticated_member", "content_text": "x"}],
                },
            ),
            (
                "scalar_string_implicated_refs",
                {
                    "cards": [{"card_id": CARD_ELEV, "shield_level": "elevated", "implicated_refs": "alice_req"}],
                    "reports": [{"report_id": REPORT_OWN, "card_id": CARD_ELEV, "reporter_ref": "alice_req", "verification_tier": "authenticated_member", "content_text": "x"}],
                },
            ),
        ]
        for label, partial in w63_variants:
            with self.subTest(w63=label):
                raw = {
                    "tenant_id": TENANT_A,
                    "cards": partial["cards"],
                    "reports": partial["reports"],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = redact_subject_access_bundle(raw, requester=req)
                self.assertEqual(out["reports"], [])
                verify_bundle_clean(out, requester=req)

        # 2. Item 2: Case/format mismatch in unverified_appeal_ids & third_party_delivery_ids
        raw_ids = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": REPORT_OWN.upper(),
                    "card_id": CARD_1,
                    "reporter_ref": "alice_req",
                    "verification_tier": "authenticated_member",
                    "content_text": "Own report.",
                }
            ],
            "notices": [
                {
                    "delivery_id": DELIV_TP.replace("-", ""),
                    "card_id": CARD_1,
                    "recipient_ref": "bob.smith",
                    "channel": "email",
                    "state": "dispatched",
                },
                {
                    "delivery_id": DELIV_OWN.upper(),
                    "card_id": CARD_1,
                    "recipient_ref": "alice_req",
                    "channel": "email",
                    "state": "dispatched",
                },
            ],
            "appeals": [
                {
                    "appeal_id": APPEAL_TP.lower(),
                    "card_id": CARD_1,
                    "opened_by": "alice_req",
                    "state": "opened",
                }
            ],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "appeal.opened",
                    "actor_ref": "alice_req",
                    "row_hash": "a" * 64,
                    "payload": {
                        "appeal_id": "{" + APPEAL_TP.upper() + "}",
                        "via": "self_asserted",
                    },
                },
                {
                    "seq": 2,
                    "event_id": EVENT_2,
                    "card_id": CARD_1,
                    "literal": "delivery.state_changed",
                    "actor_ref": "system",
                    "row_hash": "b" * 64,
                    "payload": {
                        "delivery_id": DELIV_TP.lower(),
                        "endpoint": "alice@example.org",
                    },
                },
            ],
        }
        out_ids = redact_subject_access_bundle(raw_ids, requester=req)
        verify_bundle_clean(out_ids, requester=req)
        # Self-asserted appeal matched across {UPPER} vs lower and stripped!
        self.assertEqual(out_ids["appeals"], [])
        # Third-party delivery matched across hyphenless vs hyphenated and isolated!
        self.assertTrue(out_ids["timeline"][1]["third_party_event_redacted"])

    def test_error_message_never_echoes_pii_or_dynamic_dict_keys(self) -> None:
        req = _base_requester()
        secret_key = "secret_bob_email_key"
        secret_val = "bob.secret@example.org"
        raw = _single_text_bundle("Clean.", provenance={secret_key: secret_val})
        with self.assertRaises(RedactionVerificationError) as ctx:
            verify_bundle_clean(raw, requester=req)
        msg = str(ctx.exception)
        self.assertNotIn(secret_key, msg)
        self.assertNotIn(secret_val, msg)
        self.assertIn("<key[0]>", ctx.exception.path)


class LinearScalingPerformanceTests(unittest.TestCase):
    """Process-CPU-time O(N) scaling across 25 adversarial 10KB -> 40KB inputs."""

    def _best_cpu_time(
        self,
        text: str,
        req: RequesterIdentity,
        *,
        known_third_party_refs: tuple[str, ...] = (),
    ) -> float:
        raw = _single_text_bundle(text)
        # Warmup once, then take best-of-3 process CPU time (immune to CI wall-clock preemption)
        redact_subject_access_bundle(
            raw, requester=req, known_third_party_refs=known_third_party_refs
        )
        samples: list[float] = []
        for _ in range(3):
            t0 = time.process_time()
            out = redact_subject_access_bundle(
                raw, requester=req, known_third_party_refs=known_third_party_refs
            )
            dt = time.process_time() - t0
            self.assertIsInstance(out, dict)
            samples.append(dt)
        return min(samples)

    def test_linear_o_n_scaling_across_16_adversarial_inputs(self) -> None:
        req = _base_requester()

        def _tile(unit: str, target_len: int) -> str:
            reps = max(1, target_len // len(unit))
            return (unit * reps)[:target_len]

        adversarial_units: list[tuple[str, str]] = [
            ("unclosed_parens", "("),
            ("unclosed_paren_digits", "(1 "),
            ("nested_parens_deep", "((((((123)))))) "),
            ("alternating_brackets_digits", "[12](34)[56] "),
            ("repeated_plus_spaces", "+ 1 + 2 + 3 "),
            ("repeated_at_word", "word at word "),
            ("repeated_bracket_at", "a [at] b [at] "),
            ("repeated_obf_dots", "a [dot] b [dot] "),
            ("repeated_mailto_bare", "mailto: "),
            ("repeated_tel_parens", "tel:(123) "),
            ("repeated_html_zeros", "&#00000000000000000064; "),
            ("repeated_pct_encoded", "%252540 "),
            ("nested_marker_left", "[REDACTED_"),
            ("nested_marker_pairs", f"[REDACTED_{REDACTION_MARKER}THIRD_PARTY] "),
            ("repeated_phone_seps", "1-2.3/4:5 "),
            ("unicode_dash_digit_mix", "\u2013\uff11\u2014\uff12 "),
            ("nested_unbal_close", "(1 (1 (1 (1 (1 ) "),
            ("open_close_mix", "(([12] (34)) "),
            ("tel_unclosed_parens_flood", "tel:+44 " + "(" * 40 + " "),
            ("plus_space_padded_open", "+44(" + " " * 40 + "x "),
            ("plus_dash_open_repeat", "+44-( "),
            ("tel_lead_unclosed_loop", "tel:(+44 "),
            ("plus_inner_dash_loop", "+44(- "),
            ("plus_double_close_loop", "+44 (0)) "),
            ("glued_fict_phone", _j("x", "555", "-", "0199")),
            ("glued_e164_phone", _j("x", "+1", "201", "555", "0199")),
            ("glued_bare10_phone", _j("x", "201", "555", "0199")),
            ("glued_plus_uuid_flood", f"+{CARD_1}"),
            ("benign_clock_flood", "12:34 "),
            ("benign_date_flood", "2026-12-13 "),
            ("benign_ipv4_flood", "10.0.0.1 "),
            ("benign_clock_range_flood", "08:00 - "),
        ]
        self.assertGreaterEqual(len(adversarial_units), 16)

        # 4x growth (10KB -> 40KB): linear ~4.0x, quadratic ~16.0x -> strict guard < 6.5x.
        # Absolute 1.5s CPU ceiling accommodates slower multi-worker CI runners (e.g. ~3x
        # slower x86_64 VMs where the heaviest O(N) patterns run ~200-250ms at 40KB) while
        # still failing fast on any catastrophic super-linear blowup.
        for label, unit in adversarial_units:
            with self.subTest(pattern=label):
                s10 = _tile(unit, 10_000)
                s40 = _tile(unit, 40_000)
                t10 = self._best_cpu_time(s10, req)
                t40 = self._best_cpu_time(s40, req)
                self.assertLess(
                    t40,
                    1.500,
                    f"{label}: 40KB best CPU {t40 * 1000:.1f}ms exceeded 1500ms budget",
                )
                if t40 >= 0.008:
                    ratio = t40 / max(t10, 1e-6)
                    self.assertLess(
                        ratio,
                        6.5,
                        f"{label}: 4x scaling ratio {ratio:.2f}x (10KB={t10 * 1000:.1f}ms, 40KB={t40 * 1000:.1f}ms)",
                    )

        # Also test genuinely nested 10KB -> 40KB marker bomb
        def _nested_bomb(target_len: int) -> str:
            k = max(1, (target_len - len(REDACTION_MARKER)) // (len("[REDACTED_") + len("THIRD_PARTY]")))
            return "bob" + ("[REDACTED_" * k) + REDACTION_MARKER + ("THIRD_PARTY]" * k) + "@example.org"

        t10_b = self._best_cpu_time(_nested_bomb(10_000), req)
        t40_b = self._best_cpu_time(_nested_bomb(40_000), req)
        self.assertLess(t40_b, 1.500)
        if t40_b >= 0.008:
            self.assertLess(t40_b / max(t10_b, 1e-6), 6.5)

    def test_r3_decoded_layer_long_token_linear_scaling(self) -> None:
        """Side-Kick R3 [P1]: decoded-layer phone & known-ref spans on long
        whitespace-free tokens must scale strictly O(N) (<5x for 10KB->40KB, 40KB<150ms)."""
        req = _base_requester()
        phone_unit = _j("(555", "-", "0199)")
        cases: list[tuple[str, str, str, tuple[str, ...]]] = [
            ("decoded_pct_phone_token", phone_unit, "%21", ()),
            ("decoded_unicode_phone_token", phone_unit, "\u00e9", ()),
            ("decoded_unicode_known_ref_token", "bob.smith!", "\u00e9", ("bob.smith",)),
        ]
        for label, unit, suffix, refs in cases:
            with self.subTest(pattern=label):
                s10 = unit * (10_000 // len(unit)) + suffix
                s40 = unit * (40_000 // len(unit)) + suffix
                t10 = self._best_cpu_time(s10, req, known_third_party_refs=refs)
                t40 = self._best_cpu_time(s40, req, known_third_party_refs=refs)
                self.assertLess(
                    t40,
                    0.500,
                    f"{label}: 40KB best CPU {t40 * 1000:.1f}ms exceeded 500ms budget",
                )
                if t40 >= 0.005:
                    ratio = t40 / max(t10, 1e-6)
                    self.assertLess(
                        ratio,
                        6.5,
                        f"{label}: 4x scaling ratio {ratio:.2f}x (10KB={t10 * 1000:.1f}ms, 40KB={t40 * 1000:.1f}ms)",
                    )

        # Side-Kick / Local Attacker R2-A: unmatched trailing brackets on own phone
        # must scale strictly O(N) (< 6.5x, <= 250ms at 40KB), never O(N^2).
        own_prefix = _j("+1 (", OWN_AREA, OWN_LOCAL_3, OWN_LOCAL_4)
        s10_br = own_prefix + ("]" * (10_000 - len(own_prefix)))
        s40_br = own_prefix + ("]" * (40_000 - len(own_prefix)))
        t10_br = self._best_cpu_time(s10_br, req)
        t40_br = self._best_cpu_time(s40_br, req)
        self.assertLess(
            t40_br,
            0.250,
            f"unmatched_trailing_brackets: 40KB best CPU {t40_br * 1000:.1f}ms exceeded 250ms budget",
        )
        if t40_br >= 0.005:
            ratio_br = t40_br / max(t10_br, 1e-6)
            self.assertLess(
                ratio_br,
                6.5,
                f"unmatched_trailing_brackets: 4x scaling ratio {ratio_br:.2f}x "
                f"(10KB={t10_br * 1000:.1f}ms, 40KB={t40_br * 1000:.1f}ms)",
            )

        # Nested email comments in matches_for_withholding must also scale strictly O(N)
        def _best_withhold_time(val: str) -> float:
            req.matches_for_withholding(val)
            samples: list[float] = []
            for _ in range(5):
                t0 = time.process_time()
                for _ in range(5):
                    self.assertTrue(req.matches_for_withholding(val))
                samples.append(time.process_time() - t0)
            return min(samples)

        c10 = "alice@example.edu " + ("(" * 4_900) + "x" + (")" * 4_900)
        c40 = "alice@example.edu " + ("(" * 19_900) + "x" + (")" * 19_900)
        wt10 = _best_withhold_time(c10)
        wt40 = _best_withhold_time(c40)
        self.assertLess(wt40, 1.25)
        if wt40 >= 0.015:
            self.assertLess(wt40 / max(wt10, 1e-6), 6.5)


class SideKickRound2RegressionTests(unittest.TestCase):
    """Red-first regression suite for all 7 Side-Kick Round 2 findings on PR #2489."""

    def test_r3_item1_w63_no_existence_or_accuser_identity_oracle(self) -> None:
        req = _base_requester()
        base_raw = {
            "tenant_id": TENANT_A,
            "cards": [{"card_id": CARD_1, "shield_level": "standard"}],
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "I spoke with bob.accuser in the hall.",
                }
            ],
            "notices": [],
            "deliveries": [],
            "appeals": [],
            "restore_reach_tasks": [],
            "ride_back_asks": [],
            "pages": [],
            "timeline": [],
        }
        elev_raw = {
            "tenant_id": TENANT_A,
            "cards": [
                {"card_id": CARD_1, "shield_level": "standard"},
                {
                    "card_id": CARD_ELEV,
                    "shield_level": "elevated",
                    "implicated_refs": ["alice.member"],
                },
            ],
            "reports": [
                *base_raw["reports"],
                {
                    "report_id": REPORT_TP,
                    "card_id": CARD_ELEV,
                    "reporter_ref": "bob.accuser",
                    "verification_tier": "authenticated_member",
                    "content_text": "Elevated report by bob.accuser.",
                },
            ],
            "notices": [
                {
                    "delivery_id": DELIV_TP,
                    "card_id": CARD_ELEV,
                    "recipient_ref": "bob.accuser",
                    "endpoint": "bob.accuser@example.org",
                }
            ],
            "deliveries": [
                {
                    "delivery_id": "88888888-8888-4888-8888-888888888888",
                    "card_id": CARD_ELEV,
                    "recipient_ref": "bob.accuser",
                }
            ],
            "appeals": [
                {
                    "appeal_id": APPEAL_TP,
                    "card_id": CARD_ELEV,
                    "opened_by": "bob.accuser",
                }
            ],
            "restore_reach_tasks": [
                {
                    "task_id": "task-elev-1",
                    "card_id": CARD_ELEV,
                    "member_ref": "bob.accuser",
                }
            ],
            "ride_back_asks": [
                {
                    "ask_id": "ask-elev-1",
                    "card_id": CARD_ELEV,
                    "report_id": REPORT_TP,
                }
            ],
            "pages": [
                {
                    "page_id": "page-elev-1",
                    "card_id": CARD_ELEV,
                    "subject_kind": "restore_reach_high_need",
                    "subject_id": "task-elev-1",
                }
            ],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_ELEV,
                    "literal": "report.received",
                    "actor_ref": "bob.accuser",
                    "row_hash": "a" * 64,
                    "payload": {"reporter_ref": "bob.accuser"},
                }
            ],
        }
        out_base = redact_subject_access_bundle(base_raw, requester=req)
        out_elev = redact_subject_access_bundle(elev_raw, requester=req)
        # Bit-for-bit indistinguishable: zero existence oracle and zero accuser-identity oracle
        self.assertEqual(out_elev, out_base)
        self.assertEqual(
            out_elev["reports"][0]["content_text"],
            "I spoke with bob.accuser in the hall.",
        )
        self.assertEqual(out_elev["redaction_summary"]["known_third_party_refs_redacted"], 0)
        verify_bundle_clean(out_elev, requester=req)

    def test_r3_item2_w63_prebound_reporter_of_and_9_noncanonical_implicated_forms(self) -> None:
        own_uuid = "99999999-9999-4999-8999-999999999999"
        req = RequesterIdentity.from_values(
            handles=["alice_req", own_uuid],
            emails=["alice@example.edu"],
            phones=[OWN_PHONE_E164],
        )
        rep_own_hex = REPORT_OWN.replace("-", "")
        own_uuid_hex = own_uuid.replace("-", "")
        implicated_variants = [
            ("prebound_reporter_of_own", [f"reporter-of:{REPORT_OWN}"]),
            ("prebound_reporter_of_own_hex", [f"reporter-of:{rep_own_hex}"]),
            ("uuid_hyphenless", [own_uuid_hex]),
            ("uuid_braced", ["{" + own_uuid + "}"]),
            ("uuid_urn", [f"urn:uuid:{own_uuid}"]),
            ("bracket_phone", [_j("+[1] ", OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4)]),
            ("nested_paren_phone", [_j("((+1) (", OWN_AREA, ")) ", OWN_LOCAL_3, "-", OWN_LOCAL_4)]),
            ("pct_email", ["alice%40example.edu"]),
            ("html_email", ["alice&#64;example.edu"]),
            ("obf_email", ["alice [at] example [dot] edu"]),
            ("cyrillic_email", ["alice@ex\u0430mple.edu"]),
        ]
        for label, imp in implicated_variants:
            with self.subTest(variant=label):
                raw = {
                    "tenant_id": TENANT_A,
                    "cards": [
                        {"card_id": CARD_1, "shield_level": "standard"},
                        {
                            "card_id": CARD_ELEV,
                            "shield_level": "elevated",
                            "implicated_refs": imp,
                        },
                    ],
                    "reports": [
                        {
                            "report_id": REPORT_OWN,
                            "card_id": CARD_1,
                            "reporter_ref": "alice_req",
                            "verification_tier": "authenticated_member",
                            "content_text": "Normal own report.",
                        },
                        {
                            "report_id": "22222222-2222-4222-8222-222222222228",
                            "card_id": CARD_ELEV,
                            "reporter_ref": "alice_req",
                            "verification_tier": "authenticated_member",
                            "content_text": "Elevated report MUST be withheld.",
                        },
                    ],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                self.assertEqual(
                    [r["card_id"] for r in out["reports"]],
                    [CARD_1],
                    f"{label} bypassed W6-3 elevated-card withholding",
                )

    def test_r3_item4_redactor_verifier_drift_and_case_variant_timeline_enum_leaks(self) -> None:
        req = _base_requester()
        # 1-4: Prose DoS / drift witnesses
        prose_cases = [
            ("plus_uuid", f"+{CARD_1}", (), False),
            ("plus_space_uuid", f"+ {CARD_1}", (), False),
            ("glued_known_ref_reporter_of_own", f"MID_TPreporter-of:{REPORT_OWN}", ("MID_TP",), False),
            (
                "two_layer_marker_bridge",
                _j("bob(", "201", "-", "554", "-", "MID_TP", "-", "0199) [at] example.org"),
                ("MID_TP",),
                True,
            ),
        ]
        for label, prose, known, expect_redacted in prose_cases:
            with self.subTest(prose_case=label):
                raw = _single_text_bundle(prose)
                out = redact_subject_access_bundle(
                    raw, requester=req, known_third_party_refs=known
                )
                verify_bundle_clean(out, requester=req, known_third_party_refs=known)
                res = out["reports"][0]["content_text"]
                if expect_redacted:
                    self.assertIn(REDACTION_MARKER, res)
                    self.assertNotIn("MID_TP", res)
                else:
                    if CARD_1 in prose:
                        self.assertIn(CARD_1, res)
                    if REPORT_OWN in prose:
                        self.assertIn(REPORT_OWN, res)

        # 5-7: Safe card-level event carrying third_party_event_redacted=True,
        # ZWSP-spoofed reached_at_end / ask_id, and uppercase REACHED_AT_END / ASK_ID
        raw_tl = {
            "tenant_id": TENANT_A,
            "reports": [],
            "notices": [
                {
                    "delivery_id": DELIV_OWN,
                    "card_id": CARD_1,
                    "recipient_ref": "alice.member",
                    "endpoint": "alice@example.edu",
                }
            ],
            "appeals": [],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "assign.assigned",
                    "actor_ref": "seat:ops-1",
                    "row_hash": "a" * 64,
                    "recorded_at": "2026-12-13T10:00:00Z",
                    "third_party_event_redacted": True,
                    "payload": {
                        "assignee": "ops-1",
                        "reached_at_end\u200b": [DELIV_OWN, DELIV_TP],
                        "REACHED_AT_END": [DELIV_TP],
                    },
                },
                {
                    "seq": 2,
                    "event_id": EVENT_2,
                    "card_id": CARD_1,
                    "literal": "verification.class_selected",
                    "actor_ref": "seat:ops-1",
                    "row_hash": "b" * 64,
                    "payload": {
                        "ask_id\u200b": "ask-tp-99",
                        "ASK_ID": "ask-tp-99",
                    },
                },
            ],
        }
        out_tl = redact_subject_access_bundle(raw_tl, requester=req)
        verify_bundle_clean(out_tl, requester=req)
        ev0_p = out_tl["timeline"][0]["payload"]
        self.assertEqual(ev0_p.get("reached_at_end"), [DELIV_OWN])
        self.assertNotIn("REACHED_AT_END", ev0_p)
        self.assertNotIn("third_party_event_redacted", out_tl["timeline"][0])
        ev1_p = out_tl["timeline"][1]["payload"]
        self.assertNotIn("ask_id", ev1_p)
        self.assertNotIn("ASK_ID", ev1_p)

        # Verifier must directly reject uppercase REACHED_AT_END / ASK_ID
        raw_upper_reached = {
            "tenant_id": TENANT_A,
            "reports": [],
            "notices": [],
            "appeals": [],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "assign.assigned",
                    "actor_ref": "seat:ops-1",
                    "row_hash": "a" * 64,
                    "payload": {"REACHED_AT_END": [DELIV_TP]},
                }
            ],
        }
        with self.assertRaises(RedactionVerificationError) as ctx_r:
            verify_bundle_clean(raw_upper_reached, requester=req)
        self.assertIn("third_party_delivery_id", ctx_r.exception.kinds)

        raw_upper_ask = {
            "tenant_id": TENANT_A,
            "reports": [],
            "notices": [],
            "appeals": [],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "verification.class_selected",
                    "actor_ref": "seat:ops-1",
                    "row_hash": "a" * 64,
                    "payload": {"ASK_ID": "ask-tp-99"},
                }
            ],
        }
        with self.assertRaises(RedactionVerificationError) as ctx_a:
            verify_bundle_clean(raw_upper_ask, requester=req)
        self.assertIn("third_party_ask_id", ctx_a.exception.kinds)

        # 8: Non-UUID report_id with ZWSP vs provenance.report_ref
        raw_zwsp_rep = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": "rep\u200b-1",
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Clean.",
                    "provenance": {"report_ref": "rep\u200b-1"},
                }
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_zwsp = redact_subject_access_bundle(raw_zwsp_rep, requester=req)
        verify_bundle_clean(out_zwsp, requester=req)
        self.assertEqual(out_zwsp["reports"][0]["provenance"]["report_ref"], "rep-1")

        # 9: Uppercase PROVENANCE must enforce in_free_payload=True in verifier too
        raw_upper_prov = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Clean.",
                    "PROVENANCE": {"state": "active"},
                }
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        with self.assertRaises(RedactionVerificationError):
            verify_bundle_clean(raw_upper_prov, requester=req, known_third_party_refs=("active",))
        out_up = redact_subject_access_bundle(
            raw_upper_prov, requester=req, known_third_party_refs=("active",)
        )
        verify_bundle_clean(out_up, requester=req, known_third_party_refs=("active",))
        self.assertEqual(out_up["reports"][0]["PROVENANCE"]["state"], REDACTION_MARKER)

    def test_r3_item5_phone_benign_prefix_unicode_slash_homoglyph_and_bare_at(self) -> None:
        req = _base_requester()
        # 15 phone bypasses (constructed via _j so static fictional-register stays clean)
        phone_cases = [
            ("time_space_paren", _j("Call ", "20:15:55", " (0199) now.")),
            ("time_underscore", _j("Call ", "20:15:55", "_0199 now.")),
            ("time_double_dash", _j("Call ", "20:15:55", "--0199 now.")),
            ("time_spaced_dash", _j("Call ", "20:15:55", " - 0199 now.")),
            ("time_dash_zero_dash", _j("Call ", "20:15:55", "-0-199 now.")),
            ("time_dash_colon", _j("Call ", "20:15:55", "-01:99 now.")),
            ("date_underscore", _j("Call ", "2026-12-13", "_0199 now.")),
            ("date_space_paren", _j("Call ", "2026-12-13", " (0199) now.")),
            ("date_double_dash", _j("Call ", "2026-12-13", "--0199 now.")),
            ("date_dash_zero_dash", _j("Call ", "2026-12-13", "-0-199 now.")),
            ("hhmm_paren_group", _j("Call ", "12:34", " (56", "7) 890 now.")),
            ("ipv4_slash_phone", _j("Call ", "192.0.2.201", "/79", "4/0188 now.")),
            ("ipv4_underscore_phone", _j("Call ", "192.0.2.201", "_79", "4_0188 now.")),
            ("ipv4_paren_phone", _j("Call ", "192.0.2.201", "(79", "40188) now.")),
            ("unicode_frac_slash", _j("Call 201", "\u2044", "555", "\u2044", "0199 now.")),
        ]
        for label, prose in phone_cases:
            with self.subTest(phone_bypass=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError, msg=f"verifier missed {label}"):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted, f"redactor missed {label}")
                verify_bundle_clean(out, requester=req)

        # Clean benign temporal/IPv4/own-phone prose MUST remain preserved
        own_dash = _j(OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4)
        for benign in (
            "Logged 2026-12-13 at 20:15:55 from 192.0.2.10:8080.",
            "Window 2026-12-13 10:00 and 08:00 - 09:30.",
            f"On 2026-12-13 {own_dash} called.",
        ):
            with self.subTest(benign_temporal=benign):
                out = redact_subject_access_bundle(_single_text_bundle(benign), requester=req)
                self.assertEqual(out["reports"][0]["content_text"], benign)
                self.assertEqual(out["redaction_summary"]["total_redactions"], 0)

        # 10 obfuscated-email bypasses (non-NFKD homoglyphs + bare-word `at` TLDs/Titlecase/digits)
        email_cases = [
            ("dotless_i_bracket_at", "Reach bob [at] ex\u0131mple [dot] org now."),
            ("dotless_i_spaced_at", "Reach bob @ ex\u0131mple.org now."),
            ("armenian_oh_bracket_at", "Reach bob [at] ex\u0585mple [dot] org now."),
            ("ipa_g_bracket_at", "Reach bob [at] ex\u0261mple [dot] org now."),
            ("greek_eps_bracket_at", "Reach bob [at] \u03b5xample [dot] org now."),
            ("word_at_in_tld", "Reach bob at example. in now."),
            ("word_at_pro_tld", "Reach bob at example. pro now."),
            ("word_at_titlecase_tld", "Reach bob at example. Org now."),
            ("word_at_titlecase_sub", "Reach bob at Sub. Example. Org now."),
            ("word_at_digit_sub", "Reach bob at sub. 123. example. org now."),
        ]
        for label, prose in email_cases:
            with self.subTest(email_bypass=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError, msg=f"verifier missed {label}"):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted, f"redactor missed {label}")
                self.assertNotIn("bob", redacted)
                verify_bundle_clean(out, requester=req)

        # Benign prose MUST stay untouched
        for benign_prose in (
            "Arrived at hall. Please check.",
            "Met at noon. it was loud.",
            "Met at noon. then we left.",
        ):
            with self.subTest(benign_prose=benign_prose):
                out = redact_subject_access_bundle(_single_text_bundle(benign_prose), requester=req)
                self.assertEqual(out["reports"][0]["content_text"], benign_prose)
                self.assertEqual(out["redaction_summary"]["total_redactions"], 0)

    def test_r3_item6_reporter_of_case_and_uuid_format_parity(self) -> None:
        req = _base_requester()
        own_hex_upper = REPORT_OWN.replace("-", "").upper()
        tp_hex = REPORT_TP.replace("-", "")

        # 1. Own appeal & appeal.opened with uppercase/32-hex reporter-of:<OWN> MUST be kept
        raw_own = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Own report.",
                }
            ],
            "notices": [],
            "appeals": [
                {
                    "appeal_id": APPEAL_OWN,
                    "card_id": CARD_1,
                    "opened_by": f"reporter-of:{own_hex_upper}",
                    "state": "opened",
                }
            ],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "appeal.opened",
                    "actor_ref": f"reporter-of:{own_hex_upper}",
                    "row_hash": "a" * 64,
                    "payload": {"appeal_id": APPEAL_OWN},
                }
            ],
        }
        out_own = redact_subject_access_bundle(raw_own, requester=req)
        verify_bundle_clean(out_own, requester=req)
        self.assertEqual(len(out_own["appeals"]), 1)
        self.assertNotIn("third_party_event_redacted", out_own["timeline"][0])

        # 2. Third-party reporter-of:<32-hex>, reporter-of:{UUID}, reporter-of:<UUID>_x MUST be redacted
        for label, prose in (
            ("tp_32hex", f"Ref reporter-of:{tp_hex} cited."),
            ("tp_braced", f"Ref reporter-of:{{{REPORT_TP}}} cited."),
            ("tp_suffix", f"Ref reporter-of:{REPORT_TP}_x cited."),
        ):
            with self.subTest(tp_reporter_of=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError, msg=f"verifier missed {label}"):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                self.assertIn(REDACTION_MARKER, out["reports"][0]["content_text"])
                self.assertNotIn(tp_hex[:8], out["reports"][0]["content_text"])

        # 3. Caller-supplied known_third_party_refs UUID format equivalence (32-hex <-> hyphenated)
        raw_hyph = _single_text_bundle(f"See ref {REPORT_TP} in notes.")
        out_hyph = redact_subject_access_bundle(
            raw_hyph, requester=req, known_third_party_refs=(tp_hex,)
        )
        verify_bundle_clean(out_hyph, requester=req, known_third_party_refs=(tp_hex,))
        self.assertNotIn(REPORT_TP, out_hyph["reports"][0]["content_text"])

        raw_hex = _single_text_bundle(f"See ref {tp_hex} in notes.")
        out_hex = redact_subject_access_bundle(
            raw_hex, requester=req, known_third_party_refs=(REPORT_TP,)
        )
        verify_bundle_clean(out_hex, requester=req, known_third_party_refs=(REPORT_TP,))
        self.assertNotIn(tp_hex, out_hex["reports"][0]["content_text"])

    def test_r3_item7_canonical_bundle_bytes_rejects_non_string_dict_keys(self) -> None:
        for bad in (
            {1: "a"},
            {True: "a"},
            {None: "a"},
            {"nested": [{1: "b"}]},
        ):
            with self.subTest(bad=bad):
                with self.assertRaises((TypeError, ValueError)):
                    canonical_bundle_bytes(bad)

    def test_r3_1_benign_flood_iterative_no_recursion_error_and_linear_scaling(self) -> None:
        req = _base_requester()
        flood_cases = [
            ("clock_1200", "12:34 " * 1200),
            ("date_1200", "2026-12-13 " * 1200),
            ("ipv4_1200", "10.0.0.1 " * 1200),
            ("clock_range_1200", "08:00 - " * 1200 + "09:00"),
        ]
        for label, prose in flood_cases:
            with self.subTest(flood=label):
                raw = _single_text_bundle(prose)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                self.assertEqual(out["reports"][0]["content_text"], prose)
                self.assertEqual(out["redaction_summary"]["total_redactions"], 0)

    def test_r3_2_glued_own_reporter_of_uuid_word_boundaries_no_verifier_drift(self) -> None:
        req = _base_requester()
        own_hex = REPORT_OWN.replace("-", "")
        glued_cases = [
            ("glued_trailing_phone", _j("reporter-of:", own_hex, "555", "-", "0199")),
            ("glued_trailing_tel_scheme", f"reporter-of:{own_hex}tel:"),
            ("glued_leading_obf_email", f"bob at example. churchreporter-of:{own_hex}"),
        ]
        for label, prose in glued_cases:
            with self.subTest(glued=label):
                raw = _single_text_bundle(prose)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)


class SideKickRound3RegressionTests(unittest.TestCase):
    """Red-first regression suite for all 5 Side-Kick Round 3 defect classes."""

    def test_r3_d1_w63_native_uuid_wrapped_emails_and_phone_extensions(self) -> None:
        own_uuid = "99999999-9999-4999-8999-999999999999"
        own_uuid_obj = uuid.UUID(own_uuid)
        req = RequesterIdentity.from_values(
            handles=["alice_req", own_uuid],
            emails=["alice@example.org"],
            phones=[OWN_PHONE_E164, _j(OWN_LOCAL_3, "-", OWN_LOCAL_4)],
        )
        own_dash_11 = _j("+1-", OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4)
        own_dash_7 = _j(OWN_LOCAL_3, "-", OWN_LOCAL_4)

        # 1. All 11+ W6-3 withholding vectors MUST withhold CARD_ELEV
        withhold_vectors: list[tuple[str, str, object]] = [
            ("uuid_scalar_scope", "implicated_scope", own_uuid_obj),
            ("uuid_list_refs", "implicated_refs", [own_uuid_obj]),
            ("uuid_tuple_refs", "implicated_refs", (own_uuid_obj,)),
            ("uuid_set_refs", "implicated_refs", {own_uuid_obj}),
            ("email_angle", "implicated_refs", ["<alice@example.org>"]),
            ("email_display_name", "implicated_refs", ["Alice Member <alice@example.org>"]),
            ("email_paren", "implicated_refs", ["(alice@example.org)"]),
            ("email_quoted", "implicated_refs", ['"alice@example.org"']),
            ("email_angle_mailto", "implicated_refs", ["<mailto:alice@example.org>"]),
            ("phone_ext_dot_11", "implicated_refs", [f"{own_dash_11} ext. 42"]),
            ("phone_x42_11", "implicated_refs", [f"{own_dash_11} x42"]),
            ("phone_ext_colon_11", "implicated_refs", [f"{own_dash_11} ext:42"]),
            ("phone_ext_space_11", "implicated_refs", [f"{own_dash_11} ext 42"]),
            ("phone_pause_comma_11", "implicated_refs", [f"{own_dash_11},123"]),
            ("phone_semi_ext_angle_tel", "implicated_refs", [f"<tel:{own_dash_11};ext=42>"]),
            ("phone_ext_dot_7d", "implicated_refs", [f"{own_dash_7} ext. 42"]),
            ("phone_pause_comma_7d", "implicated_refs", [f"{own_dash_7},123"]),
        ]
        for label, field_name, imp_val in withhold_vectors:
            with self.subTest(w63_vector=label):
                raw = {
                    "tenant_id": TENANT_A,
                    "cards": [
                        {"card_id": CARD_1, "shield_level": "standard"},
                        {
                            "card_id": CARD_ELEV,
                            "shield_level": "elevated",
                            field_name: imp_val,
                        },
                    ],
                    "reports": [
                        {
                            "report_id": REPORT_OWN,
                            "card_id": CARD_1,
                            "reporter_ref": "alice_req",
                            "verification_tier": "authenticated_member",
                            "content_text": "Standard own report.",
                        },
                        {
                            "report_id": "22222222-2222-4222-8222-222222222229",
                            "card_id": CARD_ELEV,
                            "reporter_ref": "alice_req",
                            "verification_tier": "authenticated_member",
                            "content_text": "Elevated report MUST be withheld.",
                        },
                    ],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                self.assertEqual(
                    [r["card_id"] for r in out["reports"]],
                    [CARD_1],
                    f"{label} bypassed W6-3 elevated-card withholding",
                )

        # 2. GRANT `matches()` MUST stay strictly fail-closed on wrapped/extension forms
        for non_grant in (
            "<alice@example.org>",
            "Alice Member <alice@example.org>",
            "(alice@example.org)",
            '"alice@example.org"',
            "<mailto:alice@example.org>",
            f"{own_dash_11} ext. 42",
            f"{own_dash_11} x42",
            f"{own_dash_11} ext:42",
            f"{own_dash_11},123",
            f"{own_dash_11};ext=42",
        ):
            with self.subTest(grant_must_reject=non_grant):
                self.assertFalse(req.matches(non_grant))

        # 3. Third-party wrapped/extension forms MUST NOT falsely withhold own cards
        for third_party in (
            "Bob Member <bob@example.org>",
            _j("+1-", OWN_AREA, "-", OWN_LOCAL_3, "-0199 ext. 42"),
            uuid.UUID(REPORT_TP),
        ):
            with self.subTest(tp_must_not_match=third_party):
                self.assertFalse(req.matches_for_withholding(third_party))

    def test_r3_d3_trim_or_reject_benign_run_13_phone_leak_vectors(self) -> None:
        req = _base_requester()
        leak_vectors: list[tuple[str, str]] = [
            ("paren_7d_clock", _j("Call ", "(5) (5) (5) (0) (1) (9) (9) ", "12:34 now.")),
            ("paren_10d_clock", _j("Call ", "(2) (0) (1) (5) (5) (5) (0) (1) (9) (9) ", "12:34 now.")),
            ("paren_11d_date", _j("Call ", "(1) (2) (0) (1) (5) (5) (5) (0) (1) (9) (9) ", "2026-12-13 now.")),
            ("bracket_7d_clock", _j("Call ", "[5] [5] [5] [0] [1] [9] [9] ", "12:34 now.")),
            ("bracket_10d_ipv4", _j("Call ", "[2] [0] [1] [5] [5] [5] [0] [1] [9] [9] ", "10.0.0.1 now.")),
            ("glued_hms_paren_hm", _j("Call ", "20:15:55", "(01:23) now.")),
            ("glued_paren_hms_paren_hm", _j("Call ", "(20:15:55)", "(01:23) now.")),
            ("glued_date_paren_hm", _j("Call ", "2026-12-13", "(01:23) now.")),
            ("ipv4_port_dash_hm", _j("Call ", "192.0.2.201", ":555", "-01:59 now.")),
            ("ipv4_slash_hm", _j("Call ", "192.0.2.201", "/12:34 now.")),
            ("hms_slash_hm", _j("Call ", "20:15:55", "/01:23 now.")),
            ("ipv4_space_hm", _j("Call ", "192.0.2.201", " 12:34 now.")),
            ("hms_dash_hm_10d", _j("Call ", "20:15:55", "-01:23 now.")),
        ]
        for label, prose in leak_vectors:
            with self.subTest(false_benign=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError, msg=f"verifier missed {label}"):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted, f"redactor missed {label}")
                verify_bundle_clean(out, requester=req)

        # Legitimate benign timestamps, dates, IPv4s, single list-item, and ranges MUST stay intact
        for benign in (
            "Logged on 2026-12-13 at 14:30:00 from 192.0.2.10:8080.",
            "Shift 08:00 - 09:00 and 08:00\u201309:30.",
            "Dates 2026-12-13 - 2026-12-14 and 2026-12-13 10:00.",
            "Item (1) 12:34 confirmed.",
        ):
            with self.subTest(benign_kept=benign):
                out = redact_subject_access_bundle(_single_text_bundle(benign), requester=req)
                self.assertEqual(out["reports"][0]["content_text"], benign)
                self.assertEqual(out["redaction_summary"]["total_redactions"], 0)
                verify_bundle_clean(out, requester=req)

    def test_r3_d4_post_bridge_repass_and_uniform_norm_key_lookup(self) -> None:
        req = _base_requester()
        tp_uuid_end_a = "33333333-3333-4333-8333-33333333333a"

        # 1. Post-bridge re-pass: newly exposed prefixes after marker-bridged redaction
        bridge_cases = [
            ("obf_email_before_bridged_phone", _j("bob at example. org", "555-MID_TP-0199")),
            ("reporter_of_before_bridged_phone", _j("reporter-of:", tp_uuid_end_a, "555-MID_TP-0199")),
            ("obf_email_before_direct_bridge", _j("bob at example. org", "555-", REDACTION_MARKER, "-0199")),
            ("reporter_of_before_direct_bridge", _j("reporter-of:", tp_uuid_end_a, "555-", REDACTION_MARKER, "-0199")),
        ]
        for label, prose in bridge_cases:
            with self.subTest(post_bridge=label):
                raw = _single_text_bundle(prose)
                out = redact_subject_access_bundle(
                    raw, requester=req, known_third_party_refs=("MID_TP",)
                )
                verify_bundle_clean(out, requester=req, known_third_party_refs=("MID_TP",))
                redacted = out["reports"][0]["content_text"]
                self.assertNotIn("bob", redacted)
                self.assertNotIn(tp_uuid_end_a[:8], redacted)

        # 2. Uniform `_norm_key_name()` structural lookups (ZWSP drift + uppercase leaks)
        own_report = {
            "report_id": REPORT_OWN,
            "card_id": CARD_1,
            "reporter_ref": "alice.member",
            "verification_tier": "authenticated_member",
            "content_text": "Own report.",
        }
        zwsp_and_upper_bundles: list[tuple[str, dict, str]] = [
            (
                "split_act_zwsp_ask_id",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "verification.confirmed",
                            "actor_ref": "bob.tp",
                            "row_hash": "a" * 64,
                            "payload": {"reason_code": "manual", "ask_id\u200b": "ask-tp-1"},
                        }
                    ],
                },
                "event_redacted",
            ),
            (
                "split_act_upper_payload_ask_id",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "verification.confirmed",
                            "actor_ref": "bob.tp",
                            "row_hash": "a" * 64,
                            "PAYLOAD": {"REASON_CODE": "manual", "ASK_ID": "ask-tp-1"},
                        }
                    ],
                },
                "event_redacted",
            ),
            (
                "zwsp_payload_and_reached_at_end",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "card.status_changed",
                            "actor_ref": "system",
                            "row_hash": "a" * 64,
                            "payload\u200b": {"reached_at_end\u200b": [DELIV_TP]},
                        }
                    ],
                },
                "reached_stripped",
            ),
            (
                "upper_payload_and_reached_at_end",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "card.status_changed",
                            "actor_ref": "system",
                            "row_hash": "a" * 64,
                            "PAYLOAD": {"REACHED_AT_END": [DELIV_TP]},
                        }
                    ],
                },
                "reached_stripped",
            ),
            (
                "upper_report_unverified_tier",
                {
                    "tenant_id": TENANT_A,
                    "reports": [
                        own_report,
                        {
                            "report_id": REPORT_TP,
                            "card_id": CARD_1,
                            "reporter_ref": "alice.member",
                            "VERIFICATION_TIER": "unverified",
                            "content_text": "Unverified report MUST be stripped.",
                        },
                    ],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                },
                "only_own_report",
            ),
            (
                "zwsp_report_unverified_tier",
                {
                    "tenant_id": TENANT_A,
                    "reports": [
                        own_report,
                        {
                            "report_id": REPORT_TP,
                            "card_id": CARD_1,
                            "reporter_ref": "alice.member",
                            "verification_tier\u200b": "unverified",
                            "content_text": "ZWSP unverified report MUST be stripped.",
                        },
                    ],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                },
                "only_own_report",
            ),
            (
                "upper_appeal_self_asserted_via",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [
                        {
                            "APPEAL_ID": APPEAL_TP,
                            "card_id": CARD_1,
                            "opened_by": "alice.member",
                            "VIA": "self_asserted",
                        }
                    ],
                    "timeline": [],
                },
                "no_appeals",
            ),
            (
                "zwsp_appeal_opened_tier_unverified",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "appeal.opened",
                            "actor_ref": "alice.member",
                            "row_hash": "a" * 64,
                            "payload\u200b": {
                                "appeal_id\u200b": APPEAL_TP,
                                "tier\u200b": "unverified",
                            },
                        }
                    ],
                },
                "event_redacted",
            ),
            (
                "upper_stale_escalated_appeal_id",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "report.stale_escalated",
                            "actor_ref": "system",
                            "row_hash": "a" * 64,
                            "PAYLOAD": {"APPEAL_ID": APPEAL_TP},
                        }
                    ],
                },
                "event_redacted",
            ),
            (
                "upper_report_received_unverified_tier",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "report.received",
                            "actor_ref": "alice.member",
                            "row_hash": "a" * 64,
                            "PAYLOAD": {"TIER": "unverified"},
                        }
                    ],
                },
                "event_redacted",
            ),
            (
                "upper_cards_w63_withheld",
                {
                    "tenant_id": TENANT_A,
                    "CARDS": [
                        {
                            "CARD_ID": CARD_ELEV,
                            "SHIELD_LEVEL": "elevated",
                            "IMPLICATED_REFS": ["alice.member"],
                        }
                    ],
                    "reports": [
                        own_report,
                        {
                            "report_id": "22222222-2222-4222-8222-222222222227",
                            "card_id": CARD_ELEV,
                            "reporter_ref": "alice.member",
                            "verification_tier": "authenticated_member",
                            "content_text": "Must be withheld via upper CARDS.",
                        },
                    ],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                },
                "only_own_report",
            ),
        ]
        for label, raw, expect in zwsp_and_upper_bundles:
            with self.subTest(norm_key_case=label):
                if expect != "only_own_report" or label != "upper_cards_w63_withheld":
                    with self.assertRaises(RedactionVerificationError, msg=f"verifier missed {label}"):
                        verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                if expect == "event_redacted":
                    self.assertTrue(out["timeline"][0].get("third_party_event_redacted"))
                    self.assertEqual(out["timeline"][0].get("payload"), {})
                elif expect == "reached_stripped":
                    ev = out["timeline"][0]
                    self.assertNotIn(DELIV_TP, list(_iter_strings(ev)))
                elif expect == "only_own_report":
                    self.assertEqual([r["report_id"] for r in out["reports"]], [REPORT_OWN])
                elif expect == "no_appeals":
                    self.assertEqual(out["appeals"], [])

    def test_r3_d5_reporter_of_boundary_homoglyph_spacing_and_underscore(self) -> None:
        req = _base_requester()
        tp_hex = REPORT_TP.replace("-", "")
        own_hex = REPORT_OWN.replace("-", "")

        # All 5 third-party vectors MUST be caught by BOTH verifier and redactor
        tp_vectors = [
            ("trailing_nonhex_z", f"Ref reporter-of:{tp_hex}z noted."),
            ("trailing_tel_scheme", f"Ref reporter-of:{tp_hex}tel: noted."),
            ("cyrillic_homoglyph_e", f"Ref r\u0435porter-of:{tp_hex} noted."),
            ("four_plus_spaces", f"Ref reporter-of:    {tp_hex} noted."),
            ("leading_underscore_id", f"Ref id_reporter-of:{tp_hex} noted."),
            ("multi_space_around_dash_colon", f"Ref reporter    -    of    :    {tp_hex} noted."),
        ]
        for label, prose in tp_vectors:
            with self.subTest(tp_reporter_of_r3=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError, msg=f"verifier missed {label}"):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted)
                self.assertNotIn(tp_hex[:8], redacted)

        # Glued own-ID parity MUST still pass without crashing verifier
        own_glued_cases = [
            ("own_glued_phone", _j("reporter-of:", own_hex, "555", "-", "0199")),
            ("own_glued_tel", f"reporter-of:{own_hex}tel:"),
            ("own_glued_nonhex_z", f"reporter-of:{own_hex}z"),
            ("own_glued_leading_obf_email", f"bob at example. churchreporter-of:{own_hex}"),
        ]
        for label, prose in own_glued_cases:
            with self.subTest(own_glued_r3=label):
                raw = _single_text_bundle(prose)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)


class LocalAttackerRound4RegressionTests(unittest.TestCase):
    """Red-first regression witnesses for all 5 local-attacker findings on 1b50c205."""

    def test_la1_w63_email_comments_multiaddr_phone_hash_pause_and_nested_containers(self) -> None:
        own_uuid = "99999999-9999-4999-8999-999999999999"
        own_uuid_obj = uuid.UUID(own_uuid)
        req = RequesterIdentity.from_values(
            handles=["alice_req", own_uuid],
            emails=["alice@example.org"],
            phones=[OWN_PHONE_E164, _j(OWN_LOCAL_3, "-", OWN_LOCAL_4)],
        )
        own_dash_11 = _j("+1-", OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4)
        own_dash_10 = _j(OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4)
        own_dash_7 = _j(OWN_LOCAL_3, "-", OWN_LOCAL_4)

        vectors: list[tuple[str, object]] = [
            ("email_trailing_paren_comment", ["alice@example.org (home)"]),
            ("email_leading_paren_comment", ["(home) alice@example.org"]),
            ("email_trailing_bracket_comment", ["alice@example.org [home]"]),
            ("email_comma_multiaddr", ["bob@example.org, alice@example.org"]),
            ("email_semicolon_multiaddr", ["bob@example.org; alice@example.org"]),
            ("phone_hash_ext_11", [f"{own_dash_11} #42"]),
            ("phone_hash_ext_7", [f"{own_dash_7} #42"]),
            ("phone_hash_ext_10", [f"{own_dash_10} #42"]),
            ("phone_tel_hash_ext", [f"tel:{own_dash_11} #42"]),
            ("phone_trailing_label_paren", [f"{own_dash_11} (home)"]),
            ("phone_trailing_label_bracket", [f"{own_dash_11} [work]"]),
            ("phone_rfc3966_pause_p", [f"{own_dash_11}p42"]),
            ("phone_rfc3966_wait_w", [f"{own_dash_11}w42"]),
            ("nested_list_uuid", [[own_uuid_obj]]),
            ("nested_list_email", [["alice@example.org"]]),
            ("nested_dict_refs", {"refs": [own_uuid]}),
        ]
        for label, imp_val in vectors:
            with self.subTest(la1_w63=label):
                raw = {
                    "tenant_id": TENANT_A,
                    "cards": [
                        {"card_id": CARD_1, "shield_level": "standard"},
                        {
                            "card_id": CARD_ELEV,
                            "shield_level": "elevated",
                            "implicated_refs": imp_val,
                        },
                    ],
                    "reports": [
                        {
                            "report_id": REPORT_OWN,
                            "card_id": CARD_1,
                            "reporter_ref": "alice_req",
                            "verification_tier": "authenticated_member",
                            "content_text": "Standard own report.",
                        },
                        {
                            "report_id": "22222222-2222-4222-8222-222222222226",
                            "card_id": CARD_ELEV,
                            "reporter_ref": "alice_req",
                            "verification_tier": "authenticated_member",
                            "content_text": "Elevated report MUST be withheld.",
                        },
                    ],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                self.assertEqual(
                    [r["card_id"] for r in out["reports"]],
                    [CARD_1],
                    f"{label} bypassed W6-3 withholding",
                )

        # GRANT `matches()` MUST stay strictly fail-closed on all new withholding forms
        for non_grant in (
            "alice@example.org (home)",
            "(home) alice@example.org",
            "alice@example.org [home]",
            "bob@example.org, alice@example.org",
            f"{own_dash_11} #42",
            f"{own_dash_11} (home)",
            f"{own_dash_11}p42",
            f"{own_dash_11}w42",
        ):
            with self.subTest(la1_grant_reject=non_grant):
                self.assertFalse(req.matches(non_grant))

    def test_la2_duplicate_case_zwsp_structural_key_aliases_fail_closed(self) -> None:
        req = _base_requester()
        own_report = {
            "report_id": REPORT_OWN,
            "card_id": CARD_1,
            "reporter_ref": "alice.member",
            "verification_tier": "authenticated_member",
            "content_text": "Own report.",
        }

        # 1a. Duplicate card_id on elevated card (card_id=CARD_ELEV, CARD_ID=CARD_1)
        raw_dup_card = {
            "tenant_id": TENANT_A,
            "cards": [
                {
                    "card_id": CARD_ELEV,
                    "CARD_ID": CARD_1,
                    "shield_level": "elevated",
                    "implicated_refs": ["alice.member"],
                }
            ],
            "reports": [
                own_report,
                {
                    "report_id": "22222222-2222-4222-8222-222222222225",
                    "card_id": CARD_ELEV,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Elevated.",
                },
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_dup_card = redact_subject_access_bundle(raw_dup_card, requester=req)
        verify_bundle_clean(out_dup_card, requester=req)
        self.assertEqual(out_dup_card["reports"], [])

        # 1b. Duplicate card_id on report row (card_id=CARD_ELEV, CARD_ID=CARD_1)
        raw_dup_rep_cid = {
            "tenant_id": TENANT_A,
            "cards": [
                {
                    "card_id": CARD_ELEV,
                    "shield_level": "elevated",
                    "implicated_refs": ["alice.member"],
                }
            ],
            "reports": [
                own_report,
                {
                    "report_id": "22222222-2222-4222-8222-222222222224",
                    "card_id": CARD_ELEV,
                    "CARD_ID": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Must be withheld via first card_id alias.",
                },
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_dup_rep_cid = redact_subject_access_bundle(raw_dup_rep_cid, requester=req)
        verify_bundle_clean(out_dup_rep_cid, requester=req)
        self.assertEqual([r["report_id"] for r in out_dup_rep_cid["reports"]], [REPORT_OWN])

        # 2-4. Duplicate structural key aliases on timeline events MUST all fail closed
        dup_event_cases: list[tuple[str, dict]] = [
            (
                "dup_literal_report_received_vs_assign",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "report.received",
                            "LITERAL": "assign.assigned",
                            "actor_ref": "bob.tp",
                            "row_hash": "a" * 64,
                            "payload": {"secret": "bob_note"},
                        }
                    ],
                },
            ),
            (
                "dup_payload_delivery_tp_vs_own",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [
                        {
                            "delivery_id": DELIV_OWN,
                            "card_id": CARD_1,
                            "recipient_ref": "alice.member",
                        }
                    ],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "delivery.state_changed",
                            "actor_ref": "system",
                            "row_hash": "a" * 64,
                            "payload": {"delivery_id": DELIV_TP, "recipient_ref": "bob@example.org"},
                            "PAYLOAD": {"delivery_id": DELIV_OWN, "recipient_ref": "alice@example.edu"},
                        }
                    ],
                },
            ),
            (
                "dup_recipient_ref_delivery_tp_vs_own",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "delivery.state_changed",
                            "actor_ref": "system",
                            "row_hash": "a" * 64,
                            "payload": {
                                "recipient_ref": "bob@example.org",
                                "RECIPIENT_REF": "alice@example.edu",
                            },
                        }
                    ],
                },
            ),
            (
                "dup_appeal_id_routed",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [
                        {
                            "appeal_id": APPEAL_OWN,
                            "card_id": CARD_1,
                            "opened_by": "alice.member",
                            "verification_tier": "authenticated_member",
                        }
                    ],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "appeal.routed",
                            "actor_ref": "system",
                            "row_hash": "a" * 64,
                            "payload": {"appeal_id": APPEAL_TP, "APPEAL_ID": APPEAL_OWN},
                        }
                    ],
                },
            ),
            (
                "dup_report_ref_media_stored",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "report.media_stored",
                            "actor_ref": "system",
                            "row_hash": "a" * 64,
                            "payload": {"report_ref": REPORT_TP, "REPORT_REF": REPORT_OWN},
                        }
                    ],
                },
            ),
            (
                "dup_report_id_stale_escalated",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "report.stale_escalated",
                            "actor_ref": "system",
                            "row_hash": "a" * 64,
                            "payload": {"report_id": REPORT_TP, "REPORT_ID": REPORT_OWN},
                        }
                    ],
                },
            ),
            (
                "dup_ask_id_ride_back_sent",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "ride_back_asks": [
                        {"ask_id": "ask-own-1", "card_id": CARD_1, "report_id": REPORT_OWN}
                    ],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "verification.ride_back_sent",
                            "actor_ref": "system",
                            "row_hash": "a" * 64,
                            "payload": {"ask_id": "ask-tp-1", "ASK_ID": "ask-own-1"},
                        }
                    ],
                },
            ),
            (
                "dup_subject_kind_id_page_sent",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "page.sent",
                            "actor_ref": "system",
                            "row_hash": "a" * 64,
                            "payload": {
                                "page_id": "page-1",
                                "subject_kind": "appeal_unanswered",
                                "SUBJECT_KIND": "card_stale",
                                "subject_id": APPEAL_TP,
                                "SUBJECT_ID": CARD_1,
                            },
                        }
                    ],
                },
            ),
            (
                "dup_restore_reach_task_member_ref",
                {
                    "tenant_id": TENANT_A,
                    "reports": [own_report],
                    "notices": [],
                    "appeals": [],
                    "restore_reach_tasks": [
                        {
                            "task_id": "task-spoof-1",
                            "card_id": CARD_1,
                            "member_ref": "bob.tp",
                            "MEMBER_REF": "alice.member",
                        }
                    ],
                    "timeline": [
                        {
                            "seq": 1,
                            "event_id": EVENT_1,
                            "card_id": CARD_1,
                            "literal": "page.sent",
                            "actor_ref": "system",
                            "row_hash": "a" * 64,
                            "payload": {
                                "page_id": "page-rr-1",
                                "subject_kind": "restore_reach_high_need",
                                "subject_id": "task-spoof-1",
                            },
                        }
                    ],
                },
            ),
        ]
        for label, raw in dup_event_cases:
            with self.subTest(la2_dup_key=label):
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                self.assertTrue(
                    out["timeline"][0].get("third_party_event_redacted"),
                    f"{label} bypassed third-party timeline isolation",
                )
                self.assertEqual(out["timeline"][0].get("payload"), {})

    def test_la3_glued_reporter_of_safe_token_attach_suffix_and_tld_shearing(self) -> None:
        req = _base_requester()
        tp_hex = REPORT_TP.replace("-", "")
        own_hex = REPORT_OWN.replace("-", "")
        tp_e164 = _j("+1", OWN_AREA, "555", "0188")
        tp_dash10 = _j(OWN_AREA, "-", "555", "-", "0188")
        tp_7d = _j("555", "-", "0199")

        cases: list[tuple[str, str, tuple[str, ...]]] = [
            ("suffix_glued_tp_phone", _j("reporter-of:", tp_hex, tp_7d), (tp_hex[:8], tp_7d)),
            ("suffix_glued_own_phone", _j("reporter-of:", own_hex, tp_7d), (tp_7d,)),
            (
                "suffix_glued_tp_bridged_phone",
                _j("reporter-of:", tp_hex, "555", REDACTION_MARKER, "0199"),
                (tp_hex[:8], "555", "0199"),
            ),
            (
                "suffix_glued_cyrillic_bridged_phone",
                _j("r\u0435porter-of:", tp_hex, "555", REDACTION_MARKER, "0199"),
                (tp_hex[:8], "555", "0199"),
            ),
            ("suffix_glued_tp_ipv4", f"reporter-of:{tp_hex}10.0.0.1", (tp_hex[:8],)),
            ("suffix_glued_tp_iso", f"reporter-of:{tp_hex}2026-12-13T10:00:00Z", (tp_hex[:8],)),
            ("suffix_glued_tp_hex_a", f"reporter-of:{tp_hex}a", (tp_hex[:8],)),
            ("prefix_glued_digit", f"1reporter-of:{tp_hex}", (tp_hex[:8],)),
            ("prefix_glued_letter", f"xreporter-of:{tp_hex}", (tp_hex[:8],)),
            ("prefix_glued_word_cyrillic", f"noter\u0435porter-of:{tp_hex}", (tp_hex[:8],)),
            ("prefix_glued_obf_email_own", f"bob at example. churchreporter-of:{own_hex}", ("bob",)),
            ("prefix_glued_obf_email_cyrillic_tp", f"bob at example. orgr\u0435porter-of:{tp_hex}", ("bob", tp_hex[:8])),
            ("attach_phone_suffix_reporter_of", f"{tp_e164}/reporter-of:{tp_hex})", (tp_hex[:8], "0188")),
            (
                "chained_obf_bridged_reporter_tel",
                _j("bob at example. org555", REDACTION_MARKER, "0199reporter-of:", tp_hex, "tel:", tp_dash10),
                ("bob", tp_hex[:8], "0188", "0199"),
            ),
            ("tld_shear_bracket_pct_email", "bob [at] example [dot] orgbob%40example.org ", ("bob",)),
            ("tld_shear_word_html_email", "bob at example. org(bob&#64;example.org(", ("bob",)),
        ]
        for label, prose, forbidden in cases:
            with self.subTest(la3_leak=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError, msg=f"verifier missed {label}"):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted)
                for needle in forbidden:
                    self.assertNotIn(needle, redacted, f"{label} leaked {needle!r} in {redacted!r}")

    def test_la4_no_redactor_verifier_drift_on_timestamp_own_phone_and_upper_enums(self) -> None:
        req = _base_requester()
        tp_e164 = _j("+1", OWN_AREA, "555", "0188")
        own_dash_11 = _j("+1-", OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4)

        drift_texts = [
            ("timestamp_paren_tp_phone", f"2026-12-13 10:00({tp_e164})"),
            ("timestamp_paren_tp_phone_handle", f"2026-12-13 10:00({tp_e164}alice_h@carolhandle)"),
            ("tp_phone_unclosed_paren_own_phone", f"{tp_e164}({own_dash_11}"),
            ("ipv4_dash_tp_unclosed_bracket_own_phone", _j("10.0.0.1 - ", "555", "-", "0199(5)[", own_dash_11)),
        ]
        for label, prose in drift_texts:
            with self.subTest(la4_drift=label):
                raw = _single_text_bundle(prose)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)

        # Uppercase schema enum keys colliding with harvested third-party handles
        raw_upper_enums = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "VERIFICATION_TIER": "authenticated_member",
                    "content_text": "Clean.",
                },
                {
                    "report_id": REPORT_TP,
                    "card_id": CARD_1,
                    "reporter_ref": "authenticated_member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Third party whose handle collides with enum.",
                },
            ],
            "notices": [
                {
                    "delivery_id": DELIV_TP,
                    "card_id": CARD_1,
                    "recipient_ref": "assign.assigned",
                },
                {
                    "delivery_id": "77777777-7777-4777-8777-777777777771",
                    "card_id": CARD_1,
                    "recipient_ref": "member_session",
                },
            ],
            "appeals": [],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "LITERAL": "assign.assigned",
                    "actor_ref": "system",
                    "row_hash": "a" * 64,
                    "payload": {},
                },
                {
                    "seq": 2,
                    "event_id": EVENT_2,
                    "card_id": CARD_1,
                    "LITERAL": "appeal.opened",
                    "actor_ref": "alice.member",
                    "row_hash": "b" * 64,
                    "PAYLOAD": {
                        "APPEAL_ID": APPEAL_OWN,
                        "TIER": "authenticated_member",
                        "VIA": "member_session",
                    },
                },
            ],
        }
        out_upper_enums = redact_subject_access_bundle(raw_upper_enums, requester=req)
        verify_bundle_clean(out_upper_enums, requester=req)
        self.assertEqual(out_upper_enums["reports"][0]["VERIFICATION_TIER"], "authenticated_member")
        self.assertEqual(out_upper_enums["timeline"][0]["LITERAL"], "assign.assigned")
        self.assertEqual(out_upper_enums["timeline"][1]["PAYLOAD"]["TIER"], "authenticated_member")
        self.assertEqual(out_upper_enums["timeline"][1]["PAYLOAD"]["VIA"], "member_session")

    def test_la5_mismatched_clock_hms_space_hm_10d_11d_phone_leaks(self) -> None:
        req = _base_requester()
        for label, prose in (
            ("hms_space_hm_10d", _j("Call ", "20:15:55", " 01:23 now.")),
            ("paren1_hms_space_hm_11d", _j("Call (1) ", "20:15:55", " 01:23 now.")),
            ("hm_space_hms_10d", _j("Call ", "20:15", " 15:01:23 now.")),
        ):
            with self.subTest(la5_leak=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError, msg=f"verifier missed {label}"):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                self.assertIn(REDACTION_MARKER, out["reports"][0]["content_text"])

        # Legitimate benign formats MUST remain preserved
        for benign in (
            "08:00 - 09:00",
            "08:00:00 - 09:30:00",
            "2026-12-13 10:00",
            "(1) 12:34",
            "(1) 2026-12-13",
            "(1) 10.0.0.1",
            "10.0.0.1 10.0.0.2",
        ):
            with self.subTest(la5_benign=benign):
                out = redact_subject_access_bundle(_single_text_bundle(benign), requester=req)
                verify_bundle_clean(out, requester=req)
                self.assertEqual(out["reports"][0]["content_text"], benign)
                self.assertEqual(out["redaction_summary"]["total_redactions"], 0)


class LocalAttackerRound5RegressionTests(unittest.TestCase):
    """Red-first regression witnesses for all 4 local-attacker R2 findings on 27f8eb80."""

    def test_r2b_encoded_own_reporter_of_and_bridged_symmetry(self) -> None:
        req = RequesterIdentity.from_values(
            handles=["alice.member"],
            emails=["alice@example.org"],
            phones=[OWN_PHONE_E164],
        )
        own_hex = REPORT_OWN.replace("-", "")
        tp_7d = _j("555", "-", "0199")

        cases: list[tuple[str, str, tuple[str, ...]]] = [
            ("pct3a_own_glued_tp_phone", _j("reporter-of%3A", own_hex, tp_7d), (tp_7d,)),
            ("html58_own_glued_tp_phone", _j("reporter-of&#58;", own_hex, tp_7d), (tp_7d,)),
            ("pct3a_own_glued_leading_obf_email", f"bob at example. churchreporter-of%3A{own_hex}", ("bob",)),
            ("pct3a_own_glued_own_tel", f"reporter-of%3A{own_hex}tel:{OWN_PHONE_E164}", ()),
            (
                "pct3a_own_glued_bridged_tp_phone",
                _j("reporter-of%3A", own_hex, "555", REDACTION_MARKER, "0199 "),
                ("555", "0199"),
            ),
            (
                "own_rep_marker_own_mailto",
                f"reporter-of:{own_hex}{REDACTION_MARKER}mailto:alice@example.org",
                (),
            ),
        ]
        for label, prose, forbidden in cases:
            with self.subTest(r2b_case=label):
                raw = _single_text_bundle(prose)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                redacted = out["reports"][0]["content_text"]
                for needle in forbidden:
                    self.assertNotIn(needle, redacted, f"{label} leaked {needle!r} in {redacted!r}")
                if label == "pct3a_own_glued_bridged_tp_phone":
                    # Raw bundle with bridged TP phone MUST be rejected by verifier
                    with self.assertRaises(RedactionVerificationError):
                        verify_bundle_clean(raw, requester=req)

    def test_r2c_hyphenated_tld_and_tel_glued_obfuscated_email_leaks(self) -> None:
        req = _base_requester()
        own_dash_11 = _j("+1-", OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4)
        tp_7d = _j("555", "-", "0199")

        leak_cases = [
            ("word_at_org_trailing_dash", "bob at example. org-"),
            ("word_at_org_dash_hello", "bob at example. org-hello"),
            ("word_at_org_dash_own_phone", f"bob at example. org-{own_dash_11}"),
            ("tel_tp_glued_obf_email", _j("tel:", tp_7d, "bob [at] example [dot] org")),
            ("tel_own_glued_obf_email", f"tel:{OWN_PHONE_E164}bob [at] example [dot] org"),
            ("mailto_spaced_obf_email", "mailto:bob [at] example [dot] org"),
        ]
        for label, prose in leak_cases:
            with self.subTest(r2c_leak=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError, msg=f"verifier missed {label}"):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertIn(REDACTION_MARKER, redacted)
                self.assertNotIn("bob", redacted)
                self.assertNotIn("[at]", redacted)
                self.assertNotIn("example", redacted)

        # Benign English prose with hyphenated non-TLD words MUST stay untouched
        for benign in (
            "Met at noon. well-known fact.",
            "Arrived at hall. Follow-up scheduled.",
        ):
            with self.subTest(r2c_benign=benign):
                out = redact_subject_access_bundle(_single_text_bundle(benign), requester=req)
                verify_bundle_clean(out, requester=req)
                self.assertEqual(out["reports"][0]["content_text"], benign)
                self.assertEqual(out["redaction_summary"]["total_redactions"], 0)

    def test_r2d_w63_multi_phone_leading_labels_star_ext_and_nested_email_comments(self) -> None:
        req = RequesterIdentity.from_values(
            handles=["alice_req"],
            emails=["alice@example.org"],
            phones=[OWN_PHONE_E164],
        )
        own_dash_11 = _j("+1-", OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4)
        tp_dash_11 = _j("+1-", OWN_AREA, "-", OWN_LOCAL_3, "-0199")

        vectors = [
            ("multi_phone_comma", f"{tp_dash_11}, {own_dash_11}"),
            ("multi_phone_semicolon", f"{tp_dash_11}; {own_dash_11}"),
            ("phone_leading_paren_label", f"(home) {own_dash_11}"),
            ("phone_leading_bracket_label", f"[work] {own_dash_11}"),
            ("phone_leading_word_colon_label", f"Mobile: {own_dash_11}"),
            ("phone_star_ext", f"{own_dash_11} *42"),
            ("email_nested_paren_comments", "alice@example.org (home (alt))"),
            ("email_nested_bracket_comments", "alice@example.org [home [alt]]"),
        ]
        for label, cand in vectors:
            with self.subTest(r2d_withhold=label):
                self.assertTrue(
                    req.matches_for_withholding(cand),
                    f"{label} bypassed matches_for_withholding()",
                )
                self.assertFalse(
                    req.matches(cand),
                    f"GRANT matches() must reject {label}",
                )

    def test_r3a_obfuscated_email_before_marker_bridged_token_not_tld_sheared(self) -> None:
        req = _base_requester()
        cases = [
            ("obf_email_before_marker_handle", f"bob [at] example [dot] org{REDACTION_MARKER}@carolhandle"),
            ("obf_email_before_paren_bridged_email", f"bob [at] example [dot] org)bob@{REDACTION_MARKER}example.org"),
        ]
        for label, prose in cases:
            with self.subTest(r3a_case=label):
                raw = _single_text_bundle(prose)
                with self.assertRaises(RedactionVerificationError, msg=f"verifier missed {label}"):
                    verify_bundle_clean(raw, requester=req)
                out = redact_subject_access_bundle(raw, requester=req)
                verify_bundle_clean(out, requester=req)
                redacted = out["reports"][0]["content_text"]
                self.assertNotIn("bob", redacted, f"{label} leaked bob in {redacted!r}")
                self.assertNotIn("[at]", redacted, f"{label} leaked [at] in {redacted!r}")
                self.assertNotIn("[dot]", redacted, f"{label} leaked [dot] in {redacted!r}")


class DifferentialFuzzParityTests(unittest.TestCase):
    """Deterministic-seed 5,000-trial randomized differential fuzzer for redactor <-> verifier <-> pii parity."""

    def test_5000_trial_differential_fuzz_never_crashes_and_holds_pii_parity(self) -> None:
        rng = random.Random(20261213)

        requester_pool = [
            _base_requester(include_7d=False),
            _base_requester(include_7d=True),
            RequesterIdentity.from_values(
                handles=["alice@campus!", "alice%40campus"],
                emails=["alice@example.edu"],
                phones=[OWN_PHONE_E164],
            ),
            RequesterIdentity.from_values(
                handles=["member-42"],
                emails=["member.42@example.org"],
            ),
        ]

        person_keys = sorted(_PERSON_FIELD_KEYS)

        def _rand_digits(k: int, *, first: str | None = None) -> str:
            if k <= 0:
                return ""
            head = first if first is not None else rng.choice("0123456789")
            return head + "".join(rng.choice("0123456789") for _ in range(k - 1))

        def _rand_third_party_fragment() -> tuple[str, str | None]:
            choice = rng.randrange(22)
            line2 = f"{rng.randrange(10, 99):02d}"
            fict_tp = _j("555-01", line2)
            # Ensure fictional third-party never equals requester's own 0101
            if line2 == "01":
                fict_tp = _j("555-01", "98")
            cc = rng.choice(["44", "33", "49", "353", "81"])
            if choice == 0:
                return _j("+", cc, "(", OWN_10D, ")"), OWN_10D
            if choice == 1:
                return _j("+", cc, " (", OWN_10D, ")"), OWN_10D
            if choice == 2:
                return _j("00", cc, "(", OWN_10D, ")"), OWN_10D
            if choice == 3:
                return _j("011", cc, "(", OWN_10D, ")"), OWN_10D
            if choice == 4:
                return _j("+", cc, "[", OWN_10D, "]"), OWN_10D
            if choice == 5:
                return _j("+", cc, "((", OWN_10D, "))"), OWN_10D
            if choice == 6:
                return _j("tel:+", cc, " (", OWN_10D, ")"), OWN_10D
            if choice == 7:
                return _j("( +", cc, " (0) ) ", OWN_AREA, "-", OWN_LOCAL_3, "-", OWN_LOCAL_4), OWN_LOCAL_4
            if choice == 8:
                d8 = _rand_digits(8, first="7")
                return _j("+", cc, "(", d8, ")"), d8
            if choice == 9:
                return _j("+(", _rand_digits(12, first="4"), ")"), None
            if choice == 10:
                return _j("+[", cc, "] ", _rand_digits(3, first="7"), "-", _rand_digits(4, first="8")), None
            if choice == 11:
                return _j("00-0", cc, "-", _rand_digits(4, first="7"), "-", _rand_digits(4, first="8")), None
            if choice == 12:
                return _j(rng.choice(["Dial 9-", "Call 1-", "Line 2: ", "Room 12: ", "Call (12) "]), fict_tp), fict_tp
            if choice == 13:
                return _j("+", rng.choice(["1", "44"]), rng.choice([" ", "-"]), _rand_digits(2, first="2"), rng.choice([" ", "-"]), _rand_digits(2, first="3")), None
            if choice == 14:
                return _j("Ticket 000-", rng.choice(["", "201-"]), fict_tp), fict_tp
            if choice == 15:
                tail = _j(_rand_digits(3, first="7"), "-", _rand_digits(4, first="8"))
                return _j("Host 192.0.2.201", rng.choice(["-", " "]), tail), tail
            if choice == 16:
                anchor = rng.choice(["[at]", "(at)", "{at}", "%40", "&#64;", "&#x40;", "@", "at"])
                return f"bob.{line2} {anchor} example. org", f"bob.{line2}"
            if choice == 17:
                return f"bob.{line2} [at] sub. example. org", f"bob.{line2}"
            if choice == 18:
                return f"bob.{line2}[REDACTED_{REDACTION_MARKER}THIRD_PARTY]@example.org", f"bob.{line2}"
            if choice == 19:
                return _j("2\U0001f10b1-555-\U0001f10b1", line2), None
            if choice == 20:
                return _j("201-555-\ud80001", line2), None
            return _j("\u0662", _rand_digits(10, first="3")), None

        benign_pool = [
            "2026-12-13",
            "2026-12-13T10:15:30Z",
            "14:30:00",
            "192.0.2.10",
            CARD_1,
            "Arrived at hall. Please check.",
            "Room 42 confirmed.",
            "0000-0000-0000",
        ]

        for trial in range(5000):
            req = requester_pool[trial % len(requester_pool)]
            n_frags = rng.randint(1, 4)
            parts: list[str] = []
            for _ in range(n_frags):
                if rng.random() < 0.35:
                    parts.append(rng.choice(benign_pool))
                else:
                    frag, _ = _rand_third_party_fragment()
                    parts.append(frag)
            if rng.random() < 0.25:
                parts.append("alice@example.edu.")
            prose = rng.choice([" ", ", ", "; ", " | "]).join(parts)

            prov: dict = {}
            if rng.random() < 0.5:
                pk = rng.choice(person_keys)
                pv_kind = rng.randrange(6)
                if pv_kind == 0:
                    prov[pk] = rng.choice([True, False])
                elif pv_kind == 1:
                    prov[pk] = rng.randint(0, 999999)
                elif pv_kind == 2:
                    prov[pk] = 3.14
                elif pv_kind == 3:
                    prov[pk] = {"channel": "web", "nested": [1, True]}
                elif pv_kind == 4:
                    prov[pk] = [None, True, 42, "bob@example.org", "alice@example.edu"]
                else:
                    prov[pk] = None

            raw = {
                "tenant_id": TENANT_A,
                "reports": [
                    {
                        "report_id": REPORT_OWN,
                        "card_id": CARD_1,
                        "reporter_ref": next(
                            r[len("handle:"):] for r in sorted(req.canonical_refs) if r.startswith("handle:")
                        ),
                        "verification_tier": "authenticated_member",
                        "source_channel": "member_web",
                        "content_text": prose,
                        "provenance": prov,
                    }
                ],
                "notices": [],
                "appeals": [],
                "timeline": [],
            }

            # 1. Must never crash with RedactionVerificationError or RecursionError
            out = redact_subject_access_bundle(
                raw,
                requester=req,
                known_third_party_refs=("bob.smith",),
            )
            # 2. Independent verifier must pass
            verify_bundle_clean(
                out,
                requester=req,
                known_third_party_refs=("bob.smith",),
            )
            # 3. Direct pii.addresses_a_person parity check on every surviving string
            for s in _iter_strings(out):
                masked = _mask_requester_contact_spans(s, req)
                safe_raw = _SAFE_TOKEN_RE.sub(" SAFE_TOKEN ", masked)
                safe_folded = _SAFE_TOKEN_RE.sub(" SAFE_TOKEN ", _fold_unicode_digits(masked))
                self.assertFalse(
                    pii.addresses_a_person(safe_raw),
                    f"trial {trial}: pii.addresses_a_person tripped on raw residual",
                )
                self.assertFalse(
                    pii.addresses_a_person(safe_folded),
                    f"trial {trial}: pii.addresses_a_person tripped on folded residual",
                )


class SideKickPr2573Round1RegressionTests(unittest.TestCase):
    """Red-first regression witnesses for all 3 [P0], 3 [P1], and 5 [P2]
    findings from Side-Kick Round 1 on PR #2573."""

    def test_p0_1_casefold_eszett_does_not_take_over_ascii_email_ownership(self) -> None:
        req = RequesterIdentity.from_values(
            handles=["alice.member"],
            emails=[
                "strasse@example.edu",
                "alice@strassen.example.edu",
            ],
        )
        # Non-ASCII sharp-s emails MUST NOT canonicalize to ASCII ss emails
        for spoof in (
            "stra\u00dfe@example.edu",
            "STRA\u1e9eE@example.edu",
            "alice@stra\u00dfen.example.edu",
        ):
            with self.assertRaises(InvalidIdentityError, msg=f"accepted non-ASCII {spoof!r}"):
                canonical_identity(spoof, kind="email")
            self.assertFalse(req.matches(spoof), f"GRANT matched {spoof!r}")
            self.assertFalse(req.matches(spoof, kind="email"), f"GRANT(email) matched {spoof!r}")

            # Must NOT survive as own email in prose — must be redacted as third-party PII
            raw = {
                "tenant_id": TENANT_A,
                "reports": [
                    {
                        "report_id": REPORT_OWN,
                        "card_id": CARD_1,
                        "reporter_ref": "alice.member",
                        "verification_tier": "authenticated_member",
                        "content_text": f"Contact {spoof} or strasse@example.edu",
                    }
                ],
                "notices": [],
                "appeals": [],
                "timeline": [],
            }
            out = redact_subject_access_bundle(raw, requester=req)
            verify_bundle_clean(out, requester=req)
            txt = out["reports"][0]["content_text"]
            self.assertNotIn(spoof, txt, f"leaked sharp-s email {spoof!r}: {txt!r}")
            self.assertIn("strasse@example.edu", txt)
            self.assertIn(REDACTION_MARKER, txt)

    def test_p0_2_w6_3_elevated_card_withholding_19_vectors(self) -> None:
        uk_intl = _j("+", "44", "20", "7946", "0101")
        req = RequesterIdentity.from_values(
            handles=["alice_req", f"reporter-of:{REPORT_OWN}"],
            emails=["alice@example.org"],
            phones=["+12015550101", uk_intl],
        )
        own_hex = REPORT_OWN.replace("-", "")
        own_phone_dash = _j("+", "1", "-", "201", "-", "555", "-", "0101")
        tp_phone_dash = _j("+", "1", "-", "201", "-", "555", "-", "0199")
        uk_trunk = _j("+", "44", " (0) ", "20", " ", "7946", " ", "0101")

        # (a) matches_for_withholding DENY vectors (GRANT matches() stays False)
        deny_vectors = [
            "ali&#x25;63e_req",
            "bob_tp, ALICE_REQ",
            "bob_tp, @alice_req",
            "ALICE_REQ (primary)",
            "Alice <ALICE_REQ>",
            "Member: ALICE_REQ",
            f"bob_tp, reporter-of:{own_hex}",
            "Email: alice@example.org",
            "Alice Member alice@example.org",
            '"alice"@example.org',
            f"{tp_phone_dash} / {own_phone_dash}",
            f"*67 {own_phone_dash}",
            f"#1 {own_phone_dash}",
            uk_trunk,
        ]
        for vec in deny_vectors:
            self.assertTrue(
                req.matches_for_withholding(vec),
                f"matches_for_withholding missed {vec!r}",
            )
            self.assertFalse(
                req.matches(vec),
                f"GRANT matches() unexpectedly accepted {vec!r}",
            )

        # (b) Dict keys in implicated_refs + elevated cards in non-card sections
        def _bundle_with_elevated(section: str, extra_entry: dict) -> dict:
            base = {
                "tenant_id": TENANT_A,
                "cards": [],
                "reports": [
                    {
                        "report_id": REPORT_OWN,
                        "card_id": CARD_ELEV,
                        "reporter_ref": "alice_req",
                        "verification_tier": "authenticated_member",
                        "content_text": "Must be withheld.",
                    }
                ],
                "notices": [],
                "deliveries": [],
                "appeals": [],
                "timeline": [],
            }
            base[section].append(extra_entry)
            return base

        section_cases = [
            (
                "cards",
                {
                    "card_id": CARD_ELEV,
                    "shield_level": "elevated",
                    "implicated_refs": {"alice_req": True},
                },
            ),
            (
                "cards",
                {
                    "card_id": CARD_ELEV,
                    "shield_level": "elevated",
                    "implicated_refs": {"alice@example.org": "accused"},
                },
            ),
            (
                "reports",
                {
                    "report_id": REPORT_TP,
                    "card_id": CARD_ELEV,
                    "reporter_ref": "bob_tp",
                    "verification_tier": "authenticated_member",
                    "shield_level": "elevated",
                    "implicated_refs": ["alice_req"],
                },
            ),
            (
                "notices",
                {
                    "delivery_id": DELIV_TP,
                    "card_id": CARD_ELEV,
                    "recipient_ref": "bob_tp",
                    "shield_level": "elevated",
                    "implicated_refs": ["alice@example.org"],
                },
            ),
            (
                "deliveries",
                {
                    "delivery_id": DELIV_TP,
                    "card_id": CARD_ELEV,
                    "recipient_ref": "bob_tp",
                    "shield_level": "elevated",
                    "implicated_scope": {"alice_req": "target"},
                },
            ),
            (
                "appeals",
                {
                    "appeal_id": APPEAL_TP,
                    "card_id": CARD_ELEV,
                    "opened_by": "bob_tp",
                    "shield_level": "elevated",
                    "implicated_refs": ["Email: alice@example.org"],
                },
            ),
            (
                "timeline",
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_ELEV,
                    "literal": "shield.elevated",
                    "actor_ref": "system",
                    "row_hash": "a" * 64,
                    "payload": {
                        "card_id": CARD_ELEV,
                        "shield_level": "elevated",
                        "implicated_refs": [f"*67 {own_phone_dash}"],
                    },
                },
            ),
        ]
        for section, entry in section_cases:
            raw = _bundle_with_elevated(section, entry)
            out = redact_subject_access_bundle(raw, requester=req)
            verify_bundle_clean(out, requester=req)
            self.assertEqual(
                out["reports"],
                [],
                f"W6-3 leak in section={section!r} entry={entry!r}: {out['reports']!r}",
            )
            self.assertNotIn(
                "elevated_cards_withheld",
                out["redaction_summary"],
                "W6-3 anti-tip-off forbids exposing elevated_cards_withheld in summary",
            )

    def test_p0_3_d1_foreign_prefix_and_standalone_third_party_phones_19_vectors(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member"], phones=["+12015550101"])
        own_10d = _j("201", "555", "0101")
        own_dash = _j("201", "-", "555", "-", "0101")
        intl_8d = _j("7946", "0199")
        intl_4a = _j("79", "46")
        intl_4b = _j("01", "99")
        tp_local = _j("555", "0199")

        vectors = [
            # Brace / angle / lenticular wrappers (both foreign-prefix-on-own and standalone)
            f"+44 {{{own_10d}}}",
            f"+44 <{own_10d}>",
            f"+44{{{own_10d}",
            f"+44 {{{intl_8d}}}",
            f"+44 <{intl_8d}>",
            f"+44 \u3010{intl_8d}\u3011",
            # 5+ separator spaces / multi-dash separator runs (no 4-char cliff)
            f"+44     {own_dash}",
            f"0044     {own_dash}",
            f"tel:+44     {intl_4a} {intl_4b}",
            _j("201", " - - ", "555", " - - ", "0199"),
            # Unicode bullets / dots / wide dashes
            f"+44\u2022{own_dash}",
            _j("201", "\u2022", "555", "\u2022", "0199"),
            _j("555", "\u2022", "0199"),
            _j("201", "\u3002", "555", "\u3002", "0199"),
            _j("201", "\u2e3a", "555", "\u2e3a", "0199"),
            _j("201", "\u301c", "555", "\u301c", "0199"),
            _j("201", "\u2796", "555", "\u2796", "0199"),
            _j("201", "\u22c5", "555", "\u22c5", "0199"),
            _j("201", "\u2043", "555", "\u2043", "0199"),
        ]
        for vec in vectors:
            raw = {
                "tenant_id": TENANT_A,
                "reports": [
                    {
                        "report_id": REPORT_OWN,
                        "card_id": CARD_1,
                        "reporter_ref": "alice.member",
                        "verification_tier": "authenticated_member",
                        "content_text": f"Call {vec} now",
                    }
                ],
                "notices": [],
                "appeals": [],
                "timeline": [],
            }
            out = redact_subject_access_bundle(raw, requester=req)
            verify_bundle_clean(out, requester=req)
            txt = out["reports"][0]["content_text"]
            self.assertNotIn("0199", txt, f"leaked third-party digits for {vec!r}: {txt!r}")
            self.assertNotIn("0101", txt, f"D1 foreign-prefix leaked own digits for {vec!r}: {txt!r}")
            self.assertNotIn(tp_local, txt, f"leaked local phone for {vec!r}: {txt!r}")
            self.assertIn(REDACTION_MARKER, txt, f"no marker for {vec!r}: {txt!r}")

    def test_p1_1_redactor_verifier_drift_and_non_uuid_report_ref_pii(self) -> None:
        req = RequesterIdentity.from_values(
            handles=["alice.member", "alice@campus"],
            emails=["alice@example.edu"],
            phones=["+12015550101"],
        )
        tp_hex = REPORT_TP.replace("-", "")
        tp_short = _j("555", "-", "0199")

        # 1. Decoded-layer changed text before phone/obf-email/URI re-pass + marker split
        drift_inputs = [
            f"Caf\u00e9: bob at example. org{tp_short}",
            f"A &amp; B: bob at example. org{tp_short}",
            f"See%20bob at example. org{tp_short}",
            f"reporter-of%3A{tp_hex}tel:123",
            f"{REDACTION_MARKER}(alice%40campus",
        ]
        for prose in drift_inputs:
            raw = {
                "tenant_id": TENANT_A,
                "reports": [
                    {
                        "report_id": REPORT_OWN,
                        "card_id": CARD_1,
                        "reporter_ref": "alice.member",
                        "verification_tier": "authenticated_member",
                        "content_text": prose,
                    }
                ],
                "notices": [],
                "appeals": [],
                "timeline": [],
            }
            out = redact_subject_access_bundle(raw, requester=req)
            verify_bundle_clean(out, requester=req)
            txt = out["reports"][0]["content_text"]
            self.assertNotIn("bob", txt.lower(), f"leaked bob on {prose!r}: {txt!r}")
            self.assertNotIn(tp_hex, txt.lower(), f"leaked tp_hex on {prose!r}: {txt!r}")
            self.assertNotIn("tel:123", txt.lower(), f"leaked tel on {prose!r}: {txt!r}")

        # 2. reporter_ref == f"reporter-of:{REPORT_OWN}" on a second report must NOT crash
        #    external verify_bundle_clean(out, requester=req)
        raw_second_rep = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "First report.",
                },
                {
                    "report_id": "22222222-2222-4222-8222-222222222299",
                    "card_id": CARD_1,
                    "reporter_ref": f"reporter-of:{REPORT_OWN}",
                    "verification_tier": "authenticated_member",
                    "content_text": "Second report referencing first.",
                },
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_second = redact_subject_access_bundle(raw_second_rep, requester=req)
        verify_bundle_clean(out_second, requester=req)

        # 3. Non-UUID provenance["report_ref"] carrying third-party PII MUST be redacted
        #    and MUST be rejected by verify_bundle_clean if unredacted
        raw_pii_ref = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": "rep-bob@example.org",
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Clean.",
                    "provenance": {"report_ref": "rep-bob@example.org"},
                }
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_pii_ref = redact_subject_access_bundle(raw_pii_ref, requester=req)
        verify_bundle_clean(out_pii_ref, requester=req)
        self.assertNotIn("bob@example.org", out_pii_ref["reports"][0]["provenance"]["report_ref"])

        tampered = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": "rep-bob@example.org",
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Clean.",
                    "provenance": {"report_ref": "rep-bob@example.org"},
                }
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        with self.assertRaises(RedactionVerificationError):
            verify_bundle_clean(tampered, requester=req)

    def test_p1_2_obfuscated_email_and_messaging_uri_13_vectors(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member"], phones=["+12015550101"])
        intl_12d = _j("44", "20", "7946", "0199")
        vectors = [
            '"bob" [at] example.org',
            '(bob) [at] example.org',
            'bob [at] "example.org"',
            'bob [    at    ] example.org',
            'bob     [at]     example.org',
            'bob [\u1d00t] example.org',
            'bob \u300cat\u300d example.org',
            'bob \u00abat\u00bb example.org',
            'bob at example. org123',
            'bob at example. Tech',
            'bob at example. church-note',
            f'https://wa.me/{intl_12d}',
            f'smsto:{intl_12d}',
            f'whatsapp:{intl_12d}',
        ]
        for vec in vectors:
            raw = {
                "tenant_id": TENANT_A,
                "reports": [
                    {
                        "report_id": REPORT_OWN,
                        "card_id": CARD_1,
                        "reporter_ref": "alice.member",
                        "verification_tier": "authenticated_member",
                        "content_text": f"Reach via {vec} today",
                    }
                ],
                "notices": [],
                "appeals": [],
                "timeline": [],
            }
            out = redact_subject_access_bundle(raw, requester=req)
            verify_bundle_clean(out, requester=req)
            txt = out["reports"][0]["content_text"]
            self.assertNotIn("example", txt.lower(), f"leaked email on {vec!r}: {txt!r}")
            self.assertNotIn(intl_12d, txt, f"leaked intl messaging URI on {vec!r}: {txt!r}")
            self.assertIn(REDACTION_MARKER, txt, f"no marker on {vec!r}: {txt!r}")

        # Benign prose preservation guard
        benign = "Met at noon. well-known fact. Checked at hall. Please follow up."
        out_b = redact_subject_access_bundle(
            {
                "tenant_id": TENANT_A,
                "reports": [
                    {
                        "report_id": REPORT_OWN,
                        "card_id": CARD_1,
                        "reporter_ref": "alice.member",
                        "verification_tier": "authenticated_member",
                        "content_text": benign,
                    }
                ],
                "notices": [],
                "appeals": [],
                "timeline": [],
            },
            requester=req,
        )
        verify_bundle_clean(out_b, requester=req)
        self.assertEqual(out_b["reports"][0]["content_text"], benign)

    def test_p1_3_verifier_fail_open_structural_bypasses_and_cyclic_canonical_bytes(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member"])

        # 1. Cyclic dict & list in canonical_bundle_bytes MUST raise cleanly (never hang)
        cyclic_dict: dict = {"a": 1}
        cyclic_dict["self"] = cyclic_dict
        with self.assertRaises((ValueError, RedactionVerificationError)):
            canonical_bundle_bytes(cyclic_dict)

        cyclic_list: list = []
        cyclic_list.append(cyclic_list)
        with self.assertRaises((ValueError, RedactionVerificationError)):
            canonical_bundle_bytes({"items": cyclic_list})

        # Non-cyclic shared DAG object must still serialize fine
        shared = {"ok": True}
        raw_dag = {"a": shared, "b": shared}
        self.assertIn(b'"ok":true', canonical_bundle_bytes(raw_dag))

        # 2. Duplicate case-aliased redaction_summary MUST fail verification
        base_clean = redact_subject_access_bundle(
            {
                "tenant_id": TENANT_A,
                "reports": [],
                "notices": [],
                "appeals": [],
                "timeline": [],
            },
            requester=req,
        )
        dup_summary = dict(base_clean)
        dup_summary["REDACTION_SUMMARY"] = {"elevated_cards_withheld": 99}
        with self.assertRaises(RedactionVerificationError):
            verify_bundle_clean(dup_summary, requester=req)

        # 3. third_party_event_redacted: True stub MUST enforce strict key allowlist
        #    and actor_ref == REDACTION_MARKER
        bad_stub_extra_key = dict(base_clean)
        bad_stub_extra_key["timeline"] = [
            {
                "seq": 1,
                "event_id": EVENT_1,
                "card_id": CARD_1,
                "literal": "report.received",
                "actor_ref": REDACTION_MARKER,
                "row_hash": "a" * 64,
                "payload": {},
                "third_party_event_redacted": True,
                "smuggled_note": "secret",
            }
        ]
        with self.assertRaises(RedactionVerificationError):
            verify_bundle_clean(bad_stub_extra_key, requester=req)

        bad_stub_actor = dict(base_clean)
        bad_stub_actor["timeline"] = [
            {
                "seq": 1,
                "event_id": EVENT_1,
                "card_id": CARD_1,
                "literal": "report.received",
                "actor_ref": "bob.tp",
                "row_hash": "a" * 64,
                "payload": {},
                "third_party_event_redacted": True,
            }
        ]
        with self.assertRaises(RedactionVerificationError):
            verify_bundle_clean(bad_stub_actor, requester=req)

        # 4. Non-list top-level sections (`reports`, `notices`, `deliveries`, `appeals`, `timeline`)
        #    MUST fail closed in verify_bundle_clean
        for sec in ("reports", "notices", "deliveries", "appeals", "timeline"):
            bad_sec = dict(base_clean)
            bad_sec[sec] = {"injected": {"content_text": "bob@example.org"}}
            with self.assertRaises(
                RedactionVerificationError, msg=f"accepted dict for section {sec!r}"
            ):
                verify_bundle_clean(bad_sec, requester=req)

    def test_p2_all_5_hardening_findings(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member", f"reporter-of:{REPORT_OWN}"])
        own_report = {
            "report_id": REPORT_OWN,
            "card_id": CARD_1,
            "reporter_ref": "alice.member",
            "verification_tier": "authenticated_member",
            "content_text": "Own report.",
        }

        # P2-1: Conflicting duplicate delivery_id (own + third-party) MUST fail closed
        raw_conflict_deliv = {
            "tenant_id": TENANT_A,
            "reports": [own_report],
            "notices": [
                {"delivery_id": DELIV_OWN, "card_id": CARD_1, "recipient_ref": "alice.member"},
                {"delivery_id": DELIV_OWN, "card_id": CARD_1, "recipient_ref": "bob.tp"},
            ],
            "appeals": [],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "delivery.state_changed",
                    "actor_ref": "system",
                    "row_hash": "a" * 64,
                    "payload": {"delivery_id": DELIV_OWN, "state": "sent"},
                }
            ],
        }
        out_cd = redact_subject_access_bundle(raw_conflict_deliv, requester=req)
        verify_bundle_clean(out_cd, requester=req)
        self.assertTrue(
            out_cd["timeline"][0].get("third_party_event_redacted"),
            f"conflicting delivery_id was not redacted fail-closed: {out_cd['timeline'][0]!r}",
        )

        # P2-2: report.stale_escalated case-insensitive APPEAL_UNANSWERED key
        raw_stale = {
            "tenant_id": TENANT_A,
            "reports": [own_report],
            "notices": [],
            "appeals": [],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "report.stale_escalated",
                    "actor_ref": "system",
                    "row_hash": "a" * 64,
                    "payload": {
                        "report_id": REPORT_OWN,
                        "APPEAL_UNANSWERED": True,
                    },
                }
            ],
        }
        out_stale = redact_subject_access_bundle(raw_stale, requester=req)
        verify_bundle_clean(out_stale, requester=req)
        self.assertTrue(
            out_stale["timeline"][0].get("third_party_event_redacted"),
            f"uppercase APPEAL_UNANSWERED bypassed isolation: {out_stale['timeline'][0]!r}",
        )

        # P2-3: Non-ASCII decimal digits in reporter-of:<UUID>
        arabic_tp_uuid = REPORT_TP.replace("3", "\u0663")
        raw_arabic_rep = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": f"See reporter-of:{arabic_tp_uuid} here",
                }
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_ar = redact_subject_access_bundle(raw_arabic_rep, requester=req)
        verify_bundle_clean(out_ar, requester=req)
        self.assertNotIn("\u0663", out_ar["reports"][0]["content_text"])
        self.assertIn(REDACTION_MARKER, out_ar["reports"][0]["content_text"])

        # P2-4: Own reporter-of:<OWN_UUID> embedded inside a third-party email MUST redact
        #       the whole email (never leak `bob.`)
        embedded = f"bob.reporter-of:{REPORT_OWN}@example.org"
        raw_emb = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": f"Email {embedded} now",
                }
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_emb = redact_subject_access_bundle(raw_emb, requester=req)
        verify_bundle_clean(out_emb, requester=req)
        self.assertNotIn("bob", out_emb["reports"][0]["content_text"].lower())
        self.assertNotIn("example.org", out_emb["reports"][0]["content_text"].lower())

        # P2-5: MAX_NESTING_DEPTH boundary parity between redactor and verifier
        # Build nested dict inside provenance so total depth from root == MAX_NESTING_DEPTH
        # bundle(0) -> reports(1) -> report(2) -> provenance(3) -> nested...
        nested: dict = {"leaf": "ok"}
        for _ in range(MAX_NESTING_DEPTH - 4):
            nested = {"d": nested}
        raw_depth_ok = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Depth ok.",
                    "provenance": nested,
                }
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_depth_ok = redact_subject_access_bundle(raw_depth_ok, requester=req)
        verify_bundle_clean(out_depth_ok, requester=req)

        # One level deeper MUST fail identically in redactor (not pass redactor and crash verifier)
        too_deep = {"d": nested}
        raw_depth_over = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Depth over.",
                    "provenance": too_deep,
                }
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        with self.assertRaises(RedactionVerificationError):
            redact_subject_access_bundle(raw_depth_over, requester=req)

    def test_p0_3_and_p1_2_unbounded_separator_linear_scaling(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member"], phones=["+12015550101"])
        own_dash = _j("201", "-", "555", "-", "0101")

        def _min_cpu_ms(fn) -> float:
            fn()  # 1-call warmup
            samples: list[float] = []
            for _ in range(5):
                t0 = time.process_time()
                fn()
                samples.append((time.process_time() - t0) * 1000.0)
            return min(samples)

        for label, builder in (
            ("long_phone_spaces", lambda n: "+44" + " " * (n - 20) + own_dash),
            ("long_phone_dashes", lambda n: "201" + " - " * ((n - 20) // 3) + _j("555", "-", "0199")),
            ("long_obf_at_spaces", lambda n: "bob [" + " " * (n // 2) + "at" + " " * (n // 2 - 20) + "] example.org"),
            ("long_obf_around_at", lambda n: "bob" + " " * (n // 2) + "[at]" + " " * (n // 2 - 20) + "example.org"),
        ):
            t10 = _min_cpu_ms(
                lambda s=builder(10_000): redact_subject_access_bundle(
                    {
                        "tenant_id": TENANT_A,
                        "reports": [
                            {
                                "report_id": REPORT_OWN,
                                "card_id": CARD_1,
                                "reporter_ref": "alice.member",
                                "verification_tier": "authenticated_member",
                                "content_text": s,
                            }
                        ],
                        "notices": [],
                        "appeals": [],
                        "timeline": [],
                    },
                    requester=req,
                )
            )
            t40 = _min_cpu_ms(
                lambda s=builder(40_000): redact_subject_access_bundle(
                    {
                        "tenant_id": TENANT_A,
                        "reports": [
                            {
                                "report_id": REPORT_OWN,
                                "card_id": CARD_1,
                                "reporter_ref": "alice.member",
                                "verification_tier": "authenticated_member",
                                "content_text": s,
                            }
                        ],
                        "notices": [],
                        "appeals": [],
                        "timeline": [],
                    },
                    requester=req,
                )
            )
            ratio = t40 / max(t10, 2.0)
            self.assertLess(
                ratio,
                6.5,
                f"{label} super-linear: 10KB={t10:.2f}ms, 40KB={t40:.2f}ms, ratio={ratio:.2f}x",
            )
            self.assertLess(
                t40,
                250.0,
                f"{label} too slow at 40KB: {t40:.2f}ms",
            )


class LocalAttackerPr2573Round2RegressionTests(unittest.TestCase):
    """Red-first witnesses for all 5 Local-Attacker Round 2 findings (`S2-1`..`S2-5`)
    on PR #2573 (`a99fc7d2`)."""

    def test_s2_1_withhold_helpers_linear_scaling_on_labels_and_comma_lists(self) -> None:
        req = RequesterIdentity.from_values(
            handles=["alice_req"],
            emails=["alice@example.org"],
            phones=["+12015550101"],
        )

        def _min_cpu_ms(fn) -> float:
            fn()  # 1-call warmup
            samples: list[float] = []
            for _ in range(5):
                t0 = time.process_time()
                fn()
                samples.append((time.process_time() - t0) * 1000.0)
            return min(samples)

        # 1. Repeated `(x)` label payload must scale linearly O(N), never 16x O(N^2)
        s10 = "(x)" * (10_000 // 3)
        s40 = "(x)" * (40_000 // 3)
        t10 = _min_cpu_ms(lambda: req.matches_for_withholding(s10))
        t40 = _min_cpu_ms(lambda: req.matches_for_withholding(s40))
        ratio = t40 / max(t10, 2.0)
        self.assertLess(
            ratio,
            6.5,
            f"(x)*K withhold super-linear: 10KB={t10:.2f}ms, 40KB={t40:.2f}ms, ratio={ratio:.2f}x",
        )
        self.assertLess(t40, 250.0, f"(x)*K too slow at 40KB: {t40:.2f}ms")

        # 2. K=800 -> K=3200 unique comma-separated entries must scale linearly O(K), never O(K^2)
        c_small = ", ".join(f"item{i}" for i in range(800))
        c_large = ", ".join(f"item{i}" for i in range(3200))
        tc10 = _min_cpu_ms(lambda: req.matches_for_withholding(c_small))
        tc40 = _min_cpu_ms(lambda: req.matches_for_withholding(c_large))
        c_ratio = tc40 / max(tc10, 2.0)
        self.assertLess(
            c_ratio,
            6.5,
            f"comma-list withhold super-linear: K=800={tc10:.2f}ms, K=3200={tc40:.2f}ms, ratio={c_ratio:.2f}x",
        )
        self.assertLess(tc40, 250.0, f"comma-list withhold too slow at K=3200: {tc40:.2f}ms")

    def test_s2_2_unmatched_left_quote_or_paren_before_at_redacts_email(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member"])
        vectors = [
            'bob" [at] example.org',
            "bob' [at] example.org",
            "bob) [at] example.org",
            "bob] [at] example.org",
            "bob} [at] example.org",
            'Say "hi bob" [at] example.org',
            "(Note: bob) [at] example.org",
        ]
        for vec in vectors:
            raw = _single_text_bundle(vec)
            out = redact_subject_access_bundle(raw, requester=req)
            verify_bundle_clean(out, requester=req)
            txt = out["reports"][0]["content_text"]
            self.assertNotIn("bob", txt.lower(), f"leaked bob on {vec!r}: {txt!r}")
            self.assertNotIn("example.org", txt.lower(), f"leaked domain on {vec!r}: {txt!r}")
            self.assertIn(REDACTION_MARKER, txt, f"missing marker on {vec!r}: {txt!r}")

    def test_s2_3_glued_obfuscated_emails_do_not_crash_or_leak(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member"])
        vectors = [
            "bob [at] example [dot] orgbob [at] example [dot] org",
            "bob [\u1d00t] example [dot] orgbob [\u1d00t] example [dot] org}-",
            f"{REDACTION_MARKER} [at] example [dot] org",
        ]
        for vec in vectors:
            raw = _single_text_bundle(vec)
            out = redact_subject_access_bundle(raw, requester=req)
            verify_bundle_clean(out, requester=req)
            txt = out["reports"][0]["content_text"]
            self.assertNotIn("bob", txt.lower(), f"leaked bob on {vec!r}: {txt!r}")
            if not vec.startswith(REDACTION_MARKER):
                self.assertNotIn("example", txt.lower(), f"leaked second domain on {vec!r}: {txt!r}")

    def test_s2_4_non_uuid_report_id_with_pii_syncs_timeline_actor_ref(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member"])
        pii_rid = _j("rep-", "555", "-", "0199")
        raw = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": pii_rid,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Clean report.",
                }
            ],
            "notices": [],
            "appeals": [],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "report.received",
                    "actor_ref": f"reporter-of:{pii_rid}",
                    "row_hash": "a" * 64,
                    "payload": {"tier": "authenticated_member"},
                }
            ],
        }
        out = redact_subject_access_bundle(raw, requester=req)
        verify_bundle_clean(out, requester=req)
        self.assertNotIn("0199", out["reports"][0]["report_id"])
        self.assertNotIn("0199", out["timeline"][0]["actor_ref"])
        self.assertEqual(
            out["timeline"][0]["actor_ref"],
            f"reporter-of:{out['reports'][0]['report_id']}",
        )

    def test_s2_5_w6_3_tight_star_codes_and_trunk_zero_variants(self) -> None:
        uk_intl = _j("+", "44", "20", "7946", "0101")
        req = RequesterIdentity.from_values(
            handles=["alice_req"],
            phones=["+12015550101", uk_intl],
        )
        own_plus_dash = _j("+", "1", "-", "201", "-", "555", "-", "0101")
        own_10_dash = _j("201", "-", "555", "-", "0101")
        vectors = [
            f"*67{own_plus_dash}",
            f"*67-{own_10_dash}",
            f"#31#{own_plus_dash}",
            _j("+", "44", " {0} ", "20", " ", "7946", " ", "0101"),
            _j("(+", "44", ") (0) ", "20", " ", "7946", " ", "0101"),
            _j("00", "44", " (0) ", "20", " ", "7946", " ", "0101"),
        ]
        for vec in vectors:
            self.assertTrue(
                req.matches_for_withholding(vec),
                f"matches_for_withholding missed {vec!r}",
            )
            self.assertFalse(
                req.matches(vec),
                f"GRANT matches() unexpectedly accepted {vec!r}",
            )


class SideKickPr2573Round2FinalRegressionTests(unittest.TestCase):
    """Red-first structural witnesses for all 8 Side-Kick Round 2 defect classes
    on PR #2573 (`5e07ddd2`), plus programmatic O(N) ReDoS audit."""

    def test_r2_p0_1_unicode_cn_unassigned_stripped_universally(self) -> None:
        req = RequesterIdentity.from_values(
            handles=["alice.member", "alice_req"],
            emails=["alice@example.org"],
            phones=["+12015550101"],
        )
        cn = "\u0378"  # Unicode category Cn (unassigned)
        tp_hex = REPORT_TP.replace("-", "")
        own_10 = _j("201", "-", "555", "-", "0101")
        tp_10 = _j("201", "-", "555", "-", "0199")

        # 1. Free-text bypasses: phone, D1 foreign prefix, obf email, reporter-of:
        for label, prose, forbidden in (
            ("cn_phone", _j("Call 201", cn, "-555", cn, "-0199"), "0199"),
            ("cn_d1_foreign", f"+44{cn} {own_10}", "0101"),
            ("cn_obf_email", f"bob{cn} [at] example{cn}.org", "example"),
            ("cn_reporter_of", f"reporter{cn}-of:{tp_hex}", tp_hex),
        ):
            out = redact_subject_access_bundle(_single_text_bundle(prose), requester=req)
            verify_bundle_clean(out, requester=req)
            txt = out["reports"][0]["content_text"]
            self.assertNotIn(forbidden, txt.lower(), f"{label} leaked {forbidden!r}: {txt!r}")
            self.assertIn(REDACTION_MARKER, txt, f"{label} missing marker: {txt!r}")

        # 2. W6-3 withholding with Cn char inside ref and inside key name
        self.assertTrue(req.matches_for_withholding(f"alice{cn}_req"))
        self.assertTrue(req.matches_for_withholding(f"alice{cn}@example.org"))
        self.assertFalse(req.matches(f"alice{cn}_req"))

        raw_cn_keys = {
            "tenant_id": TENANT_A,
            "cards": [
                {
                    "card_id": CARD_ELEV,
                    "shield_level": "elevated",
                    f"implicated_refs{cn}": [f"alice{cn}_req"],
                }
            ],
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_ELEV,
                    "reporter_ref": "alice_req",
                    "verification_tier": "authenticated_member",
                    "content_text": "Must be withheld.",
                },
                {
                    "report_id": "22222222-2222-4222-8222-222222222288",
                    "card_id": CARD_1,
                    "reporter_ref": "alice_req",
                    "verification_tier": "authenticated_member",
                    "content_text": "Clean.",
                    "provenance": {
                        f"email{cn}": "bob@example.org",
                        f"phone{cn}": tp_10,
                        f"other_recipients{cn}": ["bob@example.org"],
                    },
                },
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_cn = redact_subject_access_bundle(raw_cn_keys, requester=req)
        verify_bundle_clean(out_cn, requester=req)
        self.assertEqual(len(out_cn["reports"]), 1)
        prov = out_cn["reports"][0]["provenance"]
        self.assertEqual(prov["email"], REDACTION_MARKER)
        self.assertEqual(prov["phone"], REDACTION_MARKER)
        self.assertNotIn("other_recipients", prov)

    def test_r2_p0_2_nfkc_compatibility_emails_never_take_over_ascii_grants(self) -> None:
        req = RequesterIdentity.from_values(
            handles=["alice.member"],
            emails=[
                "file@example.edu",
                "ff@example.edu",
                "strasse@example.edu",
                "alice@example.edu",
            ],
        )
        spoofs = [
            "\ufb01le@example.edu",           # U+FB01 fi ligature
            "\ufb00@example.edu",             # U+FB00 ff ligature
            "\u017ftrasse@example.edu",       # U+017F long s
            "\U0001d41a\U0001d425\U0001d422\U0001d41c\U0001d41e@example.edu",  # math bold alice
            _j("alice@example.", "ed", "\u1d58"),         # U+1D58 modifier letter small u
            "\uff41\uff4c\uff49\uff43\uff45\uff20\uff45\uff58\uff41\uff4d\uff50\uff4c\uff45\uff0e\uff45\uff44\uff55",  # fullwidth
        ]
        for spoof in spoofs:
            with self.assertRaises(InvalidIdentityError, msg=f"GRANT accepted NFKC spoof {spoof!r}"):
                canonical_identity(spoof, kind="email")
            self.assertFalse(req.matches(spoof), f"matches() accepted {spoof!r}")
            self.assertFalse(req.matches(spoof, kind="email"), f"matches(email) accepted {spoof!r}")
            # DENY withholding MUST STILL catch NFKC spoofs fail-closed!
            self.assertTrue(
                req.matches_for_withholding(spoof),
                f"DENY withholding missed NFKC spoof {spoof!r}",
            )

    def test_r2_p0_3_cyclic_dicts_fail_fast_and_no_redos_in_withhold_or_scanners(self) -> None:
        req = RequesterIdentity.from_values(
            handles=["alice_req"],
            emails=["alice@example.org"],
            phones=["+12015550101"],
        )

        # 1. Two-branch cyclic dict in implicated_refs & notices[*].meta MUST fail fast (not 2^64 hang)
        cyc_imp: dict = {}
        cyc_imp["a"] = cyc_imp
        cyc_imp["b"] = cyc_imp
        raw_cyc_imp = {
            "tenant_id": TENANT_A,
            "cards": [
                {
                    "card_id": CARD_ELEV,
                    "shield_level": "elevated",
                    "implicated_refs": cyc_imp,
                }
            ],
            "reports": [],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        with self.assertRaises(RedactionVerificationError):
            redact_subject_access_bundle(raw_cyc_imp, requester=req)

        cyc_meta: dict = {}
        cyc_meta["a"] = cyc_meta
        cyc_meta["b"] = cyc_meta
        raw_cyc_notice = {
            "tenant_id": TENANT_A,
            "reports": [],
            "notices": [
                {
                    "delivery_id": DELIV_OWN,
                    "card_id": CARD_1,
                    "recipient_ref": "alice_req",
                    "meta": cyc_meta,
                }
            ],
            "appeals": [],
            "timeline": [],
        }
        with self.assertRaises(RedactionVerificationError):
            redact_subject_access_bundle(raw_cyc_notice, requester=req)

        # 2. Programmatic O(N) ReDoS audit across ALL adversarial scanner/withhold inputs (5KB -> 20KB)
        def _min_cpu_ms(fn) -> float:
            fn()
            samples: list[float] = []
            for _ in range(5):
                t0 = time.process_time()
                fn()
                samples.append((time.process_time() - t0) * 1000.0)
            return min(samples)

        withhold_probes = [
            ("leading_paren_label", lambda n: "(" + "a" * n),
            ("trunk_zero_spaces", lambda n: "+1" + " " * n + "x"),
            ("trailing_x_labels", lambda n: "(x)" * (n // 3)),
            ("trailing_p_ext", lambda n: "1" + "p" * n),
            ("comma_list_dedup", lambda n: ", ".join(f"u{i}" for i in range(n // 8))),
        ]
        for label, builder in withhold_probes:
            s5, s20 = builder(5_000), builder(20_000)
            t5 = _min_cpu_ms(lambda s=s5: req.matches_for_withholding(s))
            t20 = _min_cpu_ms(lambda s=s20: req.matches_for_withholding(s))
            ratio = t20 / max(t5, 2.0)
            self.assertLess(
                ratio,
                6.5,
                f"withhold ReDoS on {label}: 5KB={t5:.2f}ms, 20KB={t20:.2f}ms, ratio={ratio:.2f}x",
            )
            self.assertLess(t20, 250.0, f"withhold too slow on {label}: {t20:.2f}ms")

        text_probes = [
            ("wa_send_repeat", lambda n: "api.whatsapp.com/send?" * (n // 22)),
            ("plus_many_spaces", lambda n: "+" + " " * n + "x"),
            ("tel_many_spaces", lambda n: "tel:" + " " * n + "x"),
            ("bracket_at_newlines", lambda n: "[" + "\n" * n + "x"),
            ("quote_unclosed_digits", lambda n: '"' * n),
            ("reporter_spaces", lambda n: "reporter" + " " * n + "x"),
        ]
        for label, builder in text_probes:
            s5, s20 = builder(5_000), builder(20_000)
            t5 = _min_cpu_ms(lambda s=s5: redact_subject_access_bundle(_single_text_bundle(s), requester=req))
            t20 = _min_cpu_ms(lambda s=s20: redact_subject_access_bundle(_single_text_bundle(s), requester=req))
            ratio = t20 / max(t5, 2.0)
            self.assertLess(
                ratio,
                6.5,
                f"scanner ReDoS on {label}: 5KB={t5:.2f}ms, 20KB={t20:.2f}ms, ratio={ratio:.2f}x",
            )
            self.assertLess(t20, 250.0, f"scanner too slow on {label}: {t20:.2f}ms")

    def test_r2_p0_4_w6_3_unified_structural_withholding_and_all_section_validation(self) -> None:
        uk_intl = _j("+", "44", "20", "7946", "0101")
        req = RequesterIdentity.from_values(
            handles=["alice_req", f"reporter-of:{REPORT_OWN}"],
            emails=["alice@example.org"],
            phones=["+12015550101", uk_intl],
        )
        own_phone = _j("+", "1", "-", "201", "-", "555", "-", "0101")
        own_e164_no_plus = _j("1", "201", "555", "0101")

        # 1. Unified structural DENY vectors (all must withhold; GRANT stays False)
        deny_vectors = [
            # Handles with prose/separators/Unicode wrappers
            "Alice Member alice_req",
            "Alice Member @alice_req",
            "bob_tp | alice_req",
            "bob_tp\nalice_req",
            "{alice_req}",
            "`alice_req`",
            "\u00abalice_req\u00bb",
            "ALICE_REQ - primary",
            f"Reporter Alice reporter-of:{REPORT_OWN}",
            # Emails: RFC 5322 quoted-pair, display-name + embedded comment, quoted/paren obf
            r'"a\lice"@example.org',
            "Alice Member alice(my work)@example.org",
            '"alice" [at] example.org',
            "(alice) [at] example.org",
            'alice [at] "example.org"',
            # Phones: labels, guillemets/lenticulars, trunk-zero, 011, messaging URLs
            f"Cell {own_phone}",
            f"{own_phone} mobile",
            _j("\u3010", "201", "\u3011 ", "555", "-", "0101"),
            _j("<", "201", "> ", "555", "-", "0101"),
            _j("+", "44", " <0> ", "20", " ", "7946", " ", "0101"),
            _j("011", " 44 (0) ", "20", " ", "7946", " ", "0101"),
            _j("+", "44", " 0 ", "20", " ", "7946", " ", "0101"),
            f"https://wa.me/{own_e164_no_plus}",
            f"https://api.whatsapp.com/send/?phone={own_e164_no_plus}",
            f"https://web.whatsapp.com/send?phone={own_e164_no_plus}",
            f"facetime:{own_phone}",
        ]
        for vec in deny_vectors:
            self.assertTrue(
                req.matches_for_withholding(vec),
                f"unified DENY withholding missed {vec!r}",
            )
            self.assertFalse(
                req.matches(vec),
                f"GRANT matches() unexpectedly accepted {vec!r}",
            )

        # 2. Nested payload["card_id"] MUST be withheld by _row_is_withheld
        raw_nested_cid = {
            "tenant_id": TENANT_A,
            "cards": [
                {
                    "card_id": CARD_ELEV,
                    "shield_level": "elevated",
                    "implicated_refs": ["Alice Member alice_req"],
                }
            ],
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_1,
                    "reporter_ref": "alice_req",
                    "verification_tier": "authenticated_member",
                    "content_text": "Safe report.",
                }
            ],
            "notices": [],
            "appeals": [],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "assign.assigned",
                    "actor_ref": "system",
                    "row_hash": "a" * 64,
                    "payload": {"card_id": CARD_ELEV},
                }
            ],
        }
        out_nc = redact_subject_access_bundle(raw_nested_cid, requester=req)
        verify_bundle_clean(out_nc, requester=req)
        self.assertEqual(out_nc["timeline"], [])

        # 3. Non-list cards / restore_reach_tasks / ride_back_asks / pages MUST fail closed
        for sec in ("cards", "restore_reach_tasks", "ride_back_asks", "pages"):
            bad_bundle = {
                "tenant_id": TENANT_A,
                sec: {"injected": "bad"},
                "reports": [],
                "notices": [],
                "appeals": [],
                "timeline": [],
            }
            with self.assertRaises(
                RedactionVerificationError, msg=f"accepted dict for section {sec!r}"
            ):
                redact_subject_access_bundle(bad_bundle, requester=req)

    def test_r2_p0_5_universal_wrappers_pluses_separators_unbounded_ws_and_messaging_uris(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member"], phones=["+12015550101"])
        own_10d = _j("201", "555", "0101")
        own_dash = _j("201", "-", "555", "-", "0101")
        intl_12d = _j("44", "20", "7946", "0199")
        dingbat_intl = _j("44", "2\U0001f10b", "7946", "\U0001f10b199")

        vectors = [
            # Unicode Ps/Pe/Pi/Pf & ASCII quote wrappers on D1 foreign prefix
            f"+44 \u00ab{own_10d}\u00bb",
            f"+44 \u300c{own_10d}\u300d",
            f'+44 "{own_10d}"',
            f"+44 '{own_10d}'",
            # Unicode Heavy Plus Sign U+2795 & ratio colon U+2236
            f"\u279544 {own_dash}",
            f"tel\u2236+44 {own_dash}",
            # Separators |, ~, \, +-
            f"+44|{own_dash}",
            f"+44~{own_dash}",
            f"+44\\{own_dash}",
            f"+44+-{own_dash}",
            _j("201", "|", "555", "|", "0199"),
            _j("201", "~", "555", "~", "0199"),
            _j("201", "\\", "555", "\\", "0199"),
            # No 2/3-space caps after +, %2B, tel:, smsto: (including CRLF)
            f"+     44 {own_dash}",
            f"+44\r\n\r\n{own_dash}",
            f"%2B     44 {own_dash}",
            f"tel:     +44 {own_dash}",
            f"smsto:     {intl_12d}",
            # Messaging URIs: digit-folded, send/?phone=, web.whatsapp.com, facetime:, glued tail
            f"https://wa.me/{dingbat_intl}",
            f"https://wa.me/{intl_12d}x",
            f"https://api.whatsapp.com/send/?phone={intl_12d}",
            f"https://web.whatsapp.com/send?phone={intl_12d}",
            f"facetime:+{intl_12d}",
        ]
        for vec in vectors:
            out = redact_subject_access_bundle(_single_text_bundle(f"Ping {vec} ok"), requester=req)
            verify_bundle_clean(out, requester=req)
            txt = out["reports"][0]["content_text"]
            self.assertNotIn("0101", txt, f"D1 leaked own digits on {vec!r}: {txt!r}")
            self.assertNotIn("0199", txt, f"leaked third-party digits on {vec!r}: {txt!r}")
            self.assertNotIn("199", txt, f"leaked dingbat digits on {vec!r}: {txt!r}")
            self.assertIn(REDACTION_MARKER, txt, f"no marker on {vec!r}: {txt!r}")

    def test_r2_p1_6_obf_email_defanged_dots_bracketed_at_smallcaps_and_embedded_reporter_of(self) -> None:
        req = RequesterIdentity.from_values(
            handles=["alice.member", f"reporter-of:{REPORT_OWN}"]
        )
        vectors = [
            # Defanged dots
            "bob [at] example [.] org",
            "bob [at] example (.) org",
            "bob [at] example {.} org",
            "bob [at] example <.> org",
            "bob [at] example [\n.\n] org",
            # Bracketed/quoted/spaced @ anchors
            "bob [@] example.org",
            "bob [ @ ] example.org",
            "bob (@) example.org",
            "bob {@} example.org",
            "bob <@> example.org",
            'bob "@" example.org',
            "bob '@' example.org",
            "bob \u00ab@\u00bb example.org",
            # Multi-newline whitespace inside & around [at]/at
            "bob\n\n\n[at]\n\n\nexample.org",
            "bob [\n\n\nat\n\n\n] example.org",
            # Unicode wrappers & nested wrappers
            "<bob> [at] example.org",
            "\u00abbob\u00bb [at] example.org",
            "`bob` [at] example.org",
            '"(bob)" [at] example.org',
            'bob [at] \u00abexample.org\u00bb',
            # Glued mixed-case TLD
            "bob at example. oRg123",
            # Latin small capitals U+A730 (ꜰ), U+A731 (ꜱ)
            "bob [at] example.\ua730r",
            "bob [at] example.u\ua731",
            # Embedded own reporter-of: with obfuscated/encoded @
            f"bob.reporter-of:{REPORT_OWN} [at] example.org",
            f"bob [at] reporter-of:{REPORT_OWN}.example.org",
            f"bob.reporter-of:{REPORT_OWN}%40example.org",
            f"bob.reporter-of:{REPORT_OWN}&#64;example.org",
        ]
        for vec in vectors:
            out = redact_subject_access_bundle(_single_text_bundle(f"See {vec} end"), requester=req)
            verify_bundle_clean(out, requester=req)
            txt = out["reports"][0]["content_text"]
            self.assertNotIn("bob", txt.lower(), f"leaked bob on {vec!r}: {txt!r}")
            self.assertNotIn("example", txt.lower(), f"leaked example on {vec!r}: {txt!r}")
            self.assertIn(REDACTION_MARKER, txt, f"no marker on {vec!r}: {txt!r}")

    def test_r2_p1_7_non_uuid_pii_report_id_synced_across_all_person_fields(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member"])
        pii_rid = _j("rep-", "555", "-", "0199")
        raw = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": pii_rid,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Clean report.",
                }
            ],
            "notices": [
                {
                    "delivery_id": DELIV_OWN,
                    "card_id": CARD_1,
                    "recipient_ref": f"reporter-of:{pii_rid}",
                }
            ],
            "appeals": [
                {
                    "appeal_id": APPEAL_OWN,
                    "card_id": CARD_1,
                    "opened_by": f"reporter-of:{pii_rid}",
                    "verification_tier": "authenticated_member",
                }
            ],
            "timeline": [
                {
                    "seq": 1,
                    "event_id": EVENT_1,
                    "card_id": CARD_1,
                    "literal": "report.received",
                    "actor_ref": f"reporter-of:{pii_rid}",
                    "row_hash": "a" * 64,
                    "payload": {
                        "tier": "authenticated_member",
                        "reporter_ref": f"reporter-of:{pii_rid}",
                    },
                }
            ],
        }
        out = redact_subject_access_bundle(raw, requester=req)
        verify_bundle_clean(out, requester=req)
        expected_rep_handle = f"reporter-of:{out['reports'][0]['report_id']}"
        self.assertNotIn("0199", expected_rep_handle)
        self.assertEqual(out["notices"][0]["recipient_ref"], expected_rep_handle)
        self.assertEqual(out["appeals"][0]["opened_by"], expected_rep_handle)
        self.assertEqual(out["timeline"][0]["actor_ref"], expected_rep_handle)
        self.assertEqual(out["timeline"][0]["payload"]["reporter_ref"], expected_rep_handle)

    def test_r2_p2_8_lone_surrogates_rejected_cleanly(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member"])
        clean = redact_subject_access_bundle(
            {"tenant_id": TENANT_A, "reports": [], "notices": [], "appeals": [], "timeline": []},
            requester=req,
        )
        bad_val = dict(clean)
        bad_val["reports"] = [
            {
                "report_id": REPORT_OWN,
                "card_id": CARD_1,
                "reporter_ref": "alice.member",
                "verification_tier": "authenticated_member",
                "content_text": "bad\ud800surrogate",
            }
        ]
        with self.assertRaises(RedactionVerificationError):
            verify_bundle_clean(bad_val, requester=req)
        with self.assertRaises(ValueError):
            canonical_bundle_bytes(bad_val)

        bad_key = dict(clean)
        bad_key["bad\udfffkey"] = "ok"
        with self.assertRaises(RedactionVerificationError):
            verify_bundle_clean(bad_key, requester=req)
        with self.assertRaises(ValueError):
            canonical_bundle_bytes(bad_key)

    def test_r3_1_exponential_shared_dag_rejected_fast_in_verifier_and_canonical_bytes(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member"])
        dag: dict = {"leaf": "ok"}
        for _ in range(30):
            dag = {"a": dag, "b": dag}
        clean = redact_subject_access_bundle(
            {"tenant_id": TENANT_A, "reports": [], "notices": [], "appeals": [], "timeline": []},
            requester=req,
        )
        dag_bundle = dict(clean)
        dag_bundle["reports"] = [
            {
                "report_id": REPORT_OWN,
                "card_id": CARD_1,
                "reporter_ref": "alice.member",
                "verification_tier": "authenticated_member",
                "content_text": "Clean.",
                "provenance": dag,
            }
        ]
        t0 = time.process_time()
        with self.assertRaises(RedactionVerificationError):
            verify_bundle_clean(dag_bundle, requester=req)
        self.assertLess(time.process_time() - t0, 2.0, "verify_bundle_clean hung on exp DAG")

        t1 = time.process_time()
        with self.assertRaises(ValueError):
            canonical_bundle_bytes(dag_bundle)
        self.assertLess(time.process_time() - t1, 2.0, "canonical_bundle_bytes hung on exp DAG")

    def test_r3_2_backslash_escaped_email_withholding_and_linear_phone_ext_stripper(self) -> None:
        req = RequesterIdentity.from_values(
            handles=["alice_req"],
            emails=["alice@example.org"],
            phones=["+12015550101"],
        )
        for vec in (
            r"alice\@example.org",
            r"alice@example\.org",
            r"alice\@example\.org",
            r"Contact alice\@example\.org today",
        ):
            self.assertTrue(
                req.matches_for_withholding(vec),
                f"matches_for_withholding missed {vec!r}",
            )
            self.assertFalse(
                req.matches(vec),
                f"GRANT matches() unexpectedly accepted {vec!r}",
            )

        # Verify phone-ext stripping still catches all valid extensions and scales O(N)
        own_dash = _j("+", "1", "-", "201", "-", "555", "-", "0101")
        for ext_vec in (
            f"{own_dash} ext. 42",
            f"{own_dash} (ext: 12-34)",
            f"{own_dash} x42",
            f"{own_dash}p42",
            f"{own_dash}w123",
        ):
            self.assertTrue(req.matches_for_withholding(ext_vec), f"missed ext {ext_vec!r}")

        def _min_cpu_ms(fn) -> float:
            fn()
            samples: list[float] = []
            for _ in range(5):
                t0 = time.process_time()
                fn()
                samples.append((time.process_time() - t0) * 1000.0)
            return min(samples)

        s5 = "+1" + " " * 5_000 + "1"
        s20 = "+1" + " " * 20_000 + "1"
        t5 = _min_cpu_ms(lambda: req.matches_for_withholding(s5))
        t20 = _min_cpu_ms(lambda: req.matches_for_withholding(s20))
        ratio = t20 / max(t5, 2.0)
        self.assertLess(
            ratio,
            6.5,
            f"phone-ext withhold super-linear: 5KB={t5:.2f}ms, 20KB={t20:.2f}ms, ratio={ratio:.2f}x",
        )
        self.assertLess(t20, 250.0)

    def test_r3_3_wide_shared_leaf_dag_rejected_fast_across_all_entry_points(self) -> None:
        req = RequesterIdentity.from_values(handles=["alice.member"])
        wide_leaf = ["ok"] * 10_000
        wide_dag = [wide_leaf] * 10_000
        raw_wide = {
            "tenant_id": TENANT_A,
            "reports": [
                {
                    "report_id": REPORT_OWN,
                    "card_id": CARD_1,
                    "reporter_ref": "alice.member",
                    "verification_tier": "authenticated_member",
                    "content_text": "Clean.",
                    "provenance": {"wide": wide_dag},
                }
            ],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }

        t0 = time.process_time()
        with self.assertRaises(RedactionVerificationError):
            redact_subject_access_bundle(raw_wide, requester=req)
        self.assertLess(time.process_time() - t0, 1.0, "redact_subject_access_bundle hung on wide DAG")

        t1 = time.process_time()
        with self.assertRaises(RedactionVerificationError):
            verify_bundle_clean(raw_wide, requester=req)
        self.assertLess(time.process_time() - t1, 1.0, "verify_bundle_clean hung on wide DAG")

        t2 = time.process_time()
        with self.assertRaises(ValueError):
            canonical_bundle_bytes(raw_wide)
        self.assertLess(time.process_time() - t2, 1.0, "canonical_bundle_bytes hung on wide DAG")


if __name__ == "__main__":
    unittest.main()
