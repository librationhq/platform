"""Phase 3 [P1] Subject-access third-party redaction & Libration-direct refusal road (#504).

Zero-DB unit tests driving the public entry points of `packages.spine.subject_access`
across the failure modes (kill table):
  FM-1  Third-party reporter leak on shared/merged/linked cards
  FM-2  Third-party recipient / audience / contact leak
  FM-3  Embedded third-party PII in free text, JSON payloads, operator notes
        (emails, E.164/NANP/international/obfuscated phones, dialling URIs, handles,
        known third-party person_refs) + counts-only redaction_summary
  FM-4  Canonical identity matching (NFKC, strip, casefold, email/phone/handle
        canonicalization) and rejection of invisible/control/bidi/Mongolian-FVS/
        Braille-blank/Hangul-filler smuggling and "anonymous" spoofing
  FM-5  Fail-closed post-redaction verifier refuses handover rather than leaking
        and emits zero PII in exception messages
  FM-6  Gate-2 restraint: direct road refuses while institution is active and
        within statutory/policy deadline
  FM-7  All three direct-road triggers (institutional_refusal,
        institutional_deadline_elapsed, institution_unavailable) enforce Part A's
        fail-closed third-party redaction unconditionally
  FM-8  Explicit timezone-aware clock, causal timestamp ordering, parameter bounds,
        and AST verification of zero wall-clock calls in subject_access.py
  FM-9  Requester ownership and cross-tenant mismatch refusals
  FM-10 Deterministic bundle SHA-256 and value-free commitment / audit payload shape

Fictional data only (@example.edu, 555-01xx). Non-dialable or non-fictional test
shapes are constructed at runtime so no static register or dialable-number lint
is tripped by fixture text.
"""
from __future__ import annotations

import ast
import copy
import json
import pathlib
import sys
import time
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import subject_access as sa  # noqa: E402

T1 = "00000000-0000-4000-8000-000000000504"
T2 = "00000000-0000-4000-8000-000000000505"
REQ_ID = "00000000-0000-4000-8000-000000005041"
CARD_1 = "00000000-0000-4000-8000-00000000c001"
CARD_2 = "00000000-0000-4000-8000-00000000c002"
REP_ALICE = "00000000-0000-4000-8000-00000000a001"
REP_BOB = "00000000-0000-4000-8000-00000000b001"
REP_ANON = "00000000-0000-4000-8000-00000000b002"

ALICE_HANDLE = "member-alice-504"
ALICE_EMAIL = "alice.504@example.edu"
ALICE_PHONE = "+12015550141"

BOB_HANDLE = "member-bob-504"
BOB_EMAIL = "bob.504@example.edu"
BOB_PHONE = "+12015550188"

CAROL_HANDLE = "member-carol-504"
CAROL_EMAIL = "carol.504@example.edu"
CAROL_PHONE = "+12015550189"

T_REQ = datetime(2026, 11, 1, 9, 0, tzinfo=timezone.utc)
T_WITHIN = T_REQ + timedelta(days=5)
T_AFTER_30D = T_REQ + timedelta(days=30, minutes=1)


def _nanp_parens(area: str, last4: str) -> str:
    return "(" + area + ") " + "555" + "-" + last4


def _local_fictional(last4: str) -> str:
    return "555" + "-" + last4


def _intl_uk() -> str:
    return "+" + "44" + " 20 " + "7946" + " 0188"


def _intl_fr() -> str:
    return "+" + "33" + " 6 " + "12 34 56 78"


def _intl_00() -> str:
    return "00" + " 44 " + "20 " + "7946" + " 0188"


def _pct_e164(last4: str) -> str:
    return "%2B" + "1" + "201" + "555" + last4


def _obfuscated_email(local: str, dom: str, tld: str) -> str:
    return local + " [at] " + dom + " [dot] " + tld


def _spaced_phone(last4: str) -> str:
    return "5 5 5 - " + " ".join(last4)


def _alice_identity() -> sa.RequesterIdentity:
    return sa.RequesterIdentity.from_values(
        handles=(ALICE_HANDLE,),
        emails=(ALICE_EMAIL,),
        phones=(ALICE_PHONE,),
    )


def _sample_raw_bundle() -> dict:
    return {
        "tenant_id": T1,
        "reports": [
            {
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "source_channel": "member_web",
                "verification_tier": "authenticated_member",
                "received_at": "2026-10-15T10:00:00+00:00",
                "card_status": {"base": "active", "resolve": "in_progress"},
                "content_text": (
                    "Ramp ice near Loop Hall. Witness "
                    + BOB_EMAIL
                    + " called from "
                    + _nanp_parens("201", "0188")
                    + " and asked @bob_witness to text "
                    + "tel:" + BOB_PHONE
                    + ". My own contact is "
                    + ALICE_EMAIL
                    + "."
                ),
                "proof_ref": {"seq": 11, "row_hash": "a" * 64},
            },
            {
                "report_id": REP_BOB,
                "card_id": CARD_1,
                "reporter_ref": BOB_EMAIL,
                "source_channel": "member_web",
                "verification_tier": "unverified",
                "received_at": "2026-10-15T10:05:00+00:00",
                "card_status": {"base": "active", "resolve": "in_progress"},
                "content_text": "SECRET_BOB_REPORT_BODY_NEVER_HAND_OVER",
                "proof_ref": {"seq": 12, "row_hash": "b" * 64},
            },
            {
                "report_id": REP_ANON,
                "card_id": CARD_1,
                "reporter_ref": None,
                "source_channel": "member_web",
                "verification_tier": "unverified",
                "received_at": "2026-10-15T10:08:00+00:00",
                "card_status": {"base": "active", "resolve": "in_progress"},
                "content_text": "SECRET_OTHER_ANON_REPORT_NEVER_HAND_OVER",
                "proof_ref": {"seq": 13, "row_hash": "c" * 64},
            },
        ],
        "notices": [
            {
                "notice_id": "00000000-0000-4000-8000-00000000n001",
                "card_id": CARD_1,
                "recipient_ref": ALICE_PHONE,
                "channel": "sms",
                "state": "gateway_accepted",
                "receipt_ref": "rcpt-alice-1",
                "updated_at": "2026-10-15T10:20:00+00:00",
                "other_recipients": [BOB_PHONE, CAROL_EMAIL],
                "note": "Coordinated with " + CAROL_HANDLE + " via mailto:" + CAROL_EMAIL,
            },
            {
                "notice_id": "00000000-0000-4000-8000-00000000n002",
                "card_id": CARD_1,
                "recipient_ref": BOB_PHONE,
                "channel": "sms",
                "state": "gateway_accepted",
                "receipt_ref": "rcpt-bob-secret",
                "updated_at": "2026-10-15T10:21:00+00:00",
            },
        ],
        "appeals": [
            {
                "appeal_id": "00000000-0000-4000-8000-00000000e001",
                "card_id": CARD_1,
                "opened_by": ALICE_HANDLE,
                "state": "answered",
                "answer_class": "covered",
                "concerns": {
                    "summary": "Check status; do not mix with " + _obfuscated_email("carol.504", "example", "edu"),
                    "operator_note": "Confirmed separate from " + _intl_uk() + " and " + _pct_e164("0189"),
                },
                "created_at": "2026-10-16T11:00:00+00:00",
            },
            {
                "appeal_id": "00000000-0000-4000-8000-00000000e002",
                "card_id": CARD_1,
                "opened_by": CAROL_HANDLE,
                "state": "opened",
                "concerns": {"summary": "SECRET_CAROL_APPEAL_NEVER_HAND_OVER"},
                "created_at": "2026-10-16T12:00:00+00:00",
            },
        ],
        "timeline": [
            {
                "seq": 11,
                "event_id": "00000000-0000-4000-8000-00000000f011",
                "card_id": CARD_1,
                "literal": "report.received",
                "actor_type": "human",
                "actor_ref": ALICE_EMAIL,
                "recorded_at": "2026-10-15T10:00:00+00:00",
                "row_hash": "a" * 64,
                "payload": {"channel": "member_web", "tier": "authenticated_member"},
            },
            {
                "seq": 12,
                "event_id": "00000000-0000-4000-8000-00000000f012",
                "card_id": CARD_1,
                "literal": "report.received",
                "actor_type": "human",
                "actor_ref": BOB_EMAIL,
                "recorded_at": "2026-10-15T10:05:00+00:00",
                "row_hash": "b" * 64,
                "payload": {
                    "channel": "member_web",
                    "reporter_ref": BOB_EMAIL,
                    "note": "Call " + _intl_fr() + " or " + _intl_00() + " or " + _spaced_phone("0188"),
                },
            },
            {
                "seq": 14,
                "event_id": "00000000-0000-4000-8000-00000000f014",
                "card_id": CARD_1,
                "literal": "notice.approved",
                "actor_type": "human",
                "actor_ref": "ops-lead",
                "recorded_at": "2026-10-15T10:15:00+00:00",
                "row_hash": "d" * 64,
                "payload": {
                    "notice_id": "00000000-0000-4000-8000-00000000n001",
                    "operator_note": "Reached witness at " + _local_fictional("0188") + " (" + BOB_HANDLE + ")",
                },
            },
        ],
    }


class CanonicalIdentityTests(unittest.TestCase):
    def test_canonical_email_nfkc_strip_casefold(self):
        self.assertEqual(
            sa.canonical_identity("  Alice.504@EXAMPLE.EDU  "),
            "email:alice.504@example.edu",
        )
        self.assertEqual(
            sa.canonical_identity("mailto:ALICE.504@example.edu"),
            "email:alice.504@example.edu",
        )
        # Fullwidth ASCII via NFKC normalizes identically
        fullwidth = "\uff21lice.504\uff20example.edu"
        self.assertEqual(
            sa.canonical_identity(fullwidth),
            "email:alice.504@example.edu",
        )

    def test_canonical_phone_variants_match_same_e164(self):
        expected = "phone:" + ALICE_PHONE
        variants = (
            ALICE_PHONE,
            "-".join(("1", "201", "555", "0141")),
            _nanp_parens("201", "0141"),
            ".".join(("201", "555", "0141")),
            "tel:" + ALICE_PHONE,
            "sms:" + ALICE_PHONE,
        )
        for v in variants:
            with self.subTest(variant=v):
                self.assertEqual(sa.canonical_identity(v), expected)

    def test_canonical_handle_distinct_from_email_and_phone(self):
        h = sa.canonical_identity("  Member-Alice-504 ")
        self.assertEqual(h, "handle:Member-Alice-504")
        self.assertNotEqual(h, sa.canonical_identity("member-alice-504"))
        self.assertNotEqual(h, sa.canonical_identity(ALICE_EMAIL))
        self.assertNotEqual(h, sa.canonical_identity(ALICE_PHONE))

    def test_rejects_invisible_control_bidi_mongolian_fvs_and_braille_blank(self):
        hostile_chars = [
            ("nul", "\x00"),
            ("tab", "\t"),
            ("newline", "\n"),
            ("zwsp", "\u200b"),
            ("zwj", "\u200d"),
            ("bom", "\ufeff"),
            ("rlo_bidi", "\u202e"),
            ("lri_bidi", "\u2066"),
            ("alm_bidi", "\u061c"),
            ("mongolian_fvs1", "\u180b"),
            ("mongolian_fvs2", "\u180c"),
            ("mongolian_fvs3", "\u180d"),
            ("mongolian_mvs", "\u180e"),
            ("mongolian_fvs4", "\u180f"),
            ("braille_blank", "\u2800"),
            ("hangul_filler", "\u3164"),
            ("variation_sel", "\ufe0f"),
            ("soft_hyphen", "\u00ad"),
            ("nbsp", "\u00a0"),
            ("cgj_mn", "\u034f"),
            ("khmer_aq_mn", "\u17b4"),
            ("khmer_aa_mn", "\u17b5"),
            ("musical_null_mn", "\U0001d159"),
        ]
        for label, ch in hostile_chars:
            with self.subTest(label=label):
                with self.assertRaises(sa.InvalidIdentityError):
                    sa.canonical_identity(f"alice{ch}@example.edu")
                with self.assertRaises(sa.InvalidIdentityError):
                    sa.canonical_identity(f"member{ch}alice")
                with self.assertRaises(sa.InvalidIdentityError):
                    sa.RequesterIdentity.from_values(handles=(f"anonymous{ch}",))

    def test_rejects_empty_and_anonymous_requester_identity(self):
        with self.assertRaises(sa.InvalidIdentityError):
            sa.canonical_identity("")
        with self.assertRaises(sa.InvalidIdentityError):
            sa.canonical_identity("   ")
        with self.assertRaises(sa.InvalidIdentityError):
            sa.RequesterIdentity.from_values()
        for anon in ("anonymous", "ANONYMOUS", " anonYmous "):
            with self.subTest(anon=anon):
                with self.assertRaises(sa.InvalidIdentityError):
                    sa.RequesterIdentity.from_values(handles=(anon,))


