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
        bundle = sa.redact_subject_access_bundle(_sample_raw_bundle(), requester=_alice_identity())
        commit = sa.requester_commitment(b"k" * 32, T1, _alice_identity())
        sa._stage_direct_member_view(
            cur,
            tenant_id=T1,
            request_id=REQ_ID,
            fulfilled_by="libration-direct:ombuds-1",
            requester_commit=commit,
            bundle=bundle,
            viewed_at=T_WITHIN,
            is_replay=False,
        )
        sa._stage_direct_member_view(
            cur,
            tenant_id=T1,
            request_id=REQ_ID,
            fulfilled_by="libration-direct:ombuds-1",
            requester_commit=commit,
            bundle=bundle,
            viewed_at=T_WITHIN + timedelta(minutes=5),
            is_replay=True,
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
            for pii_val in (ALICE_EMAIL, ALICE_PHONE, ALICE_HANDLE, BOB_EMAIL, BOB_PHONE, REQ_ID):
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
            ("subsecond_iso_ts", "2026-12-07T12:34:56." + "201" + "555" + "0141" + "Z"),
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


if __name__ == "__main__":
    unittest.main()
