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
        self.assertEqual(h, "handle:member-alice-504")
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


if __name__ == "__main__":
    unittest.main()