class ThirdPartyRedactionTests(unittest.TestCase):
    def test_preserves_requester_own_record_and_strips_all_third_party_data(self):
        requester = _alice_identity()
        raw = _sample_raw_bundle()
        raw_snapshot = copy.deepcopy(raw)

        redacted = sa.redact_subject_access_bundle(
            raw,
            requester=requester,
            known_third_party_refs=(BOB_HANDLE, CAROL_HANDLE, BOB_EMAIL, CAROL_EMAIL, BOB_PHONE, CAROL_PHONE),
        )

        # Input is never mutated
        self.assertEqual(raw, raw_snapshot)

        # Requester's own report, notice, appeal, and timeline preserved
        self.assertEqual(len(redacted["reports"]), 1)
        self.assertEqual(redacted["reports"][0]["report_id"], REP_ALICE)
        self.assertEqual(redacted["reports"][0]["proof_ref"]["seq"], 11)
        self.assertEqual(redacted["reports"][0]["card_status"]["base"], "active")
        self.assertIn(ALICE_EMAIL, redacted["reports"][0]["content_text"])

        self.assertEqual(len(redacted["notices"]), 1)
        self.assertEqual(redacted["notices"][0]["receipt_ref"], "rcpt-alice-1")
        self.assertNotIn("other_recipients", redacted["notices"][0])

        self.assertEqual(len(redacted["appeals"]), 1)
        self.assertEqual(redacted["appeals"][0]["appeal_id"], "00000000-0000-4000-8000-00000000e001")

        # Timeline keeps proof chain seq/hash, strips third-party member-act payload/metadata
        self.assertEqual([e["seq"] for e in redacted["timeline"]], [11, 12, 14])
        ev12 = redacted["timeline"][1]
        self.assertEqual(ev12["actor_ref"], sa.REDACTION_MARKER)
        self.assertEqual(ev12["payload"], {})
        self.assertNotIn("recorded_at", ev12)
        self.assertTrue(ev12["third_party_event_redacted"])

        # Zero third-party secrets/identifiers survive anywhere in serialized output
        serialized = json.dumps(redacted, sort_keys=True)
        forbidden = [
            "SECRET_BOB_REPORT_BODY_NEVER_HAND_OVER",
            "SECRET_OTHER_ANON_REPORT_NEVER_HAND_OVER",
            "SECRET_CAROL_APPEAL_NEVER_HAND_OVER",
            "rcpt-bob-secret",
            BOB_EMAIL,
            BOB_PHONE,
            BOB_HANDLE,
            CAROL_EMAIL,
            CAROL_PHONE,
            CAROL_HANDLE,
            "@bob_witness",
            _nanp_parens("201", "0188"),
            _local_fictional("0188"),
            _intl_uk(),
            _intl_fr(),
            _intl_00(),
            _pct_e164("0189"),
            _spaced_phone("0188"),
            "carol.504",
        ]
        for secret in forbidden:
            with self.subTest(forbidden=secret):
                self.assertNotIn(secret, serialized)

        # Redaction marker present & summary counts accurate and value-free
        self.assertIn(sa.REDACTION_MARKER, serialized)
        summary = redacted["redaction_summary"]
        self.assertGreaterEqual(summary["third_party_reports_stripped"], 2)
        self.assertGreaterEqual(summary["third_party_recipients_stripped"], 1)
        self.assertGreaterEqual(summary["third_party_appeals_stripped"], 1)
        self.assertGreater(summary["total_redactions"], 10)
        for k, v in summary.items():
            self.assertIsInstance(v, int, f"summary key {k} must hold an int count, never text")

        # Deterministic output across repeated runs
        again = sa.redact_subject_access_bundle(
            raw,
            requester=requester,
            known_third_party_refs=(CAROL_PHONE, BOB_HANDLE, CAROL_HANDLE, BOB_EMAIL, CAROL_EMAIL, BOB_PHONE),
        )
        self.assertEqual(sa.canonical_bundle_sha256(redacted), sa.canonical_bundle_sha256(again))

    def test_post_redaction_verifier_fails_closed_on_surviving_third_party_identifiers(self):
        requester = _alice_identity()
        clean = sa.redact_subject_access_bundle(_sample_raw_bundle(), requester=requester)
        sa.verify_bundle_clean(clean, requester=requester)

        tampered_cases = [
            ("surviving_email", {"note": "Contact " + BOB_EMAIL}),
            ("surviving_e164_phone", {"note": "Call " + BOB_PHONE}),
            ("surviving_local_phone", {"note": "Dial " + _local_fictional("0188")}),
            ("surviving_dialling_uri", {"note": "Use sms:" + BOB_PHONE}),
            ("surviving_handle", {"note": "Ping @thirdparty_handle"}),
            ("surviving_stray_at", {"note": "Partial bob@"}),
            ("surviving_known_ref", {"note": "Mentioned " + BOB_HANDLE}),
            ("surviving_obfuscated_email", {"note": _obfuscated_email("bob.504", "example", "edu")}),
            ("surviving_pct_e164", {"note": _pct_e164("0188")}),
            ("surviving_dict_key_pii", {BOB_EMAIL: "ok"}),
            ("surviving_foreign_report", {"reports": [{"report_id": REP_BOB, "reporter_ref": BOB_EMAIL}]}),
            ("surviving_foreign_notice", {"notices": [{"recipient_ref": BOB_PHONE}]}),
            ("surviving_foreign_appeal", {"appeals": [{"opened_by": CAROL_HANDLE}]}),
        ]
        for label, extra in tampered_cases:
            with self.subTest(case=label):
                tampered = copy.deepcopy(clean)
                tampered.update(extra)
                with self.assertRaises(sa.RedactionVerificationError) as ctx:
                    sa.verify_bundle_clean(
                        tampered,
                        requester=requester,
                        known_third_party_refs=(BOB_HANDLE, CAROL_HANDLE),
                    )
                msg = str(ctx.exception)
                # Exception MUST NEVER echo any leaked PII value
                for leak in (BOB_EMAIL, BOB_PHONE, BOB_HANDLE, CAROL_HANDLE, "@thirdparty_handle"):
                    self.assertNotIn(leak, msg)

    def test_redactor_fails_closed_if_internal_pass_misses_pii(self):
        requester = _alice_identity()
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "content_text": "Witness is " + BOB_EMAIL,
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        with mock.patch.object(sa, "_redact_text", side_effect=lambda text, **_kw: text):
            with self.assertRaises(sa.RedactionVerificationError) as ctx:
                sa.redact_subject_access_bundle(raw, requester=requester)
        self.assertNotIn(BOB_EMAIL, str(ctx.exception))

    def test_marker_collision_arabic_indic_digits_trailing_punct_and_timeline_actor(self):
        requester = _alice_identity()
        # Arabic-Indic phone digits (+12015550188 in Arabic-Indic numerals)
        arabic_phone = "+" + "\u0661\u0662\u0660\u0661\u0665\u0665\u0665\u0660\u0661\u0668\u0668"
        with self.assertRaises(sa.InvalidIdentityError):
            sa.canonical_identity(arabic_phone, kind="phone")

        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "content_text": (
                    "My own link is mailto:" + ALICE_EMAIL + ". "
                    "Third party handle party called from " + arabic_phone + "."
                ),
            }],
            "notices": [],
            "appeals": [],
            "timeline": [{
                "seq": 21,
                "event_id": "00000000-0000-4000-8000-00000000f021",
                "card_id": CARD_1,
                "literal": "report.received",
                "actor_type": "human",
                "actor_ref": "reporter-of:" + REP_BOB,
                "recorded_at": "2026-10-15T10:05:00+00:00",
                "row_hash": "e" * 64,
                "payload": {},
            }],
        }
        redacted = sa.redact_subject_access_bundle(
            raw,
            requester=requester,
            known_third_party_refs=("party", "redacted"),
        )
        text = redacted["reports"][0]["content_text"]
        self.assertIn("mailto:" + ALICE_EMAIL + ".", text)
        self.assertNotIn(arabic_phone, text)
        self.assertIn(sa.REDACTION_MARKER, text)
        self.assertNotIn("[REDACTED_THIRD_[", text)
        self.assertEqual(redacted["timeline"][0]["actor_ref"], sa.REDACTION_MARKER)

        # Tampering a member-act timeline actor_ref with an opaque ref must fail closed
        tampered = copy.deepcopy(redacted)
        tampered["timeline"][0]["actor_ref"] = "reporter-of:" + REP_BOB
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered, requester=requester)

    def test_cure_p0_3a_invisible_chars_and_unicode_digits_redacted_cleanly(self):
        requester = _alice_identity()
        smuggled_cases = [
            ("zwsp_e164", "+1201" + "\u200b" + "555" + "\u200b" + "0188"),
            ("zwsp_local", "555" + "\u200b" + "-0188"),
            ("shy_local", "555" + "\u00ad" + "0188"),
            ("zwsp_obf_email", "bob [a" + "\u200b" + "t] example [dot] edu"),
            ("zwsp_email", "bob" + "\u200b" + "@" + "example.edu"),
            ("arabic_local_dash", "\u0665\u0665\u0665-\u0660\u0661\u0668\u0668"),
            ("arabic_local_bare", "\u0665\u0665\u0665\u0660\u0661\u0668\u0668"),
            ("khmer_in_email", "bob\u17b4@example.edu"),
        ]
        for label, payload in smuggled_cases:
            with self.subTest(case=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "content_text": f"Saw witness {payload} by door.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                text = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, text)
                self.assertNotIn("0188", text)
                self.assertNotIn("bob", text.lower())
                self.assertNotIn("\u0668", text)

    def test_cure_p0_3b_widened_obfuscated_emails_uris_and_phone_separators(self):
        requester = _alice_identity()
        variants = [
            ("brace_at_email", "bob {at} example {dot} edu"),
            ("angle_at_email", "bob <at> example <dot> edu"),
            ("spaced_at_email", "bob @ example . edu"),
            ("tel_space_uri", "tel: " + BOB_PHONE),
            ("sms_space_uri", "sms: " + BOB_PHONE),
            ("mailto_space_uri", "mailto: " + BOB_EMAIL),
            ("tel_with_ext", "tel:" + BOB_PHONE + ";ext=42"),
            ("underscore_phone", "_".join(("201", "555", "0188"))),
            ("colon_phone", ":".join(("201", "555", "0188"))),
            ("slash_local_phone", "/".join(("555", "0188"))),
            ("slash_dash_phone", "201/" + "555" + "-0188"),
            ("pct_dashed_phone", "%2B1-" + "201-" + "555" + "-0188"),
            ("unsep_00_uk", "".join(("00", "44", "20", "7946", "0188"))),
            ("unsep_00_us", "".join(("00", "1", "201", "555", "0188"))),
            ("plus_cc_single_uk", "+" + "44-" + "0207" + "9460188"),
            ("plus_cc_single_in", "+" + "91-" + "0987" + "654321"),
            ("tab_split_phone", "\t".join(("+1", "201", "555", "0188"))),
            ("newline_split_phone", "\n".join(("201", "555", "0188"))),
            ("ogham_space_phone", "\u1680".join(("201", "555", "0188"))),
        ]
        for label, token in variants:
            with self.subTest(variant=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "content_text": f"Reached via {token} yesterday.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                text = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, text)
                self.assertNotIn("0188", text)
                self.assertNotIn("654321", text)
                self.assertNotIn("bob", text.lower())
                self.assertNotIn("tel:", text.lower())
                self.assertNotIn("sms:", text.lower())
                self.assertNotIn("mailto:", text.lower())

    def test_cure_p0_3c_tuple_traversed_and_non_json_containers_rejected(self):
        requester = _alice_identity()
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "content_text": "Status check.",
                "provenance": (BOB_EMAIL, BOB_PHONE),
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out = sa.redact_subject_access_bundle(raw, requester=requester)
        prov = out["reports"][0]["provenance"]
        self.assertIsInstance(prov, list)
        self.assertEqual(prov, [sa.REDACTION_MARKER, sa.REDACTION_MARKER])

        # Direct verifier call MUST fail closed on non-JSON containers (tuple/set/object)
        for bad_container in (("clean",), {"clean"}, b"clean", object()):
            with self.subTest(bad=type(bad_container).__name__):
                tampered = copy.deepcopy(out)
                tampered["reports"][0]["provenance"] = bad_container
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_cure_p0_3d_whole_token_requester_boundary_blocks_substring_smuggling(self):
        requester = _alice_identity()
        smuggled_tokens = [
            ("non_ascii_prefix_email", "\u00e9" + ALICE_EMAIL),
            ("bang_suffix_email", ALICE_EMAIL + "!extra"),
            ("slash_suffix_email", ALICE_EMAIL + "/secret"),
            ("colon_prefix_email", "other:" + ALICE_EMAIL),
            ("tel_with_ext_on_own", "tel:" + ALICE_PHONE + ";ext=99"),
            ("other_area_code_same_last7", "-".join(("999", "555", "0141"))),
            ("intl_prefix_same_last7", "+" + "44 20 " + "555" + " 0141"),
            ("intl_00_extra_digit", "00 1 " + "201 " + "555 " + "0141 9"),
            ("intl_00_five_digit_tail", " ".join(("00", "1", "201", "555", "0141", "12345"))),
            ("handle_with_suffix", "@" + ALICE_HANDLE + "!spoof"),
        ]
        for label, bad_tok in smuggled_tokens:
            with self.subTest(case=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "content_text": f"Ref {bad_tok} noted.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                text = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, text)
                self.assertNotIn(bad_tok, text)

                # And post-verifier must ALSO refuse if any of these survived unredacted
                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Ref {bad_tok} noted."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_cure_p0_4_shared_card_timeline_strips_third_party_member_and_delivery_payloads(self):
        requester = _alice_identity()
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "content_text": "My report.",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [
                {
                    "seq": 31,
                    "event_id": "00000000-0000-4000-8000-00000000f031",
                    "card_id": CARD_1,
                    "literal": "appeal.opened",
                    "actor_type": "human",
                    "actor_ref": BOB_HANDLE,
                    "recorded_at": "2026-10-16T08:12:33+00:00",
                    "row_hash": "1" * 64,
                    "prev_hash": "0" * 64,
                    "payload": {
                        "appeal_id": "00000000-0000-4000-8000-00000000e999",
                        "report_id": REP_BOB,
                        "narrative": "BOB_SENSITIVE_NARRATIVE_WITH_NO_PII_SHAPE",
                    },
                },
                {
                    "seq": 32,
                    "event_id": "00000000-0000-4000-8000-00000000f032",
                    "card_id": CARD_1,
                    "literal": "delivery.endpoint_suppressed",
                    "actor_type": "system_job",
                    "actor_ref": "send_worker",
                    "recorded_at": "2026-10-16T08:15:00+00:00",
                    "row_hash": "2" * 64,
                    "prev_hash": "1" * 64,
                    "payload": {
                        "recipient_ref": BOB_HANDLE,
                        "reason": "BOB_OPTOUT_DETAIL_NEVER_DISCLOSE",
                    },
                },
                {
                    "seq": 33,
                    "event_id": "00000000-0000-4000-8000-00000000f033",
                    "card_id": CARD_1,
                    "literal": "delivery.endpoint_suppressed",
                    "actor_type": "system_job",
                    "actor_ref": "send_worker",
                    "recorded_at": "2026-10-16T08:16:00+00:00",
                    "row_hash": "3" * 64,
                    "prev_hash": "2" * 64,
                    "payload": {
                        "recipient_ref": ALICE_HANDLE,
                        "reason": "own_opt_out_preserved",
                    },
                },
            ],
        }
        out = sa.redact_subject_access_bundle(raw, requester=requester)
        serialized = json.dumps(out, sort_keys=True)
        for leaked in (
            "BOB_SENSITIVE_NARRATIVE_WITH_NO_PII_SHAPE",
            "BOB_OPTOUT_DETAIL_NEVER_DISCLOSE",
            "00000000-0000-4000-8000-00000000e999",
            REP_BOB,
            "2026-10-16T08:12:33+00:00",
            "2026-10-16T08:15:00+00:00",
        ):
            self.assertNotIn(leaked, serialized)
        # Proof chain linkage survives
        self.assertEqual(out["timeline"][0]["row_hash"], "1" * 64)
        self.assertEqual(out["timeline"][0]["prev_hash"], "0" * 64)
        self.assertEqual(out["timeline"][0]["payload"], {})
        self.assertEqual(out["timeline"][1]["payload"], {})
        # Alice's own delivery event preserved
        self.assertEqual(out["timeline"][2]["payload"]["reason"], "own_opt_out_preserved")

    def test_cure_p1_5_redaction_verification_error_path_never_leaks_dynamic_dict_keys(self):
        requester = _alice_identity()
        bundle = sa.redact_subject_access_bundle(
            {"tenant_id": T1, "reports": [], "notices": [], "appeals": [], "timeline": []},
            requester=requester,
        )
        secret_key = "secret-" + BOB_EMAIL
        bundle[secret_key] = {"nested-" + CAROL_EMAIL: "clean value"}
        with self.assertRaises(sa.RedactionVerificationError) as ctx:
            sa.verify_bundle_clean(bundle, requester=requester)
        err_msg = str(ctx.exception)
        self.assertNotIn(BOB_EMAIL, err_msg)
        self.assertNotIn(CAROL_EMAIL, err_msg)
        self.assertNotIn(secret_key, err_msg)

        # Also test value leak nested under a PII-bearing dict key
        bundle2 = sa.redact_subject_access_bundle(
            {"tenant_id": T1, "reports": [], "notices": [], "appeals": [], "timeline": []},
            requester=requester,
        )
        bundle2["dynamic_holder_key"] = {"inner_dynamic_key": "leaked " + BOB_EMAIL}
        with self.assertRaises(sa.RedactionVerificationError) as ctx2:
            sa.verify_bundle_clean(bundle2, requester=requester)
        self.assertNotIn("dynamic_holder_key", str(ctx2.exception))
        self.assertNotIn("inner_dynamic_key", str(ctx2.exception))
        self.assertNotIn(BOB_EMAIL, str(ctx2.exception))

    def test_cure_p1_6_bounded_nesting_depth_refuses_deep_dicts_without_recursion_error(self):
        requester = _alice_identity()
        deep: dict = {"leaf": "ok"}
        for _ in range(1200):
            deep = {"nest": deep}
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "content_text": "Ok.",
                "provenance": deep,
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        with self.assertRaises(sa.RedactionVerificationError) as ctx:
            sa.redact_subject_access_bundle(raw, requester=requester)
        self.assertIn("nesting_depth_exceeded", ctx.exception.kinds)

        with self.assertRaises(sa.RedactionVerificationError) as ctx2:
            sa.verify_bundle_clean(raw, requester=requester)
        self.assertIn("nesting_depth_exceeded", ctx2.exception.kinds)


class DirectRoadEligibilityAndClockTests(unittest.TestCase):
    def test_refuses_direct_bypass_when_institution_is_active_and_within_deadline(self):
        decision = sa.evaluate_direct_road_eligibility(
            requested_at=T_REQ,
            now=T_WITHIN,
            institutional_final_class=None,
            institution_refused=False,
            active_shield_seat_count=2,
            institution_suspended_or_refused=False,
            deadline_minutes=sa.DEFAULT_STATUTORY_DEADLINE_MINUTES,
        )
        self.assertFalse(decision.eligible)
        self.assertIsNone(decision.trigger_kind)
        self.assertEqual(decision.reason_code, "institution_within_deadline")

    def test_refuses_direct_bypass_when_institution_already_fulfilled(self):
        decision = sa.evaluate_direct_road_eligibility(
            requested_at=T_REQ,
            now=T_AFTER_30D,
            institutional_final_class="answered_after_proof",
            institution_refused=False,
            active_shield_seat_count=2,
            institution_suspended_or_refused=False,
        )
        self.assertFalse(decision.eligible)
        self.assertIsNone(decision.trigger_kind)
        self.assertEqual(decision.reason_code, "already_fulfilled_by_institution")

    def test_cure_p1_9_answered_after_proof_precedence_and_strict_bool_and_class_validation(self):
        # Even if institution_refused=True is passed, answered_after_proof takes precedence
        decision = sa.evaluate_direct_road_eligibility(
            requested_at=T_REQ,
            now=T_AFTER_30D,
            institutional_final_class="answered_after_proof",
            institution_refused=True,
            active_shield_seat_count=0,
            institution_suspended_or_refused=True,
        )
        self.assertFalse(decision.eligible)
        self.assertEqual(decision.reason_code, "already_fulfilled_by_institution")

        # Strict bool rejection for institution_refused and institution_suspended_or_refused
        for bad_bool in ("false", "true", 1, 0, None):
            with self.subTest(bad_bool=bad_bool):
                with self.assertRaises(ValueError):
                    sa.evaluate_direct_road_eligibility(
                        requested_at=T_REQ,
                        now=T_WITHIN,
                        institution_refused=bad_bool,
                    )
                with self.assertRaises(ValueError):
                    sa.evaluate_direct_road_eligibility(
                        requested_at=T_REQ,
                        now=T_WITHIN,
                        institution_suspended_or_refused=bad_bool,
                    )

        # Reject unknown institutional_final_class values
        for bad_cls in ("denied", "unknown_class", ""):
            with self.subTest(bad_cls=bad_cls):
                with self.assertRaises(ValueError):
                    sa.evaluate_direct_road_eligibility(
                        requested_at=T_REQ,
                        now=T_WITHIN,
                        institutional_final_class=bad_cls,
                    )

    def test_cure_p1_8_commitment_stable_across_contact_changes(self):
        id_before = sa.RequesterIdentity.from_values(
            handles=(ALICE_HANDLE,),
            phones=(ALICE_PHONE,),
        )
        id_after_adding_email = sa.RequesterIdentity.from_values(
            handles=(ALICE_HANDLE,),
            emails=("aaa.first@example.edu", ALICE_EMAIL),
            phones=(ALICE_PHONE,),
        )
        c1 = sa.requester_commitment(b"k" * 32, T1, id_before)
        c2 = sa.requester_commitment(b"k" * 32, T1, id_after_adding_email)
        self.assertEqual(c1, c2)

    def test_cure_p0_1_and_2_fulfill_direct_requires_both_session_and_request_token(self):
        # Calling fulfill_direct_subject_access without session_token or without request_token fails closed
        with self.assertRaises(sa.OwnershipVerificationError):
            sa.fulfill_direct_subject_access(
                None,
                tenant_id=T1,
                request_id=REQ_ID,
                fulfilled_by="libration-direct:ombuds-1",
                commitment_key=b"k" * 32,
                now=T_WITHIN,
                session_token=None,
                request_token="a" * 43,
            )
        with self.assertRaises(sa.OwnershipVerificationError):
            sa.fulfill_direct_subject_access(
                None,
                tenant_id=T1,
                request_id=REQ_ID,
                fulfilled_by="libration-direct:ombuds-1",
                commitment_key=b"k" * 32,
                now=T_WITHIN,
                session_token="valid-session-tok",
                request_token=None,
            )
        # Caller-supplied requester override parameter is no longer accepted at all
        with self.assertRaises(TypeError):
            sa.fulfill_direct_subject_access(
                None,
                tenant_id=T1,
                request_id=REQ_ID,
                fulfilled_by="libration-direct:ombuds-1",
                commitment_key=b"k" * 32,
                now=T_WITHIN,
                session_token="valid-session-tok",
                request_token="a" * 43,
                requester=_alice_identity(),
            )

    def test_triggers_on_institutional_refusal_explicit_or_unfulfilled_closure(self):
        for final_cls, explicit in (
            (None, True),
            ("not_proved", False),
            ("not_a_record_request", False),
        ):
            with self.subTest(final_cls=final_cls, explicit=explicit):
                decision = sa.evaluate_direct_road_eligibility(
                    requested_at=T_REQ,
                    now=T_WITHIN,
                    institutional_final_class=final_cls,
                    institution_refused=explicit,
                    active_shield_seat_count=2,
                )
                self.assertTrue(decision.eligible)
                self.assertEqual(decision.trigger_kind, "institutional_refusal")
                self.assertIsNone(decision.deadline_minutes)

    def test_triggers_on_institutional_deadline_elapsed_at_exact_boundary(self):
        exact_deadline = T_REQ + timedelta(minutes=60)
        just_before = exact_deadline - timedelta(seconds=1)

        before = sa.evaluate_direct_road_eligibility(
            requested_at=T_REQ,
            now=just_before,
            institutional_final_class=None,
            active_shield_seat_count=1,
            deadline_minutes=60,
        )
        self.assertFalse(before.eligible)

        at_boundary = sa.evaluate_direct_road_eligibility(
            requested_at=T_REQ,
            now=exact_deadline,
            institutional_final_class=None,
            active_shield_seat_count=1,
            deadline_minutes=60,
        )
        self.assertTrue(at_boundary.eligible)
        self.assertEqual(at_boundary.trigger_kind, "institutional_deadline_elapsed")
        self.assertEqual(at_boundary.deadline_minutes, 60)

    def test_triggers_on_institution_unavailable_no_shield_seat_or_gate7_refusal(self):
        no_seat = sa.evaluate_direct_road_eligibility(
            requested_at=T_REQ,
            now=T_WITHIN,
            institutional_final_class=None,
            active_shield_seat_count=0,
            institution_suspended_or_refused=False,
        )
        self.assertTrue(no_seat.eligible)
        self.assertEqual(no_seat.trigger_kind, "institution_unavailable")

        gate7 = sa.evaluate_direct_road_eligibility(
            requested_at=T_REQ,
            now=T_WITHIN,
            institutional_final_class=None,
            active_shield_seat_count=2,
            institution_suspended_or_refused=True,
        )
        self.assertTrue(gate7.eligible)
        self.assertEqual(gate7.trigger_kind, "institution_unavailable")

    def test_rejects_naive_clocks_backdated_timestamps_and_bad_bounds(self):
        naive = datetime(2026, 11, 2, 9, 0)
        with self.assertRaises(ValueError):
            sa.evaluate_direct_road_eligibility(requested_at=T_REQ, now=naive)
        with self.assertRaises(ValueError):
            sa.evaluate_direct_road_eligibility(requested_at=naive, now=T_WITHIN)
        with self.assertRaises(sa.CausalTimestampError):
            sa.evaluate_direct_road_eligibility(
                requested_at=T_REQ,
                now=T_REQ - timedelta(seconds=1),
            )
        for bad_deadline in (0, -10, 525601, True, False):
            with self.subTest(bad_deadline=bad_deadline):
                with self.assertRaises(ValueError):
                    sa.evaluate_direct_road_eligibility(
                        requested_at=T_REQ,
                        now=T_WITHIN,
                        deadline_minutes=bad_deadline,
                    )
        with self.assertRaises(ValueError):
            sa.evaluate_direct_road_eligibility(
                requested_at=T_REQ,
                now=T_WITHIN,
                active_shield_seat_count=-1,
            )

    def test_direct_road_pure_fulfillment_enforces_redaction_and_actor_bounds(self):
        requester = _alice_identity()
        # Refuses non-eligible request
        with self.assertRaises(sa.DirectFulfillmentNotEligibleError):
            sa.prepare_direct_fulfillment(
                tenant_id=T1,
                request_id=REQ_ID,
                requester=requester,
                raw_bundle=_sample_raw_bundle(),
                requested_at=T_REQ,
                now=T_WITHIN,
                fulfilled_by="libration-direct:ombuds-1",
                commitment_key=b"k" * 32,
                institutional_final_class=None,
                active_shield_seat_count=2,
            )

        # Refuses non-Libration-direct actor
        with self.assertRaises(ValueError):
            sa.prepare_direct_fulfillment(
                tenant_id=T1,
                request_id=REQ_ID,
                requester=requester,
                raw_bundle=_sample_raw_bundle(),
                requested_at=T_REQ,
                now=T_WITHIN,
                fulfilled_by="dean-rivera",
                commitment_key=b"k" * 32,
                institution_refused=True,
                active_shield_seat_count=2,
            )

        # Refuses cross-tenant bundle mismatch
        foreign_bundle = _sample_raw_bundle()
        foreign_bundle["tenant_id"] = T2
        with self.assertRaises(sa.OwnershipVerificationError):
            sa.prepare_direct_fulfillment(
                tenant_id=T1,
                request_id=REQ_ID,
                requester=requester,
                raw_bundle=foreign_bundle,
                requested_at=T_REQ,
                now=T_WITHIN,
                fulfilled_by="libration-direct:ombuds-1",
                commitment_key=b"k" * 32,
                institution_refused=True,
            )

        # Eligible refusal path: produces redacted bundle + zero-PII audit envelope
        prepared = sa.prepare_direct_fulfillment(
            tenant_id=T1,
            request_id=REQ_ID,
            requester=requester,
            raw_bundle=_sample_raw_bundle(),
            known_third_party_refs=(BOB_HANDLE, CAROL_HANDLE),
            requested_at=T_REQ,
            now=T_WITHIN,
            fulfilled_by="libration-direct:ombuds-1",
            commitment_key=b"k" * 32,
            institution_refused=True,
        )
        self.assertEqual(prepared.trigger_kind, "institutional_refusal")
        self.assertEqual(len(prepared.bundle_sha256), 32)
        self.assertEqual(len(prepared.requester_commitment), 32)
        self.assertGreater(prepared.redaction_count, 0)
        # Commitment binds tenant & identity without containing raw PII
        other_tenant_commit = sa.requester_commitment(b"k" * 32, T2, requester)
        self.assertNotEqual(prepared.requester_commitment, other_tenant_commit)
        # Audit dict holds zero PII
        audit_json = json.dumps(prepared.audit_dict(), sort_keys=True)
        for pii_val in (ALICE_EMAIL, ALICE_PHONE, ALICE_HANDLE, BOB_EMAIL, BOB_PHONE, CAROL_EMAIL):
            self.assertNotIn(pii_val, audit_json)

    def test_subject_access_module_never_calls_wall_clock(self):
        mod_path = pathlib.Path(sa.__file__).resolve()
        tree = ast.parse(mod_path.read_text(encoding="utf-8"))
        forbidden_attrs = {"now", "utcnow", "today", "time", "monotonic"}
        hits = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr in forbidden_attrs:
                    hits.append(f"{node.lineno}:{node.func.attr}")
        self.assertEqual(
            hits, [],
            f"subject_access.py must accept explicit clocks and never call wall clock: {hits}",
        )


class Round2BlockingDefectsTests(unittest.TestCase):
    """Failing-first witnesses for Round 2 P0/P1 defects (#1-#7)."""

    def test_r2_p0_1_w6_3_elevated_card_harmed_recipients_third_party_appeals_and_verifier_keys(self):
        requester = _alice_identity()
        elevated_card = "00000000-0000-4000-8000-00000000e1e7"
        alice_appeal_id = "00000000-0000-4000-8000-00000000ea01"
        bob_appeal_id = "00000000-0000-4000-8000-00000000eb02"

        raw = {
            "tenant_id": T1,
            "cards": [
                {
                    "card_id": elevated_card,
                    "shield_level": "elevated",
                    "implicated_refs": [ALICE_HANDLE, "seat-director"],
                }
            ],
            "reports": [
                {
                    "report_id": REP_ALICE,
                    "card_id": CARD_1,
                    "reporter_ref": ALICE_EMAIL,
                    "verification_tier": "authenticated_member",
                    "content_text": "My normal card report.",
                },
                {
                    "report_id": "00000000-0000-4000-8000-00000000e991",
                    "card_id": elevated_card,
                    "reporter_ref": ALICE_EMAIL,
                    "verification_tier": "authenticated_member",
                    "shield_level": "elevated",
                    "content_text": "ELEVATED_CARD_REPORT_MUST_BE_WITHHELD",
                },
            ],
            "notices": [
                {
                    "notice_id": "00000000-0000-4000-8000-00000000n991",
                    "card_id": elevated_card,
                    "recipient_ref": ALICE_PHONE,
                    "state": "gateway_accepted",
                }
            ],
            "appeals": [
                {
                    "appeal_id": alice_appeal_id,
                    "card_id": CARD_1,
                    "opened_by": ALICE_HANDLE,
                    "state": "answered",
                    "concerns": {"note": "My own appeal"},
                },
                {
                    "appeal_id": bob_appeal_id,
                    "card_id": CARD_1,
                    "opened_by": BOB_HANDLE,
                    "state": "answered",
                    "concerns": {"note": "BOB_APPEAL_CONCERN_SECRET"},
                },
            ],
            "timeline": [
                {
                    "seq": 101,
                    "event_id": "00000000-0000-4000-8000-000000001101",
                    "card_id": elevated_card,
                    "literal": "route.exception",
                    "actor_type": "system_job",
                    "actor_ref": "router",
                    "recorded_at": "2026-10-15T10:00:00+00:00",
                    "row_hash": "1" * 64,
                    "payload": {
                        "implicated_scope": [ALICE_HANDLE, "seat-director"],
                        "implicated_scope_basis": "presumed_from_resolved_chain",
                    },
                },
                {
                    "seq": 102,
                    "event_id": "00000000-0000-4000-8000-000000001102",
                    "card_id": CARD_1,
                    "literal": "route.exception",
                    "actor_type": "system_job",
                    "actor_ref": "router",
                    "recorded_at": "2026-10-15T10:01:00+00:00",
                    "row_hash": "2" * 64,
                    "payload": {
                        "implicated_scope": ["seat-supervisor-x", "seat-backup-y"],
                        "implicated_scope_basis": "presumed_from_resolved_chain",
                        "reason": "routed to shield review",
                    },
                },
                {
                    "seq": 103,
                    "event_id": "00000000-0000-4000-8000-000000001103",
                    "card_id": CARD_1,
                    "literal": "correction.issued",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "recorded_at": "2026-10-15T10:02:00+00:00",
                    "row_hash": "3" * 64,
                    "payload": {
                        "corrects_event_id": "00000000-0000-4000-8000-000000001100",
                        "reason": "Re-notified usr-departed-88 after correction",
                        "harmed_recipients": ["usr-departed-88", "usr-unlisted-99"],
                    },
                },
                {
                    "seq": 104,
                    "event_id": "00000000-0000-4000-8000-000000001104",
                    "card_id": CARD_1,
                    "literal": "appeal.routed",
                    "actor_type": "system_job",
                    "actor_ref": "appeal.route",
                    "recorded_at": "2026-10-15T10:03:00+00:00",
                    "row_hash": "4" * 64,
                    "payload": {
                        "appeal_id": bob_appeal_id,
                        "to": "ops-lead",
                        "reason": "BOB_ROUTED_NARRATIVE_SECRET",
                    },
                },
                {
                    "seq": 105,
                    "event_id": "00000000-0000-4000-8000-000000001105",
                    "card_id": CARD_1,
                    "literal": "appeal.answered",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "recorded_at": "2026-10-15T10:04:00+00:00",
                    "row_hash": "5" * 64,
                    "payload": {
                        "appeal_id": bob_appeal_id,
                        "outcome": "should_have_been",
                        "reason": "BOB_ANSWERED_OPERATOR_REASON_SECRET",
                    },
                },
                {
                    "seq": 106,
                    "event_id": "00000000-0000-4000-8000-000000001106",
                    "card_id": CARD_1,
                    "literal": "appeal.answered",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "recorded_at": "2026-10-15T10:05:00+00:00",
                    "row_hash": "6" * 64,
                    "payload": {
                        "appeal_id": alice_appeal_id,
                        "outcome": "covered",
                        "reason": "ALICE_OWN_APPEAL_ANSWER_PRESERVED",
                    },
                },
            ],
        }
        out = sa.redact_subject_access_bundle(raw, requester=requester)
        serialized = json.dumps(out, sort_keys=True)

        # W6-3: elevated card implicating Alice is withheld completely (not even a stub!)
        for secret in (
            elevated_card,
            "ELEVATED_CARD_REPORT_MUST_BE_WITHHELD",
            "seat-supervisor-x",
            "seat-backup-y",
            "implicated_scope",
            "implicated_scope_basis",
            "harmed_recipients",
            "usr-departed-88",
            "usr-unlisted-99",
            bob_appeal_id,
            "BOB_ROUTED_NARRATIVE_SECRET",
            "BOB_ANSWERED_OPERATOR_REASON_SECRET",
            "should_have_been",
        ):
            self.assertNotIn(secret, serialized)

        # Alice's own appeal answer survives
        self.assertIn("ALICE_OWN_APPEAL_ANSWER_PRESERVED", serialized)

        # Verifier MUST enforce forbidden _STRIP_LIST_KEYS, _PERSON_FIELD_KEYS, and appeal.routed/answered
        for label, mutation in (
            ("forbidden_other_recipients", lambda b: b["reports"][0].__setitem__("other_recipients", ["opaque-1"])),
            ("forbidden_harmed_recipients", lambda b: b["timeline"][1]["payload"].__setitem__("harmed_recipients", ["opaque-2"])),
            ("forbidden_implicated_scope", lambda b: b["timeline"][0]["payload"].__setitem__("implicated_scope", ["seat-a"])),
            ("forbidden_witness_ref", lambda b: b["reports"][0].__setitem__("witness_ref", "opaque-witness-99")),
            ("unredacted_third_party_appeal_answered", lambda b: b["timeline"].append({
                "seq": 199,
                "event_id": "00000000-0000-4000-8000-000000001199",
                "card_id": CARD_1,
                "literal": "appeal.answered",
                "actor_type": "human",
                "actor_ref": "ops-lead",
                "row_hash": "9" * 64,
                "payload": {"appeal_id": bob_appeal_id, "outcome": "covered", "reason": "leaked"},
            })),
            ("unredacted_third_party_appeal_routed", lambda b: b["timeline"].append({
                "seq": 198,
                "event_id": "00000000-0000-4000-8000-000000001198",
                "card_id": CARD_1,
                "literal": "appeal.routed",
                "actor_type": "system_job",
                "actor_ref": "appeal.route",
                "row_hash": "8" * 64,
                "payload": {"appeal_id": bob_appeal_id, "to": "ops-lead"},
            })),
        ):
            with self.subTest(verifier_case=label):
                tampered = copy.deepcopy(out)
                mutation(tampered)
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_r2_p0_2_thirteen_phone_email_encodings_and_third_party_uuid_member_ref(self):
        requester = _alice_identity()
        encodings = [
            ("u2010_hyphen", "555" + "\u2010" + "0188", "0188"),
            ("u2011_nb_hyphen", "201" + "\u2011" + "555" + "\u2011" + "0188", "0188"),
            ("u2013_en_dash", "201" + "\u2013" + "555" + "\u2013" + "0188", "0188"),
            ("u2014_em_dash", "555" + "\u2014" + "0188", "0188"),
            ("u2015_horiz_bar", "555" + "\u2015" + "0188", "0188"),
            ("u2212_minus", "555" + "\u2212" + "0188", "0188"),
            ("u00b7_middot", "201" + "\u00b7" + "555" + "\u00b7" + "0188", "0188"),
            ("hex_suffix_local", "call" + "555" + "-0142a", "0142"),
            ("hex_prefix_local", "cafe" + "555" + "-0199", "0199"),
            ("hex_both_nanp", "dead" + "201" + "-555-" + "0188" + "beef", "0188"),
            ("spaced_no_dash_local", "5 5 5 0 1 2 3", "0 1 2 3"),
            ("spaced_u2013_local", "5 5 5 \u2013 0 1 2 3", "0 1 2 3"),
            ("spaced_nanp_groups", "201" + " " + "555" + " " + "0142", "0142"),
            ("spaced_ten_digits", "2 0 1 5 5 5 0 1 4 2", "0 1 4 2"),
            ("intl_011_dashed", "011-" + "44-20-" + "7946-" + "0188", "0188"),
            ("intl_011_compact", "011" + "44207946" + "0188", "0188"),
            ("pct_40_email", "bob%40example.edu", "bob"),
            ("pct_40_2e_email", "bob%40example%2Eedu", "bob"),
            ("local_dot_obf_email", "bob [dot] jones [at] example [dot] edu", "bob"),
            ("local_dot_literal_at", "bob [dot] jones@example.edu", "bob"),
            ("domain_dot_literal_at", "bob@example [dot] edu", "bob"),
        ]
        for label, payload, needle in encodings:
            with self.subTest(encoding=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Saw contact {payload} on board.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                text = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, text)
                self.assertNotIn(needle, text.lower())

                # Post-redaction verifier MUST also catch every single one unredacted
                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Saw contact {payload} on board."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

        # Third-party SSO UUID member_ref must be redacted cleanly (NOT self-crash verify_bundle_clean!)
        bob_uuid_ref = "11111111-2222-4333-8444-555555555555"
        raw_uuid = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": "Routine check.",
                "provenance": {"related_sso_subject": bob_uuid_ref},
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_uuid = sa.redact_subject_access_bundle(
            raw_uuid,
            requester=requester,
            known_third_party_refs=(bob_uuid_ref,),
        )
        self.assertEqual(
            out_uuid["reports"][0]["provenance"]["related_sso_subject"],
            sa.REDACTION_MARKER,
        )
        self.assertEqual(out_uuid["reports"][0]["card_id"], CARD_1)

    def test_r2_p0_3_gate2_authority_rejects_caller_bypass_flags_and_hardens_0153_sql(self):
        # fulfill_direct_subject_access MUST NOT accept caller-controlled bypass flags or arbitrary deadline
        for bad_kw in (
            {"institution_refused": True},
            {"institution_suspended_or_refused": True},
            {"deadline_minutes": 1},
        ):
            with self.subTest(bad_kw=bad_kw):
                with self.assertRaises(TypeError):
                    sa.fulfill_direct_subject_access(
                        None,
                        tenant_id=T1,
                        request_id=REQ_ID,
                        fulfilled_by="libration-direct:ombuds-1",
                        commitment_key=b"k" * 32,
                        now=T_WITHIN,
                        session_token="sess-tok",
                        request_token="a" * 43,
                        **bad_kw,
                    )

        # Static contract check on 0153_subject_access_direct_road.sql trigger hardening
        sql_path = (
            pathlib.Path(sa.__file__).resolve().parents[2]
            / "db"
            / "migrations"
            / "0153_subject_access_direct_road.sql"
        )
        sql = sql_path.read_text(encoding="utf-8")
        self.assertIn("SET search_path = pg_catalog, pg_temp", sql)
        self.assertIn("ENABLE ALWAYS TRIGGER", sql)
        self.assertIn("synthetic", sql)
        self.assertIn("answered_after_proof", sql)
        self.assertIn("clock_timestamp()", sql)
        self.assertIn("IS DISTINCT FROM req_created", sql)
        self.assertIn("jsonb_each", sql)
        self.assertNotIn("btrim(", sql.lower())
        self.assertNotIn(" between ", sql.lower())

    def test_r2_p0_4_case_sensitive_member_ref_verified_tier_reporter_of_and_split_verification_confirmed(self):
        # 1. Case-sensitive member_ref: usr-Ab12 != usr-ab12
        self.assertNotEqual(
            sa.canonical_identity("usr-Ab12", kind="handle"),
            sa.canonical_identity("usr-ab12", kind="handle"),
        )
        alice_cs = sa.RequesterIdentity.from_values(
            handles=("usr-Ab12",),
            emails=(ALICE_EMAIL,),
        )
        self.assertTrue(alice_cs.matches("usr-Ab12"))
        self.assertFalse(alice_cs.matches("usr-ab12"))

        own_anchored_appeal = "00000000-0000-4000-8000-00000000aa01"
        raw = {
            "tenant_id": T1,
            "reports": [
                {
                    "report_id": REP_ALICE,
                    "card_id": CARD_1,
                    "reporter_ref": "usr-Ab12",
                    "verification_tier": "authenticated_member",
                    "content_text": "My ref usr-Ab12 saw other ref usr-ab12.",
                },
                {
                    "report_id": "00000000-0000-4000-8000-00000000a009",
                    "card_id": CARD_1,
                    "reporter_ref": ALICE_EMAIL,
                    "verification_tier": "unverified",
                    "content_text": "STRANGER_UNVERIFIED_SPOOFING_ALICE_EMAIL",
                },
                {
                    "report_id": REP_BOB,
                    "card_id": CARD_1,
                    "reporter_ref": "usr-ab12",
                    "verification_tier": "authenticated_member",
                    "content_text": "CASE_COLLISION_BOB_REPORT_SECRET",
                },
            ],
            "notices": [
                {
                    "notice_id": "00000000-0000-4000-8000-00000000n101",
                    "card_id": CARD_1,
                    "recipient_ref": "usr-Ab12",
                    "receipt_ref": "rcpt-own-case",
                },
                {
                    "notice_id": "00000000-0000-4000-8000-00000000n102",
                    "card_id": CARD_1,
                    "recipient_ref": "usr-ab12",
                    "receipt_ref": "rcpt-other-case-secret",
                },
            ],
            "appeals": [
                {
                    "appeal_id": own_anchored_appeal,
                    "card_id": CARD_1,
                    "opened_by": f"reporter-of:{REP_ALICE}",
                    "state": "answered",
                    "concerns": {"summary": "ALICE_ANCHORED_APPEAL_PRESERVED"},
                },
                {
                    "appeal_id": "00000000-0000-4000-8000-00000000bb02",
                    "card_id": CARD_1,
                    "opened_by": f"reporter-of:{REP_BOB}",
                    "state": "opened",
                    "concerns": {"summary": "BOB_ANCHORED_APPEAL_SECRET"},
                },
            ],
            "timeline": [
                {
                    "seq": 201,
                    "event_id": "00000000-0000-4000-8000-000000002201",
                    "card_id": CARD_1,
                    "literal": "report.received",
                    "actor_type": "human",
                    "actor_ref": ALICE_EMAIL,
                    "recorded_at": "2026-10-15T10:00:00+00:00",
                    "row_hash": "a" * 64,
                    "payload": {"channel": "member_web", "tier": "unverified", "spoof": "STRANGER_EVENT"},
                },
                {
                    "seq": 202,
                    "event_id": "00000000-0000-4000-8000-000000002202",
                    "card_id": CARD_1,
                    "literal": "appeal.opened",
                    "actor_type": "human",
                    "actor_ref": f"reporter-of:{REP_ALICE}",
                    "recorded_at": "2026-10-15T10:01:00+00:00",
                    "row_hash": "b" * 64,
                    "payload": {"appeal_id": own_anchored_appeal, "note": "OWN_ANCHORED_EVENT"},
                },
                {
                    "seq": 203,
                    "event_id": "00000000-0000-4000-8000-000000002203",
                    "card_id": CARD_1,
                    "literal": "verification.confirmed",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "recorded_at": "2026-10-15T10:02:00+00:00",
                    "row_hash": "c" * 64,
                    "payload": {"class": "field_check", "leaf": "l1", "reason_code": "SEAT_ATTESTATION_PRESERVED"},
                },
                {
                    "seq": 204,
                    "event_id": "00000000-0000-4000-8000-000000002204",
                    "card_id": CARD_1,
                    "literal": "verification.confirmed",
                    "actor_type": "human",
                    "actor_ref": f"reporter-of:{REP_ALICE}",
                    "recorded_at": "2026-10-15T10:03:00+00:00",
                    "row_hash": "d" * 64,
                    "payload": {"ask_id": "ask-own", "answer": "ALICE_RIDEBACK_YES_PRESERVED"},
                },
                {
                    "seq": 205,
                    "event_id": "00000000-0000-4000-8000-000000002205",
                    "card_id": CARD_1,
                    "literal": "verification.confirmed",
                    "actor_type": "human",
                    "actor_ref": f"reporter-of:{REP_BOB}",
                    "recorded_at": "2026-10-15T10:04:00+00:00",
                    "row_hash": "e" * 64,
                    "payload": {"ask_id": "ask-bob", "answer": "BOB_RIDEBACK_SECRET"},
                },
            ],
        }
        out = sa.redact_subject_access_bundle(raw, requester=alice_cs)
        serialized = json.dumps(out, sort_keys=True)

        # Case-sensitive isolation + unverified rejection + Bob ride-back stripped
        for leaked in (
            "usr-ab12",
            "CASE_COLLISION_BOB_REPORT_SECRET",
            "rcpt-other-case-secret",
            "STRANGER_UNVERIFIED_SPOOFING_ALICE_EMAIL",
            "STRANGER_EVENT",
            "BOB_ANCHORED_APPEAL_SECRET",
            "BOB_RIDEBACK_SECRET",
        ):
            self.assertNotIn(leaked, serialized)

        # Alice's own case-exact ref, anchored appeal, seat attestation, and own ride-back survive!
        self.assertEqual(len(out["reports"]), 1)
        self.assertIn("usr-Ab12", out["reports"][0]["content_text"])
        self.assertEqual(len(out["notices"]), 1)
        self.assertEqual(len(out["appeals"]), 1)
        self.assertIn("ALICE_ANCHORED_APPEAL_PRESERVED", serialized)
        self.assertIn("OWN_ANCHORED_EVENT", serialized)
        self.assertIn("SEAT_ATTESTATION_PRESERVED", serialized)
        self.assertIn("ALICE_RIDEBACK_YES_PRESERVED", serialized)

        # Verifier must also reject an unverified report if tampered in
        tampered = copy.deepcopy(out)
        tampered["reports"].append({
            "report_id": "00000000-0000-4000-8000-00000000a009",
            "card_id": CARD_1,
            "reporter_ref": ALICE_EMAIL,
            "verification_tier": "unverified",
            "content_text": "tampered",
        })
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered, requester=alice_cs)

    def test_r2_p1_6_member_view_staging_helper_stages_zero_pii_and_no_human_ast_constant(self):
        # AST check: subject_access.py does not introduce an unclassified "human" constant
        mod_path = pathlib.Path(sa.__file__).resolve()
        tree = ast.parse(mod_path.read_text(encoding="utf-8"))
        human_lines = [
            n.lineno for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and n.value == "human"
        ]
        self.assertEqual(human_lines, [])

        # Staging helper stages valid access.member_view through access.stage on initial & replay
        staged = []

        class _FakeCur:
            def execute(self, sql, params=None):
                if "current_tenant" in sql or "app.tenant_id" in sql:
                    self._last = (T1,)
                else:
                    staged.append((sql, params))

            def fetchone(self):
                return getattr(self, "_last", None)

        cur = _FakeCur()
        commit = sa.requester_commitment(b"k" * 32, T1, _alice_identity())
        salt = b"\x33" * 32
        sa._stage_direct_member_view(
            cur,
            tenant_id=T1,
            request_id=REQ_ID,
            fulfilled_by="libration-direct:ombuds-1",
            viewed_at=T_WITHIN,
            is_replay=False,
            seal_salt=salt,
        )
        sa._stage_direct_member_view(
            cur,
            tenant_id=T1,
            request_id=REQ_ID,
            fulfilled_by="libration-direct:ombuds-1",
            viewed_at=T_WITHIN + timedelta(minutes=5),
            is_replay=True,
            seal_salt=salt,
        )
        self.assertEqual(len(staged), 2)
        for idx, (sql, params) in enumerate(staged):
            self.assertIn("INSERT INTO spine.event_staging", sql)
            tid, cid, lit, body_json = params
            self.assertEqual(tid, T1)
            self.assertIsNone(cid)
            self.assertEqual(lit, "access.member_view")
            body = json.loads(body_json)
            self.assertEqual(body["_actor"], {"type": "system_job", "ref": "libration-direct:ombuds-1"})
            self.assertEqual(body["purpose"], "direct_fulfillment_replay" if idx == 1 else "direct_fulfillment")
            self.assertEqual(set(body["subjects"].keys()), {"record_request"})
            self.assertEqual(body["count"], 1)
            for pii_val in (ALICE_EMAIL, ALICE_PHONE, ALICE_HANDLE, BOB_EMAIL, BOB_PHONE, REQ_ID, CARD_1, REP_ALICE, commit.hex()):
                self.assertNotIn(pii_val, body_json)


class Round2AttackerBlockFixesTests(unittest.TestCase):
    """Failing-first witnesses for local Attacker BLOCK findings (P0-1..P0-5, P1-1, P2-1)."""

    def test_p0_2_restore_reach_high_need_isolation_and_impact_assessed_case_mismatch_strip(self):
        requester = _alice_identity()
        bob_task_id = "00000000-0000-4000-8000-000000007a01"
        alice_task_id = "00000000-0000-4000-8000-000000007a02"
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": "Shared incident report.",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [
                {
                    "seq": 301,
                    "event_id": "00000000-0000-4000-8000-000000003301",
                    "card_id": CARD_1,
                    "literal": "restore_reach.opened",
                    "actor_type": "system_job",
                    "actor_ref": "notify.restore_reach",
                    "recorded_at": "2026-10-15T11:00:00+00:00",
                    "row_hash": "1" * 64,
                    "payload": {
                        "task_id": bob_task_id,
                        "notice_id": "00000000-0000-4000-8000-00000000n301",
                        "member_ref": BOB_HANDLE,
                        "reason": "sms_timeout",
                        "high_need": True,
                    },
                },
                {
                    "seq": 302,
                    "event_id": "00000000-0000-4000-8000-000000003302",
                    "card_id": CARD_1,
                    "literal": "restore_reach.resolved",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "recorded_at": "2026-10-15T11:05:00+00:00",
                    "row_hash": "2" * 64,
                    "payload": {
                        "task_id": bob_task_id,
                        "notice_id": "00000000-0000-4000-8000-00000000n301",
                        "member_ref": BOB_HANDLE,
                        "opened_reason": "sms_timeout",
                        "resolved_reason": "BOB_DISABILITY_WHEELCHAIR_DOOR_KNOCK_SECRET",
                        "high_need": True,
                    },
                },
                {
                    "seq": 303,
                    "event_id": "00000000-0000-4000-8000-000000003303",
                    "card_id": CARD_1,
                    "literal": "restore_reach.opened",
                    "actor_type": "system_job",
                    "actor_ref": "notify.restore_reach",
                    "recorded_at": "2026-10-15T11:06:00+00:00",
                    "row_hash": "3" * 64,
                    "payload": {
                        "task_id": alice_task_id,
                        "notice_id": "00000000-0000-4000-8000-00000000n301",
                        "member_ref": ALICE_HANDLE,
                        "reason": "ALICE_OWN_RESTORE_REACH_PRESERVED",
                        "high_need": False,
                    },
                },
                {
                    "seq": 304,
                    "event_id": "00000000-0000-4000-8000-000000003304",
                    "card_id": CARD_1,
                    "literal": "impact.assessed",
                    "actor_type": "system_job",
                    "actor_ref": "criteria.assess",
                    "recorded_at": "2026-10-15T11:07:00+00:00",
                    "row_hash": "4" * 64,
                    "payload": {
                        "possible_member_ref_case_mismatch": ["usr-ThirdPartyA", "usr-thirdpartya"],
                        "note": "Checked usr-ThirdPartyA mismatch",
                    },
                },
            ],
        }
        out = sa.redact_subject_access_bundle(raw, requester=requester)
        serialized = json.dumps(out, sort_keys=True)
        for secret in (
            bob_task_id,
            "BOB_DISABILITY_WHEELCHAIR_DOOR_KNOCK_SECRET",
            "possible_member_ref_case_mismatch",
            "usr-ThirdPartyA",
            "usr-thirdpartya",
        ):
            self.assertNotIn(secret, serialized)
        # Third-party restore_reach events are isolated to empty-payload stubs
        self.assertEqual(out["timeline"][0]["payload"], {})
        self.assertTrue(out["timeline"][0]["third_party_event_redacted"])
        self.assertEqual(out["timeline"][1]["payload"], {})
        self.assertTrue(out["timeline"][1]["third_party_event_redacted"])
        # Alice's own restore_reach event survives
        self.assertIn("ALICE_OWN_RESTORE_REACH_PRESERVED", serialized)

        # Verifier must directly reject unredacted third-party restore_reach.* and possible_member_ref_case_mismatch
        tampered_rr = copy.deepcopy(out)
        tampered_rr["timeline"][0] = copy.deepcopy(raw["timeline"][0])
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered_rr, requester=requester)

        tampered_cm = copy.deepcopy(out)
        tampered_cm["timeline"][3]["payload"]["possible_member_ref_case_mismatch"] = ["usr-X"]
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered_cm, requester=requester)

    def test_p0_3_elevated_card_zero_existence_oracle_and_implicated_refs_only_card(self):
        requester = _alice_identity()
        elevated_card = "00000000-0000-4000-8000-00000000e1e9"
        base_raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": "Normal report.",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        with_elevated_raw = copy.deepcopy(base_raw)
        # Card carries ONLY `implicated_refs` (no `shield_level` field repeated on card/report)
        with_elevated_raw["cards"] = [{
            "card_id": elevated_card,
            "implicated_refs": [ALICE_HANDLE, "seat-director"],
        }]
        with_elevated_raw["reports"].append({
            "report_id": "00000000-0000-4000-8000-00000000e992",
            "card_id": elevated_card,
            "reporter_ref": ALICE_EMAIL,
            "verification_tier": "authenticated_member",
            "content_text": "IMPLICATED_CARD_ONLY_REFS_MUST_BE_WITHHELD",
        })

        out_without = sa.redact_subject_access_bundle(base_raw, requester=requester)
        out_with = sa.redact_subject_access_bundle(with_elevated_raw, requester=requester)

        # Byte-for-byte indistinguishable: ZERO existence oracle in redaction_summary or total_redactions!
        self.assertNotIn("elevated_cards_withheld", out_with["redaction_summary"])
        self.assertEqual(sa.canonical_bundle_bytes(out_without), sa.canonical_bundle_bytes(out_with))
        self.assertNotIn(elevated_card, json.dumps(out_with))

    def test_p0_4_six_additional_phone_and_email_redaction_bypasses(self):
        requester = _alice_identity()
        # All non-dialable phone shapes constructed at runtime so static register/dialable lints stay clean
        cases = [
            ("intl_uk_tight_trunk", "+" + "44" + "(0)" + "20 " + "7946 " + "0188", "7946"),
            ("intl_011_trunk", "011 " + "44 " + "(0)" + "20 " + "7946 " + "0188", "7946"),
            ("intl_00_compact_trunk", "00" + "44 " + "(0)" + "20 " + "7946 " + "0188", "7946"),
            ("uk_mobile_zero_prefix", "07" + "700 " + "900" + "188", "900188"),
            ("fictional_mixed_space", "555" + " " + "01" + " " + "88", "88"),
            ("html_entity_dec_at", "bob" + "&#64;" + "example.edu", "bob"),
            ("html_entity_hex_at", "bob" + "&#x40;" + "example.edu", "bob"),
            ("double_pct_encoded_at", "bob" + "%2540" + "example.edu", "bob"),
            ("double_pct_encoded_at_dot", "bob" + "%2540" + "example" + "%252E" + "edu", "bob"),
        ]
        for label, payload, needle in cases:
            with self.subTest(case=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Saw contact {payload} posted.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                text = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, text)
                self.assertNotIn(needle, text.lower())

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Saw contact {payload} posted."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_p0_5_numeric_ten_digit_member_ref_and_benign_handover_dos_crashes(self):
        # 1. 10-digit numeric member_ref MUST match requester's own record (never erase it!)
        num_ref = "201" + "555" + "0199"
        other_num_ref = "201" + "555" + "0188"
        num_requester = sa.RequesterIdentity.from_values(handles=(num_ref,))
        self.assertTrue(num_requester.matches(num_ref))
        self.assertFalse(num_requester.matches(other_num_ref))

        raw_num = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": num_ref,
                "verification_tier": "authenticated_member",
                "content_text": f"My ID is {num_ref}; witness ID {other_num_ref}.",
            }],
            "notices": [{
                "notice_id": "00000000-0000-4000-8000-00000000n501",
                "card_id": CARD_1,
                "recipient_ref": num_ref,
                "state": "gateway_accepted",
            }],
            "appeals": [],
            "timeline": [],
        }
        out_num = sa.redact_subject_access_bundle(raw_num, requester=num_requester)
        self.assertEqual(len(out_num["reports"]), 1)
        self.assertEqual(len(out_num["notices"]), 1)
        self.assertIn(num_ref, out_num["reports"][0]["content_text"])
        self.assertNotIn(other_num_ref, out_num["reports"][0]["content_text"])

        # 2. Benign inputs MUST NOT crash verify_bundle_clean!
        requester = _alice_identity()
        benign_texts = [
            ("bare_mailto", "Click mailto: (none listed)"),
            ("bare_tel", "Use tel: or sms: when ready"),
            ("subsecond_iso_ts", "2026-12-07T12:34:56.123456789Z"),
            ("own_obfuscated_email", "Contact me at alice.504@example [dot] edu please"),
        ]
        for label, text in benign_texts:
            with self.subTest(benign=label):
                raw_b = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": text,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out_b = sa.redact_subject_access_bundle(raw_b, requester=requester)
                self.assertEqual(len(out_b["reports"]), 1)
                if label == "own_obfuscated_email":
                    self.assertIn("alice.504@example [dot] edu", out_b["reports"][0]["content_text"])
                if label == "subsecond_iso_ts":
                    self.assertIn("2026-12-07T12:34:56.", out_b["reports"][0]["content_text"])

    def test_p1_1_and_p2_1_0153_trigger_state_guards_and_known_ref_dotted_boundary(self):
        # P2-1a: non-alnum known ref `usr.1` MUST NOT corrupt `usr.10`
        requester = _alice_identity()
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": "Ticket usr.10 stayed open after usr.1 left.",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out = sa.redact_subject_access_bundle(
            raw, requester=requester, known_third_party_refs=("usr.1",)
        )
        text = out["reports"][0]["content_text"]
        self.assertIn("usr.10", text)
        self.assertNotIn("usr.1 ", text)
        self.assertIn(sa.REDACTION_MARKER, text)

        # P1-1: 0153 SQL enforces institutional_refusal, institution_unavailable, proofing_needed >= 43200,
        # ::numeric::integer cast, and omits elevated_cards_withheld oracle key
        sql_path = (
            pathlib.Path(sa.__file__).resolve().parents[2]
            / "db"
            / "migrations"
            / "0153_subject_access_direct_road.sql"
        )
        sql = sql_path.read_text(encoding="utf-8")
        self.assertIn("spine.operator_roles", sql)
        self.assertIn("spine.tenant_send_freeze", sql)
        self.assertIn("global_send_freeze", sql)
        self.assertIn("proofing_needed", sql)
        self.assertIn("43200", sql)
        self.assertIn("::numeric::integer", sql)
        self.assertNotIn("elevated_cards_withheld", sql)


class Round3SideKickBlockFixesTests(unittest.TestCase):
    """Failing-first zero-DB witnesses for ALL 8 Side-Kick Round 2 blocking findings."""

    def test_r3_f1_member_view_zero_cross_card_ids_and_per_request_salted_ref(self):
        staged = []

        class _FakeCur:
            def execute(self, sql, params=None):
                if "current_tenant" in sql or "app.tenant_id" in sql:
                    self._last = (T1,)
                else:
                    staged.append((sql, params))

            def fetchone(self):
                return getattr(self, "_last", None)

        cur = _FakeCur()
        card_2 = "00000000-0000-4000-8000-00000000c002"
        req_1 = "00000000-0000-4000-8000-00000000f101"
        req_2 = "00000000-0000-4000-8000-00000000f102"
        salt_1 = b"\x11" * 32
        salt_2 = b"\x22" * 32
        raw = _sample_raw_bundle()
        raw["reports"].append({
            "report_id": "00000000-0000-4000-8000-00000000a002",
            "card_id": card_2,
            "reporter_ref": ALICE_EMAIL,
            "verification_tier": "authenticated_member",
            "content_text": "Second card report.",
        })
        bundle = sa.redact_subject_access_bundle(raw, requester=_alice_identity())
        static_commit = sa.requester_commitment(b"k" * 32, T1, _alice_identity())

        sa._stage_direct_member_view(
            cur,
            tenant_id=T1,
            request_id=req_1,
            fulfilled_by="libration-direct:ombuds-1",
            viewed_at=T_WITHIN,
            is_replay=False,
            seal_salt=salt_1,
        )
        sa._stage_direct_member_view(
            cur,
            tenant_id=T1,
            request_id=req_2,
            fulfilled_by="libration-direct:ombuds-1",
            viewed_at=T_WITHIN + timedelta(minutes=1),
            is_replay=False,
            seal_salt=salt_2,
        )
        # Scrubbed request (seal_salt=None) must produce distinct fresh per-view commitments
        sa._stage_direct_member_view(
            cur,
            tenant_id=T1,
            request_id=req_1,
            fulfilled_by="libration-direct:ombuds-1",
            viewed_at=T_WITHIN + timedelta(minutes=2),
            is_replay=True,
            seal_salt=None,
        )
        sa._stage_direct_member_view(
            cur,
            tenant_id=T1,
            request_id=req_1,
            fulfilled_by="libration-direct:ombuds-1",
            viewed_at=T_WITHIN + timedelta(minutes=3),
            is_replay=True,
            seal_salt=None,
        )

        self.assertEqual(len(staged), 4)
        refs = []
        for idx, (_sql, params) in enumerate(staged):
            tid, cid, lit, body_json = params
            self.assertEqual(tid, T1)
            self.assertIsNone(cid)
            self.assertEqual(lit, "access.member_view")
            body = json.loads(body_json)
            self.assertEqual(body["scope"], "subject_access.direct")
            self.assertEqual(set(body["subjects"].keys()), {"record_request"})
            self.assertEqual(body["count"], 1)
            self.assertEqual(len(body["subjects"]["record_request"]), 1)
            refs.append(body["subjects"]["record_request"][0])
            # Zero cross-card IDs and zero static per-member HMAC
            for forbidden in (
                CARD_1,
                card_2,
                REP_ALICE,
                "00000000-0000-4000-8000-00000000a002",
                "00000000-0000-4000-8000-00000000e001",
                "00000000-0000-4000-8000-00000000n001",
                static_commit.hex(),
                req_1,
                req_2,
            ):
                self.assertNotIn(forbidden, body_json)
        self.assertEqual(len(set(refs)), 4)

    def test_r3_f2_unverified_self_asserted_appeal_rejected_in_redactor_and_verifier(self):
        requester = _alice_identity()
        spoof_appeal_email = "00000000-0000-4000-8000-00000000ea91"
        spoof_appeal_anchor = "00000000-0000-4000-8000-00000000ea92"
        own_anchored_appeal = "00000000-0000-4000-8000-00000000ea93"
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": "My verified report.",
            }],
            "notices": [],
            "appeals": [
                {
                    "appeal_id": spoof_appeal_email,
                    "card_id": CARD_1,
                    "opened_by": ALICE_EMAIL,
                    "verification_tier": "unverified",
                    "via": "self_asserted",
                    "concerns": {"uncovered_claim": {"description": "STRANGER_SELF_ASSERTED_APPEAL_SECRET"}},
                    "state": "opened",
                },
                {
                    "appeal_id": spoof_appeal_anchor,
                    "card_id": CARD_1,
                    "opened_by": f"reporter-of:{REP_ALICE}",
                    "verification_tier": "unverified",
                    "via": "self_asserted",
                    "concerns": {"uncovered_claim": {"description": "STRANGER_ANCHOR_SPOOF_SECRET"}},
                    "state": "opened",
                },
                {
                    "appeal_id": own_anchored_appeal,
                    "card_id": CARD_1,
                    "opened_by": f"reporter-of:{REP_ALICE}",
                    "verification_tier": "authenticated_member",
                    "via": "receipt",
                    "concerns": {"report_id": REP_ALICE, "description": "ALICE_VERIFIED_APPEAL_PRESERVED"},
                    "state": "answered",
                },
            ],
            "timeline": [
                {
                    "seq": 401,
                    "event_id": "00000000-0000-4000-8000-00000000f401",
                    "card_id": CARD_1,
                    "literal": "appeal.opened",
                    "actor_type": "human",
                    "actor_ref": ALICE_EMAIL,
                    "recorded_at": "2026-10-16T10:00:00+00:00",
                    "row_hash": "a" * 64,
                    "payload": {
                        "appeal_id": spoof_appeal_email,
                        "concerns": {"kind": "uncovered_claim"},
                        "tier": "unverified",
                        "via": "self_asserted",
                    },
                },
                {
                    "seq": 402,
                    "event_id": "00000000-0000-4000-8000-00000000f402",
                    "card_id": CARD_1,
                    "literal": "appeal.routed",
                    "actor_type": "system_job",
                    "actor_ref": "appeal.route",
                    "recorded_at": "2026-10-16T10:01:00+00:00",
                    "row_hash": "b" * 64,
                    "payload": {"appeal_id": spoof_appeal_email, "to": "ops-lead", "note": "SPOOF_ROUTE_SECRET"},
                },
                {
                    "seq": 403,
                    "event_id": "00000000-0000-4000-8000-00000000f403",
                    "card_id": CARD_1,
                    "literal": "appeal.opened",
                    "actor_type": "human",
                    "actor_ref": f"reporter-of:{REP_ALICE}",
                    "recorded_at": "2026-10-16T10:02:00+00:00",
                    "row_hash": "c" * 64,
                    "payload": {
                        "appeal_id": spoof_appeal_anchor,
                        "concerns": {"kind": "uncovered_claim"},
                        "tier": "unverified",
                        "via": "self_asserted",
                    },
                },
                {
                    "seq": 404,
                    "event_id": "00000000-0000-4000-8000-00000000f404",
                    "card_id": CARD_1,
                    "literal": "appeal.opened",
                    "actor_type": "human",
                    "actor_ref": f"reporter-of:{REP_ALICE}",
                    "recorded_at": "2026-10-16T10:03:00+00:00",
                    "row_hash": "d" * 64,
                    "payload": {
                        "appeal_id": own_anchored_appeal,
                        "concerns": {"kind": "report", "report_id": REP_ALICE},
                        "tier": "authenticated_member",
                        "via": "receipt",
                    },
                },
            ],
        }
        out = sa.redact_subject_access_bundle(raw, requester=requester)
        serialized = json.dumps(out, sort_keys=True)
        self.assertEqual([a["appeal_id"] for a in out["appeals"]], [own_anchored_appeal])
        self.assertIn("ALICE_VERIFIED_APPEAL_PRESERVED", serialized)
        for secret in (
            "STRANGER_SELF_ASSERTED_APPEAL_SECRET",
            "STRANGER_ANCHOR_SPOOF_SECRET",
            "SPOOF_ROUTE_SECRET",
            spoof_appeal_email,
            spoof_appeal_anchor,
        ):
            self.assertNotIn(secret, serialized)
        for idx in (0, 1, 2):
            self.assertEqual(out["timeline"][idx]["payload"], {})
            self.assertTrue(out["timeline"][idx]["third_party_event_redacted"])
        self.assertEqual(out["timeline"][3]["payload"]["appeal_id"], own_anchored_appeal)

        # Verifier MUST reject unverified/self-asserted appeals AND unverified appeal.opened events
        tampered_appeal = copy.deepcopy(out)
        tampered_appeal["appeals"].append({
            "appeal_id": spoof_appeal_email,
            "card_id": CARD_1,
            "opened_by": ALICE_EMAIL,
            "verification_tier": "unverified",
            "via": "self_asserted",
            "concerns": {"uncovered_claim": {"description": "injected"}},
        })
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered_appeal, requester=requester)

        tampered_ev = copy.deepcopy(out)
        tampered_ev["timeline"][0] = copy.deepcopy(raw["timeline"][0])
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered_ev, requester=requester)

    def test_r3_f3_shared_card_timeline_isolates_all_four_real_event_families_and_unknown_literals(self):
        requester = _alice_identity()
        bob_task_id = "00000000-0000-4000-8000-000000007b01"
        alice_task_id = "00000000-0000-4000-8000-000000007a02"
        bob_appeal_id = "00000000-0000-4000-8000-00000000eb99"
        bob_ask_id = "00000000-0000-4000-8000-00000000ab99"
        bob_page_id = "00000000-0000-4000-8000-00000000pb99"
        alice_page_id = "00000000-0000-4000-8000-00000000pa99"
        raw = {
            "tenant_id": T1,
            "reports": [
                {
                    "report_id": REP_ALICE,
                    "card_id": CARD_1,
                    "reporter_ref": ALICE_EMAIL,
                    "verification_tier": "authenticated_member",
                    "content_text": "Alice shared report.",
                },
                {
                    "report_id": REP_BOB,
                    "card_id": CARD_1,
                    "reporter_ref": BOB_EMAIL,
                    "verification_tier": "authenticated_member",
                    "content_text": "BOB_SECRET_REPORT",
                },
            ],
            "notices": [],
            "appeals": [
                {
                    "appeal_id": bob_appeal_id,
                    "card_id": CARD_1,
                    "opened_by": BOB_HANDLE,
                    "concerns": {"note": "BOB_APPEAL_SECRET"},
                },
            ],
            "timeline": [
                # 1. Third-party redirect.deflection_sealed
                {
                    "seq": 501,
                    "event_id": "00000000-0000-4000-8000-00000000f501",
                    "card_id": CARD_1,
                    "literal": "redirect.deflection_sealed",
                    "actor_type": "system_job",
                    "actor_ref": "member_web_surface",
                    "recorded_at": "2026-10-16T11:00:00+00:00",
                    "row_hash": "1" * 64,
                    "payload": {"surface": "member_web", "report_ref": REP_BOB},
                },
                # 2. Alice's own redirect.deflection_sealed (preserved)
                {
                    "seq": 502,
                    "event_id": "00000000-0000-4000-8000-00000000f502",
                    "card_id": CARD_1,
                    "literal": "redirect.deflection_sealed",
                    "actor_type": "system_job",
                    "actor_ref": "member_web_surface",
                    "recorded_at": "2026-10-16T11:01:00+00:00",
                    "row_hash": "2" * 64,
                    "payload": {"surface": "member_web", "report_ref": REP_ALICE},
                },
                # 3. Third-party page.sent (restore_reach_high_need)
                {
                    "seq": 503,
                    "event_id": "00000000-0000-4000-8000-00000000f503",
                    "card_id": CARD_1,
                    "literal": "page.sent",
                    "actor_type": "system_job",
                    "actor_ref": "paging.sweep",
                    "recorded_at": "2026-10-16T11:02:00+00:00",
                    "row_hash": "3" * 64,
                    "payload": {
                        "page_id": bob_page_id,
                        "subject_kind": "restore_reach_high_need",
                        "subject_id": bob_task_id,
                        "class": "high_need_unreached",
                    },
                },
                # 4. Third-party page.acknowledged & page.stale_escalated
                {
                    "seq": 504,
                    "event_id": "00000000-0000-4000-8000-00000000f504",
                    "card_id": CARD_1,
                    "literal": "page.acknowledged",
                    "actor_type": "human",
                    "actor_ref": "oncall-seat",
                    "recorded_at": "2026-10-16T11:03:00+00:00",
                    "row_hash": "4" * 64,
                    "payload": {
                        "page_id": bob_page_id,
                        "subject_kind": "restore_reach_high_need",
                        "subject_id": bob_task_id,
                    },
                },
                {
                    "seq": 505,
                    "event_id": "00000000-0000-4000-8000-00000000f505",
                    "card_id": CARD_1,
                    "literal": "page.stale_escalated",
                    "actor_type": "system_job",
                    "actor_ref": "paging.sweep",
                    "recorded_at": "2026-10-16T11:04:00+00:00",
                    "row_hash": "5" * 64,
                    "payload": {
                        "page_id": "00000000-0000-4000-8000-00000000pb98",
                        "subject_kind": "appeal_unanswered",
                        "subject_id": bob_appeal_id,
                        "cascade": "backup",
                    },
                },
                # 5. Third-party report.stale_escalated (appeal_unanswered)
                {
                    "seq": 506,
                    "event_id": "00000000-0000-4000-8000-00000000f506",
                    "card_id": CARD_1,
                    "literal": "report.stale_escalated",
                    "actor_type": "system_job",
                    "actor_ref": "escalation.sweep",
                    "recorded_at": "2026-10-16T11:05:00+00:00",
                    "row_hash": "6" * 64,
                    "payload": {
                        "kind": "appeal_unanswered",
                        "appeal_id": bob_appeal_id,
                        "clock_minutes": 240,
                        "routed_to": "ops-lead",
                    },
                },
                # 6. Third-party verification.ride_back_sent
                {
                    "seq": 507,
                    "event_id": "00000000-0000-4000-8000-00000000f507",
                    "card_id": CARD_1,
                    "literal": "verification.ride_back_sent",
                    "actor_type": "system_job",
                    "actor_ref": "worker.ride_back",
                    "recorded_at": "2026-10-16T11:06:00+00:00",
                    "row_hash": "7" * 64,
                    "payload": {
                        "ask_id": bob_ask_id,
                        "channel": "sms",
                        "outcome": "sent",
                        "window_ends_at": "2026-10-17T11:06:00+00:00",
                    },
                },
                # 7. Third-party quarantine.readmitted
                {
                    "seq": 508,
                    "event_id": "00000000-0000-4000-8000-00000000f508",
                    "card_id": CARD_1,
                    "literal": "quarantine.readmitted",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "recorded_at": "2026-10-16T11:07:00+00:00",
                    "row_hash": "8" * 64,
                    "payload": {
                        "report_id": REP_BOB,
                        "readmitted_reason": "BOB_QUARANTINE_READMIT_SECRET",
                    },
                },
                # 8. Unknown non-allowlisted literal (fail-closed)
                {
                    "seq": 509,
                    "event_id": "00000000-0000-4000-8000-00000000f509",
                    "card_id": CARD_1,
                    "literal": "future.unknown_person_event",
                    "actor_type": "system_job",
                    "actor_ref": "future.worker",
                    "recorded_at": "2026-10-16T11:08:00+00:00",
                    "row_hash": "9" * 64,
                    "payload": {"secret_note": "UNKNOWN_FUTURE_LITERAL_SECRET"},
                },
                # 9. Alice's own restore_reach.opened + page.sent (preserved)
                {
                    "seq": 510,
                    "event_id": "00000000-0000-4000-8000-00000000f510",
                    "card_id": CARD_1,
                    "literal": "restore_reach.opened",
                    "actor_type": "system_job",
                    "actor_ref": "notify.restore_reach",
                    "recorded_at": "2026-10-16T11:09:00+00:00",
                    "row_hash": "a" * 64,
                    "payload": {
                        "task_id": alice_task_id,
                        "member_ref": ALICE_HANDLE,
                        "high_need": True,
                    },
                },
                {
                    "seq": 511,
                    "event_id": "00000000-0000-4000-8000-00000000f511",
                    "card_id": CARD_1,
                    "literal": "page.sent",
                    "actor_type": "system_job",
                    "actor_ref": "paging.sweep",
                    "recorded_at": "2026-10-16T11:10:00+00:00",
                    "row_hash": "b" * 64,
                    "payload": {
                        "page_id": alice_page_id,
                        "subject_kind": "restore_reach_high_need",
                        "subject_id": alice_task_id,
                        "class": "high_need_unreached",
                    },
                },
                # 10. Card-level report.stale_escalated (preserved)
                {
                    "seq": 512,
                    "event_id": "00000000-0000-4000-8000-00000000f512",
                    "card_id": CARD_1,
                    "literal": "report.stale_escalated",
                    "actor_type": "system_job",
                    "actor_ref": "escalation.sweep",
                    "recorded_at": "2026-10-16T11:11:00+00:00",
                    "row_hash": "c" * 64,
                    "payload": {"kind": "card_waiting_active", "note": "CARD_STALE_PRESERVED"},
                },
            ],
        }
        out = sa.redact_subject_access_bundle(raw, requester=requester)
        serialized = json.dumps(out, sort_keys=True)
        for secret in (
            REP_BOB,
            bob_task_id,
            bob_appeal_id,
            bob_ask_id,
            bob_page_id,
            "BOB_QUARANTINE_READMIT_SECRET",
            "UNKNOWN_FUTURE_LITERAL_SECRET",
            "2026-10-17T11:06:00+00:00",
        ):
            self.assertNotIn(secret, serialized)
        for idx in (0, 2, 3, 4, 5, 6, 7, 8):
            self.assertEqual(out["timeline"][idx]["payload"], {}, f"timeline[{idx}] leaked payload")
            self.assertTrue(out["timeline"][idx]["third_party_event_redacted"])
        # Alice's own deflection, restore_reach page, and card-level stale escalation survive
        self.assertEqual(out["timeline"][1]["payload"]["report_ref"], REP_ALICE)
        self.assertEqual(out["timeline"][10]["payload"]["page_id"], alice_page_id)
        self.assertIn("CARD_STALE_PRESERVED", serialized)

        # Verifier MUST reject EVERY ONE of the 7 isolated third-party events if tampered back in
        for idx in (0, 2, 3, 4, 5, 6, 7, 8):
            with self.subTest(tampered_timeline_idx=idx, literal=raw["timeline"][idx]["literal"]):
                tampered = copy.deepcopy(out)
                tampered["timeline"][idx] = copy.deepcopy(raw["timeline"][idx])
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_r3_f4_known_ref_seven_delimiter_leaks_and_requester_email_segment_collision_dos(self):
        requester = _alice_identity()
        known = (f"reporter-of:{REP_BOB}", "bob.smith", "sso:bob", "member-bob-r2")
        leak_cases = [
            ("period_after_reporter_of", f"Filed by reporter-of:{REP_BOB}.", REP_BOB),
            ("period_after_dotted_ref", "Witness was bob.smith.", "bob.smith"),
            ("colon_after_dotted_ref", "bob.smith: confirmed hazard", "bob.smith"),
            ("slash_before_dotted_ref", "folder/bob.smith", "bob.smith"),
            ("period_after_colon_ref", "Account sso:bob.", "sso:bob"),
            ("colon_before_reporter_of", f"ref:reporter-of:{REP_BOB}", REP_BOB),
            ("unicode_dash_ref", "Witness member\u2013bob\u2013r2 confirmed", "member\u2013bob"),
        ]
        for label, body, needle in leak_cases:
            with self.subTest(leak=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": body,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester, known_third_party_refs=known)
                text = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, text)
                self.assertNotIn(needle, text)

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = body
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester, known_third_party_refs=known)

        # Benign DoS witness: third-party member_ref="jones" vs requester email "alice.jones@example.edu"
        alice_jones = sa.RequesterIdentity.from_values(
            handles=("member-alice-jones",),
            emails=("alice.jones@example.edu",),
        )
        raw_dos = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": "alice.jones@example.edu",
                "verification_tier": "authenticated_member",
                "content_text": "Reach alice.jones@example.edu please. Witness jones saw it too.",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_dos = sa.redact_subject_access_bundle(
            raw_dos, requester=alice_jones, known_third_party_refs=("jones", "alice")
        )
        self.assertEqual(out_dos["reports"][0]["reporter_ref"], "alice.jones@example.edu")
        self.assertIn("alice.jones@example.edu", out_dos["reports"][0]["content_text"])
        self.assertIn(sa.REDACTION_MARKER, out_dos["reports"][0]["content_text"])
        self.assertNotIn("Witness jones", out_dos["reports"][0]["content_text"])

    def test_r3_f5_cc_control_mn_combining_and_fourteen_real_world_encodings(self):
        requester = _alice_identity()
        known = ("bob.smith",)
        # Runtime-constructed non-dialable shapes so static dialable/register scans stay clean
        cases = [
            ("cc_bell_in_email", "b\x07ob@example.edu", "example.edu"),
            ("cc_soh_in_phone", "555" + "\x01" + "-0188", "0188"),
            ("cc_bell_in_obf_email", "b\x07ob [at] example [dot] edu", "example"),
            ("cc_bell_in_known_ref", "bob\x07.smith", "smith"),
            ("mn_combining_in_email_1", "b\u0301ob@example.edu", "example.edu"),
            ("mn_combining_precompose_email", "bo\u0301b@example.edu", "example.edu"),
            ("mn_combining_in_phone", "5\u030155-0188", "0188"),
            ("mn_combining_in_known_ref", "bob\u0301.smith", "smith"),
            ("html5_commat_email", "bob&commat;example.edu", "bob"),
            ("html5_commat_period_email", "bob&commat;example&period;edu", "bob"),
            ("html5_plus_phone", "&plus;" + "1-" + "201-" + "555-" + "0188", "0188"),
            ("semicolonless_dec_email", "bob&#64example.edu", "bob"),
            ("semicolonless_hex_email", "bob&#x40example.edu", "bob"),
            ("double_pct_phone", "%252B" + "1" + "201" + "555" + "0188", "0188"),
            ("pct_sep_phone", "%2B1%20" + "201%2D555%2D0188", "0188"),
            ("pct_tel_uri", "tel%3A%2B1%2D" + "201%2D555%2D0188", "0188"),
            ("intl_uk_paren_area", "+" + "44" + " (020) " + "7946 " + "0188", "7946"),
            ("intl_de_paren_area", "+" + "49" + " (30) " + "5550" + "188", "5550"),
            ("natl_paren_area", "(020) " + "7946 " + "0188", "7946"),
            ("natl_zero_unsep_uk_mobile", "07" + "700" + "900" + "188", "900188"),
            ("natl_zero_unsep_eu_mobile", "06" + "0055" + "0188", "0055"),
        ]
        for label, payload, needle in cases:
            with self.subTest(encoding=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Saw {payload} near door.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester, known_third_party_refs=known)
                text = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, text)
                self.assertNotIn(needle, text.lower())

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Saw {payload} near door."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester, known_third_party_refs=known)

        # Benign campus prose with accents, percentages, ampersands, short numbers, dates stays intact
        benign_text = "Meet at caf\u00e9 on Main St. Q&A 50% off on 2026-12-07 at 09:30, room 01234, ref 00123."
        out_benign = sa.redact_subject_access_bundle(
            {
                "tenant_id": T1,
                "reports": [{
                    "report_id": REP_ALICE,
                    "card_id": CARD_1,
                    "reporter_ref": ALICE_EMAIL,
                    "verification_tier": "authenticated_member",
                    "content_text": benign_text,
                }],
                "notices": [],
                "appeals": [],
                "timeline": [],
            },
            requester=requester,
        )
        self.assertEqual(out_benign["reports"][0]["content_text"], benign_text)

    def test_r3_f6_bitemporal_contact_reassignment_and_superseded_contact(self):
        t0 = datetime(2026, 10, 1, 9, 0, tzinfo=timezone.utc)
        t_bob = datetime(2026, 10, 2, 9, 0, tzinfo=timezone.utc)
        t1 = datetime(2026, 10, 3, 9, 0, tzinfo=timezone.utc)
        t2 = datetime(2026, 10, 4, 9, 0, tzinfo=timezone.utc)
        t_alice = datetime(2026, 10, 5, 9, 0, tzinfo=timezone.utc)

        contacts = [
            # Phone reassigned from Bob [t0, t1) to Alice [t2, None)
            (BOB_HANDLE, "sms", ALICE_PHONE, t0, t1),
            (ALICE_HANDLE, "sms", ALICE_PHONE, t2, None),
            # Alice's historical email [t0, t1) superseded by new email [t1, None)
            (ALICE_HANDLE, "email", "alice.old504@example.edu", t0, t1),
            (ALICE_HANDLE, "email", ALICE_EMAIL, t1, None),
        ]
        idx = sa._build_bitemporal_contact_index(contacts)
        alice = sa.RequesterIdentity.from_values(
            handles=(ALICE_HANDLE,),
            emails=(ALICE_EMAIL, "alice.old504@example.edu"),
            phones=(ALICE_PHONE,),
        )
        # Reassigned phone: Bob's earlier report at t_bob MUST NOT match Alice; Alice's at t_alice MUST match
        self.assertFalse(sa._endpoint_matches_requester_at(ALICE_PHONE, t_bob, alice, idx))
        self.assertTrue(sa._endpoint_matches_requester_at(ALICE_PHONE, t_alice, alice, idx))
        # Superseded email: Alice's historical report at t_bob MUST match Alice
        self.assertTrue(sa._endpoint_matches_requester_at("alice.old504@example.edu", t_bob, alice, idx))

    def test_r3_f7_for_share_locks_and_causal_timestamp_bounds_sql_and_python(self):
        sql_path = (
            pathlib.Path(sa.__file__).resolve().parents[2]
            / "db"
            / "migrations"
            / "0153_subject_access_direct_road.sql"
        )
        sql = sql_path.read_text(encoding="utf-8")
        # Both spine.tenants and spine.record_requests locked FOR SHARE in canonical order
        self.assertRegex(sql, r"FROM\s+spine\.tenants\b[^;]*\bFOR\s+SHARE")
        self.assertRegex(sql, r"FROM\s+spine\.record_requests\b[^;]*\bFOR\s+SHARE")
        self.assertIn("req_final_at", sql)
        self.assertIn("NEW.fulfilled_at < req_final_at", sql)

        py_src = pathlib.Path(sa.__file__).resolve().read_text(encoding="utf-8")
        self.assertRegex(
            py_src,
            r"FROM\s+spine\.tenants[\s\"']+WHERE\s+tenant_id\s*=\s*%s\s+FOR\s+SHARE",
        )

        # Causal bound: institutional_refusal cannot predate institutional_final_at
        final_at = T_REQ + timedelta(minutes=30)
        with self.assertRaises(sa.CausalTimestampError):
            sa.evaluate_direct_road_eligibility(
                requested_at=T_REQ,
                now=T_REQ + timedelta(minutes=10),
                institutional_final_class="not_proved",
                institutional_final_at=final_at,
            )

        # Replay timestamp cannot predate record.fulfilled_at
        fake_rec = sa.DirectFulfillmentRecord(
            fulfillment_id="00000000-0000-4000-8000-00000000f001",
            tenant_id=T1,
            request_id=REQ_ID,
            requester_commitment=sa.requester_commitment(b"k" * 32, T1, _alice_identity()),
            trigger_kind="institutional_refusal",
            fulfilled_by="libration-direct:ombuds-1",
            requested_at=T_REQ,
            fulfilled_at=T_REQ + timedelta(minutes=60),
            deadline_minutes=None,
            bundle_sha256=b"\x00" * 32,
            redaction_count=0,
            redaction_summary={"total_redactions": 0},
            recorded_at=T_REQ + timedelta(minutes=60),
        )
        with self.assertRaises(sa.CausalTimestampError):
            sa._build_verified_replay(
                None,
                tenant_id=T1,
                record=fake_rec,
                verified_requester=_alice_identity(),
                commit=fake_rec.requester_commitment,
                fulfilled_by="libration-direct:ombuds-1",
                viewed_at=T_REQ + timedelta(minutes=30),
            )

    def test_r3_f8_delivery_receipt_ref_bitemporal_accept_cutoff_helper(self):
        t_accept = datetime(2026, 10, 15, 10, 5, tzinfo=timezone.utc)
        t_before = datetime(2026, 10, 15, 10, 4, tzinfo=timezone.utc)
        t_after = datetime(2026, 10, 15, 10, 6, tzinfo=timezone.utc)
        # Real notify/send.py delivery: receipt_ref on delivery_projections with accepted_at <= as_of
        self.assertEqual(
            sa._resolve_delivery_receipt_ref("SM-fake-001", t_accept, None, as_of=t_after),
            "SM-fake-001",
        )
        # Accepted AFTER as_of -> withheld (None)
        self.assertIsNone(
            sa._resolve_delivery_receipt_ref("SM-fake-001", t_accept, "SM-fake-001", as_of=t_before),
        )
        # Legacy/no accepted_at -> falls back to sealed event receipt_ref
        self.assertEqual(
            sa._resolve_delivery_receipt_ref("SM-legacy", None, "rcpt-sealed", as_of=t_after),
            "rcpt-sealed",
        )


class Round3PrePushAttackerFixesTests(unittest.TestCase):
    """Failing-first witnesses for pre-push Attacker findings (P0-1..P0-3, P1-1..P1-2, P2-1..P2-2)."""

    def test_p0_1_international_european_asian_phones_redacted_whole_without_crash(self):
        requester = _alice_identity()
        # Runtime-assembled international phone witnesses (zero static dialable literals)
        cases = [
            ("de_berlin_8digit", "+" + "49 " + "30 " + "7946" + "0188", "7946"),
            ("uk_london_8digit", "+" + "44 " + "20 " + "7946" + "0188", "7946"),
            ("de_trunk_tight", "+" + "49 " + "(0)" + "30 " + "7946" + "0188", "7946"),
            ("de_trunk_spaced", "+" + "49 " + "(0) " + "30 " + "7946" + "0188", "7946"),
            ("uk_trunk_tight", "+" + "44 " + "(0)" + "20 " + "7946" + "0188", "7946"),
            ("uk_trunk_spaced", "+" + "44 " + "(0) " + "20 " + "7946" + "0188", "7946"),
            ("fr_paris_8digit", "+" + "33 " + "1 " + "4268" + "5300", "4268"),
            ("jp_tokyo_8digit", "+" + "81 " + "3 " + "5550" + "1234", "5550"),
            ("de_trunk_5550100_whole", "+" + "49 " + "(0)" + "30 " + "5550" + "100", "+49"),
        ]
        for label, phone_str, needle in cases:
            with self.subTest(phone=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Witness called {phone_str} yesterday.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                text = out["reports"][0]["content_text"]
                self.assertEqual(text, f"Witness called {sa.REDACTION_MARKER} yesterday.")
                self.assertNotIn(needle, text)

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Witness called {phone_str} yesterday."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_p0_2_bitemporal_reassigned_phone_delivery_event_not_leaked_via_endpoint_fallback(self):
        # Bob's delivery on shared card carried reassigned phone `ALICE_PHONE` while Bob held it.
        # Even though `endpoint` matches Alice's current phone, `delivery_id` is Bob's third-party delivery!
        requester = _alice_identity()
        alice_del = "00000000-0000-4000-8000-00000000da01"
        bob_del = "00000000-0000-4000-8000-00000000db02"
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": "Shared card report.",
            }],
            "notices": [
                {
                    "delivery_id": alice_del,
                    "notice_id": "00000000-0000-4000-8000-00000000n801",
                    "card_id": CARD_1,
                    "recipient_ref": ALICE_HANDLE,
                    "channel": "sms",
                    "state": "dispatched",
                },
                {
                    "delivery_id": bob_del,
                    "notice_id": "00000000-0000-4000-8000-00000000n801",
                    "card_id": CARD_1,
                    "recipient_ref": ALICE_PHONE,
                    "channel": "sms",
                    "state": "endpoint_suppressed",
                    "_bitemporal_third_party": True,
                },
            ],
            "appeals": [],
            "timeline": [
                {
                    "seq": 601,
                    "event_id": "00000000-0000-4000-8000-00000000f601",
                    "card_id": CARD_1,
                    "literal": "delivery.endpoint_suppressed",
                    "actor_type": "system_job",
                    "actor_ref": "send_worker",
                    "recorded_at": "2026-10-16T12:00:00+00:00",
                    "row_hash": "1" * 64,
                    "payload": {
                        "delivery_id": bob_del,
                        "endpoint": ALICE_PHONE,
                        "why": "BOB_REASSIGNED_PHONE_SUPPRESSED_SECRET",
                    },
                },
                {
                    "seq": 602,
                    "event_id": "00000000-0000-4000-8000-00000000f602",
                    "card_id": CARD_1,
                    "literal": "delivery.endpoint_suppressed",
                    "actor_type": "system_job",
                    "actor_ref": "send_worker",
                    "recorded_at": "2026-10-16T12:01:00+00:00",
                    "row_hash": "2" * 64,
                    "payload": {
                        "member_ref": BOB_HANDLE,
                        "endpoint": ALICE_PHONE,
                        "why": "BOB_MEMBER_REF_WITH_REASSIGNED_ENDPOINT_SECRET",
                    },
                },
            ],
        }
        out = sa.redact_subject_access_bundle(raw, requester=requester)
        serialized = json.dumps(out, sort_keys=True)
        for secret in (
            bob_del,
            "BOB_REASSIGNED_PHONE_SUPPRESSED_SECRET",
            "BOB_MEMBER_REF_WITH_REASSIGNED_ENDPOINT_SECRET",
        ):
            self.assertNotIn(secret, serialized)
        self.assertEqual(out["timeline"][0]["payload"], {})
        self.assertTrue(out["timeline"][0]["third_party_event_redacted"])
        self.assertEqual(out["timeline"][1]["payload"], {})
        self.assertTrue(out["timeline"][1]["third_party_event_redacted"])

        # Verifier MUST reject either unredacted third-party delivery event
        for idx in (0, 1):
            tampered = copy.deepcopy(out)
            tampered["timeline"][idx] = copy.deepcopy(raw["timeline"][idx])
            with self.assertRaises(sa.RedactionVerificationError):
                sa.verify_bundle_clean(tampered, requester=requester)

    def test_p1_1_html5_leading_zero_entities_and_zwsp_inside_entities(self):
        requester = _alice_identity()
        known = ("bob.smith",)
        cases = [
            ("leading_zero_dec_plus", "&#00000043;" + "44 20 " + "7946 " + "0188", "7946"),
            ("leading_zero_hex_plus", "&#x000002B;" + "44 20 " + "7946 " + "0188", "7946"),
            ("leading_zero_dec_dot_ref", "bob&#00000046;smith", "smith"),
            ("leading_zero_hex_dot_ref", "bob&#x000002e;smith", "smith"),
            ("zwsp_inside_commat_email", "charlie&com&#x200b;mat;example.edu", "charlie"),
            ("zwsp_inside_period_ref", "bob&per&#x200b;iod;smith", "smith"),
        ]
        for label, payload, needle in cases:
            with self.subTest(case=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Saw {payload} here.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester, known_third_party_refs=known)
                text = out["reports"][0]["content_text"]
                self.assertEqual(text, f"Saw {sa.REDACTION_MARKER} here.")
                self.assertNotIn(needle, text.lower())

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Saw {payload} here."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester, known_third_party_refs=known)

    def test_p1_2_page_delivery_attempted_fail_closed_on_unknown_subject_kind_and_stripped_parent(self):
        requester = _alice_identity()
        unk_page_id = "00000000-0000-4000-8000-00000000pu01"
        bob_page_id = "00000000-0000-4000-8000-00000000pb77"
        card_page_id = "00000000-0000-4000-8000-00000000pc01"
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": "Shared card report.",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [
                # Unknown future subject_kind on page.sent + follow-up page.delivery_attempted
                {
                    "seq": 701,
                    "event_id": "00000000-0000-4000-8000-00000000f701",
                    "card_id": CARD_1,
                    "literal": "page.sent",
                    "actor_type": "system_job",
                    "actor_ref": "paging.sweep",
                    "recorded_at": "2026-10-16T13:00:00+00:00",
                    "row_hash": "1" * 64,
                    "payload": {
                        "page_id": unk_page_id,
                        "subject_kind": "future_sensitive_subject",
                        "subject_id": "00000000-0000-4000-8000-000000009999",
                    },
                },
                {
                    "seq": 702,
                    "event_id": "00000000-0000-4000-8000-00000000f702",
                    "card_id": CARD_1,
                    "literal": "page.delivery_attempted",
                    "actor_type": "system_job",
                    "actor_ref": "page_delivery",
                    "recorded_at": "2026-10-16T13:01:00+00:00",
                    "row_hash": "2" * 64,
                    "payload": {
                        "page_id": unk_page_id,
                        "slot": "primary",
                        "outcome": "UNKNOWN_PAGE_DELIVERY_SECRET",
                    },
                },
                # Legitimate card-level escalation_task page.sent + follow-up page.delivery_attempted (preserved)
                {
                    "seq": 703,
                    "event_id": "00000000-0000-4000-8000-00000000f703",
                    "card_id": CARD_1,
                    "literal": "page.sent",
                    "actor_type": "system_job",
                    "actor_ref": "paging.sweep",
                    "recorded_at": "2026-10-16T13:02:00+00:00",
                    "row_hash": "3" * 64,
                    "payload": {
                        "page_id": card_page_id,
                        "subject_kind": "escalation_task",
                        "subject_id": "00000000-0000-4000-8000-000000008888",
                    },
                },
                {
                    "seq": 704,
                    "event_id": "00000000-0000-4000-8000-00000000f704",
                    "card_id": CARD_1,
                    "literal": "page.delivery_attempted",
                    "actor_type": "system_job",
                    "actor_ref": "page_delivery",
                    "recorded_at": "2026-10-16T13:03:00+00:00",
                    "row_hash": "4" * 64,
                    "payload": {
                        "page_id": card_page_id,
                        "slot": "primary",
                        "outcome": "CARD_LEVEL_PAGE_DELIVERY_PRESERVED",
                    },
                },
            ],
        }
        out = sa.redact_subject_access_bundle(raw, requester=requester)
        serialized = json.dumps(out, sort_keys=True)
        self.assertNotIn(unk_page_id, serialized)
        self.assertNotIn("UNKNOWN_PAGE_DELIVERY_SECRET", serialized)
        self.assertEqual(out["timeline"][0]["payload"], {})
        self.assertTrue(out["timeline"][0]["third_party_event_redacted"])
        self.assertEqual(out["timeline"][1]["payload"], {})
        self.assertTrue(out["timeline"][1]["third_party_event_redacted"])
        self.assertIn("CARD_LEVEL_PAGE_DELIVERY_PRESERVED", serialized)

        # verify_bundle_clean MUST fail CLOSED if a page.sent was stripped and its follow-up
        # page.delivery_attempted / page.manual_fallback_recorded remains unredacted!
        tampered = copy.deepcopy(out)
        tampered["timeline"].append({
            "seq": 705,
            "event_id": "00000000-0000-4000-8000-00000000f705",
            "card_id": CARD_1,
            "literal": "page.sent",
            "actor_ref": sa.REDACTION_MARKER,
            "row_hash": "5" * 64,
            "payload": {},
            "third_party_event_redacted": True,
        })
        tampered["timeline"].append({
            "seq": 706,
            "event_id": "00000000-0000-4000-8000-00000000f706",
            "card_id": CARD_1,
            "literal": "page.delivery_attempted",
            "actor_type": "system_job",
            "actor_ref": "page_delivery",
            "recorded_at": "2026-10-16T13:05:00+00:00",
            "row_hash": "6" * 64,
            "payload": {"page_id": bob_page_id, "slot": "primary", "outcome": "accepted"},
        })
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered, requester=requester)

    def test_p2_1_and_p2_2_uncovered_claim_kind_rejected_and_schema_enum_collision_no_dos(self):
        requester = _alice_identity()
        # P2-1: appeal row with concerns={"kind": "uncovered_claim"} and no verified tier is rejected
        raw_uncov = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": "My report.",
            }],
            "notices": [],
            "appeals": [{
                "appeal_id": "00000000-0000-4000-8000-00000000ea88",
                "card_id": CARD_1,
                "opened_by": ALICE_EMAIL,
                "concerns": {"kind": "uncovered_claim", "note": "UNCOVERED_KIND_SPOOF_SECRET"},
            }],
            "timeline": [],
        }
        out_u = sa.redact_subject_access_bundle(raw_uncov, requester=requester)
        self.assertEqual(out_u["appeals"], [])
        self.assertNotIn("UNCOVERED_KIND_SPOOF_SECRET", json.dumps(out_u))

        tampered_u = copy.deepcopy(out_u)
        tampered_u["appeals"].append(copy.deepcopy(raw_uncov["appeals"][0]))
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered_u, requester=requester)

        # P2-2: hostile third-party member_refs matching schema enum strings MUST NOT DoS handover
        hostile_refs = ("authenticated_member", "subject-access-v1", "member_web", "dispatched")
        raw_enum = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "source_channel": "member_web",
                "verification_tier": "authenticated_member",
                "content_text": "Witness authenticated_member reported the spill.",
            }],
            "notices": [{
                "delivery_id": "00000000-0000-4000-8000-00000000d901",
                "notice_id": "00000000-0000-4000-8000-00000000n901",
                "card_id": CARD_1,
                "recipient_ref": ALICE_HANDLE,
                "channel": "sms",
                "state": "dispatched",
            }],
            "appeals": [],
            "timeline": [],
        }
        out_e = sa.redact_subject_access_bundle(
            raw_enum, requester=requester, known_third_party_refs=hostile_refs
        )
        self.assertEqual(out_e["bundle_version"], "subject-access-v1")
        self.assertEqual(out_e["reports"][0]["verification_tier"], "authenticated_member")
        self.assertEqual(out_e["reports"][0]["source_channel"], "member_web")
        self.assertEqual(out_e["notices"][0]["state"], "dispatched")
        # Free prose STILL redacts the hostile third-party ref!
        self.assertEqual(
            out_e["reports"][0]["content_text"],
            f"Witness {sa.REDACTION_MARKER} reported the spill.",
        )

    def test_delta_p1_html_unescape_4301_leading_zeros_no_value_error_dos(self):
        requester = _alice_identity()
        # Python 3.12 int-str 4300-digit limit DoS via huge leading-zero numeric entities
        plain_ent = "Note: &#" + ("0" * 4301) + "65;"
        smuggled_phone = (
            "Note: &#" + ("0" * 4301) + "43; "
            + "44" + " " + "20" + " " + "7946" + " " + "0188"
        )
        raw_plain = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": plain_ent,
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_plain = sa.redact_subject_access_bundle(raw_plain, requester=requester)
        self.assertEqual(len(out_plain["reports"]), 1)

        raw_phone = copy.deepcopy(raw_plain)
        raw_phone["reports"][0]["content_text"] = smuggled_phone
        out_phone = sa.redact_subject_access_bundle(raw_phone, requester=requester)
        out_txt = out_phone["reports"][0]["content_text"]
        self.assertIn(sa.REDACTION_MARKER, out_txt)
        self.assertNotIn("7946", out_txt)
        self.assertNotIn("0188", out_txt)

    def test_delta_p1_schema_enum_exemption_never_leaks_inside_free_payload(self):
        requester = _alice_identity()
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "source_channel": "member_web",
                "card_status": {
                    "card_id": CARD_1,
                    "last_sealed_literal": "workorder.status_changed",
                },
                "content_text": "My report.",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [{
                "seq": 910,
                "event_id": "00000000-0000-4000-8000-00000000e910",
                "card_id": CARD_1,
                "literal": "workorder.status_changed",
                "actor_type": "system_job",
                "actor_ref": "workorder.sync",
                "recorded_at": "2026-10-16T11:00:00+00:00",
                "row_hash": "a" * 64,
                "payload": {
                    "state": "assigned to bob.smith",
                    "channel": "bob.smith",
                    "note": "ok",
                },
            }],
        }
        out = sa.redact_subject_access_bundle(
            raw,
            requester=requester,
            known_third_party_refs=("bob.smith", "workorder.status_changed"),
        )
        # Top-level enum fields still preserved despite hostile ref matching literal
        self.assertEqual(out["timeline"][0]["literal"], "workorder.status_changed")
        self.assertEqual(out["reports"][0]["card_status"]["last_sealed_literal"], "workorder.status_changed")
        # Free-form payload["state"] and payload["channel"] MUST redact bob.smith!
        pl = out["timeline"][0]["payload"]
        self.assertNotIn("bob.smith", pl["state"])
        self.assertIn(sa.REDACTION_MARKER, pl["state"])
        self.assertNotIn("bob.smith", pl["channel"])
        self.assertEqual(pl["channel"], sa.REDACTION_MARKER)

        # verify_bundle_clean MUST catch unredacted payload["state"] AND single-token payload["channel"]!
        for bad_field, bad_val in (("state", "assigned to bob.smith"), ("channel", "bob.smith")):
            tampered = copy.deepcopy(out)
            tampered["timeline"][0]["payload"][bad_field] = bad_val
            with self.assertRaises(sa.RedactionVerificationError):
                sa.verify_bundle_clean(
                    tampered,
                    requester=requester,
                    known_third_party_refs=("bob.smith",),
                )

    def test_delta_p0_cross_card_reporter_of_uuid_redacted_and_verified_fail_closed(self):
        requester = _alice_identity()
        # Cross-card third-party report UUID NOT present in raw_bundle or known_third_party_refs!
        cross_card_bob_rid = "0c091ac6-2aaa-4a87-9995-001b33cb421d"
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": (
                    f"Own ref reporter-of:{REP_ALICE} stays. "
                    f"Filed by reporter-of:{cross_card_bob_rid}. "
                    f"Also ref:reporter-of:{cross_card_bob_rid} "
                    f"and dash reporter\u2013of:{cross_card_bob_rid} "
                    f"and pct reporter-of%3A{cross_card_bob_rid} "
                    f"and html reporter-of&#58;{cross_card_bob_rid} "
                    f"and zwsp repo\u200brter-of:{cross_card_bob_rid} "
                    f"and htmlzwsp reporter-of&col&#x200b;on;{cross_card_bob_rid}."
                ),
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out = sa.redact_subject_access_bundle(raw, requester=requester)
        text = out["reports"][0]["content_text"]
        self.assertIn(f"reporter-of:{REP_ALICE}", text)
        self.assertNotIn(cross_card_bob_rid, text.lower())
        self.assertNotIn("reporter-of&#58;", text.lower())
        self.assertNotIn("reporter-of%3a", text.lower())

        # verify_bundle_clean MUST fail closed on ANY surviving third-party reporter-of:<uuid>
        for variant in (
            f"Filed by reporter-of:{cross_card_bob_rid}",
            f"ref:reporter-of:{cross_card_bob_rid}",
            f"reporter_of : {cross_card_bob_rid.upper()}",
            f"reporter-of%3A{cross_card_bob_rid}",
            f"reporter-of&#58;{cross_card_bob_rid}",
            f"reporter-of&col&#x200b;on;{cross_card_bob_rid}",
        ):
            tampered = copy.deepcopy(out)
            tampered["reports"][0]["content_text"] = variant
            with self.assertRaises(sa.RedactionVerificationError, msg=f"Failed to reject {variant!r}"):
                sa.verify_bundle_clean(tampered, requester=requester)


class V2Round3FinalCureTests(unittest.TestCase):
    """Fail-first witnesses for v2 Round 3 blocking findings F1-F5, all 6 P2 hardening items,
    and all pre-open attacker findings."""

    def test_f1_compound_prefix_handles_and_short_handle_verifier_blinding(self):
        # Defect 1: 7 compound / prefix-sharing third-party handles MUST NOT leak past redactor or verifier
        cases = [
            ("member-alice", "member-alice-2"),
            ("stu-10", "stu-10-b"),
            ("alice", "alice-bob"),
            ("alice", "bob.alice"),
            ("alice", "alice.smith"),
            ("alice", "sso:alice"),
            ("alice", "dept/alice"),
        ]
        for own_handle, tp_handle in cases:
            with self.subTest(own=own_handle, tp=tp_handle):
                req = sa.RequesterIdentity.from_values(
                    handles=(own_handle,), emails=(ALICE_EMAIL,), phones=(ALICE_PHONE,)
                )
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Own {own_handle}. Witness was {tp_handle} here.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(
                    raw, requester=req, known_third_party_refs=(tp_handle,)
                )
                txt = out["reports"][0]["content_text"]
                self.assertIn(f"Own {own_handle}.", txt)
                self.assertNotIn(tp_handle, txt)
                self.assertIn(sa.REDACTION_MARKER, txt)

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Own {own_handle}. Witness was {tp_handle} here."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(
                        tampered, requester=req, known_third_party_refs=(tp_handle,)
                    )

        # Defect 2: short numeric/word requester handles ('555', 'example', 'reporter', 'of')
        # MUST NOT blind verify_bundle_clean on phones, obfuscated emails, or reporter-of:<uuid>!
        other_rid = "0c091ac6-2aaa-4a87-9995-001b33cb4299"
        blind_probes = [
            ("555", "Call " + "201" + "-555-" + "0188"),
            ("example", "Mail bob [at] example [dot] edu"),
            ("reporter", f"Filed by reporter-of:{other_rid}"),
            ("of", f"Filed by reporter-of:{other_rid}"),
        ]
        for short_handle, leaked_text in blind_probes:
            with self.subTest(short_handle=short_handle, leaked=leaked_text):
                req = sa.RequesterIdentity.from_values(
                    handles=(short_handle,), emails=(ALICE_EMAIL,), phones=(ALICE_PHONE,)
                )
                tampered = {
                    "bundle_version": sa.BUNDLE_VERSION,
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": leaked_text,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=req)

    def test_f2_unicode_me_mc_marks_and_intl_national_phone_shapes(self):
        requester = _alice_identity()
        other_rid = "0c091ac6-2aaa-4a87-9995-001b33cb4288"
        # Defect 1: 6 Me (U+20E3, U+20DD) and Mc (U+0903) probes
        me_mc_probes = [
            ("keycap_phone", "".join(c + "\ufe0f\u20e3" for c in ("555" + "0188"))),
            ("circle_e164", "+\u20dd" + "\u20dd".join("1" + "201" + "555" + "0188")),
            ("keycap_obf_email", "b\u20e3ob [at] example [dot] edu"),
            ("circle_known_ref", "Witness b\u20ddob.smith here"),
            ("mc_split_phone", "5\u09035\u09035-0\u09031\u09038\u09038"),
            ("keycap_reporter_of", f"r\u20e3eporter-of:{other_rid}"),
        ]
        for label, probe in me_mc_probes:
            with self.subTest(me_mc=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Probe: {probe}.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(
                    raw, requester=requester, known_third_party_refs=("bob.smith",)
                )
                txt = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, txt)
                self.assertNotIn("0188", txt)
                self.assertNotIn("bob", txt.lower())
                self.assertNotIn(other_rid, txt.lower())

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Probe: {probe}."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(
                        tampered, requester=requester, known_third_party_refs=("bob.smith",)
                    )

        # Defect 2: 18 international & national phone shapes + tel: with parens/spaces
        phone_probes = [
            ("paren_cc_uk", "(" + "+44" + ") " + "20 " + "7946 " + "0188"),
            ("paren_cc_us", "(" + "+1" + ") " + "201-" + "555-" + "0188"),
            ("paren_cc_de", "(" + "+49" + ") " + "30 " + "7946" + "0188"),
            ("paren_cc_de_trunk", "(" + "+49" + ") (0)" + "30 " + "7946" + "0188"),
            ("paren_cc_jp", "(" + "+81" + ") " + "3-" + "5550-" + "0188"),
            ("paren_cc_fr", "(" + "+33" + ") " + "1 " + "99 " + "00 " + "01 " + "88"),
            ("multi_sep_trunk_dash", "+49" + " (0) " + "30 - " + "7946" + "0188"),
            ("multi_sep_trunk_slash", "+49" + " (0) " + "30 / " + "7946" + "0188"),
            ("slash_uk", "+44" + " (0) " + "20 / " + "7946 / " + "0188"),
            ("slash_de_grouped", "+49" + " 30 / " + "7946 - " + "0188"),
            ("natl_2digit_dash", "03-" + "5550-" + "0188"),
            ("natl_2digit_space", "02 " + "5550 " + "0188"),
            ("natl_2digit_paren_dash", "(03) " + "5550-" + "0188"),
            ("natl_2digit_paren_space", "(02) " + "5550 " + "0188"),
            ("natl_slash_3digit", "030 / " + "7946" + "0188"),
            ("mobile_5_5_space", "55501" + " " + "55588"),
            ("mobile_5_5_dash", "55501" + "-" + "55588"),
            ("tel_paren_space", "tel: (03) " + "5550-" + "0188"),
        ]
        for label, phone in phone_probes:
            with self.subTest(phone=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Reach {phone} on 2026-10-16T11:00:00+00:00 card {CARD_1}.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                txt = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, txt)
                self.assertIn("2026-10-16T11:00:00+00:00", txt)
                self.assertIn(CARD_1, txt)
                for frag in ("7946", "0188", "55588", "5550"):
                    self.assertNotIn(frag, txt)

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Reach {phone} today."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_f3_shared_card_contact_attempted_notice_expired_and_verification_ask_id(self):
        requester = _alice_identity()
        alice_del = "00000000-0000-4000-8000-00000000da01"
        bob_del = "00000000-0000-4000-8000-00000000db02"
        unlisted_del = "00000000-0000-4000-8000-00000000dc03"
        alice_ask = "00000000-0000-4000-8000-00000000aa01"
        bob_ask = "00000000-0000-4000-8000-00000000ab02"
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": "My report.",
            }],
            "notices": [{
                "delivery_id": alice_del,
                "notice_id": "00000000-0000-4000-8000-00000000n101",
                "card_id": CARD_1,
                "recipient_ref": ALICE_HANDLE,
                "channel": "sms",
                "state": "dispatched",
            }],
            "appeals": [],
            "ride_back_asks": [
                {"ask_id": alice_ask, "card_id": CARD_1, "report_id": REP_ALICE},
                {"ask_id": bob_ask, "card_id": CARD_1, "report_id": REP_BOB},
            ],
            "timeline": [
                {
                    "seq": 601,
                    "event_id": "00000000-0000-4000-8000-00000000f601",
                    "card_id": CARD_1,
                    "literal": "redirect.contact_attempted",
                    "actor_type": "system_job",
                    "actor_ref": "member_web_surface",
                    "recorded_at": "2026-10-16T11:00:00+00:00",
                    "row_hash": "1" * 64,
                    "payload": {"surface": "member_web", "report_ref": REP_BOB},
                },
                {
                    "seq": 602,
                    "event_id": "00000000-0000-4000-8000-00000000f602",
                    "card_id": CARD_1,
                    "literal": "redirect.contact_attempted",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "recorded_at": "2026-10-16T11:01:00+00:00",
                    "row_hash": "2" * 64,
                    "payload": {"variant": "human_recorded", "by": "ops-lead", "reason": "Called third party"},
                },
                {
                    "seq": 603,
                    "event_id": "00000000-0000-4000-8000-00000000f603",
                    "card_id": CARD_1,
                    "literal": "redirect.contact_attempted",
                    "actor_type": "system_job",
                    "actor_ref": "member_web_surface",
                    "recorded_at": "2026-10-16T11:02:00+00:00",
                    "row_hash": "3" * 64,
                    "payload": {"surface": "member_web", "report_ref": REP_ALICE},
                },
                {
                    "seq": 604,
                    "event_id": "00000000-0000-4000-8000-00000000f604",
                    "card_id": CARD_1,
                    "literal": "notice.expired",
                    "actor_type": "system_job",
                    "actor_ref": "notify.lifecycle",
                    "recorded_at": "2026-10-16T11:03:00+00:00",
                    "row_hash": "4" * 64,
                    "payload": {
                        "notice_id": "00000000-0000-4000-8000-00000000n101",
                        "reached_at_end": [alice_del, bob_del, unlisted_del],
                    },
                },
                {
                    "seq": 605,
                    "event_id": "00000000-0000-4000-8000-00000000f605",
                    "card_id": CARD_1,
                    "literal": "verification.class_selected",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "recorded_at": "2026-10-16T11:04:00+00:00",
                    "row_hash": "5" * 64,
                    "payload": {"class": "ride_back", "leaf": "utility.lighting", "ask_id": bob_ask},
                },
                {
                    "seq": 606,
                    "event_id": "00000000-0000-4000-8000-00000000f606",
                    "card_id": CARD_1,
                    "literal": "verification.unobtainable",
                    "actor_type": "system_job",
                    "actor_ref": "worker.beat",
                    "recorded_at": "2026-10-16T11:05:00+00:00",
                    "row_hash": "6" * 64,
                    "payload": {
                        "ask_id": "00000000-0000-4000-8000-00000000ab99",
                        "checkpoint_id": "00000000-0000-4000-8000-00000000cc01",
                        "export_sha256": "a" * 64,
                    },
                },
            ],
        }
        out = sa.redact_subject_access_bundle(raw, requester=requester)
        by_seq = {ev["seq"]: ev for ev in out["timeline"]}
        self.assertTrue(by_seq[601].get("third_party_event_redacted"))
        self.assertEqual(by_seq[601]["payload"], {})
        self.assertTrue(by_seq[602].get("third_party_event_redacted"))
        self.assertEqual(by_seq[602]["payload"], {})
        self.assertFalse(by_seq[603].get("third_party_event_redacted", False))
        self.assertEqual(by_seq[603]["payload"]["report_ref"], REP_ALICE)
        self.assertEqual(by_seq[604]["payload"]["reached_at_end"], [alice_del])
        self.assertNotIn("ask_id", by_seq[605]["payload"])
        self.assertNotIn("ask_id", by_seq[606]["payload"])
        out_json = json.dumps(out)
        for secret in (REP_BOB, bob_del, unlisted_del, bob_ask, "00000000-0000-4000-8000-00000000ab99"):
            self.assertNotIn(secret, out_json)

        t_reached = copy.deepcopy(out)
        t_reached["timeline"][3]["payload"]["reached_at_end"].append(unlisted_del)
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(t_reached, requester=requester)

        t_ask = copy.deepcopy(out)
        t_ask["timeline"][5]["payload"]["ask_id"] = "00000000-0000-4000-8000-00000000ab99"
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(t_ask, requester=requester)

    def test_f4_eppn_and_leading_at_member_ref_preserved_without_collision(self):
        eppn = "alice.sso@example.edu"
        req_eppn = sa.RequesterIdentity.from_values(handles=(eppn,), phones=(ALICE_PHONE,))
        self.assertEqual(req_eppn.stable_member_ref, f"handle:{eppn}")
        self.assertTrue(req_eppn.matches(eppn))
        self.assertFalse(req_eppn.matches("bob.sso@example.edu"))
        raw_eppn = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": eppn,
                "verification_tier": "authenticated_member",
                "content_text": f"Logged in as {eppn}, saw bob.sso@example.edu.",
            }],
            "notices": [{
                "delivery_id": "00000000-0000-4000-8000-00000000de01",
                "notice_id": "00000000-0000-4000-8000-00000000ne01",
                "card_id": CARD_1,
                "recipient_ref": eppn,
                "channel": "sms",
                "state": "dispatched",
            }],
            "appeals": [],
            "timeline": [],
        }
        out_eppn = sa.redact_subject_access_bundle(raw_eppn, requester=req_eppn)
        self.assertIn(eppn, out_eppn["reports"][0]["content_text"])
        self.assertNotIn("bob.sso@example.edu", out_eppn["reports"][0]["content_text"])

        at_ref = "@alice"
        req_at = sa.RequesterIdentity.from_values(handles=(at_ref,), phones=(ALICE_PHONE,))
        self.assertEqual(req_at.stable_member_ref, "handle:@alice")
        self.assertTrue(req_at.matches("@alice"))
        self.assertFalse(req_at.matches("alice"))
        t0 = datetime(2026, 10, 1, 0, 0, tzinfo=timezone.utc)
        t1 = datetime(2026, 10, 5, 0, 0, tzinfo=timezone.utc)
        c_idx = {f"phone:{ALICE_PHONE}": [("@alice", t0, None)]}
        self.assertTrue(sa._endpoint_matches_requester_at(ALICE_PHONE, t1, req_at, c_idx))

    def test_f5_third_party_member_ref_colliding_with_bundle_keys_and_timeline_enums(self):
        requester = _alice_identity()
        hostile_key_refs = (
            "reports", "notices", "appeals", "timeline", "tenant_id", "seq",
            "payload", "literal", "actor_ref", "reporter_ref", "card_id",
            "content_text", "report_id", "tier", "via", "authenticated_member",
            "report_door",
        )
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "source_channel": "member_web",
                "verification_tier": "authenticated_member",
                "content_text": "Witness reports said tier authenticated_member.",
            }],
            "notices": [{
                "delivery_id": "00000000-0000-4000-8000-00000000d501",
                "notice_id": "00000000-0000-4000-8000-00000000n501",
                "card_id": CARD_1,
                "recipient_ref": ALICE_HANDLE,
                "channel": "sms",
                "state": "dispatched",
            }],
            "appeals": [],
            "timeline": [
                {
                    "seq": 701,
                    "event_id": "00000000-0000-4000-8000-00000000e701",
                    "card_id": CARD_1,
                    "literal": "report.received",
                    "actor_type": "human",
                    "actor_ref": ALICE_EMAIL,
                    "recorded_at": "2026-10-16T11:00:00+00:00",
                    "row_hash": "a" * 64,
                    "payload": {"tier": "authenticated_member", "note": "ok"},
                },
                {
                    "seq": 702,
                    "event_id": "00000000-0000-4000-8000-00000000e702",
                    "card_id": CARD_1,
                    "literal": "appeal.opened",
                    "actor_type": "human",
                    "actor_ref": f"reporter-of:{REP_ALICE}",
                    "recorded_at": "2026-10-16T11:01:00+00:00",
                    "row_hash": "b" * 64,
                    "payload": {
                        "appeal_id": "00000000-0000-4000-8000-00000000ea01",
                        "tier": "authenticated_member",
                        "via": "report_door",
                    },
                },
            ],
        }
        out = sa.redact_subject_access_bundle(
            raw, requester=requester, known_third_party_refs=hostile_key_refs
        )
        self.assertIn("reports", out)
        self.assertIn("content_text", out["reports"][0])
        self.assertEqual(out["timeline"][0]["payload"]["tier"], "authenticated_member")
        self.assertEqual(out["timeline"][1]["payload"]["via"], "report_door")
        self.assertNotIn("reports", out["reports"][0]["content_text"])
        self.assertNotIn("authenticated_member", out["reports"][0]["content_text"])

    def test_p2_defense_in_depth_marker_split_deep_html_middle_dot_glued_reporter_and_closed_enums(self):
        requester = _alice_identity()
        other_rid = "0c091ac6-2aaa-4a87-9995-001b33cb4277"
        marker_email = f"bob{sa.REDACTION_MARKER}@example.edu"
        marker_phone = "+1-" + "201-" + sa.REDACTION_MARKER + "555" + "-0188"
        deep_at = "&" + ("amp;" * 10) + "#64;"
        deep_html_email = f"charlie{deep_at}example.edu"
        mdot_1 = "bob@example\u00b7edu"
        mdot_2 = "bob \u00b7 smith [at] example \u00b7 edu"
        glued_rep = f"xreporter-of:{other_rid}"
        spaced_rep = f"reporter-of : {other_rid}"

        for label, probe in (
            ("marker_email", marker_email),
            ("marker_phone", marker_phone),
            ("deep_html_10", deep_html_email),
            ("middle_dot_direct", mdot_1),
            ("middle_dot_obf", mdot_2),
            ("glued_reporter_of", glued_rep),
            ("spaced_reporter_of", spaced_rep),
        ):
            with self.subTest(p2=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Text {probe} end.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                txt = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, txt)
                for secret in ("bob", "charlie", "0188", other_rid):
                    self.assertNotIn(secret, txt.lower())

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Text {probe} end."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

        raw_bad_enum = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "card_status": {"card_id": CARD_1, "last_sealed_literal": "bob.smith"},
                "content_text": "Clean.",
            }],
            "notices": [{
                "delivery_id": "00000000-0000-4000-8000-00000000d801",
                "notice_id": "00000000-0000-4000-8000-00000000n801",
                "card_id": CARD_1,
                "recipient_ref": ALICE_HANDLE,
                "channel": "sms",
                "state": "bob.smith",
            }],
            "appeals": [],
            "timeline": [],
        }
        out_be = sa.redact_subject_access_bundle(
            raw_bad_enum, requester=requester, known_third_party_refs=("bob.smith",)
        )
        self.assertEqual(out_be["notices"][0]["state"], sa.REDACTION_MARKER)
        self.assertEqual(out_be["reports"][0]["card_status"]["last_sealed_literal"], sa.REDACTION_MARKER)

        t_be = copy.deepcopy(out_be)
        t_be["notices"][0]["state"] = "bob.smith"
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(t_be, requester=requester, known_third_party_refs=("bob.smith",))

    def test_preopen_p0_1_bare_handle_never_steals_distinct_leading_at_third_party_records(self):
        req_bare = sa.RequesterIdentity.from_values(
            handles=("alice",), emails=(ALICE_EMAIL,), phones=(ALICE_PHONE,)
        )
        self.assertTrue(req_bare.matches("alice"))
        self.assertFalse(req_bare.matches("@alice"))
        self.assertFalse(req_bare.matches("@alice", kind="handle"))

        raw = {
            "tenant_id": T1,
            "reports": [
                {
                    "report_id": REP_ALICE,
                    "card_id": CARD_1,
                    "reporter_ref": "alice",
                    "verification_tier": "authenticated_member",
                    "content_text": "Bare alice own report.",
                },
                {
                    "report_id": REP_BOB,
                    "card_id": CARD_1,
                    "reporter_ref": "@alice",
                    "verification_tier": "authenticated_member",
                    "content_text": "AT_ALICE_THIRD_PARTY_SECRET",
                },
            ],
            "notices": [
                {
                    "delivery_id": "00000000-0000-4000-8000-00000000da91",
                    "notice_id": "00000000-0000-4000-8000-00000000na91",
                    "card_id": CARD_1,
                    "recipient_ref": "@alice",
                    "channel": "sms",
                    "state": "dispatched",
                },
            ],
            "appeals": [],
            "restore_reach_tasks": [
                {"task_id": "00000000-0000-4000-8000-00000000ta91", "member_ref": "@alice"},
            ],
            "timeline": [
                {
                    "seq": 801,
                    "event_id": "00000000-0000-4000-8000-00000000e801",
                    "card_id": CARD_1,
                    "literal": "restore_reach.resolved",
                    "actor_type": "human",
                    "actor_ref": "ops-lead",
                    "recorded_at": "2026-10-16T11:00:00+00:00",
                    "row_hash": "a" * 64,
                    "payload": {
                        "task_id": "00000000-0000-4000-8000-00000000ta91",
                        "member_ref": "@alice",
                        "note": "AT_ALICE_RR_SECRET",
                    },
                },
                {
                    "seq": 802,
                    "event_id": "00000000-0000-4000-8000-00000000e802",
                    "card_id": CARD_1,
                    "literal": "delivery.state_changed",
                    "actor_type": "system_job",
                    "actor_ref": "notify.send",
                    "recorded_at": "2026-10-16T11:01:00+00:00",
                    "row_hash": "b" * 64,
                    "payload": {
                        "delivery_id": "00000000-0000-4000-8000-00000000da91",
                        "member_ref": "@alice",
                        "to": "dispatched",
                        "detail": "AT_ALICE_DELIVERY_SECRET",
                    },
                },
            ],
        }
        out = sa.redact_subject_access_bundle(raw, requester=req_bare)
        out_json = json.dumps(out)
        self.assertEqual(len(out["reports"]), 1)
        self.assertEqual(out["notices"], [])
        for secret in ("AT_ALICE_THIRD_PARTY_SECRET", "AT_ALICE_RR_SECRET", "AT_ALICE_DELIVERY_SECRET"):
            self.assertNotIn(secret, out_json)
        self.assertTrue(all(ev.get("third_party_event_redacted") for ev in out["timeline"]))

    def test_preopen_p0_2_marker_bridged_benign_no_dos_and_encoded_smuggling_caught(self):
        requester = _alice_identity()
        benign_cases = [
            ("slash_spaced", "Codes 12345 / bob@example.edu / 67890"),
            ("slash_tight", "Codes 12345/bob@example.edu/67890"),
            ("dash_spaced", "ID 55501 - bob@example.edu - 55588"),
            ("ref_slash_spaced", "ID 55501 / bob.smith / 55588"),
        ]
        for label, text in benign_cases:
            with self.subTest(benign=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": text,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(
                    raw, requester=requester, known_third_party_refs=("bob.smith",)
                )
                out_txt = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, out_txt)
                self.assertNotIn("bob", out_txt.lower())

        enc_email = f"charlie&com{sa.REDACTION_MARKER}mat;example.edu"
        enc_phone = "+" + "44" + "%20" + sa.REDACTION_MARKER + "20%20" + "7946" + "%20" + "0188"
        for label, probe in (("enc_html_marker", enc_email), ("enc_pct_phone_marker", enc_phone)):
            with self.subTest(encoded_marker=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Smuggled {probe} end.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                out_txt = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, out_txt)
                self.assertNotIn("charlie", out_txt.lower())
                self.assertNotIn("7946", out_txt)
                self.assertNotIn("0188", out_txt)

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Smuggled {probe} end."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_preopen_p1_3_closed_schema_enum_values_cover_all_real_schema_enums(self):
        requester = _alice_identity()
        hostile_enum_refs = (
            "receipt", "verified",
            "covered", "should_have_been", "correctly_not_covered",
            "record_expired", "handling_stands", "handling_was_wrong",
            "proofing_needed",
            "coordinator_relay", "campus_email", "outage_page", "perception_self_report",
            "operator", "default", "dispatch_expired", "pending_approval",
        )
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "source_channel": "coordinator_relay",
                "verification_tier": "authenticated_member",
                "shield_level": "default",
                "content_text": "Witness receipt said coordinator_relay.",
            }],
            "notices": [{
                "delivery_id": "00000000-0000-4000-8000-00000000de91",
                "notice_id": "00000000-0000-4000-8000-00000000ne91",
                "card_id": CARD_1,
                "recipient_ref": ALICE_HANDLE,
                "channel": "sms",
                "state": "dispatch_expired",
            }],
            "appeals": [{
                "appeal_id": "00000000-0000-4000-8000-00000000ae91",
                "card_id": CARD_1,
                "opened_by": f"reporter-of:{REP_ALICE}",
                "verification_tier": "authenticated_member",
                "via": "receipt",
                "state": "answered",
                "answer_class": "handling_was_wrong",
                "concerns": {"note": "Clean."},
            }],
            "timeline": [{
                "seq": 850,
                "event_id": "00000000-0000-4000-8000-00000000e850",
                "card_id": CARD_1,
                "literal": "appeal.opened",
                "actor_type": "human",
                "actor_ref": f"reporter-of:{REP_ALICE}",
                "recorded_at": "2026-10-16T11:00:00+00:00",
                "row_hash": "c" * 64,
                "payload": {
                    "appeal_id": "00000000-0000-4000-8000-00000000ae91",
                    "tier": "authenticated_member",
                    "via": "receipt",
                },
            }],
        }
        out = sa.redact_subject_access_bundle(
            raw, requester=requester, known_third_party_refs=hostile_enum_refs
        )
        self.assertEqual(out["reports"][0]["source_channel"], "coordinator_relay")
        self.assertEqual(out["reports"][0]["verification_tier"], "authenticated_member")
        self.assertEqual(out["reports"][0]["shield_level"], "default")
        self.assertEqual(out["notices"][0]["state"], "dispatch_expired")
        self.assertEqual(out["appeals"][0]["via"], "receipt")
        self.assertEqual(out["appeals"][0]["answer_class"], "handling_was_wrong")
        self.assertEqual(out["timeline"][0]["payload"]["via"], "receipt")
        self.assertEqual(out["timeline"][0]["payload"]["tier"], "authenticated_member")
        self.assertNotIn("receipt", out["reports"][0]["content_text"])
        self.assertNotIn("coordinator_relay", out["reports"][0]["content_text"])
        self.assertTrue({"receipt", "verified"} <= sa._CLOSED_SCHEMA_ENUM_VALUES["via"])
        self.assertTrue(
            {"covered", "should_have_been", "correctly_not_covered",
             "record_expired", "handling_stands", "handling_was_wrong",
             "proofing_needed", "answered_after_proof", "not_proved", "not_a_record_request"}
            <= sa._CLOSED_SCHEMA_ENUM_VALUES["answer_class"]
        )
        self.assertTrue(
            {"coordinator_relay", "campus_email", "outage_page", "perception_self_report"}
            <= sa._CLOSED_SCHEMA_ENUM_VALUES["source_channel"]
        )
        self.assertTrue({"operator", "coordinator_relay"} <= sa._CLOSED_SCHEMA_ENUM_VALUES["verification_tier"])
        self.assertIn("default", sa._CLOSED_SCHEMA_ENUM_VALUES["shield_level"])
        self.assertTrue({"dispatch_expired", "pending_approval"} <= sa._CLOSED_SCHEMA_ENUM_VALUES["state"])

    def test_preopen_r2_multi_marker_runs_punct_flanked_phones_and_safe_marker_sentinel(self):
        requester = _alice_identity()
        m = sa.REDACTION_MARKER
        m2 = m * 2
        m3 = m * 3
        other_rid = "22222222-2222-2222-2222-222222222222"

        attack_probes = [
            ("x3_obf_email", f"charlie{m3}[at]example.edu"),
            ("x3_html_email", f"charlie&com{m3}mat;example.edu"),
            ("x3_pct_phone", "+" + "44" + "%20" + m3 + "20%20" + "7946" + "%20" + "0188"),
            ("x3_known_ref", f"bob{m3}.smith"),
            ("x3_nanp_phone", "+1-" + "201-" + m3 + "555" + "-0188"),
            ("x2_reporter_of", f"reporter-{m2}of:{other_rid}"),
            ("x3_reporter_of", f"reporter-{m3}of:{other_rid}"),
            ("punct_uk_dash", "+" + "44-" + m + "-20-" + "7946" + "-" + "0188"),
            ("punct_uk_paren", "(+" + "44)" + m + "(20)" + "7946" + "0188"),
            ("punct_us_dash", "+1-" + "201-" + m + "-" + "555" + "-0188"),
        ]
        for label, probe in attack_probes:
            with self.subTest(attack=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Start {probe} end.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(
                    raw, requester=requester, known_third_party_refs=("bob.smith",)
                )
                txt = out["reports"][0]["content_text"]
                self.assertIn(m, txt)
                for secret in ("charlie", "bob", "7946", "0188", other_rid):
                    self.assertNotIn(secret, txt.lower())

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Start {probe} end."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(
                        tampered, requester=requester, known_third_party_refs=("bob.smith",)
                    )

        benign_rep = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": f"The reporter - bob@example.edu of:{other_rid}",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_b = sa.redact_subject_access_bundle(benign_rep, requester=requester)
        self.assertEqual(
            out_b["reports"][0]["content_text"],
            f"The reporter - {m} of:{other_rid}",
        )

    def test_preopen_r3_encoded_marker_smuggling_and_safe_marker_sentinel_collision_no_dos(self):
        requester = _alice_identity()
        other_rid = "22222222-2222-2222-2222-222222222222"
        html_m = "&#91;REDACTED_THIRD_PARTY&#93;"
        named_m = "&lsqb;REDACTED_THIRD_PARTY&rsqb;"
        pct_m = "%5BREDACTED_THIRD_PARTY%5D"
        dbl_html_m = "&amp;#91;REDACTED_THIRD_PARTY&amp;#93;"
        dbl_pct_m = "%255BREDACTED_THIRD_PARTY%255D"
        fw_m = "\uff3bREDACTED_THIRD_PARTY\uff3d"

        encoded_marker_probes = [
            ("html_obf_email", f"Email charlie{html_m}[at]example.edu"),
            ("named_obf_email", f"Email charlie{named_m}[at]example.edu"),
            ("dbl_html_obf_email", f"Email charlie{dbl_html_m}[at]example.edu"),
            ("fw_obf_email", f"Email charlie{fw_m}[at]example.edu"),
            ("html_uk_phone", "Call +" + "44" + html_m + "20 " + "7946 " + "0188"),
            ("pct_uk_phone", "Call +" + "44" + pct_m + "20 " + "7946 " + "0188"),
            ("dbl_pct_uk_phone", "Call +" + "44" + dbl_pct_m + "20 " + "7946 " + "0188"),
            ("html_known_ref", f"See bob{html_m}.smith"),
            ("pct_known_ref", f"See bob{pct_m}.smith"),
            ("html_reporter_of", f"Ref reporter-{html_m}of:{other_rid}"),
            ("pct_reporter_of", f"Ref reporter-{pct_m}of:{other_rid}"),
        ]
        for label, probe in encoded_marker_probes:
            with self.subTest(enc_marker=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": probe,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(
                    raw, requester=requester, known_third_party_refs=("bob.smith",)
                )
                txt = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, txt)
                for secret in ("charlie", "bob", "7946", "0188", other_rid):
                    self.assertNotIn(secret, txt.lower())

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = probe
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(
                        tampered, requester=requester, known_third_party_refs=("bob.smith",)
                    )

        # P1: Third-party member_refs colliding with internal sentinel words ('safe_marker', 'own_email', etc.)
        # MUST NOT DoS-crash clean handovers!
        raw_sentinel = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": f"Own {ALICE_EMAIL}, saw bob@example.edu near door.",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_s = sa.redact_subject_access_bundle(
            raw_sentinel,
            requester=requester,
            known_third_party_refs=("safe_marker", "own_email", "own_phone", "own_handle"),
        )
        self.assertIn(ALICE_EMAIL, out_s["reports"][0]["content_text"])
        self.assertIn(sa.REDACTION_MARKER, out_s["reports"][0]["content_text"])
        self.assertNotIn("bob@example.edu", out_s["reports"][0]["content_text"])

    def test_sidekick_r1_f1_no_redos_or_quadratic_backtracking_in_email_regexes(self):
        requester = _alice_identity()
        adversarial_inputs = (
            ("dot_repeat_60", "a." * 60 + "!"),
            ("pct2e_repeat_60", "a%2e" * 60 + "!"),
            ("pct25_repeat_1500", "%25" * 1500 + "!"),
            ("alpha_repeat_8000", "a" * 8000 + "!"),
        )
        for label, payload in adversarial_inputs:
            with self.subTest(direct_regex=label):
                t0 = time.perf_counter()
                sa._EMAIL_RE.findall(payload)
                sa._PCT_EMAIL_RE.findall(payload)
                sa._OBFUSCATED_EMAIL_RE.findall(payload)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertLess(
                    elapsed_ms,
                    100.0,
                    f"Direct email regexes exceeded 100ms budget on {label}: {elapsed_ms:.1f}ms",
                )

            with self.subTest(e2e_redact=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": payload,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                t0 = time.perf_counter()
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertLess(
                    elapsed_ms,
                    100.0,
                    f"End-to-end redact_subject_access_bundle exceeded 100ms on {label}: {elapsed_ms:.1f}ms",
                )
                self.assertEqual(out["reports"][0]["content_text"], payload)

        # Positive sanity: disjoint local-part & lookbehind still catch obfuscated emails
        for label, obf in (
            ("double_dot_prefix", "x..bob [at] example [dot] edu"),
            ("stray_pct_prefix", "x%bob [at] example [dot] edu"),
            ("pct2e_local", "bob%2ejones [at] example [dot] edu"),
            ("dot_local", "bob.jones [at] example [dot] edu"),
        ):
            with self.subTest(obf_positive=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Reach {obf} now.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                self.assertNotIn("bob", out["reports"][0]["content_text"].lower())
                self.assertIn(sa.REDACTION_MARKER, out["reports"][0]["content_text"])

    def test_sidekick_r1_f2_unicode_default_ignorable_cn_and_pua_co_caught(self):
        requester = _alice_identity()
        other_rid = "22222222-2222-2222-2222-222222222222"
        probes = [
            # Raw PUA U+E000..U+E005 (including exact internal sentinel codepoints)
            ("raw_pua_e000_nanp", "201" + "-\ue000" + "555" + "-0188"),
            ("raw_pua_e001_e164", "+" + "44\ue00120" + "7946" + "0188"),
            ("raw_pua_e002_obf_email", "charlie\ue002[at]example.edu"),
            ("raw_pua_e003_known_ref", "bob\ue003.smith"),
            ("raw_pua_e004_reporter_of", f"reporter-\ue004of:{other_rid}"),
            ("raw_pua_e005_tel_uri", "t\ue005el:" + "555" + "-0188"),
            # HTML-encoded & percent-encoded PUA
            ("html_pua_e000_nanp", "201" + "-&#xe000;" + "555" + "-0188"),
            ("html_pua_e000_email", "charlie&#xe000;@example.edu"),
            ("pct_pua_e000_nanp", "201" + "-%EE%80%80" + "555" + "-0188"),
            ("pct_pua_e000_known_ref", "bob%EE%80%80.smith"),
            # Plane 15 PUA (Co)
            ("plane15_pua_email", "charlie\U000f0000[at]example.edu"),
            # Unicode Default_Ignorable Cn: U+E01F0, U+FFF0, U+FFF8, U+2065, U+E0000
            ("cn_e01f0_nanp", "201" + "-\U000e01f0" + "555" + "-0188"),
            ("cn_e01f0_e164", "+" + "44\U000e01f020" + "7946" + "0188"),
            ("cn_e01f0_obf_email", "charlie\U000e01f0[at]example.edu"),
            ("cn_e01f0_known_ref", "bob\U000e01f0.smith"),
            ("cn_e01f0_reporter_of", f"reporter-\U000e01f0of:{other_rid}"),
            ("cn_e01f0_tel_uri", "t\U000e01f0el:" + "555" + "-0188"),
            ("cn_fff0_nanp", "201" + "-\ufff0" + "555" + "-0188"),
            ("cn_fff8_email", "charlie\ufff8[at]example.edu"),
            ("cn_2065_known_ref", "bob\u2065.smith"),
            ("cn_e0000_reporter_of", f"reporter-\U000e0000of:{other_rid}"),
            ("html_cn_e01f0_tel", "t&#xE01F0;el:" + "555" + "-0188"),
        ]
        for label, probe in probes:
            with self.subTest(probe=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"See {probe} here.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(
                    raw, requester=requester, known_third_party_refs=("bob.smith",)
                )
                txt = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, txt)
                for secret in ("charlie", "bob", "7946", "0188", other_rid):
                    self.assertNotIn(secret, txt.lower())

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"See {probe} here."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(
                        tampered, requester=requester, known_third_party_refs=("bob.smith",)
                    )

    def test_sidekick_r1_f3_hostile_member_ref_colliding_with_payload_keys_or_page_enums_no_dos(self):
        requester = _alice_identity()
        own_del_id = "00000000-0000-4000-8000-00000000de92"
        own_aid = "00000000-0000-4000-8000-00000000ae92"
        own_task_id = "00000000-0000-4000-8000-000000007a92"
        page_esc_id = "00000000-0000-4000-8000-00000000fa91"
        page_em_id = "00000000-0000-4000-8000-00000000fa92"
        page_app_id = "00000000-0000-4000-8000-00000000fa93"
        page_rr_id = "00000000-0000-4000-8000-00000000fa94"

        hostile_refs = (
            "member_ref",
            "recipient_ref",
            "person_ref",
            "endpoint",
            "to_state",
            "concerns",
            "escalation_task",
            "emergency_handoff",
            "appeal_unanswered",
            "restore_reach_high_need",
            "high_need_unreached",
        )
        raw = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": "Witness member_ref mentioned escalation_task and high_need_unreached.",
            }],
            "notices": [{
                "delivery_id": own_del_id,
                "notice_id": "00000000-0000-4000-8000-00000000ne92",
                "card_id": CARD_1,
                "recipient_ref": ALICE_HANDLE,
                "endpoint": ALICE_PHONE,
                "channel": "sms",
                "state": "carrier_delivered",
            }],
            "appeals": [{
                "appeal_id": own_aid,
                "card_id": CARD_1,
                "opened_by": f"reporter-of:{REP_ALICE}",
                "verification_tier": "authenticated_member",
                "via": "receipt",
                "state": "opened",
                "concerns": {"note": "Clean."},
            }],
            "timeline": [
                {
                    "seq": 901,
                    "event_id": "00000000-0000-4000-8000-00000000e901",
                    "card_id": CARD_1,
                    "literal": "restore_reach.opened",
                    "actor_type": "system_job",
                    "actor_ref": "system",
                    "recorded_at": "2026-10-16T11:00:00+00:00",
                    "row_hash": "d" * 64,
                    "payload": {
                        "member_ref": ALICE_HANDLE,
                        "task_id": own_task_id,
                    },
                },
                {
                    "seq": 902,
                    "event_id": "00000000-0000-4000-8000-00000000e902",
                    "card_id": CARD_1,
                    "literal": "delivery.state_changed",
                    "actor_type": "system_job",
                    "actor_ref": "system",
                    "recorded_at": "2026-10-16T11:01:00+00:00",
                    "row_hash": "e" * 64,
                    "payload": {
                        "delivery_id": own_del_id,
                        "recipient_ref": ALICE_HANDLE,
                        "person_ref": ALICE_HANDLE,
                        "endpoint": ALICE_PHONE,
                        "from_state": "queued",
                        "to_state": "carrier_delivered",
                    },
                },
                {
                    "seq": 903,
                    "event_id": "00000000-0000-4000-8000-00000000e903",
                    "card_id": CARD_1,
                    "literal": "appeal.opened",
                    "actor_type": "human",
                    "actor_ref": f"reporter-of:{REP_ALICE}",
                    "recorded_at": "2026-10-16T11:02:00+00:00",
                    "row_hash": "f" * 64,
                    "payload": {
                        "appeal_id": own_aid,
                        "tier": "authenticated_member",
                        "via": "receipt",
                        "concerns": {"note": "Clean."},
                    },
                },
                {
                    "seq": 904,
                    "event_id": "00000000-0000-4000-8000-00000000e904",
                    "card_id": CARD_1,
                    "literal": "page.sent",
                    "actor_type": "system_job",
                    "actor_ref": "system",
                    "recorded_at": "2026-10-16T11:03:00+00:00",
                    "row_hash": "1" * 64,
                    "payload": {
                        "page_id": page_esc_id,
                        "subject_kind": "escalation_task",
                        "subject_id": "00000000-0000-4000-8000-00000000ec01",
                    },
                },
                {
                    "seq": 905,
                    "event_id": "00000000-0000-4000-8000-00000000e905",
                    "card_id": CARD_1,
                    "literal": "page.sent",
                    "actor_type": "system_job",
                    "actor_ref": "system",
                    "recorded_at": "2026-10-16T11:04:00+00:00",
                    "row_hash": "2" * 64,
                    "payload": {
                        "page_id": page_em_id,
                        "subject_kind": "emergency_handoff",
                        "subject_id": "00000000-0000-4000-8000-00000000ec02",
                    },
                },
                {
                    "seq": 906,
                    "event_id": "00000000-0000-4000-8000-00000000e906",
                    "card_id": CARD_1,
                    "literal": "page.sent",
                    "actor_type": "system_job",
                    "actor_ref": "system",
                    "recorded_at": "2026-10-16T11:05:00+00:00",
                    "row_hash": "3" * 64,
                    "payload": {
                        "page_id": page_app_id,
                        "subject_kind": "appeal_unanswered",
                        "subject_id": own_aid,
                    },
                },
                {
                    "seq": 907,
                    "event_id": "00000000-0000-4000-8000-00000000e907",
                    "card_id": CARD_1,
                    "literal": "page.sent",
                    "actor_type": "system_job",
                    "actor_ref": "system",
                    "recorded_at": "2026-10-16T11:06:00+00:00",
                    "row_hash": "4" * 64,
                    "payload": {
                        "page_id": page_rr_id,
                        "subject_kind": "restore_reach_high_need",
                        "subject_id": own_task_id,
                        "class": "high_need_unreached",
                    },
                },
            ],
        }
        out = sa.redact_subject_access_bundle(
            raw, requester=requester, known_third_party_refs=hostile_refs
        )
        self.assertEqual(out["timeline"][0]["payload"]["member_ref"], ALICE_HANDLE)
        self.assertEqual(out["timeline"][1]["payload"]["to_state"], "carrier_delivered")
        self.assertIn("concerns", out["timeline"][2]["payload"])
        self.assertEqual(out["timeline"][3]["payload"]["subject_kind"], "escalation_task")
        self.assertEqual(out["timeline"][4]["payload"]["subject_kind"], "emergency_handoff")
        self.assertEqual(out["timeline"][5]["payload"]["subject_kind"], "appeal_unanswered")
        self.assertEqual(out["timeline"][6]["payload"]["subject_kind"], "restore_reach_high_need")
        self.assertEqual(out["timeline"][6]["payload"]["class"], "high_need_unreached")
        # In free-text prose, hostile refs are STILL redacted!
        txt = out["reports"][0]["content_text"]
        self.assertNotIn("member_ref", txt)
        self.assertNotIn("escalation_task", txt)
        self.assertNotIn("high_need_unreached", txt)

        # Non-vacuity: an arbitrary third-party ref in page.sent `class` is STILL rejected!
        tampered = copy.deepcopy(out)
        tampered["timeline"][3]["payload"]["class"] = "bob.smith"
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(
                tampered, requester=requester, known_third_party_refs=("bob.smith",)
            )

    def test_sidekick_r1_f4_schema_valid_requester_at_handles_and_redaction_marker_handle(self):
        # Part A: requester member_ref carrying '@' outside email/handle regexes
        for req_handle, third_party_handle in (
            ("alice@CAMPUS", "bob@CAMPUS"),
            ("@a", "@b"),
            ("a@b.c", "x@y.z"),
            ("alice@", "bob@"),
        ):
            with self.subTest(requester_handle=req_handle):
                requester = sa.RequesterIdentity.from_values(handles=(req_handle,))
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": req_handle,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Filed by {req_handle}, saw {third_party_handle} nearby.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [{
                        "seq": 910,
                        "event_id": "00000000-0000-4000-8000-00000000e910",
                        "card_id": CARD_1,
                        "literal": "report.received",
                        "actor_type": "human",
                        "actor_ref": req_handle,
                        "recorded_at": "2026-10-16T11:00:00+00:00",
                        "row_hash": "a" * 64,
                        "payload": {"tier": "authenticated_member", "report_id": REP_ALICE},
                    }],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                self.assertIn(req_handle, out["reports"][0]["content_text"])
                self.assertIn(sa.REDACTION_MARKER, out["reports"][0]["content_text"])
                self.assertNotIn(third_party_handle, out["reports"][0]["content_text"])

                # Tampering third-party '@' handle back MUST fail closed
                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Filed by {req_handle}, saw {third_party_handle} nearby."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

        # Part B: requester member_ref equal to REDACTION_MARKER
        marker_req = sa.RequesterIdentity.from_values(handles=(sa.REDACTION_MARKER,))
        raw_marker = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": sa.REDACTION_MARKER,
                "verification_tier": "authenticated_member",
                "content_text": f"Own handle {sa.REDACTION_MARKER}, saw bob@example.edu.",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [
                {
                    "seq": 911,
                    "event_id": "00000000-0000-4000-8000-00000000e911",
                    "card_id": CARD_1,
                    "literal": "report.received",
                    "actor_type": "human",
                    "actor_ref": sa.REDACTION_MARKER,
                    "recorded_at": "2026-10-16T11:00:00+00:00",
                    "row_hash": "a" * 64,
                    "payload": {"tier": "authenticated_member", "report_id": REP_ALICE},
                },
                {
                    "seq": 912,
                    "event_id": "00000000-0000-4000-8000-00000000e912",
                    "card_id": CARD_1,
                    "literal": "report.received",
                    "actor_type": "human",
                    "actor_ref": BOB_HANDLE,
                    "recorded_at": "2026-10-16T11:01:00+00:00",
                    "row_hash": "b" * 64,
                    "payload": {"tier": "authenticated_member", "report_id": REP_BOB},
                },
            ],
        }
        out_m = sa.redact_subject_access_bundle(raw_marker, requester=marker_req)
        self.assertEqual(out_m["timeline"][0]["payload"]["report_id"], REP_ALICE)
        self.assertEqual(out_m["timeline"][1]["payload"], {})
        self.assertTrue(out_m["timeline"][1]["third_party_event_redacted"])

        # True third-party redacted event tampered with non-empty payload MUST still fail closed
        tampered_tp = copy.deepcopy(out_m)
        tampered_tp["timeline"][1]["payload"] = {"leaked": "1"}
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered_tp, requester=marker_req)

        # Normal requester: actor_ref == REDACTION_MARKER with non-empty payload (even without flag) fails closed
        normal_req = _alice_identity()
        tampered_norm = {
            "bundle_version": sa.BUNDLE_VERSION,
            "tenant_id": T1,
            "reports": [],
            "notices": [],
            "appeals": [],
            "timeline": [{
                "seq": 913,
                "event_id": "00000000-0000-4000-8000-00000000e913",
                "card_id": CARD_1,
                "literal": "report.received",
                "actor_type": "human",
                "actor_ref": sa.REDACTION_MARKER,
                "row_hash": "c" * 64,
                "payload": {"leaked": "x"},
            }],
        }
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered_norm, requester=normal_req)

    def test_sidekick_r1_f5_national_phones_single_digit_runs_nfkc_and_underscore_tel(self):
        requester = _alice_identity()
        probes = [
            ("jp_nl_2_8_dash", "03" + "-" + "5550" + "1999"),
            ("nl_2_8_space", "06" + " " + "5550" + "1999"),
            ("ch_3_3_2_2", "044" + " " + "555" + " " + "01" + " " + "99"),
            ("de_4_3_2_2", "0221" + "-" + "555" + "-" + "01" + "-" + "99"),
            ("de_3_2_2_2_2", "030" + " " + "55" + " " + "01" + " " + "88" + " " + "99"),
            ("single_digit_dots", ".".join("2015" + "550188")),
            ("single_digit_dashes", "-".join("2015" + "550188")),
            ("nfkc_digit_full_stop_fictional", "\u24890\u2488-\u248c\u248c\u248c-0\u2488\u2490\u2490"),
            ("nfkc_digit_full_stop_non555", "\u24890\u2488-\u2489\u248a\u248b-\u248c\u248d\u248e\u248f"),
            ("nfkc_digit_full_stop_compact", "\u2489\u2488\u2489\u248c\u248c\u248c\u2488\u2489\u2490\u2490"),
            ("underscore_glued_tel", "href_" + "tel:" + "03" + "-" + "5550" + "1999"),
        ]
        for label, probe in probes:
            with self.subTest(phone_probe=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Call {probe} now.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                txt = out["reports"][0]["content_text"]
                self.assertIn(sa.REDACTION_MARKER, txt)
                self.assertFalse(any(ch.isdigit() for ch in txt), f"Digits leaked in {label}: {txt!r}")
                if not label.startswith("nfkc_digit_full_stop"):
                    self.assertEqual(txt, f"Call {sa.REDACTION_MARKER} now.")

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Call {probe} now."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

        # Safe tokens MUST NOT false-positive
        safe_text = (
            "Ref 00000000-0000-4000-8000-000000000099 digest "
            + ("ab" * 32)
            + " at 2026-10-16T11:00:00.123456Z host 192.168.10.20 / 192.168.100.200 "
            + "hotel: lobby motel: room 4"
        )
        raw_safe = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": safe_text,
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_safe = sa.redact_subject_access_bundle(raw_safe, requester=requester)
        self.assertEqual(out_safe["reports"][0]["content_text"], safe_text)

    def test_sidekick_r1_f6_defense_in_depth_all_five_items(self):
        requester = _alice_identity()
        m = sa.REDACTION_MARKER

        # 6.1 Marker-bridged stray '@' token (`bob&#6[REDACTED_THIRD_PARTY]4;campus-intranet`)
        probe_61 = f"bob&#6{m}4;campus-intranet"
        raw_61 = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": f"See {probe_61} end.",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_61 = sa.redact_subject_access_bundle(raw_61, requester=requester)
        self.assertNotIn("bob", out_61["reports"][0]["content_text"].lower())
        self.assertNotIn("campus-intranet", out_61["reports"][0]["content_text"].lower())
        tampered_61 = copy.deepcopy(out_61)
        tampered_61["reports"][0]["content_text"] = f"See {probe_61} end."
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered_61, requester=requester)

        # 6.2 One-sided space adjacent to bridge-attached markers leaves no fragments
        one_sided_probes = (
            ("right_space_domain", f"bob@exam{m} ple.edu", ("bob", "ple.edu")),
            ("left_space_domain", f"bob@exam {m}ple.edu", ("bob", "ple.edu")),
            ("right_space_phone", "201-" + "55" + m + " 5-" + "0188", ("201", "0188")),
            ("left_space_phone", "201-" + "55 " + m + "5-" + "0188", ("201", "0188")),
        )
        for label, probe, forbidden_frags in one_sided_probes:
            with self.subTest(one_sided=label):
                raw_os = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Start {probe} end.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out_os = sa.redact_subject_access_bundle(raw_os, requester=requester)
                txt_os = out_os["reports"][0]["content_text"]
                self.assertIn(m, txt_os)
                for frag in forbidden_frags:
                    self.assertNotIn(frag, txt_os.lower())
                tampered_os = copy.deepcopy(out_os)
                tampered_os["reports"][0]["content_text"] = f"Start {probe} end."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered_os, requester=requester)

        # 6.3 Cap fractional seconds in _SAFE_TOKEN_RE to 1..9 digits (no 10-digit phone smuggling)
        smuggled_ts = "2026-10-16T11:00:00." + "201" + "555" + "0188" + "Z"
        valid_ns_ts = "2026-10-16T11:00:00.123456789Z"
        raw_63 = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": f"Smuggled {smuggled_ts} valid {valid_ns_ts}",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_63 = sa.redact_subject_access_bundle(raw_63, requester=requester)
        self.assertNotIn("0188", out_63["reports"][0]["content_text"])
        self.assertIn(valid_ns_ts, out_63["reports"][0]["content_text"])
        tampered_63 = copy.deepcopy(out_63)
        tampered_63["reports"][0]["content_text"] = f"Smuggled {smuggled_ts} valid {valid_ns_ts}"
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered_63, requester=requester)

        # 6.4 Skip known_refs inside ISO-8601 timestamps (short numeric ref "2026" must not corrupt received_at)
        raw_64 = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "received_at": "2026-10-16T11:00:00+00:00",
                "content_text": "User 2026 met me at 2026-10-16T11:00:00+00:00.",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_64 = sa.redact_subject_access_bundle(
            raw_64, requester=requester, known_third_party_refs=("2026",)
        )
        self.assertEqual(out_64["reports"][0]["received_at"], "2026-10-16T11:00:00+00:00")
        self.assertEqual(
            out_64["reports"][0]["content_text"],
            f"User {m} met me at 2026-10-16T11:00:00+00:00.",
        )

        # 6.5 CJK brackets 【at】 / 【dot】 in _OBF_AT / _OBF_DOT
        cjk_third_party = "bob\u3010at\u3011example\u3010dot\u3011edu"
        cjk_own = "alice.504 \u3010at\u3011 example \u3010dot\u3011 edu"
        raw_65 = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": f"Own {cjk_own} and third {cjk_third_party} end.",
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_65 = sa.redact_subject_access_bundle(raw_65, requester=requester)
        self.assertIn(cjk_own, out_65["reports"][0]["content_text"])
        self.assertNotIn("bob", out_65["reports"][0]["content_text"].lower())
        self.assertIn(m, out_65["reports"][0]["content_text"])
        tampered_65 = copy.deepcopy(out_65)
        tampered_65["reports"][0]["content_text"] = f"Third {cjk_third_party} end."
        with self.assertRaises(sa.RedactionVerificationError):
            sa.verify_bundle_clean(tampered_65, requester=requester)

    def test_sidekick_r2_delta_p0_polynomial_and_cubic_dos_all_under_100ms(self):
        requester = _alice_identity()
        dos_probes = (
            ("p0_1a_cubic_phone_span", "01 " * 1000 + "!"),
            ("p0_1b_spaced_phone_ws", "2 0 1" + " " * 5000 + "!"),
            ("p0_1b_plus_ws_10k", "+" + " " * 10000 + "!"),
            ("p0_1b_natl_paren_ws", "(01)" + " " * 5000 + "!"),
            ("p0_1b_reporter_of_ws", "reporter" + " " * 5000 + "!"),
            ("p0_1c_obf_bracket_dot", "a [dot] " * 1000 + "a!"),
            ("p0_1c_obf_cjk_dot", "a\u3010dot\u3011" * 1000 + "a!"),
            ("p0_1c_obf_html_dot", "a&#46;" * 1000 + "!"),
            ("p0_1c_obf_mid_dot", "a\u00b7" * 1000 + "a!"),
            ("p0_1c_obf_word_dot", "a" + " dot " * 1000 + "!"),
            ("p0_1c_obf_domain_dot", "a@b" + " [dot] c" * 500 + "!"),
        )
        for label, payload in dos_probes:
            with self.subTest(dos_probe=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": payload,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                t0 = time.perf_counter()
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertLess(
                    elapsed_ms,
                    100.0,
                    f"End-to-end redact_subject_access_bundle exceeded 100ms on {label}: {elapsed_ms:.1f}ms",
                )
                self.assertEqual(len(out["reports"]), 1)

    def test_sidekick_r2_delta_p1_nfkc_punctuated_digits_separators_and_de_mobile(self):
        requester = _alice_identity()
        probes = (
            # P1-5a: NFKC digit-full-stop (U+2488..U+2490)
            ("5a_uk_fullstop", "0\u24890 \u248e\u2490\u248b\u248d 0\u2488" + "88"),
            ("5a_intl_uk_fullstop", "+\u248b\u248b \u24890 \u248e\u2490\u248b\u248d 0\u2488" + "88"),
            ("5a_paren_nanp_fullstop", "(\u24890\u2488) \u248c\u248c\u248c-0\u2488" + "88"),
            ("5a_plus1_nanp_fullstop", "+\u2488 \u24890\u2488 \u248c\u248c\u248c 0\u2488" + "88"),
            ("5a_jp_fullstop", "0\u248a-\u248c\u248c\u248c0\u2488\u2490\u2490\u2490"),
            ("5a_html_fullstop", "0&#x2489;0 " + "7946" + " 0188"),
            ("5a_dingbat_circled", "\u27770\u2776-\u277a\u277a\u277a-0\u2776" + "88"),
            # P1-5b: NFKC parenthesized digits (U+2474..U+247C) & literal already-decomposed
            ("5b_raw_paren_nanp", "\u24750\u2474-\u2478\u2478\u2478-0\u2474" + "88"),
            ("5b_raw_paren_uk", "0\u24750-\u247a\u247c\u2477\u2479-0\u2474" + "88"),
            ("5b_literal_paren_nanp", "(2)0(1)-(5)(5)(5)-0(1)" + "88"),
            ("5b_literal_paren_uk", "0(2)0-(7)(9)(4)(6)-0(1)" + "88"),
            # P1-5c: Single-digit '/', '_', ':' separated non-555-01xx phones
            ("5c_slash_single_digits", "/".join("020794" + "60188")),
            ("5c_underscore_single_digits", "_".join("020794" + "60188")),
            ("5c_colon_single_digits", ":".join("020794" + "60188")),
            # P1-5d: German 4+2+2+2+2 national mobile
            ("5d_de_4_2_2_2_2_mobile", "0171" + " 55 " + "50 " + "18 " + "89"),
        )
        for label, probe in probes:
            with self.subTest(phone_probe=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Call {probe} now",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                txt = out["reports"][0]["content_text"]
                self.assertEqual(
                    txt,
                    f"Call {sa.REDACTION_MARKER} now",
                    f"Incomplete redaction on {label}: {txt!r}",
                )

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Call {probe} now"
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

        # Benign prose MUST NOT false-positive on widened patterns
        benign = (
            "(1) 2026-10-16 (2) 12:34 "
            "uuid 00000000-0000-4000-8000-000000000099 "
            "ts 2026-10-16T11:00:00Z ip 192.168.10.20 hotel: lobby"
        )
        raw_ok = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": benign,
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_ok = sa.redact_subject_access_bundle(raw_ok, requester=requester)
        self.assertEqual(out_ok["reports"][0]["content_text"], benign)

    def test_sidekick_r2_final_delta_p1_paren_digit_boundary_and_7digit_local(self):
        requester = _alice_identity()
        cases = (
            (
                "adjacent_paren_phones",
                "Call (2)0(1)-(5)(5)(5)-0(1)" + "88 (2)0(1)-(5)(5)(5)-0(1)" + "99 now",
                f"Call {sa.REDACTION_MARKER} now",
            ),
            (
                "glued_nanp_and_paren_phone",
                "Call 201-" + "555" + "-0100(2)0(1)-(5)(5)(5)-0(1)" + "88 now",
                f"Call {sa.REDACTION_MARKER} now",
            ),
            (
                "repeated_paren_digit_run",
                "(1)(2)" * 15 + "!",
                f"{sa.REDACTION_MARKER}!",
            ),
            (
                "local_7digit_paren_fictional",
                "Call (5)(5)(5)-0(1)" + "88 now",
                f"Call {sa.REDACTION_MARKER} now",
            ),
        )
        for label, content, expected in cases:
            with self.subTest(case=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": content,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                self.assertEqual(out["reports"][0]["content_text"], expected)

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = content
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_sidekick_r2_p1_reg1_paren_glued_after_digit_and_2paren_local_555(self):
        requester = sa.RequesterIdentity.from_values(
            handles=(ALICE_HANDLE,),
            emails=(ALICE_EMAIL,),
            phones=("+12015550100",),
        )
        m = sa.REDACTION_MARKER
        cases = (
            # 1. Handover DoS crashes (own phone preserved + glued third-party paren phone redacted)
            (
                "own_glued_nanp_sep",
                "Call 201-" + "555" + "-0100(201)" + "794-0188 now",
                f"Call 201-555-0100{m} now",
            ),
            (
                "own_glued_uk_paren",
                "Call 201-" + "555" + "-0100(020)" + "7946-0188 now",
                f"Call 201-555-0100{m} now",
            ),
            (
                "own_glued_nanp_3_7",
                "Call 201-" + "555" + "-0100(201)" + "7940188 now",
                f"Call 201-555-0100{m} now",
            ),
            # 2. Complete 10/11-digit third-party phone leaks after trailing digit
            (
                "ref_digit_glued_nanp",
                "Ref1(201)" + "794-0188 now",
                f"Ref1{m} now",
            ),
            (
                "ref_digit_glued_uk",
                "Ref1(020)" + "7946-0188 now",
                f"Ref1{m} now",
            ),
            # 3. Partial third-party area-code leaks
            (
                "own_glued_nanp_555",
                "Call 201-" + "555" + "-0100(201)" + "555-0188 now",
                f"Call 201-555-0100{m} now",
            ),
            (
                "own_glued_ch_paren",
                "Call 201-" + "555" + "-0100(044) " + "555 01 99 now",
                f"Call 201-555-0100{m} now",
            ),
            (
                "ref_digit_glued_nanp_555",
                "Ref1(201)" + "555-0188 now",
                f"Ref1{m} now",
            ),
            (
                "ref_digit_glued_ch_paren",
                "Ref1(044) " + "555 01 99 now",
                f"Ref1{m} now",
            ),
            # 4. 2-paren local fictional 555-01xx
            (
                "local_555_two_parens",
                "Call 5(5)5-0(1)" + "88 now",
                f"Call {m} now",
            ),
        )
        for label, content, expected in cases:
            with self.subTest(case=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": content,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                self.assertEqual(out["reports"][0]["content_text"], expected)

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = content
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_sidekick_r2_p1_reg2_intl_prefix_attached_to_area_paren(self):
        requester = sa.RequesterIdentity.from_values(
            handles=(ALICE_HANDLE,),
            emails=(ALICE_EMAIL,),
            phones=("+12015550100",),
        )
        m = sa.REDACTION_MARKER
        third_party_cases = (
            ("intl_plus44", "Call +" + "44(201)" + "555-0100 now"),
            ("intl_0044", "Call 00" + "44(201)" + "555-0100 now"),
            ("intl_01144", "Call 011" + "44(201)" + "555-0100 now"),
            ("intl_plus49", "Call +" + "49(201)" + "555-0100 now"),
            ("intl_paren_plus44", "Call (+" + "44)(201)" + "555-0100 now"),
            ("intl_plus2", "Call +" + "2(201)" + "555-0100 now"),
            ("digit2_prefix", "Call 2" + "(201)" + "555-0100 now"),
        )
        for label, content in third_party_cases:
            with self.subTest(third_party=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": content,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                self.assertEqual(out["reports"][0]["content_text"], f"Call {m} now")

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = content
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

        # Requester's own `+1(201)555-0100`, `1(201)555-0100`, and glued own+third-party MUST still pass!
        for label, content, expected in (
            ("own_plus1_paren", "Call +" + "1(201)" + "555-0100 now", "Call +" + "1(201)" + "555-0100 now"),
            ("own_1_paren", "Call 1" + "(201)" + "555-0100 now", "Call 1" + "(201)" + "555-0100 now"),
            (
                "own_glued_third_party",
                "Call 201-" + "555" + "-0100(201)" + "794-0188 now",
                f"Call 201-555-0100{m} now",
            ),
        ):
            with self.subTest(own_preserved=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": content,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                self.assertEqual(out["reports"][0]["content_text"], expected)

    def test_sidekick_r2_p1_reg2b_attached_intl_prefix_after_non_ws_or_space_after_plus(self):
        requester = sa.RequesterIdentity.from_values(
            handles=(ALICE_HANDLE,),
            emails=(ALICE_EMAIL,),
            phones=("+12015550100",),
        )
        m = sa.REDACTION_MARKER
        loc = "555" + "-0100"
        cases = (
            ("foo_01144", "foo011" + "44(201)" + loc),
            ("foo_plus44", "foo+" + "44(201)" + loc),
            ("foo_paren_plus44", "foo(+" + "44)(201)" + loc),
            ("foo_0044", "foo00" + "44(201)" + loc),
            ("slash_plus44", "tel/+" + "44(201)" + loc),
            ("dash_plus44", "x-+" + "44(201)" + loc),
            ("dot_plus44", "x.+" + "44(201)" + loc),
            ("space_after_plus44", "Call + " + "44(201)" + loc + " now"),
        )
        for label, content in cases:
            with self.subTest(case=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": content,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                txt = out["reports"][0]["content_text"]
                self.assertIn(m, txt)
                self.assertNotIn("0100", txt)
                self.assertNotIn("44", txt)

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = content
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_sidekick_r2_final_p0_1_redos_and_quadratic_dos_linear_50kb(self):
        requester = _alice_identity()

        # 1. 50 KB adversarial ReDoS payloads (repeated '+' / '(' / digits / spaces / tel:)
        #    MUST run strictly linear (< 50ms each, zero catastrophic backtracking).
        redos_50kb_cases = (
            ("paren_plus_62zeros_50kb", ("(+" + "1)" + "0" * 62 + " ") * 747),  # ~50.0 KB (exact _INTL_PAREN_CC_RE ReDoS)
            ("paren_plus_50kb", ("(+" + "1)" + "0" * 18 + " ") * 2174),  # ~50.0 KB
            ("paren_plus_mixed_50kb", ("(+" + "44) " + "(0) " + "12 34 56 78 90! ") * 1923),  # ~50.0 KB
            ("plus_paren_digits_50kb", ("+" + " (1) " + "0" * 16 + " ") * 2174),  # ~50.0 KB
            ("tel_digits_50kb", ("tel:" + "0" * 20 + " ") * 2000),  # ~50.0 KB
            ("obf_dot_chain_50kb", ("a [dot] " * 6250) + "a!"),  # ~50.0 KB
        )
        for label, payload in redos_50kb_cases:
            self.assertGreaterEqual(len(payload), 49000)
            with self.subTest(redos_50kb=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": payload,
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                t0 = time.perf_counter()
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                self.assertLess(
                    elapsed_ms,
                    50.0,
                    f"50KB ReDoS payload {label} exceeded 50ms linear budget: {elapsed_ms:.1f}ms",
                )
                self.assertEqual(len(out["reports"]), 1)

        # 2. Non-phone _whole_token_span loops MUST be O(N), NOT O(N^2) (4x ratio on 2x input)
        quad_cases = (
            ("comma_emails", ("a@example.edu," * 400), ("a@example.edu," * 800)),
            ("paren_at", ("(@)" * 800), ("(@)" * 1600)),
            ("paren_tel", ("(tel:)" * 600), ("(tel:)" * 1200)),
        )
        for label, small_payload, large_payload in quad_cases:
            with self.subTest(linear_scaling=label):
                def _time_redact(body: str) -> float:
                    raw = {
                        "tenant_id": T1,
                        "reports": [{
                            "report_id": REP_ALICE,
                            "card_id": CARD_1,
                            "reporter_ref": ALICE_EMAIL,
                            "verification_tier": "authenticated_member",
                            "content_text": body,
                        }],
                        "notices": [],
                        "appeals": [],
                        "timeline": [],
                    }
                    t0 = time.perf_counter()
                    sa.redact_subject_access_bundle(raw, requester=requester)
                    return (time.perf_counter() - t0) * 1000.0

                t_small = _time_redact(small_payload)
                t_large = _time_redact(large_payload)
                self.assertLess(
                    t_large,
                    50.0,
                    f"Non-phone _whole_token_span payload {label} (2x) exceeded 50ms: {t_large:.1f}ms",
                )
                # Guard against O(N^2) blowup (4x on 2x input) when above timer noise floor
                if t_small > 5.0:
                    self.assertLess(
                        t_large / t_small,
                        2.8,
                        f"Quadratic scaling detected on {label}: {t_small:.2f}ms -> {t_large:.2f}ms",
                    )

    def test_sidekick_r2_final_p0_2_third_party_intl_trunk_zero_and_cc_phones_sharing_own_local(self):
        requester = sa.RequesterIdentity.from_values(
            handles=(ALICE_HANDLE,),
            emails=(ALICE_EMAIL,),
            phones=("+12015550100",),
        )
        m = sa.REDACTION_MARKER
        loc_own = "555" + "-0100"
        loc_tp = "555" + "-0199"
        third_party_cases = (
            ("plus44_trunk0_area", "+" + "44(0)(201)" + loc_own),
            ("0044_trunk0_area", "00" + "44(0)(201)" + loc_own),
            ("01144_trunk0_area", "011" + "44(0)(201)" + loc_own),
            ("trunk0_area", "0" + "(201)" + loc_own),
            ("bare_cc44_area", "44" + "(201)" + loc_own),
            ("paren_plus44_trunk0_area", "(+" + "44)(0)(201)" + loc_own),
            ("spaced_plus44_trunk0_area", "+" + "44 (0) (201) " + loc_own),
            ("spaced_0044_trunk0_area", "00 " + "44 (0) (201) " + loc_own),
            ("spaced_01144_trunk0_area", "011 " + "44 (0) (201) " + loc_own),
            ("spaced_trunk0_area", "0 " + "(201) " + loc_own),
            ("spaced_cc44_area", "44 " + "(201) " + loc_own),
            ("bare_cc44_trunk0_area", "44(0)" + "(201)" + loc_own),
            ("plus44_trunk0_tp_no_prefix_leak", "+" + "44(0)(201)" + loc_tp),
        )
        for label, phone_str in third_party_cases:
            with self.subTest(third_party=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Call {phone_str} now",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                self.assertEqual(
                    out["reports"][0]["content_text"],
                    f"Call {m} now",
                    f"Leaked digits or prefix on {label}: {out['reports'][0]['content_text']!r}",
                )

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Call {phone_str} now"
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

        # Requester's own NANP spellings MUST still be preserved cleanly
        for label, own_str in (
            ("own_plus1_area", "+" + "1(201)" + loc_own),
            ("own_1_area", "1(201)" + loc_own),
            ("own_area", "(201)" + loc_own),
            ("own_paren_plus1_area", "(+" + "1)(201)" + loc_own),
        ):
            with self.subTest(own_preserved=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Call {own_str} now",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                self.assertEqual(out["reports"][0]["content_text"], f"Call {own_str} now")

    def test_sidekick_r2_final_p1_3_obfuscated_email_leading_dots_trailing_dot_and_unbounded_labels(self):
        requester = _alice_identity()
        m = sa.REDACTION_MARKER
        cases = (
            ("ellipsis_prefix", "...bob [at] example [dot] org"),
            ("single_dot_prefix", ".bob [at] example [dot] org"),
            ("17_seg_local_dot", ".".join(f"s{i}" for i in range(17)) + " [at] example [dot] org"),
            ("17_seg_local_obf", " [dot] ".join(f"s{i}" for i in range(17)) + " [at] example [dot] org"),
            ("12_label_domain_dot", "bob [at] " + ".".join(f"d{i}" for i in range(12)) + ".org"),
            ("12_label_domain_obf", "bob [at] " + " [dot] ".join(f"d{i}" for i in range(12)) + " [dot] org"),
            ("trailing_spaced_dot_before_at", "bob . [at] example [dot] org"),
            ("trailing_obf_dot_before_at", "bob [dot] [at] example [dot] org"),
            ("trailing_double_dot_before_at", "bob.. [at] example [dot] org"),
        )
        for label, obf in cases:
            with self.subTest(obf_email=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Write {obf} today.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                txt = out["reports"][0]["content_text"]
                self.assertIn(m, txt)
                self.assertNotIn("bob", txt.lower())
                self.assertNotIn("example", txt.lower())
                self.assertNotIn("d11", txt.lower())
                self.assertNotIn("s16", txt.lower())

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Write {obf} today."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

        # Own obfuscated email & benign English prose with "at" must survive untouched
        benign_own = "Meet at the library. Contact alice.504 [at] example [dot] edu."
        raw_ok = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": benign_own,
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_ok = sa.redact_subject_access_bundle(raw_ok, requester=requester)
        self.assertEqual(out_ok["reports"][0]["content_text"], benign_own)

    def test_sidekick_r2_final_p1_4_schema_valid_requester_handles_with_wrappers_or_encoded_at(self):
        schema_valid_handles = (
            "alice@campus!",
            "[alice@campus]",
            "(alice@campus)",
            "{alice@campus}",
            "<alice@campus>",
            "alice@campus?",
            "alice@campus.",
            "alice@campus:",
            "alice@campus,",
            "@alice!",
            "[@alice]",
            "alice.504@example.edu!",
            "alice%40campus",
            "alice&#64;campus",
            "alice&#x40;campus",
            "alice&commat;campus",
            "alice%40campus!",
        )
        for handle in schema_valid_handles:
            with self.subTest(requester_handle=handle):
                requester = sa.RequesterIdentity.from_values(
                    handles=(handle,),
                    emails=(ALICE_EMAIL,),
                    phones=(ALICE_PHONE,),
                )
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": handle,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Submitted by {handle}, noted cleanly.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [{
                        "seq": 1,
                        "event_id": "00000000-0000-4000-8000-00000000e504",
                        "card_id": CARD_1,
                        "literal": "report.received",
                        "actor_ref": handle,
                        "row_hash": "a" * 64,
                        "payload": {"tier": "authenticated_member"},
                    }],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                self.assertEqual(out["timeline"][0]["actor_ref"], handle)
                self.assertEqual(out["reports"][0]["reporter_ref"], handle)
                self.assertEqual(
                    out["reports"][0]["content_text"],
                    f"Submitted by {handle}, noted cleanly.",
                )
                # Direct verify_bundle_clean must also pass cleanly
                sa.verify_bundle_clean(out, requester=requester)

        # Negative smuggling witness: third-party wrapper/encoded handles MUST still be redacted
        req_bang = sa.RequesterIdentity.from_values(
            handles=("alice@campus!", "alice%40campus"),
            emails=(ALICE_EMAIL,),
        )
        for bad_handle in (
            "bob@campus!",
            "[bob@campus]",
            "alice@campus!extra",
            "alice%40campus.evil",
            "bob%40campus",
            "bob&#64;campus",
        ):
            with self.subTest(smuggled_third_party=bad_handle):
                raw_bad = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Saw {bad_handle} nearby.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out_bad = sa.redact_subject_access_bundle(raw_bad, requester=req_bang)
                self.assertIn(sa.REDACTION_MARKER, out_bad["reports"][0]["content_text"])
                self.assertNotIn(bad_handle, out_bad["reports"][0]["content_text"])
                tampered = copy.deepcopy(out_bad)
                tampered["reports"][0]["content_text"] = f"Saw {bad_handle} nearby."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=req_bang)

    def test_sidekick_r2_final_p1_5_everyday_intl_national_and_multi_paren_phone_shapes(self):
        requester = _alice_identity()
        m = sa.REDACTION_MARKER
        cases = (
            # Single-block 00<CC>-<8d>
            ("00_cc_single_uk", "00" + "44-" + "2055" + "5019"),
            ("00_cc_single_fr", "00" + "33-" + "6555" + "0199"),
            ("00_cc_single_de", "00" + "49 " + "3055" + "5019"),
            # No-sep 011<CC> grouped
            ("011_nosep_uk_space", "011" + "44 20 " + "5550 " + "0199"),
            ("011_nosep_uk_dash", "011" + "44-20-" + "5550-" + "0199"),
            ("011_nosep_fr", "011" + "33 6 " + "55 50 " + "19 99"),
            ("011_nosep_de_trunk", "011" + "49 (0) " + "30 " + "5550" + "199"),
            # Multi-paren shapes
            ("multi_paren_tight", "(201)" + "(555)" + "(0199)"),
            ("multi_paren_spaced", "(201) " + "(555) " + "(0199)"),
            ("mid_paren_dash", "201-" + "(555)-" + "0199"),
            ("mid_paren_space", "201 " + "(555) " + "0199"),
            ("two_paren_dash", "(201)-" + "(555)-" + "0199"),
            # National 3+4+4
            ("natl_3_4_4_zero_dash", "090-" + "5550-" + "0199"),
            ("natl_3_4_4_zero_space", "090 " + "5550 " + "0199"),
            ("natl_3_4_4_nonzero_space", "138 " + "5550 " + "0199"),
            ("natl_3_4_4_nonzero_dash", "138-" + "5550-" + "0199"),
            # (<2d>) <5d>-<4d> (e.g., Brazil mobile)
            ("paren_2_5_4_dash", "(11) " + "95550-" + "0199"),
            ("paren_2_5_4_space", "(21) " + "95550 " + "0199"),
            # <2d> <4d> <4d>
            ("natl_2_4_4_nonzero_space", "11 " + "5550 " + "0199"),
            ("natl_2_4_4_nonzero_dash", "11-" + "5550-" + "0199"),
            ("natl_2_4_4_zero_space", "02 " + "5550 " + "0199"),
            ("natl_2_4_4_au_space", "61 " + "5550 " + "0199"),
        )
        for label, phone_str in cases:
            with self.subTest(phone_shape=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Call {phone_str} now",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                self.assertEqual(
                    out["reports"][0]["content_text"],
                    f"Call {m} now",
                    f"Failed to redact whole phone {label}: {out['reports'][0]['content_text']!r}",
                )

                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Call {phone_str} now"
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

        # Benign numbers MUST remain untouched
        benign = (
            "Date 01-02-2026 and (1) 2026-10-16 (2) 12:34 "
            "order 12345678 ip 192.168.10.20 / 192.168.100.200 hotel: lobby"
        )
        raw_ok = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": benign,
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_ok = sa.redact_subject_access_bundle(raw_ok, requester=requester)
        self.assertEqual(out_ok["reports"][0]["content_text"], benign)

    def test_sidekick_r2_final_p2_backtracking_phone_regex_pile_removed(self):
        # Verify the overlapping backtracking regex pile & dead helpers are gone.
        for removed_name in (
            "_INTL_PAREN_CC_RE",
            "_PHONE_PATTERNS",
            "_OBF_AT_EXPLICIT",
            "_OBF_AT_WORD",
            "_sub_preserving_marker",
        ):
            self.assertFalse(
                hasattr(sa, removed_name),
                f"Legacy backtracking/dead symbol {removed_name!r} should be removed",
            )

    def test_r3_attacker_f1_multi_group_parens_nested_brackets_uris_and_split_guard(self):
        requester = sa.RequesterIdentity.from_values(
            handles=(ALICE_HANDLE,),
            emails=(ALICE_EMAIL,),
            phones=("+12015550100",),
        )
        m = sa.REDACTION_MARKER
        loc_own = "555" + "-0100"
        cases = (
            ("paren_plus_space", "(+" + "44 20) " + "7946 " + "0188"),
            ("paren_plus_dash", "(+" + "44-20) " + "7946-" + "0188"),
            ("paren_plus1_space", "(+" + "1 201) " + "794-" + "0188"),
            ("paren_uk_space", "(020 " + "7946) " + "0188"),
            ("paren_de_dash", "(030-" + "2312) " + "5000"),
            ("paren_fr_dot", "(01." + "42.68) " + "53.00"),
            ("paren_nanp_dash", "(201-" + "794) " + "0188"),
            ("paren_plus_trunk0_own", "(+" + "44 0) (201) " + loc_own),
            ("tel_paren_plus_uk", "tel:(+" + "44 20) " + "7946 " + "0188"),
            ("sms_paren_plus1", "sms:(+" + "1-201) " + "794-" + "0188"),
            ("callto_paren_plus_uk", "callto:(+" + "44 20) " + "7946 " + "0188"),
            ("tel_paren_uk", "tel:(020 " + "7946) " + "0188"),
            ("tel_paren_plus_trunk0_own", "tel:(+" + "44 0) (201) " + loc_own),
            ("nested_paren_plus_own", "((+" + "44)) (201) " + loc_own),
            ("bracket_trunk0_own", "+" + "44 [0] (201) " + loc_own),
            ("glued_unsplit_fail_closed", "4420" + "7946(0)(201)" + loc_own),
        )
        for label, probe in cases:
            with self.subTest(f1_case=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Call {probe} now",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                self.assertEqual(
                    out["reports"][0]["content_text"],
                    f"Call {m} now",
                    f"Leaked or sheared {label}: {out['reports'][0]['content_text']!r}",
                )
                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Call {probe} now"
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_r3_attacker_f2_bare_word_at_never_clamps_explicit_at_anchors(self):
        requester = _alice_identity()
        m = sa.REDACTION_MARKER
        cases = (
            ("austrian_tld_at_space", "bob [at] example [dot] at "),
            ("austrian_edu_at_space", "alice [at] example [dot] edu [dot] at "),
            ("at_subdomain", "bob [at] at [dot] example [dot] org"),
            ("at_in_local", "bob [dot] at [at] example [dot] org"),
            ("at_mid_domain", "bob [at] sub [dot] at [dot] example [dot] org"),
            ("consecutive_explicit_at", "bob [at] [at] example [dot] org"),
            ("bare_word_at_and_at_tld", "bob at example dot at "),
        )
        for label, probe in cases:
            with self.subTest(f2_case=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Write {probe}today.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                txt = out["reports"][0]["content_text"]
                self.assertIn(m, txt)
                self.assertNotIn("example", txt.lower(), f"Leaked domain on {label}: {txt!r}")
                self.assertNotIn("bob", txt.lower(), f"Leaked local on {label}: {txt!r}")
                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Write {probe}today."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_r3_attacker_f3_repeated_obf_dots_glued_tlds_and_mailto_obf_email(self):
        requester = _alice_identity()
        m = sa.REDACTION_MARKER
        cases = (
            ("rep_bracket_dot_space", "bob [at] example [dot] [dot] org"),
            ("rep_bracket_dot_tight", "bob [at] example [dot][dot] org"),
            ("rep_paren_dot_tight", "bob [at] example (dot)(dot) org"),
            ("rep_middots", "bob [at] example \u00b7\u00b7 org"),
            ("rep_bracket_middot", "bob [at] example [dot] \u00b7 org"),
            ("rep_html_dot_space", "bob [at] example &#46; &#46; org"),
            ("rep_pct_dot_space", "bob [at] example %2e %2e org"),
            ("rep_local_bracket_dot_space", "bob [dot] [dot] jones [at] example [dot] org"),
            ("rep_local_bracket_dot_tight", "bob [dot][dot] jones [at] example [dot] org"),
            ("rep_local_middots", "bob \u00b7\u00b7 jones [at] example [dot] org"),
            ("cjk_glued_both_sides", "\u9023\u7d61\u5148bob [at] example [dot] org\u3067\u3059"),
            ("cyrillic_glued_both_sides", "\u043a\u043e\u043d\u0442\u0430\u043a\u0442bob [at] example [dot] org\u043a\u043e\u043d\u0435\u0446"),
            ("suffix_underscore", "bob [at] example [dot] org_notes"),
            ("suffix_digits", "bob [at] example [dot] org123"),
            ("suffix_hyphen_digit", "bob [at] example [dot] org-1"),
            ("mailto_obf_tight", "mailto:bob [at] example [dot] org"),
            ("mailto_obf_spaced", "mailto: bob [at] example [dot] org"),
            ("mailto_obf_local_dot", "mailto:bob [dot] jones [at] example [dot] org"),
        )
        for label, probe in cases:
            with self.subTest(f3_case=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"See {probe} end.",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                txt = out["reports"][0]["content_text"]
                self.assertIn(m, txt)
                self.assertNotIn("bob", txt.lower(), f"Leaked local on {label}: {txt!r}")
                self.assertNotIn("example", txt.lower(), f"Leaked domain on {label}: {txt!r}")
                self.assertNotIn("org", txt.lower(), f"Leaked TLD on {label}: {txt!r}")
                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"See {probe} end."
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

    def test_r3_attacker_f4_benign_spans_never_abort_active_phone_runs(self):
        requester = _alice_identity()
        m = sa.REDACTION_MARKER
        cases = (
            ("area_paren_date_digits", "(201) " + "2026-" + "01-15"),
            ("natl_01_date_digits", "01-" + "2026-" + "01-15"),
            ("uk_paren_date_digits", "(020) " + "1999-" + "01-15"),
            ("area_paren_time_dash", "(201) " + "12:34-" + "5678"),
            ("plain_area_time_space", "201 " + "12:34 " + "5678"),
            ("uk_0207_time", "0207 " + "12:34:" + "56"),
            ("area_paren_ipv4_digits", "(201) " + "10.20." + "30.40"),
        )
        for label, probe in cases:
            with self.subTest(f4_case=label):
                raw = {
                    "tenant_id": T1,
                    "reports": [{
                        "report_id": REP_ALICE,
                        "card_id": CARD_1,
                        "reporter_ref": ALICE_EMAIL,
                        "verification_tier": "authenticated_member",
                        "content_text": f"Call {probe} now",
                    }],
                    "notices": [],
                    "appeals": [],
                    "timeline": [],
                }
                out = sa.redact_subject_access_bundle(raw, requester=requester)
                self.assertEqual(
                    out["reports"][0]["content_text"],
                    f"Call {m} now",
                    f"Active phone aborted on {label}: {out['reports'][0]['content_text']!r}",
                )
                tampered = copy.deepcopy(out)
                tampered["reports"][0]["content_text"] = f"Call {probe} now"
                with self.assertRaises(sa.RedactionVerificationError):
                    sa.verify_bundle_clean(tampered, requester=requester)

        # Standalone date, time, IPv4, paren IPv4, and numbered list items MUST stay untouched
        benign = (
            "On 2026-01-15 at 12:34:56 host 10.20.30.40 (192.168.10.20) "
            "(1) 2026-10-16 (2) 12:34 ok."
        )
        raw_ok = {
            "tenant_id": T1,
            "reports": [{
                "report_id": REP_ALICE,
                "card_id": CARD_1,
                "reporter_ref": ALICE_EMAIL,
                "verification_tier": "authenticated_member",
                "content_text": benign,
            }],
            "notices": [],
            "appeals": [],
            "timeline": [],
        }
        out_ok = sa.redact_subject_access_bundle(raw_ok, requester=requester)
        self.assertEqual(out_ok["reports"][0]["content_text"], benign)


if __name__ == "__main__":
    unittest.main()
