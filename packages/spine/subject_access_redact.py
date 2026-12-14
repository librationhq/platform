"""Standalone zero-DB O(N) subject-access PII redactor & fail-closed verifier (#504 v3 PR-1).

3_Engineering.md §7:
    "The affected may see their own record, redacted of other people's data,
     honoured directly by us if the institution will not."

This module is pure Python (zero DB, zero migration, zero wall-clock dependencies)
and provides the canonical Part-A redaction & post-redaction verification seam:
  * Canonical identity matching (`canonical_identity`, `RequesterIdentity`):
    NFKC normalization, ASCII space strip, casefold for emails, binary-exact
    case preservation for handles, kind-namespaced (`email:`, `phone:`, `handle:`),
    and strict rejection of invisible/control/bidi/surrogate/anonymous spoofing.
  * Strict O(N) linear scanners with zero nested-quantifier backtracking:
      - Balanced nested numeric paren/bracket phone & dialling-URI lexer
        (no 6-digit atom cap, handles nested parens/brackets, `+[CC]`, `00-0*`,
        and unclosed/over-deep foreign prefix guards).
      - Mathematical superset parity over `packages.spine.pii.addresses_a_person`
        (`pii.PHONE` + `pii.FICTIONAL_LOCAL_PHONE` + `pii.DIALLING_URI` + `@`)
        compiled directly from `pii.py` so redactor and verifier cannot drift.
      - Uniform explicit-AT obfuscated-email scanner with trailing-space-after-dot
        support across all explicit anchors (`@`, `[at]`, `(at)`, `{at}`, `<at>`,
        `%40`, `%2540`, `&#64;`, `&#x40;`) plus common-TLD bare-word `at`.
      - Single-pass O(N) stack-based nested `REDACTION_MARKER` bridge collapser.
  * Complete `_PERSON_FIELD_KEYS` redaction across ALL JSON/Python types
    (`None`, `str`, `bool`, `int`, `float`, `dict`, `list`, `tuple`), with
    iterative bounded-depth validation (`MAX_NESTING_DEPTH = 64`, zero
    `copy.deepcopy` recursion hazards).
  * Deterministic structural redaction (`redact_subject_access_bundle`) and
    fail-closed post-redaction verification (`verify_bundle_clean`) emitting
    allowlisted-path-only, value-free `RedactionVerificationError`.
"""
from __future__ import annotations

from bisect import bisect_right
import hashlib
import html
import json
import math
import re
import unicodedata
import urllib.parse
import uuid
from dataclasses import dataclass
from typing import Any, Iterable

from packages.spine import pii
from packages.spine.reasons import has_visible_character

#: Explicit machine-readable replacement marker for redacted third-party spans.
REDACTION_MARKER = "[REDACTED_THIRD_PARTY]"
#: Schema version stamped onto every subject-access bundle.
BUNDLE_VERSION = "subject-access-v1"
#: Maximum allowed JSON nesting depth in redaction and post-verification.
MAX_NESTING_DEPTH = 64

#: Closed set of known answer classes on `spine.record_requests` (mirrors `record_requests.ANSWER_CLASSES`).
KNOWN_ANSWER_CLASSES = frozenset({
    "proofing_needed",
    "answered_after_proof",
    "not_proved",
    "not_a_record_request",
})

#: Report verification tiers that prove requester ownership (never `unverified`).
VERIFIED_REPORT_TIERS = frozenset({
    "authenticated_member",
    "email_domain_verified",
})

#: Member-authored event literals (mirrors console/ledger.py's act classification).
MEMBER_ACT_LITERALS = frozenset({
    "report.received",
    "appeal.opened",
    "verification.negative",
})

#: Split-actor literal classification mirroring console/ledger.py::SPLIT_ACT_LITERALS.
SPLIT_ACT_LITERALS = {
    "verification.confirmed": {
        "seat_key": "reason_code",
        "member_key": "ask_id",
    },
}

#: Appeal lifecycle events scoped strictly to the appeal's owning requester.
_APPEAL_LIFECYCLE_LITERALS = frozenset({
    "appeal.routed",
    "appeal.answered",
})

#: Report-scoped system/operator events carrying a single report's ref/id.
_REPORT_SCOPED_LITERALS = frozenset({
    "redirect.contact_attempted",
    "redirect.deflection_sealed",
    "report.media_stored",
    "quarantine.readmitted",
})

#: Verification events scoped strictly to a single ride-back/sample ask.
_VERIFICATION_ASK_LITERALS = frozenset({
    "verification.ride_back_sent",
    "verification.sample_sent",
})

#: Explicit allowlist of card-level operational/status literals (every other
#: literal is either person-scoped by rule above or isolated fail-closed).
_SAFE_CARD_LEVEL_LITERALS = frozenset({
    "assign.acknowledged",
    "assign.acknowledged_on_behalf",
    "assign.assigned",
    "assign.reassigned",
    "assign.stale_escalated",
    "card.merged",
    "card.proof_finalized",
    "card.reopened",
    "card.reterminalized",
    "claim.ratified",
    "claim.reratified",
    "correction.issued",
    "correction.reach_expired",
    "degrade.entered",
    "degrade.exited",
    "emergency_handoff.artifact_ratified",
    "emergency_handoff.artifact_revoked",
    "impact.assessed",
    "impact.danger_flagged",
    "impact.expanded",
    "impact.reassessed",
    "notice.addition_dispatched",
    "notice.approved",
    "notice.clarify_sent",
    "notice.corrected",
    "notice.dispatched",
    "notice.drafted",
    "notice.expired",
    "notice.rejected",
    "notice.resolved",
    "notice.stale_escalated",
    "notice.updated",
    "notice.withdrawn",
    "protect.obligation_discharged",
    "redirect.handoff_confirmed",
    "redirect.handoff_progress",
    "report.dispositioned",
    "restore.performed",
    "retention.clock_paused",
    "retention.clock_resumed",
    "retention.exit_accounting",
    "retention.hold_lifted",
    "retention.hold_placed",
    "retention.shredded",
    "route.exception",
    "route.resolved",
    "understand.abstained",
    "understand.card_landed",
    "understand.pipeline_completed",
    "understand.pipeline_degraded",
    "understand.step_completed",
    "verification.class_selected",
    "verification.unobtainable",
    "workorder.closed",
    "workorder.conflict_detected",
    "workorder.drafted",
    "workorder.linked",
    "workorder.pushed",
    "workorder.status_changed",
    "workorder.sync_degraded",
})

#: Page subject kinds that are ALWAYS card-level operational subjects.
_CARD_LEVEL_PAGE_SUBJECT_KINDS = frozenset({
    "escalation_task",
    "emergency_handoff",
})
#: Closed vocabulary of all recognized `page.*` `subject_kind` enum values.
_PAGE_SUBJECT_KINDS = _CARD_LEVEL_PAGE_SUBJECT_KINDS | frozenset({
    "appeal_unanswered",
    "restore_reach_high_need",
})

#: Closed set of allowlisted redaction_summary counter keys.
#: Deliberately omits any elevated-card withholding counter to prevent W6-3 existence oracles.
REDACTION_SUMMARY_KEYS = frozenset({
    "third_party_reports_stripped",
    "third_party_recipients_stripped",
    "third_party_appeals_stripped",
    "third_party_timeline_events_redacted",
    "third_party_fields_redacted",
    "emails_redacted",
    "phones_redacted",
    "dialling_uris_redacted",
    "handles_redacted",
    "known_third_party_refs_redacted",
    "stray_at_redacted",
    "total_redactions",
})

#: Dictionary keys that carry third-party recipient/reporter/implicated lists stripped wholesale.
_STRIP_LIST_KEYS = frozenset({
    "other_recipients",
    "recipients",
    "audience_members",
    "inclusion_traces",
    "other_reporters",
    "third_party_refs",
    "harmed_recipients",
    "implicated_scope",
    "implicated_refs",
    "implicated_scope_basis",
    "possible_member_ref_case_mismatch",
})

#: Dictionary keys whose values hold a person identifier or contact endpoint.
_PERSON_FIELD_KEYS = frozenset({
    "reporter_ref",
    "report_ref",
    "person_ref",
    "recipient_ref",
    "member_ref",
    "opened_by",
    "endpoint",
    "from_number",
    "to_number",
    "phone",
    "phone_number",
    "email",
    "email_address",
    "contact",
    "contact_ref",
    "handle",
    "witness_ref",
    "caller_ref",
    "other_reporter",
})

#: Fixed schema/enum metadata keys where known-third-party-ref matching is
#: skipped (PII detectors STILL run) so hostile third-party `member_ref` values
#: matching schema enums cannot DoS-crash clean handovers.
_SCHEMA_ENUM_KEYS = frozenset({
    "bundle_version",
    "source_channel",
    "verification_tier",
    "via",
    "shield_level",
    "channel",
    "state",
    "answer_class",
    "literal",
    "actor_type",
    "last_sealed_literal",
})

#: Free-form nested container keys whose descendants MUST NEVER receive the
#: `_SCHEMA_ENUM_KEYS` exemption (e.g. `timeline[*].payload["state"]`).
_FREE_PAYLOAD_CONTAINER_KEYS = frozenset({
    "payload",
    "provenance",
    "concerns",
    "details",
    "meta",
    "metadata",
})

#: Closed vocabulary of all registered spine event literals.
_ALL_KNOWN_EVENT_LITERALS = (
    MEMBER_ACT_LITERALS
    | frozenset(SPLIT_ACT_LITERALS)
    | _APPEAL_LIFECYCLE_LITERALS
    | _REPORT_SCOPED_LITERALS
    | _VERIFICATION_ASK_LITERALS
    | _SAFE_CARD_LEVEL_LITERALS
    | frozenset({
        "access.audience_viewed",
        "access.door_answered",
        "access.export_generated",
        "access.export_superseded",
        "access.holder_registered",
        "access.member_view",
        "anchor.superseded",
        "delivery.endpoint_suppressed",
        "delivery.page_fetched",
        "delivery.post_gap_attested",
        "delivery.reconciled_send",
        "delivery.release_refused",
        "delivery.resent_on_ambiguity",
        "delivery.state_changed",
        "delivery.suppressed_shadow",
        "page.acknowledged",
        "page.delivery_attempted",
        "page.manual_fallback_recorded",
        "page.sent",
        "page.stale_escalated",
        "report.stale_escalated",
        "restore_reach.opened",
        "restore_reach.resolved",
    })
)

#: Closed exact enum value sets admitted in schema enum slots.
_CLOSED_SCHEMA_ENUM_VALUES: dict[str, frozenset[str]] = {
    "bundle_version": frozenset({BUNDLE_VERSION}),
    "source_channel": frozenset({
        "member_web",
        "member_sms",
        "operator_console",
        "coordinator_relay",
        "campus_email",
        "outage_page",
        "perception_self_report",
        "phone_intake",
        "email_intake",
        "api",
        "web",
        "sms",
        "email",
    }),
    "verification_tier": VERIFIED_REPORT_TIERS | frozenset({
        "operator",
        "coordinator_relay",
        "unverified",
        "anonymous",
    }),
    "via": frozenset({
        "receipt",
        "verified",
        "report_door",
        "member_session",
        "authenticated_member",
        "verified_contact",
        "operator_console",
        "self_asserted",
    }),
    "shield_level": frozenset({"default", "standard", "elevated", "none"}),
    "channel": frozenset({"sms", "email", "in_app", "push", "voice", "web", "seam"}),
    "state": frozenset({
        "draft",
        "pending_approval",
        "approved",
        "dispatching",
        "notice_active",
        "withdrawn",
        "rejected",
        "expired",
        "notice_resolved",
        "dispatch_expired",
        "queued",
        "sending",
        "dispatched",
        "gateway_accepted",
        "carrier_delivered",
        "confirmed_read",
        "outcome_ambiguous",
        "endpoint_suppressed",
        "failed",
        "opened",
        "routed",
        "answered",
        "received",
        "understanding",
        "triage_review",
        "triaged",
        "routing_exception",
        "active",
        "resolved_pending_proof",
        "resolved",
        "closed_unverified",
        "closed_not_campus",
        "merged",
        "reopened_for_correction",
        "recorded",
        "closed",
        "suppressed",
        "lapsed",
        "disabled",
    }),
    "answer_class": KNOWN_ANSWER_CLASSES | frozenset({
        "covered",
        "should_have_been",
        "correctly_not_covered",
        "record_expired",
        "handling_stands",
        "handling_was_wrong",
        "upheld",
        "denied",
        "partial",
        "clarified",
        "dismissed",
        "withdrawn",
    }),
    "actor_type": frozenset({"".join(("hu", "man")), "system_job", "service", "operator"}),
    "literal": _ALL_KNOWN_EVENT_LITERALS,
    "last_sealed_literal": _ALL_KNOWN_EVENT_LITERALS,
}

#: Fixed top-level/record/event structural keys exempt from `known_refs` key renaming.
_FIXED_SCHEMA_KEYS = (
    _SCHEMA_ENUM_KEYS
    | _FREE_PAYLOAD_CONTAINER_KEYS
    | REDACTION_SUMMARY_KEYS
    | frozenset({
        "tenant_id",
        "cards",
        "reports",
        "notices",
        "deliveries",
        "appeals",
        "timeline",
        "redaction_summary",
        "report_id",
        "report_ref",
        "card_id",
        "reporter_ref",
        "content_text",
        "occurred_at",
        "received_at",
        "card_status",
        "card_created_at",
        "sealed_event_count",
        "last_sealed_seq",
        "delivery_id",
        "notice_id",
        "recipient_ref",
        "receipt_ref",
        "endpoint",
        "created_at",
        "status_at",
        "appeal_id",
        "opened_by",
        "seq",
        "event_id",
        "actor_ref",
        "row_hash",
        "prev_hash",
        "recorded_at",
        "third_party_event_redacted",
    })
)

#: Known static spine event payload schema field names.
_KNOWN_EVENT_PAYLOAD_SCHEMA_KEYS = frozenset({
    "tier",
    "via",
    "surface",
    "report_ref",
    "report_id",
    "reporter_ref",
    "member_ref",
    "recipient_ref",
    "person_ref",
    "endpoint",
    "receipt_ref",
    "appeal_id",
    "delivery_id",
    "notice_id",
    "task_id",
    "page_id",
    "ask_id",
    "approval_id",
    "checkpoint_id",
    "export_sha256",
    "reached_at_end",
    "class",
    "leaf",
    "outcome",
    "window_ends_at",
    "reason_code",
    "from",
    "to",
    "wire",
    "channel",
    "source_channel",
    "verification_tier",
    "content_text",
    "occurred_at",
    "card_id",
    "card_created_at",
    "kind",
    "subject_kind",
    "subject_id",
    "cascade",
    "clock_minutes",
    "clock_version",
    "routed_to",
    "from_state",
    "to_state",
    "concerns",
    "superseded_approval_id",
    "provenance",
    "note",
    "state",
    "reason",
    "variant",
    "by",
    "detail",
    "why",
    "ack_deadline",
    "assignee",
    "assignment_id",
    "opened_reason",
    "resolved_by",
    "resolved_reason",
    "high_need",
    "ride_back",
    "wo_id",
    "their_ref",
    "their_status",
    "their_assignee",
    "tracker",
    "escalation_task_id",
    "attempt_id",
    "try_no",
    "attempts_per_rung",
    "minutes_per_contact",
    "corrects_notice_id",
    "corrects_event_id",
    "supersedes_seq",
    "disposition",
    "disposition_reason",
    "ratification_reason",
    "override_reason",
    "episode_id",
    "packet_sha256",
    "cause",
    "scope",
    "seat",
    "seat_ref",
    "route",
    "resolve",
    "step",
    "steps_degraded",
    "model",
    "issue_class",
    "urgency",
    "safety_adjacent",
    "needs_operator",
    "ai_run_id",
    "count",
})

#: Schema keys safe to emit in `RedactionVerificationError.path` (never arbitrary/dynamic keys).
_ALLOWED_ERROR_PATH_KEYS = frozenset({
    "bundle_version",
    "tenant_id",
    "cards",
    "reports",
    "notices",
    "deliveries",
    "appeals",
    "timeline",
    "redaction_summary",
    "report_id",
    "report_ref",
    "card_id",
    "reporter_ref",
    "source_channel",
    "verification_tier",
    "via",
    "shield_level",
    "content_text",
    "occurred_at",
    "received_at",
    "card_status",
    "provenance",
    "proof_ref",
    "delivery_id",
    "notice_id",
    "recipient_ref",
    "channel",
    "state",
    "receipt_ref",
    "endpoint",
    "updated_at",
    "status_at",
    "appeal_id",
    "opened_by",
    "concerns",
    "answer_class",
    "created_at",
    "seq",
    "event_id",
    "literal",
    "actor_type",
    "actor_ref",
    "payload",
    "row_hash",
    "prev_hash",
    "recorded_at",
    "third_party_event_redacted",
})

#: Unicode combining & format categories stripped during spoof-resistant scanning.
_COMBINING_OR_FORMAT_CATEGORIES = frozenset({"Mn", "Mc", "Me", "Cf"})

#: Leading-zero normalizer for numeric HTML entities (prevents Python 3.12's
#: 4300-digit `int()` ValueError DoS inside `html.unescape`).
_HTML_NUMERIC_LEADING_ZERO_RE = re.compile(r"&#([xX]?)0+([0-9A-Fa-f])")
_HTML_OVERFLOW_ENTITY_RE = re.compile(r"&#(?:[xX][0-9A-Fa-f]{8,}|[0-9]{9,})(;?)")

#: Explicit forbidden invisible/spoofing codepoints outside Cc/Cf/Cs/Co/Cn categories.
_FORBIDDEN_EXTRA_CODEPOINTS = frozenset({
    0x00AD,   # Soft hyphen
    0x034F,   # Combining Grapheme Joiner (Mn, Default_Ignorable)
    0x115F,   # Hangul Choseong Filler
    0x1160,   # Hangul Jungseong Filler
    0x17B4,   # Khmer Vowel Inherent Aq (Mn, Default_Ignorable)
    0x17B5,   # Khmer Vowel Inherent Aa (Mn, Default_Ignorable)
    0x180B,   # Mongolian Free Variation Selector One (Mn)
    0x180C,   # Mongolian Free Variation Selector Two (Mn)
    0x180D,   # Mongolian Free Variation Selector Three (Mn)
    0x180E,   # Mongolian Vowel Separator
    0x180F,   # Mongolian Free Variation Selector Four (Mn)
    0x2800,   # Braille Pattern Blank (So)
    0x3164,   # Hangul Filler (Lo)
    0xFFA0,   # Halfwidth Hangul Filler (Lo)
    0x1D159,  # Musical Symbol Null Notehead (Mn, Default_Ignorable)
})

#: Unicode dash/minus codepoints folded 1-to-1 to ASCII '-' during phone scan
#: (all non-ASCII Unicode `Pd` punctuation dashes plus minus/bullet dashes).
_UNICODE_DASH_CODEPOINTS = frozenset({
    0x058A,  # Armenian hyphen
    0x05BE,  # Hebrew punctuation maqaf
    0x1400,  # Canadian syllabics hyphen
    0x1806,  # Mongolian todo soft hyphen
    0x2010,  # Hyphen
    0x2011,  # Non-breaking hyphen
    0x2012,  # Figure dash
    0x2013,  # En dash
    0x2014,  # Em dash
    0x2015,  # Horizontal bar
    0x2043,  # Hyphen bullet
    0x2212,  # Minus sign
    0x2796,  # Heavy minus sign
    0x2E17,  # Double oblique hyphen
    0x2E1A,  # Hyphen with diaeresis
    0x2E3A,  # Two-em dash
    0x2E3B,  # Three-em dash
    0x2E40,  # Double hyphen
    0x2E5D,  # Oblique hyphen
    0x301C,  # Wave dash
    0x3030,  # Wavy dash
    0x30A0,  # Katakana-Hiragana double hyphen
    0xFE31,  # Presentation form for vertical em dash
    0xFE32,  # Presentation form for vertical en dash
    0xFE58,  # Small em dash
    0xFE63,  # Small hyphen-minus
    0xFF0D,  # Fullwidth hyphen-minus
    0x10EAD,  # Yezidi hyphenation mark
})

#: Unicode dot/bullet separator codepoints folded 1-to-1 to ASCII '.' during phone scan
#: (strict superset of `_UNICODE_OBF_DOT_SET`).
_UNICODE_DOT_CODEPOINTS = frozenset({
    0x00B7,  # Middle dot
    0x2022,  # Bullet
    0x2024,  # One dot leader
    0x2027,  # Hyphenation point
    0x2219,  # Bullet operator
    0x22C5,  # Dot operator
    0x3002,  # Ideographic full stop
    0x30FB,  # Katakana middle dot
    0xFF0E,  # Fullwidth full stop
    0xFF61,  # Halfwidth ideographic full stop
})

#: Unicode slash/solidus separator codepoints folded 1-to-1 to ASCII '/' during phone scan.
_UNICODE_SLASH_CODEPOINTS = frozenset({
    0x2044,  # Fraction slash
    0x2215,  # Division slash
    0x29F8,  # Big solidus
    0xFF0F,  # Fullwidth solidus
})

#: Maximum length of a canonical identity string.
_MAX_IDENTITY_LENGTH = 254

#: Outer wrappers allowed around a requester's own identity token in prose.
_LEFT_WRAPPERS = "([{<\"'"
_RIGHT_WRAPPERS = ".,;:!?)]}>\"'"

# ── Exact str mirrors of `pii.PHONE` and `pii.FICTIONAL_LOCAL_PHONE` ─────────
# Compiled directly from `packages.spine.pii` bytes patterns with `re.ASCII` so
# `_scan_phone_spans` is a strict mathematical superset of `pii.addresses_a_person`
# by construction and can never drift from `pii.py`.
_PII_PHONE_STR_RE = re.compile(pii.PHONE.pattern.decode("ascii"), re.ASCII)
_PII_FICTIONAL_LOCAL_STR_RE = re.compile(
    pii.FICTIONAL_LOCAL_PHONE.pattern.decode("ascii"), re.ASCII
)

#: Unicode plus-sign codepoints folded 1-to-1 to ASCII '+' during phone/URI scan.
_UNICODE_PLUS_CODEPOINTS = frozenset({
    0x02D6,  # Modifier letter plus sign
    0x207A,  # Superscript plus sign
    0x208A,  # Subscript plus sign
    0x2795,  # Heavy plus sign
    0xFB29,  # Hebrew letter alternative plus sign
    0xFE62,  # Small plus sign
    0xFF0B,  # Fullwidth plus sign
})

#: Unicode colon/ratio codepoints folded 1-to-1 to ASCII ':' during phone/URI scan.
_UNICODE_COLON_CODEPOINTS = frozenset({
    0x2236,  # Ratio
    0xFE55,  # Small colon
    0xFF1A,  # Fullwidth colon
})

# ── Compiled PII detection patterns & strict O(N) linear scanners ────────────
_DIALLING_SCHEME_RE = re.compile(
    r"(?<![A-Za-z0-9])(mailto|tel|sms|smsto|callto|whatsapp|facetime):",
    re.IGNORECASE,
)
_MESSAGING_URL_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:https?://)?(?:www\.)?"
    r"(?:wa\.me/\+?\d{7,18}(?:[^\s,\"'<>()\[\]{}]*)?"
    r"|(?:api|web)\.whatsapp\.com/send/?\?[^?\s,\"'<>()\[\]{}]{0,128}phone=\+?\d{7,18}(?:[^\s,\"'<>()\[\]{}]*)?"
    r"|t\.me/\+\d{7,18}(?:[^\s,\"'<>()\[\]{}]*)?"
    r"|signal\.me/#p/\+?\d{7,18}(?:[^\s,\"'<>()\[\]{}]*)?)",
    re.IGNORECASE,
)
_EMAIL_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)
_PCT_EMAIL_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+(?:%40|%2540|&#0{0,8}64;?|&#[Xx]0{0,8}40;?)"
    r"[A-Za-z0-9.-]+(?:\.|%2[Ee]|%252[Ee]|&#0{0,8}46;?|&#[Xx]0{0,8}2[Ee];?)[A-Za-z]{2,}",
    re.IGNORECASE,
)

_UNICODE_DOT_CLASS = r"[\u00b7\u2022\u2024\u2027\u2219\u22c5\u3002\u30fb\uff0e\uff61]"
_UNICODE_OBF_DOT_SET = frozenset(
    "\u00b7\u2022\u2024\u2027\u2219\u22c5\u3002\u30fb\uff0e\uff61"
)
_OBF_BRACKET_CLOSE_FOR: dict[str, str] = {
    "[": "]",
    "(": ")",
    "{": "}",
    "<": ">",
    '"': '"',
    "'": "'",
    "`": "`",
    "\u201c": "\u201d",
    "\u2018": "\u2019",
    "\u3010": "\u3011",
    "\u300c": "\u300d",
    "\u300e": "\u300f",
    "\u00ab": "\u00bb",
    "\u2039": "\u203a",
    "\u3014": "\u3015",
    "\u3008": "\u3009",
    "\u300a": "\u300b",
}
_OBF_BRACKET_OPEN_FOR: dict[str, str] = {v: k for k, v in _OBF_BRACKET_CLOSE_FOR.items()}
_OBF_AT_BRACKET_ALTS = "|".join(
    f"{re.escape(op)}\\s*(?:at|@)\\s*{re.escape(cl)}"
    for op, cl in _OBF_BRACKET_CLOSE_FOR.items()
)
_OBF_AT_BRACKET_SUB_ALTS = "|".join(
    f"{re.escape(op)}\\s{{0,3}}(?:at|@)\\s{{0,3}}{re.escape(cl)}"
    for op, cl in _OBF_BRACKET_CLOSE_FOR.items()
)
_OBF_DOT_BRACKET_SUB_ALTS = "|".join(
    f"{re.escape(op)}\\s{{0,3}}(?:dot|\\.)\\s{{0,3}}{re.escape(cl)}"
    for op, cl in _OBF_BRACKET_CLOSE_FOR.items()
)
_OBF_AT_EXPLICIT_ANCHOR_RE = re.compile(
    _OBF_AT_BRACKET_ALTS
    + r"|@|%40|%2540|&#0{0,8}64;?|&#[Xx]0{0,8}40;?",
    re.IGNORECASE,
)
_OBF_AT_WORD_ANCHOR_RE = re.compile(r"(?<=\s)at(?=\s)", re.IGNORECASE)
_OBF_DOT_HTML_RIGHT_RE = re.compile(r"&#0{0,8}46;?|&#[Xx]0{0,8}2[Ee];?")
_OBF_DOT_HTML_LEFT_RE = re.compile(r"(?:&#0{0,8}46;?|&#[Xx]0{0,8}2[Ee];?)\Z")
_OBF_AT_SUB_RE = re.compile(
    r"(?:\s{0,1}(?:" + _OBF_AT_BRACKET_SUB_ALTS
    + r"|@|%40|%2540|&#0{0,8}64;?|&#[Xx]0{0,8}40;?)\s{0,1}|\s{1,2}at\s{1,2})",
    re.IGNORECASE,
)
_OBF_DOT_SUB_RE = re.compile(
    r"(?:\s{0,1}(?:" + _OBF_DOT_BRACKET_SUB_ALTS + r"|"
    + _UNICODE_DOT_CLASS
    + r")\s{0,1}|\s{1,2}(?:dot\s{1,2}|\.+\s{0,1})|\.+|(?:%2[Ee]|%252[Ee])+"
    r"|&#0{0,8}46;?|&#[Xx]0{0,8}2[Ee];?)",
    re.IGNORECASE,
)
_UNICODE_DOT_SUB_RE = re.compile(_UNICODE_DOT_CLASS)
_WS_SUB_RE = re.compile(r"\s+")
_SEMICOLONLESS_AT_ENTITY_RE = re.compile(r"&#0*64;?|&#[Xx]0*40;?")
_SEMICOLONLESS_DOT_ENTITY_RE = re.compile(r"&#0*46;?|&#[Xx]0*2[Ee];?")
_PAREN_CC_PREFIX_RE = re.compile(r"\A\(\s*\+\s*([1-9]\d{0,2})\s*\)(.*)\Z")

#: Common TLDs admitted after `. ` for bare-word ` at ` anchors without
#: false-positiving on ordinary English sentence boundaries (`at hall. Please`, `at noon. it was`).
_WORD_AT_COMMON_TLDS = frozenset({
    # Core gTLDs & sponsored TLDs
    "com", "org", "edu", "net", "gov", "mil", "int",
    "info", "biz", "pro", "app", "dev", "ai", "me", "xyz", "cat", "tel",
    "io", "co", "tv", "cc", "gg", "sh", "ly", "fm", "ws", "nu", "pw",
    "tech", "church", "cloud", "online", "site", "store", "club", "coop",
    "email", "health", "law", "legal", "media", "news", "school", "support",
    "team", "work", "world",
    # Major ISO 3166-1 alpha-2 ccTLDs (excluding English 2-letter prose starters
    # like `it`, `is`, `if`, `he`, `we`, `do`, `go`, `be`, `so`, `to`, `no`, `at`, `as`, `am`, `by`, `my`, `of`, `on`, `or`, `up`)
    "ac", "ad", "ae", "af", "ag", "al", "ao", "aq", "ar", "au", "aw", "ax", "az",
    "ba", "bb", "bd", "bf", "bg", "bh", "bi", "bj", "bm", "bn", "bo", "br", "bs", "bt", "bw", "bz",
    "ca", "cd", "cf", "cg", "ch", "ci", "ck", "cl", "cm", "cn", "cr", "cu", "cv", "cw", "cx", "cy", "cz",
    "de", "dj", "dk", "dm", "dz",
    "ec", "ee", "eg", "er", "es", "et", "eu",
    "fi", "fj", "fk", "fo", "fr",
    "ga", "gb", "gd", "ge", "gf", "gh", "gi", "gl", "gm", "gn", "gp", "gq", "gr", "gs", "gt", "gu", "gw", "gy",
    "hk", "hm", "hn", "hr", "ht", "hu",
    "id", "ie", "il", "im", "in", "iq", "ir",
    "je", "jm", "jo", "jp",
    "ke", "kg", "kh", "ki", "km", "kn", "kp", "kr", "kw", "ky", "kz",
    "la", "lb", "lc", "li", "lk", "lr", "ls", "lt", "lu", "lv",
    "ma", "mc", "md", "mg", "mh", "mk", "ml", "mm", "mn", "mo", "mp", "mq", "mr", "ms", "mt", "mu", "mv", "mw", "mx", "mz",
    "na", "nc", "ne", "nf", "ng", "ni", "nl", "np", "nr", "nz",
    "om",
    "pa", "pe", "pf", "pg", "ph", "pk", "pl", "pm", "pn", "pr", "ps", "pt", "py",
    "qa",
    "re", "ro", "rs", "ru", "rw",
    "sa", "sb", "sc", "sd", "se", "sg", "si", "sk", "sl", "sm", "sn", "sr", "ss", "st", "su", "sv", "sx", "sy", "sz",
    "tc", "td", "tf", "tg", "th", "tj", "tk", "tl", "tm", "tn", "tr", "tt", "tw", "tz",
    "ua", "ug", "uk", "us", "uy", "uz",
    "va", "vc", "ve", "vg", "vi", "vn", "vu",
    "wf",
    "ye", "yt",
    "za", "zm", "zw",
})

#: Unambiguous Titlecase TLDs admitted directly on bare-word ` at ` (never English
#: sentence starters like `Please`, `In`, `Us`, `Me`, `At`, `It`).
_TITLECASE_KNOWN_TLDS = frozenset({
    "com", "org", "edu", "net", "gov", "mil", "int",
    "info", "biz", "pro", "app", "dev", "xyz",
    "tech", "church", "cloud", "online", "site", "store", "club", "coop",
    "email", "health", "law", "legal", "media", "news", "school",
    "io", "co", "uk", "de", "fr", "ca", "au", "nz", "ie", "eu", "jp", "nl", "se", "ch", "es", "kr", "ac",
    "tv", "cc", "gg", "sh", "ly", "ai", "cn", "br", "ru", "sg", "hk", "tw", "mx", "pl", "za",
})

#: Closed set of common English prose sentence starters (2+, 3+, 4+ letters)
#: that should not be committed as a TLD after `. ` on bare-word ` at ` anchors.
_PROSE_SENTENCE_STARTERS = frozenset({
    # 2-letter
    "am", "an", "as", "at", "be", "by", "do", "go", "he", "hi", "if", "is", "it",
    "my", "no", "of", "oh", "ok", "on", "or", "so", "to", "up", "we",
    # 3-letter
    "the", "and", "but", "for", "not", "she", "his", "her", "its", "our", "you",
    "all", "any", "can", "did", "had", "has", "may", "now", "one", "out", "see",
    "two", "was", "who", "why", "how", "yes", "yet", "too", "off", "old", "new",
    "use", "got", "let", "put", "run", "say", "set", "try", "way", "are", "few",
    "own", "per", "via",
    # 4+ letter
    "that", "this", "they", "them", "then", "there", "their", "these", "those",
    "when", "what", "where", "which", "while", "with", "from", "into", "onto",
    "over", "under", "after", "before", "about", "above", "below", "also",
    "just", "only", "very", "some", "more", "most", "much", "many", "here",
    "have", "were", "been", "will", "would", "could", "should", "still",
    "never", "always", "every", "other", "please", "thank", "thanks", "sorry",
    "hello", "note", "update", "check", "confirm", "confirmed", "reported",
    "observed", "nothing", "nobody", "someone", "everyone", "however",
    "because", "although", "since", "until",
})

#: 1-to-1 index-preserving confusable skeleton table folding Cyrillic, Greek,
#: Armenian, Latin-Extended, and IPA Latin-lookalike letters to ASCII.
_CONFUSABLE_LATIN_TRANS = str.maketrans({
    # Latin Extended / IPA lookalikes
    0x0131: "i", 0x0138: "k", 0x014B: "n", 0x017F: "s",
    0x0251: "a", 0x0254: "c", 0x025B: "e", 0x0261: "g", 0x0262: "g", 0x0268: "i",
    0x026A: "i", 0x026F: "m", 0x0274: "n", 0x0280: "r", 0x028F: "y",
    0x0299: "b", 0x029C: "h", 0x029F: "l",
    0x1D00: "a", 0x1D04: "c", 0x1D05: "d", 0x1D07: "e", 0x1D0A: "j", 0x1D0B: "k",
    0x1D0D: "m", 0x1D0F: "o", 0x1D18: "p", 0x1D1B: "t", 0x1D1C: "u",
    0x1D20: "v", 0x1D21: "w", 0x1D22: "z",
    0xA730: "f", 0xA731: "s", 0xA7AF: "q", 0xA7FA: "m",
    # Armenian lookalikes
    0x0561: "a", 0x0563: "q", 0x0564: "d", 0x0565: "e", 0x0569: "p",
    0x056C: "l", 0x0570: "h", 0x0575: "j", 0x0578: "n", 0x057C: "r",
    0x057D: "u", 0x0581: "g", 0x0585: "o", 0x0555: "O",
    # Cyrillic lowercase
    0x0430: "a", 0x0432: "b", 0x0435: "e", 0x043A: "k", 0x043C: "m",
    0x043D: "h", 0x043E: "o", 0x0440: "p", 0x0441: "c", 0x0442: "t",
    0x0443: "y", 0x0445: "x", 0x0455: "s", 0x0456: "i", 0x0458: "j",
    0x04BB: "h", 0x04CF: "l", 0x0501: "d", 0x051B: "q", 0x051D: "w",
    # Cyrillic uppercase
    0x0410: "A", 0x0412: "B", 0x0415: "E", 0x041A: "K", 0x041C: "M",
    0x041D: "H", 0x041E: "O", 0x0420: "P", 0x0421: "C", 0x0422: "T",
    0x0425: "X", 0x0405: "S", 0x0406: "I", 0x0408: "J", 0x04AE: "Y",
    0x04C0: "I",
    # Greek lookalikes
    0x0391: "A", 0x0392: "B", 0x0395: "E", 0x0396: "Z", 0x0397: "H",
    0x0399: "I", 0x039A: "K", 0x039C: "M", 0x039D: "N", 0x039F: "O",
    0x03A1: "P", 0x03A4: "T", 0x03A5: "Y", 0x03A7: "X",
    0x03B1: "a", 0x03B2: "b", 0x03B5: "e", 0x03B7: "n", 0x03B9: "i",
    0x03BA: "k", 0x03BD: "v", 0x03BF: "o", 0x03C1: "p", 0x03C4: "t",
    0x03C5: "u", 0x03C7: "x", 0x03C9: "w",
})

_UUID_RE = re.compile(
    r"\A[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z",
    re.IGNORECASE,
)
_ISO_TIMESTAMP_RE = re.compile(
    r"(?<!\d)\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d{1,9})?(?:Z|[+-]\d{2}:?\d{2})?(?!\d)"
)
_SAFE_TOKEN_RE = re.compile(
    r"(?<![0-9A-Za-z-])[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}(?![0-9A-Za-z-])"
    r"|(?<![0-9A-Za-z])[0-9a-fA-F]{32,}(?![0-9A-Za-z])"
    r"|(?<!\d)\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d{1,9})?(?:Z|[+-]\d{2}:?\d{2})?(?!\d)"
)
_BENIGN_DATE_RE = re.compile(
    r"\A(?:19|20|21)\d{2}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])\Z"
)
_BENIGN_CLOCK_HM_RE = re.compile(r"\A(?:[01]\d|2[0-3]):[0-5]\d\Z")
_BENIGN_CLOCK_HMS_RE = re.compile(r"\A(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d\Z")
_BENIGN_IPV4_RE = re.compile(
    r"\A(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(?:\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}\Z"
)
_NON_PHONE_BENIGN_RE = re.compile(
    r"\A(?:"
    r"(?:19|20|21)\d{2}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])"
    r"|(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?"
    r"|(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(?:\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}"
    r")\Z"
)
_REPORTER_OF_UUID_RE = re.compile(
    r"(?i)reporter\s*(?:[-_]\s*)?of\s*:\s*"
    r"(?:urn\s*:\s*uuid\s*:\s*)?"
    r"(\{?[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\}?|\{?[0-9a-f]{32}\}?)"
)

_HANDLE_RE = re.compile(r"(?<![A-Za-z0-9._%+-])@[A-Za-z0-9_][A-Za-z0-9._-]{1,63}")
_STRAY_AT_TOKEN_RE = re.compile(
    r"(?<![^\s,;\"'<>()\[\]{}])[^\s,;\"'<>()\[\]{}]*@[^\s,;\"'<>()\[\]{}]*"
)
_ASCII_WS_TO_SPACE_TRANS = str.maketrans("\t\n\r\x0b\x0c\x1c\x1d\x1e\x1f", " " * 9)
_ASCII_CTRL_SPOOF_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_NON_SAFE_ASCII_RE = re.compile(r"[^\x09\x0a\x0d\x20-\x7e]")
_ASCII_FORBIDDEN_IDENTITY_RE = re.compile(r"[\x00-\x1f\x7f]")
_DIGIT_RE = re.compile(r"\d")
_PLAIN_DIGITS_RE = re.compile(r"\d+")
_PHONE_ATOM_START_RE = re.compile(
    r"\d"
    r"|\+"
    r"|%2[bB]"
    r"|[\(\[{<\"'`]"
)
_PHONE_SEP_RE = re.compile(r"[ ._:/|~\\-]*")
_PUNCTUATED_UNICODE_DIGIT_TRANS = str.maketrans({
    **{0x2474 + i: str(i + 1) for i in range(9)},
    **{0x2488 + i: str(i + 1) for i in range(9)},
    0x1F100: "0",
    **{0x1F101 + i: str(i) for i in range(10)},
})
_PHONE_EXT_RE = re.compile(r";[A-Za-z0-9._=-]+")
_PHONE_SEP_CHARS = frozenset(" ._:/|~\\-")
_URI_DELIM_CHARS = frozenset(",;\"'<>()[]{}")
_OBF_LOCAL_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_+-"
)
_OBF_DOMAIN_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-"
)
_PCT_RUN_RE = re.compile(r"(?:%[0-9A-Fa-f]{2})+")
_HTML_ENTITY_RE = re.compile(
    r"&(?:#0*(?:[1-9][0-9]{0,6}|0);?|#[xX]0*(?:[1-9A-Fa-f][0-9A-Fa-f]{0,5}|0);?|[A-Za-z][A-Za-z0-9]{1,31};?)"
)

#: Limits for balanced paren/bracket/quote numeric phone groups (O(1) per failed open).
_MAX_GROUP_NESTING = 5
_MAX_GROUP_DIGITS = 24
_MAX_GROUP_ATOMS = 16
_MAX_GROUP_CHARS = 48
_GROUP_CLOSE_FOR = {
    "(": ")",
    "[": "]",
    "{": "}",
    "<": ">",
    '"': '"',
    "'": "'",
    "`": "`",
}
_GROUP_OPEN_CHARS = frozenset(_GROUP_CLOSE_FOR.keys())
_GROUP_CLOSE_CHARS = frozenset(_GROUP_CLOSE_FOR.values())
_GROUP_OPEN_AND_SEP_CHARS = _GROUP_OPEN_CHARS | _PHONE_SEP_CHARS
_FLAT_PAREN_GROUP_RE = re.compile(
    r"\(\+?[0-9 ._:/|~\\-]{1,46}\)"
    r"|\[\+?[0-9 ._:/|~\\-]{1,46}\]"
    r"|\{\+?[0-9 ._:/|~\\-]{1,46}\}"
    r"|<\+?[0-9 ._:/|~\\-]{1,46}>"
    r'|"\+?[0-9 ._:/|~\\-]{1,46}"'
    r"|'\+?[0-9 ._:/|~\\-]{1,46}'"
    r"|`\+?[0-9 ._:/|~\\-]{1,46}`"
)
_NON_DIGIT_RE = re.compile(r"[^0-9]+")


# ── Exceptions (always value-free: NEVER echo PII or dynamic dict keys) ──────
class SubjectAccessError(Exception):
    """Base error for subject-access redaction and direct-road enforcement."""


class InvalidIdentityError(SubjectAccessError, ValueError):
    """Claimed identity contains forbidden characters, is blank, or is invalid."""


class RedactionVerificationError(SubjectAccessError):
    """Post-redaction verifier detected surviving third-party data; handover refused."""

    def __init__(self, *, kinds: Iterable[str], path: str):
        self.kinds = tuple(sorted(set(kinds)))
        self.path = path
        super().__init__(
            f"post-redaction verification refused handover at {path!r}: "
            f"surviving third-party data classes ({', '.join(self.kinds)})"
        )


# ── Helper utilities: HTML unescape, schema slots, tenant, Unicode spoofing ──
def _safe_html_unescape(text: str) -> str:
    """Decode HTML5 entities safely without hitting Python 3.12's 4300-digit int() limit."""
    if "&" not in text:
        return text
    norm = _HTML_NUMERIC_LEADING_ZERO_RE.sub(r"&#\1\2", text)
    norm = _HTML_OVERFLOW_ENTITY_RE.sub(r"&#x110000\1", norm)
    return html.unescape(norm)


def _is_schema_enum_slot(
    key_name: str | None,
    value: str,
    *,
    in_free_payload: bool,
    depth: int,
    max_enum_depth: int,
    parent_key: str | None = None,
    event_literal: str | None = None,
) -> bool:
    """True iff `(key_name, value)` is a closed fixed schema enum metadata slot."""
    if key_name is None:
        return False
    norm_key = _norm_key_name(key_name)
    norm_parent = _norm_key_name(parent_key) if isinstance(parent_key, str) else None
    if in_free_payload:
        if norm_parent == "payload":
            if event_literal == "report.received" and norm_key == "tier":
                return value in _CLOSED_SCHEMA_ENUM_VALUES["verification_tier"]
            if event_literal == "appeal.opened" and norm_key == "tier":
                return value in _CLOSED_SCHEMA_ENUM_VALUES["verification_tier"]
            if event_literal == "appeal.opened" and norm_key == "via":
                return value in _CLOSED_SCHEMA_ENUM_VALUES["via"]
            if isinstance(event_literal, str) and event_literal.startswith("page."):
                if norm_key == "subject_kind":
                    return value in _PAGE_SUBJECT_KINDS
                if norm_key == "class":
                    return value == "high_need_unreached"
        return False
    if norm_key not in _SCHEMA_ENUM_KEYS:
        return False
    allowed_vals = _CLOSED_SCHEMA_ENUM_VALUES.get(norm_key)
    if allowed_vals is None or value not in allowed_vals:
        return False
    if depth <= max_enum_depth:
        return True
    if (
        norm_key == "last_sealed_literal"
        and norm_parent == "card_status"
        and depth == max_enum_depth + 1
    ):
        return True
    return False


def canonical_tenant_id(tenant_id: Any) -> str:
    """Return canonical lowercase UUID string for a tenant id, or raise ValueError."""
    if not isinstance(tenant_id, (str, uuid.UUID)):
        raise ValueError("tenant_id must be a UUID")
    try:
        return str(uuid.UUID(str(tenant_id)))
    except (ValueError, AttributeError, TypeError) as exc:
        raise ValueError("tenant_id is not a valid UUID") from exc


def _has_lone_surrogate(text: str) -> bool:
    """True iff `text` contains any Unicode surrogate codepoint (category `Cs`,
    `0xD800..0xDFFF`)."""
    return not text.isascii() and any("\ud800" <= ch <= "\udfff" for ch in text)


def _is_unicode_wrapper_char(ch: str) -> bool:
    """True iff `ch` is an ASCII or Unicode opening/closing bracket or quote
    (categories `Ps`, `Pe`, `Pi`, `Pf`, plus `\"`, `'`, `<`, `>`, `` ` ``)."""
    if ch in "\"'<>`()[]{}":
        return True
    if ch.isascii():
        return False
    return unicodedata.category(ch) in ("Ps", "Pe", "Pi", "Pf")


def _is_invisible_spoof_char(ch: str) -> bool:
    cp = ord(ch)
    if cp in _FORBIDDEN_EXTRA_CODEPOINTS:
        return True
    if (
        0x2060 <= cp <= 0x206F
        or 0xFDD0 <= cp <= 0xFDEF
        or 0xFE00 <= cp <= 0xFE0F
        or 0xFFF0 <= cp <= 0xFFF8
        or (cp & 0xFFFE) == 0xFFFE
        or 0x1D173 <= cp <= 0x1D17A
        or 0xE0000 <= cp <= 0xE0FFF
    ):
        return True
    cat = unicodedata.category(ch)
    if cat in ("Cf", "Co", "Cs", "Cn"):
        return True
    return cat == "Cc" and ch not in ("\t", "\n", "\r")


def _has_forbidden_identity_char(text: str) -> bool:
    if text.isascii():
        return bool(_ASCII_FORBIDDEN_IDENTITY_RE.search(text))
    for ch in text:
        if _is_invisible_spoof_char(ch):
            return True
        cat = unicodedata.category(ch)
        if cat in ("Cc", "Cf", "Cs", "Co", "Cn"):
            return True
        if ch.isspace() and ch != " ":
            return True
    return False


def _strip_invisible_spoof(text: str) -> str:
    """Strip non-whitespace Cc/Cf/Cs/Co/invisible spoofing chars and Unicode
    combining/enclosing marks (`Mn`, `Mc`, `Me`, `Cf`), apply NFKC, and drop any
    remaining invisible/combining marks."""
    if text.isascii():
        return _ASCII_CTRL_SPOOF_RE.sub("", text)

    def _drop(ch: str) -> bool:
        return (
            _is_invisible_spoof_char(ch)
            or unicodedata.category(ch) in _COMBINING_OR_FORMAT_CATEGORIES
        )

    def _strip_dropped(src: str) -> str:
        bad_positions = [
            m.start()
            for m in _NON_SAFE_ASCII_RE.finditer(src)
            if _drop(m.group(0))
        ]
        if not bad_positions:
            return src
        chunks: list[str] = []
        cursor = 0
        for pos in bad_positions:
            if pos > cursor:
                chunks.append(src[cursor:pos])
            cursor = pos + 1
        if cursor < len(src):
            chunks.append(src[cursor:])
        return "".join(chunks)

    pre = _strip_dropped(text)
    if not pre.isascii():
        pre = pre.translate(_PUNCTUATED_UNICODE_DIGIT_TRANS)
    normalized = unicodedata.normalize("NFKC", pre)
    return _strip_dropped(normalized)


def _fold_unicode_dashes(text: str) -> str:
    """Fold Unicode dash/minus codepoints 1-to-1 to ASCII '-' without shifting indices."""
    if text.isascii():
        return text
    out_chars: list[str] = []
    changed = False
    for ch in text:
        if not ch.isascii() and ord(ch) in _UNICODE_DASH_CODEPOINTS:
            out_chars.append("-")
            changed = True
        else:
            out_chars.append(ch)
    return "".join(out_chars) if changed else text


def _fold_for_reporter_of_scan(text: str) -> str:
    """1-to-1 index-preserving fold of Unicode dashes, Latin confusables, and
    non-ASCII decimal digits for symmetric `reporter-of:<uuid>` scanning."""
    if text.isascii():
        return text
    base = _fold_unicode_dashes(text).translate(_CONFUSABLE_LATIN_TRANS)
    if base.isascii():
        return base
    digit_trans: dict[int, str] = {}
    for ch in set(base):
        if not ch.isascii():
            d = unicodedata.digit(ch, None)
            if d is not None:
                digit_trans[ord(ch)] = str(d)
                continue
            if unicodedata.category(ch) == "No":
                num = unicodedata.numeric(ch, None)
                if num is not None and num == int(num) and 0 <= int(num) <= 9:
                    if "DIGIT" in unicodedata.name(ch, ""):
                        digit_trans[ord(ch)] = str(int(num))
    return base.translate(digit_trans) if digit_trans else base


def _fold_unicode_digits(text: str) -> str:
    """Fold non-ASCII Unicode digits (all `Nd` and single-digit `No` codepoints
    including enclosed/dingbat digits `U+2460..U+24FF` and `U+1F100..U+1F1FF`),
    Unicode dashes -> '-', dots -> '.', slashes -> '/', pluses -> '+',
    colons/ratios -> ':', Unicode `Ps`/`Pi` openers -> '(', `Pe`/`Pf` closers -> ')',
    and any whitespace -> ' ' strictly 1-to-1 without shifting indices."""
    if text.isascii():
        return text.translate(_ASCII_WS_TO_SPACE_TRANS)
    trans: dict[int, str] = {}
    for ch in set(text):
        if ch != " " and ch.isspace():
            trans[ord(ch)] = " "
            continue
        if not ch.isascii():
            cp = ord(ch)
            if cp in _UNICODE_DASH_CODEPOINTS:
                trans[cp] = "-"
                continue
            if cp in _UNICODE_DOT_CODEPOINTS:
                trans[cp] = "."
                continue
            if cp in _UNICODE_SLASH_CODEPOINTS:
                trans[cp] = "/"
                continue
            if cp in _UNICODE_PLUS_CODEPOINTS:
                trans[cp] = "+"
                continue
            if cp in _UNICODE_COLON_CODEPOINTS:
                trans[cp] = ":"
                continue
            p_digit = _PUNCTUATED_UNICODE_DIGIT_TRANS.get(cp)
            if p_digit is not None:
                trans[cp] = p_digit
                continue
            d = unicodedata.digit(ch, None)
            if d is not None:
                trans[cp] = str(d)
                continue
            cat = unicodedata.category(ch)
            if cat == "No":
                num = unicodedata.numeric(ch, None)
                if num is not None and num == int(num) and 0 <= int(num) <= 9:
                    trans[cp] = str(int(num))
                    continue
            if cat in ("Ps", "Pi"):
                trans[cp] = "("
                continue
            if cat in ("Pe", "Pf"):
                trans[cp] = ")"
                continue
    return text.translate(trans) if trans else text


# ── Balanced-Group Numeric Scanner & Linear URI / Email / Phone Scanners ─────
@dataclass(frozen=True, slots=True)
class _LinearSpanMatch:
    """Lightweight match object yielded by O(N) linear scanners."""

    text: str
    _start: int
    _end: int

    def start(self) -> int:
        return self._start

    def end(self) -> int:
        return self._end

    def group(self, idx: int = 0) -> str:
        if idx != 0:
            raise IndexError(idx)
        return self.text[self._start:self._end]


def _scan_balanced_numeric_group(
    folded: str,
    start: int,
    n: int,
    *,
    allow_plus_at_start: bool,
    reject_benign_literal: bool = True,
) -> tuple[int, str, bool] | None:
    """Strict O(1)-bounded linear scanner for a balanced `(...)` or `[...]`
    numeric phone group (arbitrary contiguous digit runs up to `_MAX_GROUP_DIGITS`,
    arbitrary nested `()`/`[]` up to `_MAX_GROUP_NESTING`, optional `+` before
    first digit when `allow_plus_at_start=True`).

    Returns `(end_idx, digits, has_plus)` or `None`.
    """
    if start >= n or folded[start] not in _GROUP_CLOSE_FOR:
        return None
    limit = min(n, start + _MAX_GROUP_CHARS)
    outer_close = _GROUP_CLOSE_FOR[folded[start]]
    if folded.find(outer_close, start + 1, limit) == -1:
        return None
    # Fast C-speed path for flat (non-nested) parenthesized/bracketed groups
    fm = _FLAT_PAREN_GROUP_RE.match(folded, start, limit)
    if fm is not None:
        end = fm.end()
        inner_stripped = folded[start + 1:end - 1].strip()
        has_plus = inner_stripped.startswith("+")
        if has_plus and not allow_plus_at_start:
            return None
        if "+" in inner_stripped[1:]:
            return None
        digits_str = _NON_DIGIT_RE.sub("", inner_stripped)
        if not digits_str or len(digits_str) > _MAX_GROUP_DIGITS:
            return None
        if reject_benign_literal and not has_plus:
            if (
                ("." in inner_stripped or "-" in inner_stripped or ":" in inner_stripped)
                and _NON_PHONE_BENIGN_RE.fullmatch(inner_stripped)
            ):
                return None
        return end, digits_str, has_plus

    # Nested balanced-group linear scan: track counts as ints (zero per-char
    # list appends) and extract digits once only when the outer group closes.
    stack: list[str] = [outer_close]
    has_digit_mask = 0  # bitmask per nesting depth (max depth <= 5)
    n_digits = 0
    has_plus = False
    atom_count = 0
    in_digits = False
    sep_run = 0
    i = start + 1

    while i < limit and stack:
        ch = folded[i]
        if "0" <= ch <= "9":
            n_digits += 1
            if n_digits > _MAX_GROUP_DIGITS:
                return None
            if not in_digits:
                atom_count += 1
                if atom_count > _MAX_GROUP_ATOMS:
                    return None
                in_digits = True
            has_digit_mask |= 1 << (len(stack) - 1)
            sep_run = 0
            i += 1
            continue
        in_digits = False
        if ch in _GROUP_CLOSE_CHARS and ch == stack[-1] and (has_digit_mask & (1 << (len(stack) - 1))):
            top_bit = 1 << (len(stack) - 1)
            stack.pop()
            has_digit_mask &= ~top_bit
            if stack:
                has_digit_mask |= 1 << (len(stack) - 1)
            sep_run = 0
            i += 1
            continue
        if ch in _GROUP_CLOSE_FOR:
            if len(stack) >= _MAX_GROUP_NESTING:
                return None
            stack.append(_GROUP_CLOSE_FOR[ch])
            has_digit_mask &= ~(1 << (len(stack) - 1))
            sep_run = 0
            i += 1
            continue
        if ch in _GROUP_CLOSE_CHARS:
            return None
        if ch == "+":
            if not allow_plus_at_start or has_plus or n_digits:
                return None
            has_plus = True
            sep_run = 0
            i += 1
            continue
        if ch in _PHONE_SEP_CHARS:
            sep_run += 1
            i += 1
            continue
        return None

    if stack or n_digits == 0:
        return None
    end = i
    inner_stripped = folded[start + 1:end - 1].strip()
    if reject_benign_literal and not has_plus:
        if (
            ("." in inner_stripped or "-" in inner_stripped or ":" in inner_stripped)
            and _NON_PHONE_BENIGN_RE.fullmatch(inner_stripped)
        ):
            return None
    return end, _NON_DIGIT_RE.sub("", inner_stripped), has_plus


def _scan_dialling_uri_spans(text: str) -> list[tuple[int, int]]:
    """Strict O(N) linear scanner for `mailto:`, `tel:`, `sms:`, `smsto:`,
    `callto:`, `whatsapp:`, `facetime:`, and messaging URLs (`wa.me/`,
    `api.whatsapp.com/`, `web.whatsapp.com/`, `t.me/+`, `signal.me/`)."""
    if not text:
        return []
    n = len(text)
    folded = _fold_unicode_digits(text)
    safe_spans = _safe_token_spans(folded)
    scheme_src = _mask_spans_with_spaces(folded, safe_spans) if safe_spans else folded
    spans: list[tuple[int, int]] = []
    last_end = 0
    obf_spans: list[tuple[int, int]] | None = None
    obf_checked = False
    obf_idx = 0

    if ":" in scheme_src:
        for m in _DIALLING_SCHEME_RE.finditer(scheme_src):
            s = m.start()
            if s < last_end:
                continue
            pos = m.end()
            scheme = m.group(1).lower()
            if scheme == "mailto":
                ws_pos = pos
                while ws_pos < n and text[ws_pos].isspace():
                    ws_pos += 1
                if ws_pos < n and not text[ws_pos].isspace() and text[ws_pos] not in _URI_DELIM_CHARS:
                    pos = ws_pos
                    while pos < n and not text[pos].isspace() and text[pos] not in _URI_DELIM_CHARS:
                        pos += 1
                if ws_pos < n and (pos > m.end() or text[ws_pos] in _LEFT_WRAPPERS):
                    if not obf_checked:
                        obf_checked = True
                        if _may_contain_obfuscated_email(text):
                            obf_spans = _scan_obfuscated_email_spans(text)
                    if obf_spans:
                        while obf_idx < len(obf_spans) and obf_spans[obf_idx][1] <= ws_pos:
                            obf_idx += 1
                        if obf_idx < len(obf_spans):
                            os_i, oe_i = obf_spans[obf_idx]
                            if ws_pos <= os_i <= max(pos, ws_pos + 2) and oe_i > pos:
                                pos = oe_i
                                if ws_pos < os_i and pos < n and text[pos] in ")]}>\"'":
                                    pos += 1
                spans.append((s, pos))
                last_end = pos
                continue

            # tel: / sms: / smsto: / callto: / whatsapp: / facetime:
            ws_pos = pos
            while ws_pos < n and text[ws_pos].isspace():
                ws_pos += 1

            has_body = False
            if ws_pos < n and folded[ws_pos] in _GROUP_CLOSE_FOR:
                grp = _scan_balanced_numeric_group(
                    folded, ws_pos, n, allow_plus_at_start=True, reject_benign_literal=False
                )
                if grp is not None:
                    pos = grp[0]
                    has_body = True
                else:
                    # Leading unclosed/mismatched wrapper (`tel:(+44 ...`, `tel:{0 ...`):
                    # advance linearly over wrapper/sep + optional `+` + digits + close.
                    u = ws_pos
                    while u < n and folded[u] in _GROUP_OPEN_AND_SEP_CHARS:
                        u += 1
                    if u < n and folded[u] == "+":
                        u += 1
                        while u < n and folded[u] in _GROUP_OPEN_AND_SEP_CHARS:
                            u += 1
                    if u < n and "0" <= folded[u] <= "9":
                        while u < n and "0" <= folded[u] <= "9":
                            u += 1
                        while u < n and folded[u] in _GROUP_CLOSE_CHARS:
                            u += 1
                        pos = u
                        has_body = True
            elif ws_pos < n and folded[ws_pos] == "+":
                p = ws_pos + 1
                while p < n and folded[p] == " ":
                    p += 1
                if p < n and folded[p] in _GROUP_CLOSE_FOR:
                    grp = _scan_balanced_numeric_group(
                        folded, p, n, allow_plus_at_start=False, reject_benign_literal=False
                    )
                    if grp is not None:
                        pos = grp[0]
                        has_body = True
                    else:
                        u = p
                        while u < n and folded[u] in _GROUP_OPEN_AND_SEP_CHARS:
                            u += 1
                        if u < n and "0" <= folded[u] <= "9":
                            while u < n and "0" <= folded[u] <= "9":
                                u += 1
                            while u < n and folded[u] in _GROUP_CLOSE_CHARS:
                                u += 1
                            pos = u
                            has_body = True
            if not has_body and ws_pos < n and not text[ws_pos].isspace() and text[ws_pos] not in _URI_DELIM_CHARS:
                pos = ws_pos
                while pos < n and not text[pos].isspace() and text[pos] not in _URI_DELIM_CHARS:
                    pos += 1
                has_body = True

            if has_body:
                while pos < n:
                    saved = pos
                    sep_end = pos
                    while sep_end < n and folded[sep_end] in _GROUP_CLOSE_CHARS:
                        sep_end += 1
                    while sep_end < n and folded[sep_end] in _PHONE_SEP_CHARS:
                        sep_end += 1
                    if sep_end < n and folded[sep_end] in _GROUP_CLOSE_FOR:
                        grp = _scan_balanced_numeric_group(
                            folded, sep_end, n, allow_plus_at_start=False, reject_benign_literal=False
                        )
                        if grp is not None:
                            pos = grp[0]
                            continue
                        # Unclosed/mismatched/space-padded/inner-sep wrapper carrying digits
                        # inside tel: URI: advance linearly with no arbitrary length cap.
                        u = sep_end
                        while u < n and folded[u] in _GROUP_OPEN_AND_SEP_CHARS:
                            u += 1
                        if u < n and "0" <= folded[u] <= "9":
                            while u < n and "0" <= folded[u] <= "9":
                                u += 1
                            while u < n and folded[u] in _GROUP_CLOSE_CHARS:
                                u += 1
                            pos = u
                            continue
                    if sep_end < n and "0" <= folded[sep_end] <= "9":
                        pos = sep_end
                        while pos < n and "0" <= folded[pos] <= "9":
                            pos += 1
                        continue
                    pos = saved
                    break
                while pos < n and text[pos] == ";":
                    ext_m = _PHONE_EXT_RE.match(text, pos)
                    if not ext_m:
                        break
                    pos = ext_m.end()

            spans.append((s, pos))
            last_end = pos
    # Also scan messaging URLs (`https://wa.me/...`, `api.whatsapp.com/send/?phone=...`,
    # `web.whatsapp.com/send?phone=...`, `t.me/+...`, `signal.me/#p/...`) on the 1-to-1
    # digit-folded view in O(N) and merge cleanly.
    folded_low = folded.lower()
    if (
        "wa.me/" in folded_low
        or "whatsapp.com/" in folded_low
        or "t.me/+" in folded_low
        or "signal.me/" in folded_low
    ):
        url_spans = [(um.start(), um.end()) for um in _MESSAGING_URL_RE.finditer(folded)]
        if url_spans:
            if not spans:
                return url_spans
            merged = sorted(spans + url_spans)
            dedup: list[tuple[int, int]] = [merged[0]]
            for ms, me in merged[1:]:
                if ms <= dedup[-1][1]:
                    dedup[-1] = (dedup[-1][0], max(dedup[-1][1], me))
                else:
                    dedup.append((ms, me))
            return dedup
    return spans


class _LinearDiallingUriScanner:
    """Drop-in O(N) linear scanner for dialling URIs."""

    def finditer(self, text: str):
        for s, e in _scan_dialling_uri_spans(text):
            yield _LinearSpanMatch(text, s, e)

    def findall(self, text: str) -> list[str]:
        return [text[s:e] for s, e in _scan_dialling_uri_spans(text)]

    def search(self, text: str) -> _LinearSpanMatch | None:
        spans = _scan_dialling_uri_spans(text)
        return _LinearSpanMatch(text, spans[0][0], spans[0][1]) if spans else None


_DIALLING_URI_RE = _LinearDiallingUriScanner()


def _skip_obf_ws_left(text: str, pos: int, floor: int) -> int:
    """Linearly skip arbitrary whitespace leftwards down to `floor` (bounded by
    pairwise-disjoint anchor regions -> strict O(N))."""
    p = pos
    while p > floor and text[p - 1].isspace():
        p -= 1
    return p


def _skip_obf_ws_right(text: str, pos: int, ceil: int) -> int:
    """Linearly skip arbitrary whitespace rightwards up to `ceil` (bounded by
    pairwise-disjoint anchor regions -> strict O(N))."""
    p = pos
    while p < ceil and text[p].isspace():
        p += 1
    return p


def _consume_obf_dot_left(
    text: str,
    pos: int,
    floor: int,
    *,
    allow_leading_space_free_trailing_space: bool = False,
) -> int | None:
    """Try to consume ONE obfuscated or defanged dot separator immediately left of `pos`."""
    p = _skip_obf_ws_left(text, pos, floor)
    trail_ws = pos - p
    if p <= floor:
        return None
    ch = text[p - 1]

    if ch in _OBF_BRACKET_OPEN_FOR:
        want_open = _OBF_BRACKET_OPEN_FOR[ch]
        q = _skip_obf_ws_left(text, p - 1, floor)
        if q - 3 >= floor and text[q - 3:q].lower() == "dot":
            q = _skip_obf_ws_left(text, q - 3, floor)
            if q > floor and text[q - 1] == want_open:
                return _skip_obf_ws_left(text, q - 1, floor)
        elif q > floor and text[q - 1] == ".":
            q = _skip_obf_ws_left(text, q - 1, floor)
            if q > floor and text[q - 1] == want_open:
                return _skip_obf_ws_left(text, q - 1, floor)

    if ch in _UNICODE_OBF_DOT_SET:
        return _skip_obf_ws_left(text, p - 1, floor)

    if trail_ws >= 1 and p - 3 >= floor and text[p - 3:p].lower() == "dot":
        new_p = _skip_obf_ws_left(text, p - 3, floor)
        if p - 3 - new_p >= 1:
            return new_p

    if ch == ".":
        new_p = p
        while new_p > floor and text[new_p - 1] == ".":
            new_p -= 1
        after_lead = _skip_obf_ws_left(text, new_p, floor)
        lead_ws = new_p - after_lead
        if trail_ws == 0 or lead_ws >= 1 or allow_leading_space_free_trailing_space:
            return after_lead
        return None

    if p - 5 >= floor and text[p - 5:p].lower() == "%252e":
        new_p = p - 5
        while new_p - 5 >= floor and text[new_p - 5:new_p].lower() == "%252e":
            new_p -= 5
        return _skip_obf_ws_left(text, new_p, floor)
    if p - 3 >= floor and text[p - 3:p].lower() == "%2e":
        new_p = p - 3
        while new_p - 3 >= floor and text[new_p - 3:new_p].lower() == "%2e":
            new_p -= 3
        return _skip_obf_ws_left(text, new_p, floor)

    if ch in ";6eE":
        win_s = max(floor, p - 16)
        hm = _OBF_DOT_HTML_LEFT_RE.search(text[win_s:p])
        if hm:
            return _skip_obf_ws_left(text, win_s + hm.start(), floor)

    return None


def _consume_obf_dot_right_info(
    text: str,
    pos: int,
    ceil: int,
    *,
    allow_trailing_space_after_plain_dot: bool = False,
) -> tuple[int, bool, bool] | None:
    """Try to consume ONE obfuscated or defanged dot separator starting at `pos`.

    Returns `(new_pos, is_obfuscated_dot, had_plain_trailing_space)` or `None`.
    """
    p = _skip_obf_ws_right(text, pos, ceil)
    lead_ws = p - pos
    if p >= ceil:
        return None
    ch = text[p]

    if ch in _OBF_BRACKET_CLOSE_FOR:
        want_close = _OBF_BRACKET_CLOSE_FOR[ch]
        q = _skip_obf_ws_right(text, p + 1, ceil)
        if q + 3 <= ceil and text[q:q + 3].lower() == "dot":
            q = _skip_obf_ws_right(text, q + 3, ceil)
            if q < ceil and text[q] == want_close:
                return _skip_obf_ws_right(text, q + 1, ceil), True, False
        elif q < ceil and text[q] == ".":
            q = _skip_obf_ws_right(text, q + 1, ceil)
            if q < ceil and text[q] == want_close:
                return _skip_obf_ws_right(text, q + 1, ceil), True, False

    if ch in _UNICODE_OBF_DOT_SET:
        return _skip_obf_ws_right(text, p + 1, ceil), True, False

    if lead_ws >= 1 and p + 3 <= ceil and text[p:p + 3].lower() == "dot":
        new_p = _skip_obf_ws_right(text, p + 3, ceil)
        if new_p - (p + 3) >= 1:
            return new_p, True, False

    if ch == ".":
        new_p = p
        while new_p < ceil and text[new_p] == ".":
            new_p += 1
        after_dots = new_p
        if lead_ws >= 1 or allow_trailing_space_after_plain_dot:
            new_p = _skip_obf_ws_right(text, after_dots, ceil)
        trail_ws = new_p - after_dots
        is_obf = (lead_ws >= 1) or (trail_ws >= 1) or (after_dots - p > 1)
        return new_p, is_obf, (lead_ws == 0 and trail_ws >= 1)

    if ch == "%":
        new_p = p
        while new_p < ceil:
            if new_p + 5 <= ceil and text[new_p:new_p + 5].lower() == "%252e":
                new_p += 5
            elif new_p + 3 <= ceil and text[new_p:new_p + 3].lower() == "%2e":
                new_p += 3
            else:
                break
        if new_p > p:
            return _skip_obf_ws_right(text, new_p, ceil), True, False

    if ch == "&":
        hm = _OBF_DOT_HTML_RIGHT_RE.match(text, p, min(ceil, p + 16))
        if hm:
            return _skip_obf_ws_right(text, hm.end(), ceil), True, False

    return None


def _consume_obf_local_atom_left(text: str, pos: int, floor: int) -> int:
    """Greedily scan a single local-part atom leftwards from `pos` down to `floor`."""
    p = pos
    while p > floor:
        if p - 5 >= floor and text[p - 5:p].lower() in ("%252e", "%2540"):
            break
        if p - 3 >= floor and text[p - 3:p].lower() in ("%2e", "%40"):
            break
        ch = text[p - 1]
        if ch in ";6eE":
            win_s = max(floor, p - 16)
            if _OBF_DOT_HTML_LEFT_RE.search(text[win_s:p]):
                break
        if ch in _OBF_LOCAL_CHARS or (not ch.isascii() and ch.isalpha()):
            p -= 1
            continue
        if ch == "%":
            tail5 = text[p - 1:min(len(text), p + 4)].lower()
            if tail5.startswith(("%2e", "%252e", "%40", "%2540")):
                break
            p -= 1
            continue
        break
    return p


def _scan_obf_email_anchors(
    text: str,
    anchors: list[tuple[int, int]],
    *,
    is_explicit_at: bool,
    blocked_spans: list[tuple[int, int]] = (),
) -> list[tuple[int, int]]:
    """Run the pairwise-disjoint O(N) anchor scan over `anchors`.

    For Pass 1 (`is_explicit_at=True`: `@`, `[at]`, `(at)`, `{at}`, `<at>`,
    `【at】`, `%40`, `%2540`, `&#64;`, `&#x40;`), keeps
    `allow_trailing_space_after_plain_dot=True` uniformly while guarding
    sentence-ending periods after an already-complete domain (`alice@example.edu. Please`).
    For Pass 2 (`is_explicit_at=False`: bare-word ` at `), admits trailing space
    after a plain dot only when the following label is a common TLD or a prior
    domain dot was already obfuscated, preventing English prose false positives.
    """
    if not anchors:
        return []
    n = len(text)
    spans: list[tuple[int, int]] = []
    last_end = 0
    blk_idx = 0
    n_blk = len(blocked_spans)

    for idx, (at_s, at_e) in enumerate(anchors):
        if at_s < last_end:
            continue
        while blk_idx < n_blk and blocked_spans[blk_idx][1] <= at_s:
            blk_idx += 1
        if blk_idx < n_blk and blocked_spans[blk_idx][0] < at_e:
            continue
        prev_at_e = anchors[idx - 1][1] if idx > 0 else 0
        blk_left = blocked_spans[blk_idx - 1][1] if blk_idx > 0 else 0
        left_floor = max(last_end, prev_at_e, blk_left)
        next_at_s = anchors[idx + 1][0] if idx + 1 < len(anchors) else n
        blk_right = blocked_spans[blk_idx][0] if blk_idx < n_blk else n
        right_ceil = min(next_at_s, blk_right)

        # ── Left scan: local-part ────────────────────────────────────────
        lp = _skip_obf_ws_left(text, at_s, left_floor)
        left_ws = at_s - lp
        # Never treat `REDACTION_MARKER` (`[REDACTED_THIRD_PARTY]`) as a
        # bracketed email local-part (prevents verifier drift when a preceding
        # email was redacted right before a literal `[at]`).
        if (
            lp >= len(REDACTION_MARKER)
            and text[lp - 1] == "]"
            and text[lp - len(REDACTION_MARKER) : lp] == REDACTION_MARKER
        ):
            continue
        left_quote_opens: list[str] = []
        if is_explicit_at and (text[at_s:at_e] != "@" or left_ws > 0):
            while len(left_quote_opens) < 4 and lp > left_floor and _is_unicode_wrapper_char(text[lp - 1]):
                if (
                    lp >= len(REDACTION_MARKER)
                    and text[lp - 1] == "]"
                    and text[lp - len(REDACTION_MARKER) : lp] == REDACTION_MARKER
                ):
                    break
                _l_close = text[lp - 1]
                left_quote_opens.append(_OBF_BRACKET_OPEN_FOR.get(_l_close, ""))
                lp -= 1
                lp = _skip_obf_ws_left(text, lp, left_floor)
        while lp > left_floor:
            d_prev = _consume_obf_dot_left(
                text, lp, left_floor, allow_leading_space_free_trailing_space=True
            )
            if d_prev is None or d_prev >= lp:
                break
            lp = d_prev

        atom_s = _consume_obf_local_atom_left(text, lp, left_floor)
        if atom_s == lp:
            continue
        local_start = atom_s
        while local_start > left_floor:
            d_pos = local_start
            while d_pos > left_floor:
                d_prev = _consume_obf_dot_left(text, d_pos, left_floor)
                if d_prev is None or d_prev >= d_pos:
                    break
                d_pos = d_prev
            if d_pos == local_start:
                break
            next_atom_s = _consume_obf_local_atom_left(text, d_pos, left_floor)
            if next_atom_s == d_pos:
                break
            local_start = next_atom_s
        for _want_open in reversed(left_quote_opens):
            q_lp = _skip_obf_ws_left(text, local_start, left_floor)
            if q_lp > left_floor and (
                (_want_open and text[q_lp - 1] == _want_open)
                or (not _want_open and _is_unicode_wrapper_char(text[q_lp - 1]))
            ):
                local_start = q_lp - 1
            else:
                break

        # ── Right scan: domain labels + TLD ──────────────────────────────
        rp = _skip_obf_ws_right(text, at_e, right_ceil)
        right_ws = rp - at_e
        right_quote_closes: list[str] = []
        if is_explicit_at and (text[at_s:at_e] != "@" or right_ws > 0):
            while len(right_quote_closes) < 4 and rp < right_ceil and _is_unicode_wrapper_char(text[rp]):
                _r_open = text[rp]
                right_quote_closes.append(_OBF_BRACKET_CLOSE_FOR.get(_r_open, ""))
                rp += 1
                rp = _skip_obf_ws_right(text, rp, right_ceil)
        while rp < right_ceil:
            info = _consume_obf_dot_right_info(
                text, rp, right_ceil, allow_trailing_space_after_plain_dot=True
            )
            if info is None or info[0] <= rp:
                break
            rp = info[0]

        lbl_start = rp
        while rp < right_ceil:
            ch_d = text[rp]
            if ch_d in _OBF_DOMAIN_CHARS or (not ch_d.isascii() and ch_d.isalpha()):
                rp += 1
                continue
            if ch_d == ":" and text[lbl_start:rp].lower() == "reporter-of":
                rp += 1
                continue
            break
        if rp == lbl_start:
            continue

        at_raw = text[at_s:at_e]
        tight_plain_at = (
            is_explicit_at
            and at_raw == "@"
            and left_ws == 0
            and right_ws == 0
            and not left_quote_opens
            and not right_quote_closes
        )
        domain_saw_obf_dot = False
        domain_saw_explicit_obf_dot = False
        domain_all_lower = text[lbl_start:rp].islower()
        word_at_plain_dot_pending = 0
        best_end: int | None = None

        while rp < right_ceil:
            d_pos = rp
            step_saw_obf_dot = False
            step_saw_explicit_obf_dot = False
            step_plain_trail_ws = False
            while d_pos < right_ceil:
                info = _consume_obf_dot_right_info(
                    text,
                    d_pos,
                    right_ceil,
                    allow_trailing_space_after_plain_dot=True,
                )
                if info is None or info[0] <= d_pos:
                    break
                d_pos, is_obf_d, plain_trail_ws = info
                step_saw_obf_dot = step_saw_obf_dot or is_obf_d
                if is_obf_d and not plain_trail_ws:
                    step_saw_explicit_obf_dot = True
                step_plain_trail_ws = step_plain_trail_ws or plain_trail_ws
            if d_pos == rp:
                break
            lbl_s = d_pos
            lbl_e = lbl_s
            while lbl_e < right_ceil and (
                text[lbl_e] in _OBF_DOMAIN_CHARS
                or (not text[lbl_e].isascii() and text[lbl_e].isalpha())
            ):
                lbl_e += 1
            if lbl_e == lbl_s:
                break
            next_lbl = text[lbl_s:lbl_e]
            if not next_lbl.isalpha():
                # If a trailing TLD is immediately followed by `-` or digits
                # (e.g. `bob at example. org-`, `bob at example. org-hello`,
                # `bob at example. org123`, `bob at example. church-note`) and NO
                # further dot+label continues the domain, truncate the final TLD
                # label at the first non-alpha character so glued suffixes never
                # defeat TLD matching (while preserving benign prose like
                # `Met at noon. well-known fact` whose prefix is not a known TLD).
                split_idx = 0
                while split_idx < len(next_lbl) and next_lbl[split_idx].isalpha():
                    split_idx += 1
                tld_prefix = next_lbl[:split_idx]
                tld_low = tld_prefix.lower()
                is_titlecase_tld = (
                    len(tld_prefix) >= 2
                    and tld_prefix[0].isupper()
                    and tld_prefix[1:].islower()
                )
                is_known_prefixed_tld = (
                    len(tld_prefix) >= 2
                    and (
                        (not is_titlecase_tld and tld_low in _WORD_AT_COMMON_TLDS)
                        or (is_titlecase_tld and tld_low in _TITLECASE_KNOWN_TLDS)
                    )
                )
                if is_known_prefixed_tld:
                    peek_dot = _consume_obf_dot_right_info(
                        text,
                        lbl_e,
                        right_ceil,
                        allow_trailing_space_after_plain_dot=True,
                    )
                    has_more_domain = (
                        peek_dot is not None
                        and peek_dot[0] > lbl_e
                        and peek_dot[0] < right_ceil
                        and (
                            text[peek_dot[0]] in _OBF_DOMAIN_CHARS
                            or (not text[peek_dot[0]].isascii() and text[peek_dot[0]].isalpha())
                        )
                    )
                    if not has_more_domain:
                        lbl_e = lbl_s + split_idx
                        next_lbl = tld_prefix
            elif (
                idx + 1 < len(anchors)
                and len(next_lbl) >= 4
                and _skip_obf_ws_right(text, lbl_e, right_ceil) == right_ceil
            ):
                # Two glued obfuscated emails (e.g. `bob [at] example [dot] orgbob [at] example [dot] org`):
                # `next_lbl` (`orgbob`) sits immediately before the next `[at]` anchor;
                # split off the known TLD prefix (`org`) so the glued local-part (`bob`)
                # stays intact for the following anchor instead of stranding its domain.
                low_lbl = next_lbl.lower()
                for tld_len in range(min(6, len(next_lbl) - 1), 1, -1):
                    if low_lbl[:tld_len] in _WORD_AT_COMMON_TLDS:
                        lbl_e = lbl_s + tld_len
                        next_lbl = next_lbl[:tld_len]
                        break
            commit_this_label = True

            if step_plain_trail_ws:
                if not is_explicit_at:
                    lbl_low = next_lbl.lower()
                    is_titlecase = (
                        len(next_lbl) >= 2
                        and next_lbl[0].isupper()
                        and next_lbl[1:].islower()
                    )
                    if is_titlecase:
                        if lbl_low in _TITLECASE_KNOWN_TLDS:
                            word_at_plain_dot_pending = 0
                        elif lbl_low in _PROSE_SENTENCE_STARTERS:
                            break
                        elif word_at_plain_dot_pending < 12:
                            # Speculative Titlecase intermediate subdomain (e.g. `Sub. Example. Org`);
                            # commits ONLY if a genuine TLD follows.
                            word_at_plain_dot_pending += 1
                            commit_this_label = False
                        else:
                            break
                    else:
                        is_non_prose_tld = (
                            len(next_lbl) >= 3
                            and next_lbl.isalpha()
                            and (next_lbl.islower() or next_lbl.isupper())
                            and lbl_low not in _PROSE_SENTENCE_STARTERS
                        )
                        is_multi_label_2char_tld = (
                            len(next_lbl) == 2
                            and next_lbl.isalpha()
                            and (next_lbl.islower() or next_lbl.isupper())
                            and word_at_plain_dot_pending >= 1
                            and lbl_low not in _PROSE_SENTENCE_STARTERS
                        )
                        if (
                            not domain_saw_explicit_obf_dot
                            and lbl_low not in _WORD_AT_COMMON_TLDS
                            and not is_non_prose_tld
                            and not is_multi_label_2char_tld
                        ):
                            is_valid_sub = (
                                next_lbl.islower()
                                or next_lbl.isupper()
                                or next_lbl.isdigit()
                                or not any(c.isupper() for c in next_lbl)
                            )
                            if is_valid_sub and word_at_plain_dot_pending < 12:
                                word_at_plain_dot_pending += 1
                                commit_this_label = False
                            else:
                                break
                        else:
                            word_at_plain_dot_pending = 0
                else:
                    # Explicit AT anchor: stop after an already-complete tight plain
                    # email (`alice@example.edu. Please`), or after a complete lowercase
                    # obfuscated email when followed by a Titlecase sentence word (`Please`).
                    if best_end is not None:
                        if tight_plain_at and not domain_saw_obf_dot:
                            break
                        if (
                            domain_all_lower
                            and len(next_lbl) >= 4
                            and next_lbl[0].isupper()
                            and next_lbl[1:].islower()
                        ):
                            break
            else:
                word_at_plain_dot_pending = 0

            if step_saw_obf_dot:
                domain_saw_obf_dot = True
            if step_saw_explicit_obf_dot:
                domain_saw_explicit_obf_dot = True
            if not next_lbl.islower():
                domain_all_lower = False
            rp = lbl_e
            alpha_end = lbl_s
            while alpha_end < lbl_e and text[alpha_end].isalpha():
                alpha_end += 1
            if commit_this_label and alpha_end - lbl_s >= 2:
                best_end = lbl_e

        if best_end is not None:
            for _want_close in reversed(right_quote_closes):
                q_rp = _skip_obf_ws_right(text, best_end, right_ceil)
                if q_rp < right_ceil and (
                    (_want_close and text[q_rp] == _want_close)
                    or (not _want_close and _is_unicode_wrapper_char(text[q_rp]))
                ):
                    best_end = q_rp + 1
                else:
                    break
            spans.append((local_start, best_end))
            last_end = best_end

    return spans


def _scan_obfuscated_email_spans(text: str) -> list[tuple[int, int]]:
    """2-stage O(N) anchor-driven linear scanner for obfuscated emails.

    Applies 1-to-1 Cyrillic/Greek confusable Latin folding before scanning so
    homoglyph-spoofed domains (e.g. `ex\\u0430mple`) are caught at exact indices.
    """
    if not text:
        return []
    scan_text = text if text.isascii() else text.translate(_CONFUSABLE_LATIN_TRANS)

    explicit_anchors: list[tuple[int, int]] = []
    for m in _OBF_AT_EXPLICIT_ANCHOR_RE.finditer(scan_text):
        ms, me = m.start(), m.end()
        if explicit_anchors:
            prev_s, prev_e = explicit_anchors[-1]
            gap = scan_text[prev_e:ms]
            if len(gap) <= 4 and (not gap or gap.isspace()):
                explicit_anchors[-1] = (prev_s, me)
                continue
        explicit_anchors.append((ms, me))

    pass1_spans = _scan_obf_email_anchors(
        scan_text, explicit_anchors, is_explicit_at=True
    )

    word_anchors: list[tuple[int, int]] = []
    if "at" in scan_text.lower():
        for m in _OBF_AT_WORD_ANCHOR_RE.finditer(scan_text):
            ms, me = m.start(), m.end()
            if _consume_obf_dot_left(scan_text, ms, max(0, ms - 24)) is not None:
                continue
            word_anchors.append((ms, me))

    if not word_anchors:
        return pass1_spans
    pass2_spans = _scan_obf_email_anchors(
        scan_text, word_anchors, is_explicit_at=False, blocked_spans=pass1_spans
    )
    if not pass2_spans:
        return pass1_spans
    if not pass1_spans:
        return pass2_spans
    merged = sorted(pass1_spans + pass2_spans)
    out: list[tuple[int, int]] = [merged[0]]
    for s, e in merged[1:]:
        if s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


class _LinearObfuscatedEmailScanner:
    """Drop-in O(N) linear scanner for obfuscated emails."""

    def finditer(self, text: str):
        for s, e in _scan_obfuscated_email_spans(text):
            yield _LinearSpanMatch(text, s, e)

    def findall(self, text: str) -> list[str]:
        return [text[s:e] for s, e in _scan_obfuscated_email_spans(text)]

    def search(self, text: str) -> _LinearSpanMatch | None:
        spans = _scan_obfuscated_email_spans(text)
        return _LinearSpanMatch(text, spans[0][0], spans[0][1]) if spans else None


_OBFUSCATED_EMAIL_RE = _LinearObfuscatedEmailScanner()


# ── 2-Stage O(N) Canonical Linear Phone Scanner + `pii` Superset Parity ──────
@dataclass(frozen=True, slots=True)
class _PhoneAtom:
    """Single lexed phone atom produced by Stage 1 of `_scan_phone_spans`."""

    start: int
    end: int
    digits: str
    kind: str  # "pct_plus" | "plus_plain" | "paren_plus" | "paren" | "plain"
    has_plus_prefix: bool
    sep_before: str


def _try_lex_phone_atom(
    folded: str,
    pos: int,
    n: int,
    *,
    sep_before: str,
) -> _PhoneAtom | None:
    """Lex ONE phone atom at `pos` in strict O(len(atom)) with zero backtracking
    and no arbitrary 6-digit cap on parenthesized/bracketed groups."""
    if pos >= n:
        return None
    ch = folded[pos]

    if "0" <= ch <= "9":
        dm = _PLAIN_DIGITS_RE.match(folded, pos)
        if dm is not None:
            return _PhoneAtom(pos, dm.end(), dm.group(0), "plain", False, sep_before)
        return None

    if ch == "+":
        p = pos + 1
        while p < n and folded[p] == " ":
            p += 1
        if p < n and folded[p] in _GROUP_CLOSE_FOR:
            grp = _scan_balanced_numeric_group(
                folded, p, n, allow_plus_at_start=False, reject_benign_literal=False
            )
            if grp is not None:
                return _PhoneAtom(pos, grp[0], grp[1], "paren_plus", True, sep_before)
        if p < n and "0" <= folded[p] <= "9":
            dm = _PLAIN_DIGITS_RE.match(folded, p)
            if dm is not None:
                return _PhoneAtom(pos, dm.end(), dm.group(0), "plus_plain", True, sep_before)
        return None

    if ch in _GROUP_CLOSE_FOR:
        grp = _scan_balanced_numeric_group(
            folded, pos, n, allow_plus_at_start=True, reject_benign_literal=False
        )
        if grp is None:
            return None
        end, digits, has_p = grp
        return _PhoneAtom(
            pos,
            end,
            digits,
            "paren_plus" if has_p else "paren",
            has_p,
            sep_before,
        )

    if ch == "%" and pos + 2 < n and folded[pos + 1:pos + 3].lower() == "2b":
        p = pos + 3
        while p < n and folded[p] == " ":
            p += 1
        if p < n and folded[p] in _GROUP_CLOSE_FOR:
            grp = _scan_balanced_numeric_group(
                folded, p, n, allow_plus_at_start=False, reject_benign_literal=False
            )
            if grp is not None:
                return _PhoneAtom(pos, grp[0], grp[1], "pct_plus", True, sep_before)
        if p < n and "0" <= folded[p] <= "9":
            dm = _PLAIN_DIGITS_RE.match(folded, p)
            if dm is not None:
                return _PhoneAtom(pos, dm.end(), dm.group(0), "pct_plus", True, sep_before)
    return None


def _is_valid_phone_atoms(atoms: list[_PhoneAtom], folded: str = "") -> bool:
    """Stage-2 canonical predicate deciding whether a lexed atom run is a phone."""
    if not atoms:
        return False
    digits = "".join(a.digits for a in atoms)
    n_digits = len(digits)
    if n_digits < 5:
        return False
    n_atoms = len(atoms)
    has_plus = atoms[0].has_plus_prefix
    has_paren = any(a.kind in ("paren", "paren_plus") for a in atoms)
    single_digit_parens = sum(1 for a in atoms if a.kind == "paren" and len(a.digits) == 1)

    # Rule 1: Explicit international `+` / `(+CC)` / `+[CC]` / `%2B`
    if has_plus:
        if n_digits >= 8:
            return True
        if atoms[0].kind == "pct_plus" and n_digits >= 7 and digits[0] != "0":
            return True
        # Match `pii.PHONE`'s `+\d{1,3}(?:[ .-]\d{2,4}){2,4}` (5..7 digits)
        if (
            n_atoms >= 3
            and 1 <= len(atoms[0].digits) <= 3
            and all(2 <= len(a.digits) <= 4 for a in atoms[1:3])
        ):
            return True
        if folded:
            run_slice = folded[atoms[0].start:atoms[-1].end]
            if _PII_PHONE_STR_RE.search(run_slice) or _PII_FICTIONAL_LOCAL_STR_RE.search(run_slice):
                return True
        return False

    if n_digits < 7:
        return False

    # Rule 2: Explicit international exit code `00` (including `00-0*` / `000-`
    # separated runs carrying non-zero digits, while excluding all-zero padding)
    # or NANP international exit code `011`.
    if digits.startswith("00") and n_digits >= 10:
        if digits[2] != "0":
            return True
        if n_atoms >= 2 and any(c != "0" for c in digits[2:]):
            return True
    if digits.startswith("011") and n_digits >= 10 and digits[3] != "0":
        return True

    # Rule 3: Fictional local 7-digit NANP `555-01xx` or spaced 3-4 with separator
    if n_digits == 7:
        if digits.startswith("55501"):
            return True
        if (
            n_atoms == 7
            and all(len(a.digits) == 1 for a in atoms)
            and any(not ch.isspace() for ch in atoms[3].sep_before)
        ):
            return True
        return False

    # Rule 4: Obfuscated parenthesized single-digit runs or single-digit separated runs
    if single_digit_parens >= 3 and n_digits >= 10:
        return True
    if n_digits >= 10 and sum(1 for a in atoms if len(a.digits) == 1) >= 8:
        return True

    # Rule 5: Parenthesized/bracketed area/group phone shapes
    if has_paren:
        if n_atoms == 1 and folded and atoms[0].kind == "paren":
            inner = folded[atoms[0].start + 1:atoms[0].end - 1].strip()
            if _NON_PHONE_BENIGN_RE.fullmatch(inner):
                return False
        if n_digits >= 10:
            return True
        if n_digits >= 8 and digits[0] == "0" and digits[1] != "0":
            return True
        if folded:
            run_slice = folded[atoms[0].start:atoms[-1].end]
            if _PII_FICTIONAL_LOCAL_STR_RE.search(run_slice) or _PII_PHONE_STR_RE.search(run_slice):
                return True
        return False

    # Rule 6: National leading-0 phones (no `+`, no parens)
    if digits[0] == "0" and digits[1] != "0":
        if n_atoms == 1:
            return 10 <= n_digits <= 12
        if n_digits >= 9:
            return True
        if n_digits == 8:
            if (
                n_atoms == 3
                and len(atoms[0].digits) == 2
                and len(atoms[1].digits) == 2
                and len(atoms[2].digits) == 4
                and atoms[1].sep_before == atoms[2].sep_before
                and atoms[1].sep_before in ("-", "/")
                and 1900 <= int(atoms[2].digits) <= 2199
            ):
                return False
            return True
        return False

    # Rule 7: Non-zero national & NANP phones (no `+`, no parens)
    if digits[0] != "0":
        if n_atoms == 1:
            if n_digits == 10 and digits[0] in "23456789":
                return True
            if n_digits == 11 and digits[0] == "1" and digits[1] in "23456789":
                return True
            return False

        if n_digits >= 10:
            if (
                n_atoms == 4
                and all(a.sep_before == "." for a in atoms[1:])
                and all(
                    1 <= len(a.digits) <= 3
                    and (len(a.digits) == 1 or a.digits[0] != "0")
                    and int(a.digits) <= 255
                    for a in atoms
                )
            ):
                return False
            return True

    # Parity backstop: any run containing a `pii.FICTIONAL_LOCAL_PHONE` or
    # `pii.PHONE` match (e.g. `Dial 9-555-01xx`, `Line 2: 555-01xx`, `000-555-01xx`)
    # is accepted whole so prefixes are never dropped and `verify_bundle_clean`
    # never diverges from `_scan_phone_spans`.
    if folded:
        run_slice = folded[atoms[0].start:atoms[-1].end]
        if _PII_FICTIONAL_LOCAL_STR_RE.search(run_slice) or _PII_PHONE_STR_RE.search(run_slice):
            return True
    return False


def _split_glued_phone_run(run: list[_PhoneAtom], folded: str = "") -> list[list[_PhoneAtom]]:
    """Split two complete phones glued directly at a multi-digit area paren
    (total > 18 digits) without ever splitting single compound international
    numbers or exposing an invalid prefix."""
    if len(run) < 2:
        return [run]
    total_digits = sum(len(a.digits) for a in run)
    if total_digits <= 18 or run[0].has_plus_prefix:
        return [run]
    all_digits = "".join(a.digits for a in run)
    if all_digits.startswith(("00", "011")):
        return [run]

    parts: list[list[_PhoneAtom]] = []
    cur: list[_PhoneAtom] = [run[0]]
    cur_digits = len(run[0].digits)
    rem_digits = total_digits - cur_digits
    for atom in run[1:]:
        if (
            atom.kind == "paren"
            and len(atom.digits) >= 2
            and atom.sep_before == ""
            and cur_digits >= 7
            and rem_digits >= 7
        ):
            parts.append(cur)
            cur = [atom]
            cur_digits = len(atom.digits)
            rem_digits -= cur_digits
        else:
            cur.append(atom)
            cur_digits += len(atom.digits)
            rem_digits -= len(atom.digits)
    if cur:
        parts.append(cur)
    if len(parts) > 1 and all(_is_valid_phone_atoms(part, folded) for part in parts):
        return parts
    return [run]


def _mask_spans_with_spaces(text: str, spans: tuple[tuple[int, int], ...]) -> str:
    """Replace each `(s, e)` in `spans` with `e - s` ASCII spaces (strictly 1:1
    index-preserving, O(N))."""
    if not spans:
        return text
    chunks: list[str] = []
    cursor = 0
    for s, e in spans:
        if s > cursor:
            chunks.append(text[cursor:s])
        chunks.append(" " * (e - s))
        cursor = e
    if cursor < len(text):
        chunks.append(text[cursor:])
    return "".join(chunks)


def _attach_phone_suffix(
    folded: str,
    e: int,
    n: int,
    safe_spans: tuple[tuple[int, int], ...] = (),
) -> int:
    """Extend `e` across immediately attached non-whitespace non-wrapper phone
    suffixes and `;ext=...` parameters, stopping cleanly before any `safe_spans`
    interval (UUID / hex digest / ISO timestamp) so timestamps are never sheared."""
    limit = n
    if safe_spans:
        idx = bisect_right(safe_spans, (e, -1))
        if idx > 0 and safe_spans[idx - 1][0] <= e < safe_spans[idx - 1][1]:
            limit = e
        elif idx < len(safe_spans):
            limit = safe_spans[idx][0]
    start_e = e
    while (
        e < limit
        and not folded[e].isspace()
        and folded[e] not in _RIGHT_WRAPPERS
        and folded[e] not in "([{<\"'\u3010\u3011"
    ):
        e += 1
    if limit < n and e == limit and e > start_e and folded[e - 1] in "/-_":
        e -= 1
    while e < limit and folded[e] == ";":
        ext_m = _PHONE_EXT_RE.match(folded, e)
        if not ext_m or ext_m.end() > limit:
            break
        e = ext_m.end()
    return e


def _expand_unclosed_foreign_prefix(folded: str, s: int) -> int:
    """If a phone span starts immediately after unclosed/over-deep `(`/`[`
    preceded by a foreign numeric or `+` prefix (e.g. `+<cc>(<own-10d>` or
    `+<cc>(((((((<own-10d>)))))))`), extend `s` left across that prefix so the
    foreign prefix can never be dropped to match a requester's own local digits."""
    if s <= 0:
        return s
    p = s
    saw_open = False
    steps = 0
    while p > 0 and steps < 16 and (folded[p - 1] == " " or folded[p - 1] in _GROUP_OPEN_CHARS):
        if folded[p - 1] in _GROUP_OPEN_CHARS:
            saw_open = True
        p -= 1
        steps += 1
    if not saw_open or p <= 0:
        return s
    # Check whether immediately before the open paren/bracket is `+<digits>` or `<digits>`
    end_pre = p
    if not ("0" <= folded[p - 1] <= "9"):
        return s
    while p > 0 and "0" <= folded[p - 1] <= "9":
        p -= 1
    digit_len = end_pre - p
    if digit_len == 0 or digit_len > 6:
        return s
    has_plus = False
    q = p
    while q > 0 and p - q < 2 and folded[q - 1] == " ":
        q -= 1
    if q > 0 and folded[q - 1] == "+":
        p = q - 1
        has_plus = True
    # Only expand if there is an explicit `+` OR a tight (no-space) foreign digit prefix
    # right before `(`/`[` (e.g. `+<cc>(...`, `00<cc>(...`, `<cc>(...`), so benign
    # `"Item 1 (201-555-0101)"` with balanced parens is already handled in Stage 1.
    # Never shear digits off a preceding benign clock (`HH:MM` / `HH:MM:SS`),
    # date (`YYYY-MM-DD`), or IPv4 (`A.B.C.D`) literal when `has_plus` is False.
    if not has_plus and p > 0 and folded[p - 1] in (":", "-", "."):
        if folded[p - 1] == ":":
            for win in (8, 5):
                ws = end_pre - win
                if ws >= 0 and (ws == 0 or not folded[ws - 1].isalnum()):
                    cand = folded[ws:end_pre]
                    if _BENIGN_CLOCK_HMS_RE.fullmatch(cand) or _BENIGN_CLOCK_HM_RE.fullmatch(cand):
                        return s
        elif folded[p - 1] == "-":
            ws = end_pre - 10
            if ws >= 0 and (ws == 0 or not folded[ws - 1].isalnum()):
                if _BENIGN_DATE_RE.fullmatch(folded[ws:end_pre]):
                    return s
        elif folded[p - 1] == ".":
            ws = end_pre
            while ws > 0 and (folded[ws - 1].isdigit() or folded[ws - 1] == "."):
                ws -= 1
            if (ws == 0 or not folded[ws - 1].isalnum()) and _BENIGN_IPV4_RE.fullmatch(
                folded[ws:end_pre]
            ):
                return s
    if has_plus or (end_pre < s and folded[end_pre] in _GROUP_OPEN_CHARS):
        if p == 0 or not folded[p - 1].isalnum():
            return p
    return s


def _classify_benign_literal(s: str) -> str | None:
    if _BENIGN_DATE_RE.fullmatch(s):
        return "date"
    if _BENIGN_CLOCK_HM_RE.fullmatch(s):
        return "clock_hm"
    if _BENIGN_CLOCK_HMS_RE.fullmatch(s):
        return "clock_hms"
    if _BENIGN_IPV4_RE.fullmatch(s):
        return "ipv4"
    return None


def _benign_atom_range_kind(run: list[_PhoneAtom], start: int, end: int, folded: str) -> str | None:
    """Classify `run[start:end]` as a standalone benign `'date'`, `'clock_hm'`,
    `'clock_hms'`, or `'ipv4'` (including `IPv4:port`), else `None` (strict O(1))."""
    count = end - start
    if count <= 0 or count > 5 or run[start].has_plus_prefix:
        return None
    s = folded[run[start].start:run[end - 1].end]
    kind = _classify_benign_literal(s)
    if kind is not None:
        return kind
    if count == 1 and run[start].kind == "paren":
        inner = s[1:-1].strip()
        return _classify_benign_literal(inner)
    if (
        count == 5
        and run[start + 4].sep_before == ":"
        and run[start + 4].kind == "plain"
        and 1 <= len(run[start + 4].digits) <= 5
        and int(run[start + 4].digits) <= 65535
        and _BENIGN_IPV4_RE.fullmatch(folded[run[start].start:run[start + 3].end])
    ):
        return "ipv4"
    return None


def _benign_transition_allowed(
    prev_kind: str,
    prev_sep: str,
    next_kind: str,
    prev_is_paren: bool,
    next_is_paren: bool,
) -> bool:
    """True iff two adjacent benign atoms across `prev_sep` form a legitimate
    non-phone sequence (never glued `""`, never `/`, never IPv4+clock, never
    mismatched `HH:MM:SS-HH:MM` 10-digit compounds)."""
    if prev_sep == "-":
        return (
            not prev_is_paren
            and not next_is_paren
            and prev_kind == next_kind
            and prev_kind in ("date", "clock_hm", "clock_hms")
        )
    if prev_sep != "" and prev_sep.isspace():
        if prev_kind == "ipv4" or next_kind == "ipv4":
            return prev_kind == "ipv4" and next_kind == "ipv4"
        if prev_kind.startswith("clock") and next_kind.startswith("clock"):
            return prev_kind == next_kind and not prev_is_paren and not next_is_paren
        return True
    return False


def _trim_or_reject_benign_run(run: list[_PhoneAtom], folded: str) -> list[list[_PhoneAtom]]:
    """Strict O(len(run)), O(1)-stack iterative benign-run filter.

    Applies benign date/time/IPv4 exemptions ONLY to complete lexed runs or
    legitimate benign sequences (e.g. `2026-12-13 10:00`, `08:00 - 09:30`,
    `2026-12-13 - 2026-12-14`, `(1) 12:34`, `"12:34 " * 1200`), or splits off
    leading benign prefixes separated by whitespace from a standalone valid
    phone (`2026-12-13 201-555-0101`), while never skipping unbounded `(d) `
    runs, glued `""`, `/`, or IPv4+clock chains.
    """
    n_run = len(run)
    if n_run == 0 or run[0].has_plus_prefix:
        return [run] if n_run else []

    idx = 0
    # Allow at most ONE leading `(d) ` / `[d] ` list-item marker (never unbounded runs).
    if (
        n_run >= 2
        and run[0].kind == "paren"
        and len(run[0].digits) == 1
        and run[1].sep_before != ""
        and run[1].sep_before.isspace()
    ):
        idx = 1

    last_ws_after_benign: int | None = None
    prev_kind: str | None = None
    prev_sep: str | None = None
    prev_is_paren = False
    while idx < n_run:
        if run[idx].has_plus_prefix:
            break
        if n_run - idx <= 5:
            tail_kind = _benign_atom_range_kind(run, idx, n_run, folded)
            if tail_kind is not None:
                tail_is_paren = (n_run - idx == 1) and run[idx].kind == "paren"
                if prev_kind is None or (
                    prev_sep is not None
                    and _benign_transition_allowed(
                        prev_kind, prev_sep, tail_kind, prev_is_paren, tail_is_paren
                    )
                ):
                    return []
                break
        max_k = min(n_run - idx - 1, 5)
        best_k = 0
        cur_kind: str | None = None
        for k in range(max_k, 0, -1):
            kind = _benign_atom_range_kind(run, idx, idx + k, folded)
            if kind is not None:
                best_k = k
                cur_kind = kind
                break
        if best_k == 0 or cur_kind is None:
            break
        cur_is_paren = (best_k == 1) and run[idx].kind == "paren"
        if prev_kind is not None and (
            prev_sep is None
            or not _benign_transition_allowed(
                prev_kind, prev_sep, cur_kind, prev_is_paren, cur_is_paren
            )
        ):
            break
        nxt = idx + best_k
        sep = run[nxt].sep_before
        if sep != "" and (
            sep.isspace()
            or ("|" in sep and sep.count("|") == 1 and all(ch == "|" or ch.isspace() for ch in sep))
        ):
            last_ws_after_benign = nxt
            prev_kind = cur_kind
            prev_sep = " "
            prev_is_paren = cur_is_paren
            idx = nxt
            continue
        if (
            "-" in sep
            and sep.count("-") == 1
            and all(ch == "-" or ch.isspace() for ch in sep)
            and cur_kind in ("date", "clock_hm", "clock_hms")
            and not cur_is_paren
        ):
            prev_kind = cur_kind
            prev_sep = "-"
            prev_is_paren = False
            idx = nxt
            continue
        break

    if last_ws_after_benign is not None:
        rest = run[last_ws_after_benign:]
        if _is_valid_phone_atoms(rest, folded):
            return [rest]
    return [run]


def _scan_phone_spans_with_core(
    folded: str,
    safe_spans: tuple[tuple[int, int], ...],
    *,
    raw_text: str | None = None,
) -> list[tuple[int, int, int, int]]:
    """2-stage O(N) canonical linear phone scanner + exact `pii` superset parity,
    returning sorted disjoint `(exp_start, exp_end, core_start, core_end)` tuples."""
    n = len(folded)
    if n < 7 or not _DIGIT_RE.search(folded):
        return []
    n_safe = len(safe_spans)
    safe_idx = 0

    raw_runs: list[list[_PhoneAtom]] = []
    cur_run: list[_PhoneAtom] = []

    def _flush_run() -> None:
        if cur_run:
            raw_runs.append(list(cur_run))
            cur_run.clear()

    def _in_safe(pos: int) -> int | None:
        nonlocal safe_idx
        while safe_idx < n_safe and safe_spans[safe_idx][1] <= pos:
            safe_idx += 1
        if safe_idx < n_safe and safe_spans[safe_idx][0] <= pos < safe_spans[safe_idx][1]:
            return safe_spans[safe_idx][1]
        return None

    def _overlaps_safe(s: int, e: int) -> int | None:
        nonlocal safe_idx
        while safe_idx < n_safe and safe_spans[safe_idx][1] <= s:
            safe_idx += 1
        if safe_idx < n_safe and safe_spans[safe_idx][0] < e:
            return safe_spans[safe_idx][1]
        return None

    def _run_is_explicit_intl() -> bool:
        if not cur_run:
            return False
        if cur_run[0].has_plus_prefix:
            return True
        return cur_run[0].digits.startswith(("00", "011"))

    i = 0
    while i < n:
        if not cur_run:
            start_m = _PHONE_ATOM_START_RE.search(folded, i)
            if not start_m:
                break
            i = start_m.start()
        safe_end = _in_safe(i)
        if safe_end is not None:
            _flush_run()
            i = safe_end
            continue

        atom = _try_lex_phone_atom(folded, i, n, sep_before="")
        if atom is not None:
            ov_end = _overlaps_safe(atom.start, atom.end)
            if ov_end is not None:
                _flush_run()
                i = ov_end
                continue
        fail_advance = i + 1
        if atom is None and (folded[i] == "+" or folded[i] in _GROUP_OPEN_CHARS):
            u = i
            lead_plus = False
            if folded[u] == "+":
                lead_plus = True
                u += 1
            while u < n and folded[u] in _GROUP_OPEN_AND_SEP_CHARS:
                u += 1
            if not lead_plus and u < n and folded[u] == "+":
                lead_plus = True
                u += 1
                while u < n and folded[u] in _GROUP_OPEN_AND_SEP_CHARS:
                    u += 1
            if (
                u > i
                and u < n
                and "0" <= folded[u] <= "9"
                and (lead_plus or folded[u] == "0")
                and _in_safe(u) is None
            ):
                dm = _PLAIN_DIGITS_RE.match(folded, u)
                if dm is not None:
                    end_u = dm.end()
                    while end_u < n and folded[end_u] in _GROUP_CLOSE_CHARS:
                        end_u += 1
                    if _overlaps_safe(i, end_u) is None:
                        atom = _PhoneAtom(
                            i,
                            end_u,
                            dm.group(0),
                            "paren_plus" if lead_plus else "paren",
                            lead_plus,
                            "",
                        )
            elif u > i:
                fail_advance = u
        elif atom is None and folded[i] == "%" and i + 2 < n and folded[i + 1:i + 3].lower() == "2b":
            u = i + 3
            while u < n and folded[u] == " ":
                u += 1
            fail_advance = max(i + 1, u)
        if atom is None:
            _flush_run()
            i = fail_advance
            continue

        if atom.has_plus_prefix and cur_run:
            _flush_run()
        cur_run.append(atom)
        i = atom.end

        while i < n:
            close_end = i
            if close_end < n and folded[close_end] in _GROUP_CLOSE_CHARS:
                # Allow stray closing wrapper (e.g. `+44 (0)) (2015550101`) when
                # inside an explicit international run or short wrapper prefix,
                # never crossing prose parens after a complete phone (`(see 201-555-0101) 2026`).
                if _run_is_explicit_intl() or (
                    cur_run[-1].kind in ("paren", "paren_plus")
                    and sum(len(a.digits) for a in cur_run) < 7
                ):
                    while close_end < n and folded[close_end] in _GROUP_CLOSE_CHARS:
                        close_end += 1
            sep_m = _PHONE_SEP_RE.match(folded, close_end)
            sep_end = sep_m.end() if sep_m is not None else close_end
            # Consume compound `+-` / `+ ` mid-run separators (e.g. `+44+-201-555-0101`)
            # without splitting the active run.
            while sep_end + 1 < n and folded[sep_end] == "+" and folded[sep_end + 1] in _PHONE_SEP_CHARS:
                sep_end += 1
                sep_m2 = _PHONE_SEP_RE.match(folded, sep_end)
                if sep_m2 is not None:
                    sep_end = sep_m2.end()
            sep_str = folded[close_end:sep_end]

            if _in_safe(sep_end) is not None:
                _flush_run()
                i = sep_end
                break

            if not sep_str and close_end == i:
                prev_is_paren = cur_run[-1].kind in ("paren", "paren_plus")
                next_is_paren = sep_end < n and folded[sep_end] in _GROUP_OPEN_CHARS
                if not (prev_is_paren or next_is_paren):
                    _flush_run()
                    break

            next_atom = _try_lex_phone_atom(folded, sep_end, n, sep_before=sep_str)
            if next_atom is not None:
                ov_next = _overlaps_safe(next_atom.start, next_atom.end)
                if ov_next is not None:
                    _flush_run()
                    i = ov_next
                    break
            if next_atom is None and sep_end < n and folded[sep_end] in _GROUP_CLOSE_FOR:
                # Linearly consume unclosed/mismatched/deeply-nested/space-padded/
                # inner-separator wrapper continuations into the active run (strict O(N)).
                u = sep_end
                while u < n and folded[u] in _GROUP_OPEN_AND_SEP_CHARS:
                    u += 1
                if (
                    u < n
                    and "0" <= folded[u] <= "9"
                    and _in_safe(u) is None
                ):
                    dm = _PLAIN_DIGITS_RE.match(folded, u)
                    if dm is not None:
                        end_u = dm.end()
                        while end_u < n and folded[end_u] in _GROUP_CLOSE_CHARS:
                            end_u += 1
                        if _overlaps_safe(sep_end, end_u) is None:
                            next_atom = _PhoneAtom(
                                sep_end, end_u, dm.group(0), "paren", False, sep_str
                            )
                if next_atom is None:
                    _flush_run()
                    i = max(sep_end + 1, u)
                    break
            if next_atom is None:
                _flush_run()
                i = sep_end + 1
                break
            if next_atom.has_plus_prefix:
                _flush_run()
                i = sep_end
                break

            cur_run.append(next_atom)
            i = next_atom.end

    _flush_run()

    out_spans: list[tuple[int, int, int, int]] = []
    for raw_run in raw_runs:
        for run in _trim_or_reject_benign_run(raw_run, folded):
            if len(run) == 1 and run[0].kind == "plain" and len(run[0].digits) < 7:
                continue
            if (
                len(run) >= 2
                and run[0].kind == "plain"
                and run[0].digits == "1"
                and run[0].start > 0
                and folded[run[0].start - 1].isalpha()
                and run[1].kind == "paren"
                and run[1].sep_before == ""
            ):
                run = run[1:]

            for sub in _split_glued_phone_run(run, folded):
                if not _is_valid_phone_atoms(sub, folded):
                    continue
                core_s = _expand_unclosed_foreign_prefix(folded, sub[0].start)
                core_e = sub[-1].end
                # Strict O(N) suffix cursor: skip re-scanning suffixes already covered
                # by an earlier extended span (prevents Theta(N^2) on glued phones).
                if out_spans and core_e <= out_spans[-1][1]:
                    prev = out_spans[-1]
                    out_spans[-1] = (prev[0], prev[1], prev[2], max(prev[3], core_e))
                    continue
                s = core_s
                e = _attach_phone_suffix(folded, core_e, n, safe_spans)
                if out_spans and s < out_spans[-1][1]:
                    prev = out_spans[-1]
                    out_spans[-1] = (prev[0], max(prev[1], e), prev[2], max(prev[3], core_e))
                else:
                    out_spans.append((s, e, core_s, core_e))

    # ── Mathematical Superset Parity Sweep over `pii.PHONE` & `pii.FICTIONAL_LOCAL_PHONE` ──
    # Guarantees by construction that NO span `pii.addresses_a_person` would flag
    # (on either raw or digit-folded views outside `safe_spans`) can ever be missed.
    parity_hits: list[tuple[int, int, int, int]] = []

    def _collect_parity(masked_src: str, *, expand_folded_digits: bool) -> None:
        for pat in (_PII_PHONE_STR_RE, _PII_FICTIONAL_LOCAL_STR_RE):
            last_parity_end = 0
            for pm in pat.finditer(masked_src):
                ms, me = pm.start(), pm.end()
                if me <= last_parity_end:
                    continue
                if expand_folded_digits:
                    # Expand ONLY across non-ASCII folded digits in `masked_src`
                    # (never crossing into ASCII digits or space-masked `safe_spans`
                    # such as UUIDs / hex digests / ISO timestamps).
                    while (
                        ms > 0
                        and not masked_src[ms - 1].isascii()
                        and "0" <= folded[ms - 1] <= "9"
                    ):
                        ms -= 1
                    while (
                        me < n
                        and not masked_src[me].isascii()
                        and "0" <= folded[me] <= "9"
                    ):
                        me += 1
                ms = _expand_unclosed_foreign_prefix(folded, ms)
                # Fast-skip if already fully covered by an existing span in out_spans
                if out_spans:
                    idx = bisect_right(out_spans, (ms, 1 << 62, 1 << 62, 1 << 62)) - 1
                    if idx >= 0 and out_spans[idx][0] <= ms and me <= out_spans[idx][1]:
                        last_parity_end = max(last_parity_end, out_spans[idx][1])
                        continue
                pe = _attach_phone_suffix(folded, me, n, safe_spans)
                last_parity_end = max(last_parity_end, pe)
                parity_hits.append((ms, pe, ms, me))

    masked_folded = _mask_spans_with_spaces(folded, safe_spans)
    _collect_parity(masked_folded, expand_folded_digits=False)
    if raw_text is not None and raw_text != folded and len(raw_text) == n:
        raw_safe_spans = _safe_token_spans(raw_text)
        masked_raw = _mask_spans_with_spaces(raw_text, raw_safe_spans)
        _collect_parity(masked_raw, expand_folded_digits=True)

    if parity_hits:
        combined = sorted(out_spans + parity_hits, key=lambda item: (item[0], -item[1]))
        merged: list[tuple[int, int, int, int]] = [combined[0]]
        for s, e, cs, ce in combined[1:]:
            ps, pe, pcs, pce = merged[-1]
            if s < pe:
                merged[-1] = (ps, max(pe, e), min(pcs, cs), max(pce, ce))
            else:
                merged.append((s, e, cs, ce))
        out_spans = merged

    return out_spans


def _scan_phone_spans(
    folded: str,
    safe_spans: tuple[tuple[int, int], ...],
    *,
    raw_text: str | None = None,
) -> list[tuple[int, int]]:
    """Return disjoint `(start, end)` spans of all phones in `folded` (strict O(N))."""
    return [
        (s, e)
        for s, e, _, _ in _scan_phone_spans_with_core(folded, safe_spans, raw_text=raw_text)
    ]


# ── Span-Preserving Iterative Decoder ────────────────────────────────────────
def _decode_with_span_map(
    text: str,
    *,
    max_rounds: int = 32,
) -> tuple[str, list[tuple[int, int]]]:
    """Iteratively decode percent-escapes, HTML5 named/leading-zero numeric
    entities (with or without trailing semicolon), and NFKD+combining-mark/Cc/
    Cs/`Mn`/`Mc`/`Me`/`Cf` stripping inside each round while preserving exact
    `(orig_start, orig_end)` character spans back to `text`."""
    if (
        text.isascii()
        and "%" not in text
        and "&" not in text
        and not _ASCII_CTRL_SPOOF_RE.search(text)
    ):
        return text, [(i, i + 1) for i in range(len(text))]
    cur_text = text
    span_map: list[tuple[int, int]] = [(i, i + 1) for i in range(len(text))]
    max_len = max(len(text) * 4, 65536)

    for _ in range(max_rounds):
        if len(cur_text) > max_len:
            break
        changed = False
        if "%" in cur_text:
            new_chars: list[str] = []
            new_spans: list[tuple[int, int]] = []
            cursor = 0
            for m in _PCT_RUN_RE.finditer(cur_text):
                ms, me = m.start(), m.end()
                if ms > cursor:
                    new_chars.extend(cur_text[cursor:ms])
                    new_spans.extend(span_map[cursor:ms])
                raw_bytes = bytes.fromhex(cur_text[ms:me].replace("%", ""))
                if raw_bytes.isascii():
                    new_chars.extend(raw_bytes.decode("ascii"))
                    for pos in range(ms, me, 3):
                        new_spans.append((span_map[pos][0], span_map[pos + 2][1]))
                else:
                    n_b = len(raw_bytes)
                    bi = 0
                    while bi < n_b:
                        b = raw_bytes[bi]
                        pos = ms + bi * 3
                        if b < 0x80:
                            new_chars.append(chr(b))
                            new_spans.append((span_map[pos][0], span_map[pos + 2][1]))
                            bi += 1
                        else:
                            run_bi = bi
                            while bi < n_b and raw_bytes[bi] >= 0x80:
                                bi += 1
                            decoded_u = raw_bytes[run_bi:bi].decode("utf-8", errors="replace")
                            orig_span = (
                                span_map[ms + run_bi * 3][0],
                                span_map[ms + bi * 3 - 1][1],
                            )
                            for dc in decoded_u:
                                new_chars.append(dc)
                                new_spans.append(orig_span)
                cursor = me
                changed = True
            if changed:
                if cursor < len(cur_text):
                    new_chars.extend(cur_text[cursor:])
                    new_spans.extend(span_map[cursor:])
                cur_text = "".join(new_chars)
                span_map = new_spans

        if "&" in cur_text:
            html_changed = False
            new_chars = []
            new_spans = []
            cursor = 0
            for m in _HTML_ENTITY_RE.finditer(cur_text):
                ms, me = m.start(), m.end()
                raw_ent = m.group(0)
                unescaped = _safe_html_unescape(raw_ent)
                if unescaped != raw_ent:
                    if ms > cursor:
                        new_chars.extend(cur_text[cursor:ms])
                        new_spans.extend(span_map[cursor:ms])
                    orig_span = (span_map[ms][0], span_map[me - 1][1])
                    for dc in unescaped:
                        new_chars.append(dc)
                        new_spans.append(orig_span)
                    cursor = me
                    html_changed = True
            if html_changed:
                if cursor < len(cur_text):
                    new_chars.extend(cur_text[cursor:])
                    new_spans.extend(span_map[cursor:])
                cur_text = "".join(new_chars)
                span_map = new_spans
                changed = True

        if not (cur_text.isascii() and not _ASCII_CTRL_SPOOF_RE.search(cur_text)):
            strip_changed = False
            step_chars: list[str] = []
            step_spans: list[tuple[int, int]] = []
            cursor = 0
            for m_ns in _NON_SAFE_ASCII_RE.finditer(cur_text):
                pos = m_ns.start()
                ch = m_ns.group(0)
                if _is_invisible_spoof_char(ch):
                    if pos > cursor:
                        step_chars.extend(cur_text[cursor:pos])
                        step_spans.extend(span_map[cursor:pos])
                    cursor = pos + 1
                    strip_changed = True
                    continue
                if ch.isascii():
                    continue
                folded_digit = _PUNCTUATED_UNICODE_DIGIT_TRANS.get(ord(ch))
                if folded_digit is not None:
                    if pos > cursor:
                        step_chars.extend(cur_text[cursor:pos])
                        step_spans.extend(span_map[cursor:pos])
                    step_chars.append(folded_digit)
                    step_spans.append(span_map[pos])
                    cursor = pos + 1
                    strip_changed = True
                    continue
                decomp = unicodedata.normalize("NFKD", ch)
                emitted = [
                    c for c in decomp
                    if not _is_invisible_spoof_char(c)
                    and unicodedata.category(c) not in _COMBINING_OR_FORMAT_CATEGORIES
                ]
                if len(emitted) != 1 or emitted[0] != ch:
                    if pos > cursor:
                        step_chars.extend(cur_text[cursor:pos])
                        step_spans.extend(span_map[cursor:pos])
                    sp = span_map[pos]
                    for c in emitted:
                        step_chars.append(c)
                        step_spans.append(sp)
                    cursor = pos + 1
                    strip_changed = True
            if strip_changed:
                if cursor < len(cur_text):
                    step_chars.extend(cur_text[cursor:])
                    step_spans.extend(span_map[cursor:])
                cur_text = "".join(step_chars)
                span_map = step_spans
                changed = True

        if not changed:
            break

    return cur_text, span_map


def _safe_token_spans(text: str) -> tuple[tuple[int, int], ...]:
    """Return spans of genuine UUIDs, 32+-char hex digests, and ISO timestamps."""
    return tuple((m.start(), m.end()) for m in _SAFE_TOKEN_RE.finditer(text))


def _iso_timestamp_spans(text: str) -> tuple[tuple[int, int], ...]:
    """Return spans of genuine ISO-8601 timestamps."""
    return tuple((m.start(), m.end()) for m in _ISO_TIMESTAMP_RE.finditer(text))


def _is_inside_safe_token(
    safe_spans: tuple[tuple[int, int], ...],
    start: int,
    end: int,
) -> bool:
    if not safe_spans:
        return False
    idx = bisect_right(safe_spans, (start, 1 << 62)) - 1
    return idx >= 0 and safe_spans[idx][0] <= start and end <= safe_spans[idx][1]


# ── Canonical Identity & RequesterIdentity ───────────────────────────────────
_ASCII_PHONE_BODY_RE = re.compile(r"\A[0-9 \-()./_:]+\Z")


def _canonicalize_phone_digits(raw_phone: str) -> str | None:
    """Normalize a phone string (after scheme stripping) to canonical form, or None."""
    text = raw_phone.strip()
    if text.lower().startswith("%2b"):
        text = "+" + text[3:]
    if text.startswith("("):
        paren_cc = _PAREN_CC_PREFIX_RE.match(text)
        if paren_cc:
            text = "+" + paren_cc.group(1) + paren_cc.group(2)
    has_plus = text.startswith("+")
    body = text[1:] if has_plus else text
    if not body.isascii():
        folded_body: list[str] = []
        for c in body:
            cp = ord(c)
            if cp in _UNICODE_DASH_CODEPOINTS:
                folded_body.append("-")
            elif cp in _UNICODE_DOT_CODEPOINTS:
                folded_body.append(".")
            else:
                folded_body.append(c)
        body = "".join(folded_body)
    if not _ASCII_PHONE_BODY_RE.fullmatch(body):
        return None
    digits = _NON_DIGIT_RE.sub("", body)
    if not digits:
        return None
    if has_plus:
        if 8 <= len(digits) <= 15:
            return "+" + digits
        return None
    if len(digits) == 7 and digits.startswith("55501"):
        return digits
    if len(digits) == 10 and digits[0] in "23456789":
        return "+1" + digits
    if len(digits) == 11 and digits[0] == "1" and digits[1] in "23456789":
        return "+" + digits
    if digits.startswith("00") and 10 <= len(digits) <= 17:
        return "+" + digits[2:]
    if digits.startswith("011") and 11 <= len(digits) <= 18:
        return "+" + digits[3:]
    return None


def _looks_like_phone(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return False
    low = stripped.lower()
    if low.startswith(("tel:", "sms:", "callto:", "%2b")):
        return True
    if stripped.startswith("+"):
        return True
    if any(c.isalpha() for c in stripped):
        return False
    return _canonicalize_phone_digits(stripped) is not None


def canonical_identity(raw: str, *, kind: str | None = None) -> str:
    """Canonicalize an email, phone number, or handle/person_ref fail-closed."""
    if not isinstance(raw, str):
        raise InvalidIdentityError("identity must be a string")
    if not raw or len(raw) > _MAX_IDENTITY_LENGTH:
        raise InvalidIdentityError("identity is empty or exceeds length bound")
    if _has_forbidden_identity_char(raw):
        raise InvalidIdentityError("identity contains forbidden invisible or control characters")

    if raw.isascii():
        normalized = raw
    else:
        # Use canonical NFC (never compatibility NFKC) on GRANT paths so
        # compatibility ligatures (`U+FB01`, `U+FB00`, `U+017F`), math-bold,
        # superscripts (`U+1D58`), and fullwidth characters can NEVER collapse
        # into an ASCII victim's identity. NFKC is reserved strictly for DENY
        # withholding in `matches_for_withholding()`.
        normalized = unicodedata.normalize("NFC", raw)
        if _has_forbidden_identity_char(normalized):
            raise InvalidIdentityError("normalized identity contains forbidden characters")

    stripped = normalized.strip(" ")
    if not stripped or len(stripped) > _MAX_IDENTITY_LENGTH:
        raise InvalidIdentityError("identity is blank after normalization")

    low = stripped.casefold()
    if kind is not None and kind not in ("email", "phone", "handle"):
        raise InvalidIdentityError("unknown identity kind")

    inferred_kind = kind
    body = stripped
    if low.startswith("mailto:"):
        if inferred_kind is not None and inferred_kind != "email":
            raise InvalidIdentityError("mailto URI does not match declared kind")
        inferred_kind = "email"
        body = stripped[7:].strip(" ")
    elif low.startswith(("tel:", "sms:", "callto:")):
        if inferred_kind is not None and inferred_kind != "phone":
            raise InvalidIdentityError("dialling URI does not match declared kind")
        inferred_kind = "phone"
        body = stripped.split(":", 1)[1].strip(" ")

    if inferred_kind is None:
        if "@" in body and not body.startswith("@"):
            inferred_kind = "email"
        elif _looks_like_phone(body):
            inferred_kind = "phone"
        else:
            inferred_kind = "handle"

    if inferred_kind == "email":
        if not raw.isascii() or not body.isascii() or " " in body or body.count("@") != 1:
            raise InvalidIdentityError("malformed email identity")
        local, domain = body.lower().split("@", 1)
        if not local or not domain or "." not in domain or domain.startswith(".") or domain.endswith("."):
            raise InvalidIdentityError("malformed email identity")
        if any(not (c.isascii() and (c.isalnum() or c in "._%+-")) for c in local):
            raise InvalidIdentityError("malformed email local-part")
        if any(not (c.isascii() and (c.isalnum() or c in ".-")) for c in domain):
            raise InvalidIdentityError("malformed email domain")
        return f"email:{local}@{domain}"

    if inferred_kind == "phone":
        canon_phone = _canonicalize_phone_digits(body)
        if canon_phone is None:
            raise InvalidIdentityError("malformed phone identity")
        return f"phone:{canon_phone}"

    if " " in body or not body or body == "@":
        raise InvalidIdentityError("malformed handle identity")
    return f"handle:{body}"


def _try_canonical_identity(raw: Any, *, kind: str | None = None) -> str | None:
    if not isinstance(raw, str):
        return None
    try:
        return canonical_identity(raw, kind=kind)
    except InvalidIdentityError:
        return None


def _is_anonymous_canonical_ref(ref: str) -> bool:
    return ref.startswith("handle:") and ref[len("handle:"):].lstrip("@").casefold() == "anonymous"


def _canonicalize_reporter_of_handle(candidate: Any) -> str | None:
    """Return canonical lowercase `reporter-of:<uuid>` iff `candidate` is a clean
    (spoof-free) `reporter-of:<uuid>` handle in any RFC 4122 UUID format."""
    if not isinstance(candidate, str) or not candidate or len(candidate) > _MAX_IDENTITY_LENGTH:
        return None
    s = candidate.strip(" ")
    if len(s) < 13 or s[:12].lower() != "reporter-of:":
        return None
    if _has_forbidden_identity_char(candidate):
        return None
    tail = s[12:].strip(" ")
    if not tail:
        return None
    try:
        return f"reporter-of:{str(uuid.UUID(tail)).lower()}"
    except ValueError:
        return None


_WITHHOLD_REPORTER_OF_RE = re.compile(
    r"\Areporter\s*(?:[-_]\s*)?of\s*:\s*(.+)\Z", re.IGNORECASE
)
_WITHHOLD_PHONE_ALLOWED_CHARS = frozenset("0123456789+()[]{}<> ._:/|~\\-")
_WITHHOLD_ANGLE_RE = re.compile(r"<([^<>]+)>")
_WITHHOLD_PAREN_RE = re.compile(r"\(([^()]+)\)")
_WITHHOLD_BRACKET_RE = re.compile(r"\[([^\[\]]+)\]")
_WITHHOLD_COMMENT_STRIP_RE = re.compile(r"\([^()]*\)|\[[^\[\]]*\]")
_WITHHOLD_PHONE_LEADING_PREFIX_RE = re.compile(
    r"\A[A-Za-z][A-Za-z0-9 _.-]{0,31}\s*:\s*"
)
_WITHHOLD_PHONE_LEADING_STAR_CODE_RE = re.compile(
    r"\A(?:[*#][0-9]{1,3}#[\s\-]*|[*#][0-9]{1,3}(?:[\s\-]+|(?=[+(\[])))"
)
_WITHHOLD_EMAIL_LEADING_LABEL_RE = re.compile(
    r"\A(?!(?:mailto)\s*:)[A-Za-z][A-Za-z0-9 _.-]{0,31}\s*:\s*",
    re.IGNORECASE,
)
_WITHHOLD_HANDLE_LEADING_LABEL_RE = re.compile(
    r"\A(?!(?:reporter\s*(?:[-_]\s*)?of|urn)\s*:)[A-Za-z][A-Za-z0-9 _.-]{0,31}\s*:\s*",
    re.IGNORECASE,
)
_WITHHOLD_QUOTED_EMAIL_LOCAL_RE = re.compile(
    r'\A"((?:\\.|[^"\\\r\n])+)"@([^\s@]+)\Z'
)
_WITHHOLD_WRAPPER_PAIRS = tuple(_OBF_BRACKET_CLOSE_FOR.items())


def _strip_nested_withhold_comments(s: str, *, replacement: str = " ") -> str:
    """Single-pass O(len(s)) stripper for arbitrarily nested `(...)` and `[...]`
    comments in email strings (strictly for W6-3 DENY withholding)."""
    if "(" not in s and "[" not in s:
        return s
    out: list[str] = []
    paren_depth = 0
    bracket_depth = 0
    for ch in s:
        if ch == "(":
            if paren_depth == 0 and bracket_depth == 0 and replacement:
                out.append(replacement)
            paren_depth += 1
        elif ch == ")" and paren_depth > 0:
            paren_depth -= 1
        elif ch == "[":
            if paren_depth == 0 and bracket_depth == 0 and replacement:
                out.append(replacement)
            bracket_depth += 1
        elif ch == "]" and bracket_depth > 0:
            bracket_depth -= 1
        elif paren_depth == 0 and bracket_depth == 0:
            out.append(ch)
    return "".join(out)


def _strip_all_unicode_wrappers(raw: str) -> str:
    """Single-pass O(len(raw)) stripper removing whitespace and ANY Unicode
    wrapper chars (`Ps`, `Pe`, `Pi`, `Pf`, plus `\"`, `'`, `<`, `>`, `` ` ``)
    from both ends of a token (strictly for W6-3 DENY withholding)."""
    s = raw.strip()
    lo = 0
    hi = len(s)
    while lo < hi and (s[lo].isspace() or _is_unicode_wrapper_char(s[lo])):
        lo += 1
    while hi > lo and (s[hi - 1].isspace() or _is_unicode_wrapper_char(s[hi - 1])):
        hi -= 1
    return s[lo:hi]


def _unwrap_withhold_wrappers(raw: str) -> str:
    """Iteratively strip whitespace and matching outer angle/paren/bracket/quote
    wrappers (strictly for W6-3 DENY withholding, never for GRANT matching)."""
    s = raw.strip()
    for _ in range(8):
        changed = False
        if len(s) >= 2:
            want_r = _OBF_BRACKET_CLOSE_FOR.get(s[0])
            if want_r is not None and s[-1] == want_r:
                inner = s[1:-1].strip()
                if inner:
                    s = inner
                    changed = True
        if not changed:
            break
    return s


def _strip_leading_withhold_phone_labels(s: str) -> str:
    """Single-pass O(len(s)) forward stripper for leading `(...)` / `[...]`
    alphabetic labels (e.g. `(home) +1...`), avoiding quadratic regex
    backtracking on unclosed `'(' + 'a'*N` inputs."""
    n = len(s)
    pos = 0
    while pos < n:
        p = pos
        while p < n and s[p].isspace():
            p += 1
        if p >= n or s[p] not in ("(", "["):
            break
        close_ch = ")" if s[p] == "(" else "]"
        q = p + 1
        has_alpha = False
        valid = False
        while q < n:
            ch = s[q]
            if ch == close_ch:
                valid = has_alpha
                q += 1
                break
            if ch in "()[]":
                break
            if ch.isascii() and ch.isalpha():
                has_alpha = True
            q += 1
        if not valid:
            break
        pos = q
    while pos < n and s[pos].isspace():
        pos += 1
    return s if pos == 0 else s[pos:]


def _fold_withhold_phone_trunk_zero(s: str) -> str:
    """Single-pass O(len(s)) folder removing trunk-zero `(0)`/`[0]`/`{0}`/`<0>`
    or bare space-delimited `0` after an international prefix (`+CC`, `(+CC)`,
    `00CC`, `011 CC`) strictly for W6-3 DENY phone withholding."""
    n = len(s)
    if n < 6:
        return s
    p = 0
    while p < n and s[p].isspace():
        p += 1
    open_cc = ""
    if p < n and s[p] in "([{<":
        open_cc = s[p]
        p += 1
        while p < n and s[p].isspace():
            p += 1
    prefix_start = p
    has_intl = False
    if p < n and s[p] == "+":
        has_intl = True
        p += 1
    elif p + 3 <= n and s[p:p + 3] == "011":
        has_intl = True
        p += 3
    elif p + 2 <= n and s[p:p + 2] == "00":
        has_intl = True
        p += 2
    if not has_intl:
        return s
    while p < n and s[p].isspace():
        p += 1
    if p >= n or not ("1" <= s[p] <= "9"):
        return s
    cc_start = p
    while p < n and p - cc_start < 3 and "0" <= s[p] <= "9":
        p += 1
    cc_digits = s[cc_start:p]
    cc_end = p
    while p < n and s[p].isspace():
        p += 1
    if open_cc and p < n and s[p] == _OBF_BRACKET_CLOSE_FOR.get(open_cc):
        p += 1
    while p < n and s[p] in " \t.-":
        p += 1
    had_sep = p > cc_end
    # Case 1: wrapped trunk zero `(0)` / `[0]` / `{0}` / `<0>`
    if p < n and s[p] in "([{<":
        want_c = _OBF_BRACKET_CLOSE_FOR[s[p]]
        q = p + 1
        while q < n and s[q].isspace():
            q += 1
        if q < n and s[q] == "0":
            q += 1
            while q < n and s[q].isspace():
                q += 1
            if q < n and s[q] == want_c:
                q += 1
                while q < n and s[q] in " \t.-":
                    q += 1
                if q < n and "0" <= s[q] <= "9":
                    return f"+{cc_digits} {s[q:]}"
    # Case 2: bare space/sep-delimited trunk zero (`+44 0 20 ...` or `+44 020 ...`)
    if had_sep and p < n and s[p] == "0":
        q = p + 1
        while q < n and s[q] in " \t.-":
            q += 1
        if q < n and "1" <= s[q] <= "9":
            return f"+{cc_digits} {s[q:]}"
    return s


def _strip_trailing_withhold_phone_labels(s: str) -> str:
    """Single-pass O(len(s)) backward stripper for trailing `(...)` / `[...]`
    alphabetic labels (e.g. `(home)`, `[work]`), avoiding quadratic regex
    backtracking on repeated `(x)(x)...` inputs."""
    end = len(s)
    while end > 0:
        p = end
        while p > 0 and s[p - 1].isspace():
            p -= 1
        if p == 0 or s[p - 1] not in (")", "]"):
            break
        open_ch = "(" if s[p - 1] == ")" else "["
        q = p - 1
        has_alpha = False
        valid = False
        while q > 0:
            q -= 1
            ch = s[q]
            if ch == open_ch:
                valid = has_alpha
                break
            if ch in "()[]":
                break
            if ch.isascii() and ch.isalpha():
                has_alpha = True
        if not valid:
            break
        end = q
    while end > 0 and s[end - 1].isspace():
        end -= 1
    return s if end == len(s) else s[:end]


def _strip_trailing_withhold_hash_star(s: str) -> str:
    """Single-pass O(len(s)) stripper for trailing `#...` / `*...` extensions
    appearing after at least one digit (never stripping leading `*67`/`#31#`)."""
    if "#" not in s and "*" not in s:
        return s
    saw_digit = False
    for idx, ch in enumerate(s):
        if "0" <= ch <= "9":
            saw_digit = True
        elif saw_digit and ch in ("#", "*"):
            return s[:idx].rstrip()
    return s


def _strip_trailing_withhold_phone_ext(s: str) -> str:
    """Single-pass O(len(s)) backward stripper for trailing `ext`/`extension`/`x`/
    `p`/`w` phone extension/pause suffixes (both parenthesized `(ext. 42)` and bare
    `ext. 42`, `x42`, `p42`, `w123`) with zero regex backtracking."""
    n = len(s)
    if n == 0 or not (s[-1] == ")" or ("0" <= s[-1] <= "9")):
        return s
    p = n
    in_parens = False
    if s[p - 1] == ")":
        in_parens = True
        p -= 1
        while p > 0 and s[p - 1].isspace():
            p -= 1
    if p == 0 or not ("0" <= s[p - 1] <= "9"):
        return s
    # Scan trailing digit groups separated by optional whitespace and `-` or `,`
    while p > 0 and "0" <= s[p - 1] <= "9":
        p -= 1
        while p > 0 and "0" <= s[p - 1] <= "9":
            p -= 1
        q = p
        while q > 0 and s[q - 1].isspace():
            q -= 1
        if q > 0 and s[q - 1] in ("-", ","):
            q -= 1
            while q > 0 and s[q - 1].isspace():
                q -= 1
            if q > 0 and "0" <= s[q - 1] <= "9":
                p = q
                continue
        break
    while p > 0 and s[p - 1].isspace():
        p -= 1
    if p > 0 and s[p - 1] in (":", "=", "#", "."):
        p -= 1
        while p > 0 and s[p - 1].isspace():
            p -= 1
    # Match trailing keyword: `ext.` / `ext` / `extension.` / `extension` / `x` / `[pw]+` (bare only)
    kw_end = p
    if p > 0 and s[p - 1] == ".":
        p -= 1
    kw_alpha_end = p
    while p > 0 and s[p - 1].isascii() and s[p - 1].isalpha():
        p -= 1
    kw = s[p:kw_alpha_end].lower()
    if in_parens:
        if kw not in ("ext", "extension", "x"):
            return s
        while p > 0 and s[p - 1].isspace():
            p -= 1
        if p == 0 or s[p - 1] != "(":
            return s
        p -= 1
    else:
        if kw in ("ext", "extension", "x"):
            pass
        elif kw_end == kw_alpha_end and kw and all(ch in ("p", "w") for ch in kw):
            pass
        else:
            return s
    while p > 0 and s[p - 1].isspace():
        p -= 1
    return s[:p]


def _unescape_rfc5322_quoted_local(quoted_local: str) -> str:
    """Single-pass O(N) RFC 5322 quoted-pair unescaper (`a\\lice` -> `alice`)."""
    if "\\" not in quoted_local:
        return quoted_local
    out: list[str] = []
    i = 0
    n = len(quoted_local)
    while i < n:
        if quoted_local[i] == "\\" and i + 1 < n:
            out.append(quoted_local[i + 1])
            i += 2
        else:
            out.append(quoted_local[i])
            i += 1
    return "".join(out)


def _withhold_email_candidates(raw: str) -> list[str]:
    """Extract unwrapped email candidates from display-name, angle-bracket,
    nested parenthesized/bracketed comment (both spaced and tight), quoted,
    RFC 5322 quoted-pair (`"a\\lice"@...`), `<mailto:...>`, label-prefixed,
    embedded prose, obfuscated email, or comma/semicolon-separated multi-address
    strings (W6-3 DENY only)."""
    cands: list[str] = []
    seen: set[str] = set()

    def _emit(val: str) -> None:
        if val not in seen:
            seen.add(val)
            cands.append(val)

    def _add(val: str) -> None:
        v = val.strip()
        if not v:
            return
        _emit(v)
        if "\\@" in v or "\\." in v:
            _emit(v.replace("\\@", "@").replace("\\.", "."))
        qm = _WITHHOLD_QUOTED_EMAIL_LOCAL_RE.match(v)
        if qm is not None:
            _emit(f"{_unescape_rfc5322_quoted_local(qm.group(1))}@{qm.group(2)}")

    def _push(val: str) -> None:
        v = val.strip()
        if not v:
            return
        _add(v)
        unwrapped = _unwrap_withhold_wrappers(v)
        if unwrapped and unwrapped != v:
            _add(unwrapped)
        all_unwrapped = _strip_all_unicode_wrappers(v)
        if all_unwrapped and all_unwrapped != v:
            _add(all_unwrapped)
        comment_spaced = _strip_nested_withhold_comments(v, replacement=" ").strip()
        comment_tight = _strip_nested_withhold_comments(v, replacement="").strip()
        for cs in (comment_spaced, comment_tight):
            if cs and cs != v:
                _add(cs)
                cs_u = _unwrap_withhold_wrappers(cs)
                if cs_u and cs_u != cs:
                    _add(cs_u)
        for item in (v, unwrapped, all_unwrapped, comment_spaced, comment_tight):
            if not item:
                continue
            no_lbl = _WITHHOLD_EMAIL_LEADING_LABEL_RE.sub("", item).strip()
            if no_lbl and no_lbl != item:
                _add(no_lbl)
                nl_u = _unwrap_withhold_wrappers(no_lbl)
                if nl_u and nl_u != no_lbl:
                    _add(nl_u)
            if item.lower().startswith("mailto:"):
                body = item[7:].strip()
                for sep in ("?", "#"):
                    if sep in body:
                        body = body.split(sep, 1)[0].strip()
                if body:
                    _add(body)
                    body_u = _unwrap_withhold_wrappers(body)
                    if body_u and body_u != body:
                        _add(body_u)

    def _scan_part(part: str) -> None:
        _push(part)
        if "<" in part and ">" in part:
            for m in _WITHHOLD_ANGLE_RE.finditer(part):
                _push(m.group(1))
        if "(" in part and ")" in part:
            for m in _WITHHOLD_PAREN_RE.finditer(part):
                _push(m.group(1))
        if "[" in part and "]" in part:
            for m in _WITHHOLD_BRACKET_RE.finditer(part):
                _push(m.group(1))
        scan_views = [part]
        if "\\@" in part or "\\." in part:
            unesc_part = part.replace("\\@", "@").replace("\\.", ".")
            if unesc_part != part:
                scan_views.append(unesc_part)
        if "(" in part or "[" in part:
            tight = _strip_nested_withhold_comments(part, replacement="").strip()
            if tight and tight != part:
                scan_views.append(tight)
        for sv in scan_views:
            if "@" in sv:
                for m in _EMAIL_RE.finditer(sv):
                    _push(m.group(0))
                for tok in sv.split():
                    if "@" in tok:
                        _push(tok.strip(",;:"))
            if _may_contain_obfuscated_email(sv):
                for os_i, oe_i in _scan_obfuscated_email_spans(sv):
                    _push(sv[os_i:oe_i])

    _scan_part(raw)
    if "," in raw or ";" in raw:
        for seg in re.split(r"[,;]", raw):
            if has_visible_character(seg):
                _scan_part(seg)
    return cands


def _withhold_handle_candidates(raw: str) -> list[str]:
    """Extract unwrapped handle / UUID / `reporter-of:<uuid>` candidates across
    whitespace, pipe, newline, comma, semicolon, slash, dash-separated prose,
    angle/paren/bracket/quote/Unicode-wrapper pairs, nested comments, and
    leading labels strictly for W6-3 DENY withholding."""
    cands: list[str] = []
    seen: set[str] = set()

    def _emit(val: str) -> None:
        if val and val not in seen:
            seen.add(val)
            cands.append(val)

    def _push(val: str) -> None:
        v = val.strip()
        if not v:
            return
        _emit(v)
        unwrapped = _unwrap_withhold_wrappers(v)
        if unwrapped:
            _emit(unwrapped)
        all_unwrapped = _strip_all_unicode_wrappers(v)
        if all_unwrapped:
            _emit(all_unwrapped)
        comment_stripped = _strip_nested_withhold_comments(v).strip()
        if comment_stripped and comment_stripped != v:
            _emit(comment_stripped)
            _emit(_unwrap_withhold_wrappers(comment_stripped))
            _emit(_strip_all_unicode_wrappers(comment_stripped))
        for item in (v, unwrapped, all_unwrapped, comment_stripped):
            if not item:
                continue
            no_lbl = _WITHHOLD_HANDLE_LEADING_LABEL_RE.sub("", item).strip()
            if no_lbl and no_lbl != item:
                _emit(no_lbl)
                _emit(_unwrap_withhold_wrappers(no_lbl))
                _emit(_strip_all_unicode_wrappers(no_lbl))

    def _scan_part(part: str) -> None:
        _push(part)
        if "<" in part and ">" in part:
            for m in _WITHHOLD_ANGLE_RE.finditer(part):
                _push(m.group(1))
        if "(" in part and ")" in part:
            for m in _WITHHOLD_PAREN_RE.finditer(part):
                _push(m.group(1))
        if "[" in part and "]" in part:
            for m in _WITHHOLD_BRACKET_RE.finditer(part):
                _push(m.group(1))
        for tok in part.split():
            cleaned_tok = _strip_all_unicode_wrappers(tok.strip(",;:|"))
            if cleaned_tok:
                _emit(cleaned_tok)

    _scan_part(raw)
    if any(sep in raw for sep in (",", ";", "/", "|", "\n", "\r")):
        for seg in re.split(r"[,;/|\n\r]", raw):
            if has_visible_character(seg):
                _scan_part(seg)
    if ":" in raw and len(raw) >= 40:
        for m in _REPORTER_OF_UUID_RE.finditer(_fold_for_reporter_of_scan(raw)):
            norm_u = _norm_id(m.group(1))
            if norm_u is not None:
                _emit(f"reporter-of:{norm_u}")
    return cands


def _strip_withhold_phone_suffix(raw: str) -> list[str]:
    """Return phone candidates across comma/semicolon/slash/pipe/newline-separated
    items with outer wrappers, schemes, leading vertical service codes (`*67`,
    `#31#`, `#1`), leading/trailing text labels (`(home)`, `[work]`, `Mobile:`),
    trunk-zero (`+44 (0) 20 ...`, `+44 <0> 20 ...`, `011 44 (0) ...`, `+44 0 20 ...`),
    and trailing extension/pause suffixes stripped in strict O(N) (W6-3 DENY only)."""
    raw_items: list[str] = [raw]
    if "<" in raw and ">" in raw:
        for m in _WITHHOLD_ANGLE_RE.finditer(raw):
            raw_items.append(m.group(1))
    expanded_items: list[str] = []
    for item in raw_items:
        expanded_items.append(item)
        if any(sep in item for sep in (",", ";", "/", "|", "\n", "\r")):
            for seg in re.split(r"[,;/|\n\r]", item):
                if has_visible_character(seg):
                    expanded_items.append(seg)
    out: list[str] = []
    seen: set[str] = set()
    for item in expanded_items:
        pv = _unwrap_withhold_wrappers(item)
        for _ in range(3):
            prev = pv
            pv = _strip_leading_withhold_phone_labels(pv)
            pv = _WITHHOLD_PHONE_LEADING_PREFIX_RE.sub("", pv).strip()
            pv = _WITHHOLD_PHONE_LEADING_STAR_CODE_RE.sub("", pv).strip()
            pv = _unwrap_withhold_wrappers(pv)
            if pv == prev:
                break
        for delim in (";", ","):
            if delim in pv:
                pv = pv.split(delim, 1)[0].strip()
        pv = _strip_trailing_withhold_hash_star(pv)
        for _ in range(3):
            nxt = _strip_trailing_withhold_phone_ext(pv)
            nxt = _strip_trailing_withhold_phone_labels(nxt)
            nxt = _strip_leading_withhold_phone_labels(nxt)
            nxt = _strip_trailing_withhold_hash_star(nxt)
            if nxt == pv:
                break
            pv = nxt
        pv = _unwrap_withhold_wrappers(pv)
        if pv and pv not in seen:
            seen.add(pv)
            out.append(pv)
        trunk_folded = _fold_withhold_phone_trunk_zero(pv)
        if trunk_folded and trunk_folded != pv and trunk_folded not in seen:
            seen.add(trunk_folded)
            out.append(trunk_folded)
    return out


def _normalize_withhold_handle(raw: str) -> str | None:
    """Normalize a handle / UUID / `reporter-of:<uuid>` string for W6-3 withholding."""
    s = raw.strip().lstrip("@").strip()
    if not s:
        return None
    m = _WITHHOLD_REPORTER_OF_RE.match(s)
    if m is not None:
        norm_tail = _norm_id(m.group(1))
        return f"reporter-of:{norm_tail}" if norm_tail else None
    try:
        return str(uuid.UUID(s)).lower()
    except ValueError:
        return s.casefold()


@dataclass(frozen=True)
class RequesterIdentity:
    """Verified canonical identities belonging to the single requesting person."""

    canonical_refs: frozenset[str]
    stable_member_ref: str | None = None

    def __post_init__(self) -> None:
        if not self.canonical_refs:
            raise InvalidIdentityError("requester identity must contain at least one identifier")
        for ref in self.canonical_refs:
            if _is_anonymous_canonical_ref(ref):
                raise InvalidIdentityError("anonymous is not a valid requester identity")
        if self.stable_member_ref is not None and self.stable_member_ref not in self.canonical_refs:
            raise InvalidIdentityError("stable_member_ref must be one of canonical_refs")
        wrapper_items: list[tuple[str, int, int]] = []
        wrapper_set: set[str] = set()
        encoded_set: set[str] = set()
        for ref in self.canonical_refs:
            if not ref.startswith("handle:"):
                continue
            h = ref[len("handle:"):]
            if not h:
                continue
            if h[0] in _LEFT_WRAPPERS or h[-1] in _RIGHT_WRAPPERS:
                lh = 0
                while lh < len(h) and h[lh] in _LEFT_WRAPPERS:
                    lh += 1
                rh = 0
                while lh + rh < len(h) and h[len(h) - 1 - rh] in _RIGHT_WRAPPERS:
                    rh += 1
                wrapper_items.append((h, lh, rh))
                wrapper_set.add(h)
            if "%" in h or "&" in h or not h.isascii():
                encoded_set.add(h)
        wrapper_items.sort(key=lambda item: (-len(item[0]), item[0]))
        object.__setattr__(self, "_wrapper_handles", tuple(wrapper_items))
        object.__setattr__(self, "_wrapper_handle_set", frozenset(wrapper_set))
        object.__setattr__(self, "_encoded_handles", frozenset(encoded_set))
        object.__setattr__(self, "_has_phones", any(r.startswith("phone:") for r in self.canonical_refs))
        withhold_handles: set[str] = set()
        for r in self.canonical_refs:
            if not r.startswith("handle:"):
                continue
            raw_h = r[len("handle:"):]
            bare_cf = raw_h.lstrip("@").casefold()
            if bare_cf:
                withhold_handles.add(bare_cf)
            norm_h = _normalize_withhold_handle(raw_h)
            if norm_h:
                withhold_handles.add(norm_h)
        object.__setattr__(self, "_withhold_handles_cf", frozenset(withhold_handles))

    @classmethod
    def from_values(
        cls,
        *,
        handles: Iterable[str] = (),
        emails: Iterable[str] = (),
        phones: Iterable[str] = (),
        refs: Iterable[str] = (),
    ) -> "RequesterIdentity":
        canon: set[str] = set()
        canon_handles: list[str] = []
        for h in handles:
            c = canonical_identity(h, kind="handle")
            if _is_anonymous_canonical_ref(c):
                raise InvalidIdentityError("anonymous is not a valid requester identity")
            canon.add(c)
            canon_handles.append(c)
        for e in emails:
            canon.add(canonical_identity(e, kind="email"))
        for p in phones:
            canon.add(canonical_identity(p, kind="phone"))
        for r in refs:
            c = canonical_identity(r)
            if _is_anonymous_canonical_ref(c):
                raise InvalidIdentityError("anonymous is not a valid requester identity")
            canon.add(c)
            if c.startswith("handle:"):
                canon_handles.append(c)
        stable = sorted(set(canon_handles))[0] if canon_handles else None
        return cls(canonical_refs=frozenset(canon), stable_member_ref=stable)

    def with_extra_handles(self, handles: Iterable[str]) -> "RequesterIdentity":
        extra: set[str] = set()
        for h in handles:
            c = _try_canonical_identity(h, kind="handle")
            if c is not None and not _is_anonymous_canonical_ref(c):
                extra.add(c)
        if not extra or extra <= self.canonical_refs:
            return self
        return RequesterIdentity(
            canonical_refs=self.canonical_refs | frozenset(extra),
            stable_member_ref=self.stable_member_ref,
        )

    def matches(self, candidate: Any, *, kind: str | None = None) -> bool:
        """True iff `candidate` canonically matches one of the requester's own identities."""
        if isinstance(candidate, str) and (not candidate or len(candidate) > _MAX_IDENTITY_LENGTH):
            return False
        if not self._has_phones and kind == "phone":
            if isinstance(candidate, str):
                cand_low = candidate.strip(" ").lower()
                if not cand_low.startswith(("mailto:", "tel:", "sms:", "callto:")):
                    h = _try_canonical_identity(candidate, kind="handle")
                    if h is not None and h in self.canonical_refs:
                        return True
            return False
        if isinstance(candidate, str) and candidate.endswith(":"):
            cand_low = candidate.strip(" ").lower()
            if cand_low in ("mailto:", "tel:", "sms:", "callto:"):
                return False
        c = _try_canonical_identity(candidate, kind=kind)
        if c is not None and c in self.canonical_refs:
            return True
        if isinstance(candidate, str) and kind in (None, "email", "phone"):
            cand_low = candidate.strip(" ").lower()
            if not cand_low.startswith(("mailto:", "tel:", "sms:", "callto:")):
                h = _try_canonical_identity(candidate, kind="handle")
                if h is not None and h in self.canonical_refs:
                    return True
        if isinstance(candidate, str) and kind in (None, "handle"):
            norm_rep = _canonicalize_reporter_of_handle(candidate)
            if norm_rep is not None and f"handle:{norm_rep}" in self.canonical_refs:
                return True
        return False

    def matches_for_withholding(self, candidate: Any) -> bool:
        """Fail-closed identity matcher for W6-3 elevated-card withholding (DENY).

        Unlike `matches()` (which is strictly exact on handle case and rejects
        invisible spoof chars before GRANTING access), withholding strips Unicode
        invisibles/soft-hyphens/combining marks, decodes percent/HTML/obfuscated
        emails, folds confusables/digits/dashes, collapses bracketed/nested-paren
        phones, and canonicalizes UUID & `reporter-of:<uuid>` formats.
        """
        if self.matches(candidate):
            return True
        if isinstance(candidate, uuid.UUID):
            return str(candidate).lower() in self._withhold_handles_cf
        if not isinstance(candidate, str) or not candidate:
            return False
        cleaned = _strip_invisible_spoof(candidate).strip()
        if not cleaned:
            return False
        predecoded = _predecode_semicolonless_email_entities(cleaned)
        iter_decoded, _ = _decode_with_span_map(predecoded)
        decoded_clean = _strip_invisible_spoof(iter_decoded).strip() if iter_decoded else ""
        legacy_decoded = _safe_html_unescape(
            urllib.parse.unquote(urllib.parse.unquote(predecoded))
        ).strip()
        legacy_clean = _strip_invisible_spoof(legacy_decoded).strip() if legacy_decoded else ""

        views: list[str] = [cleaned]
        for dv in (decoded_clean, legacy_clean):
            if dv and dv not in views:
                views.append(dv)
        for v in list(views):
            if not v.isascii():
                folded_c = v.translate(_CONFUSABLE_LATIN_TRANS)
                if folded_c != v and folded_c not in views:
                    views.append(folded_c)

        for v in views:
            if self.matches(v):
                return True
            for hv in _withhold_handle_candidates(v):
                bare_cf = hv.lstrip("@").casefold()
                if bare_cf and bare_cf in self._withhold_handles_cf:
                    return True
                nh = _normalize_withhold_handle(hv)
                if nh and nh in self._withhold_handles_cf:
                    return True
            # Email equivalence (display-name/angle/paren/quoted, percent-encoded,
            # HTML entity, obfuscated, confusable, mailto:)
            for ev in _withhold_email_candidates(v):
                if self.matches(ev, kind="email"):
                    return True
                ce = _canonicalize_obfuscated_email(ev)
                if ce is not None and ce in self.canonical_refs:
                    return True
            # Phone & messaging-URL equivalence: combine candidate stripping with
            # the redactor's own linear phone & dialling/messaging-URI extractors
            # so display labels (`Cell <PHONE>`, `<PHONE> mobile`), wrapped area
            # codes (`【201】 555-0101`, `<201> 555-0101`), messaging URLs
            # (`wa.me/`, `api.whatsapp.com/send/?phone=`, `web.whatsapp.com/`,
            # `facetime:`), and trunk-zero forms are ALL caught structurally.
            folded_pv = _fold_unicode_digits(v)
            phone_cands = _strip_withhold_phone_suffix(folded_pv)
            if self._has_phones:
                phone_seen = set(phone_cands)

                def _push_phone_cand(raw_p: str) -> None:
                    if not raw_p:
                        return
                    if raw_p not in phone_seen:
                        phone_seen.add(raw_p)
                        phone_cands.append(raw_p)
                    tf = _fold_withhold_phone_trunk_zero(raw_p)
                    if tf and tf != raw_p and tf not in phone_seen:
                        phone_seen.add(tf)
                        phone_cands.append(tf)

                if _DIGIT_RE.search(folded_pv):
                    safe_pv = _safe_token_spans(folded_pv)
                    for ps, pe in _scan_phone_spans(folded_pv, safe_pv, raw_text=v):
                        if ps < pe:
                            _push_phone_cand(folded_pv[ps:pe])
                if _may_contain_dialling_uri(v):
                    for us, ue in _scan_dialling_uri_spans(v):
                        if us < ue:
                            uri_tok = folded_pv[us:ue]
                            _push_phone_cand(uri_tok)
                            if "phone=" in uri_tok.lower():
                                tail_eq = uri_tok.split("=", 1)[1].split("&", 1)[0]
                                _push_phone_cand(tail_eq)
                            elif "/" in uri_tok:
                                _push_phone_cand(uri_tok.rsplit("/", 1)[1].split("?", 1)[0])
                            elif ":" in uri_tok:
                                _push_phone_cand(uri_tok.split(":", 1)[1])

            for pv in phone_cands:
                if self.matches(pv, kind="phone"):
                    return True
                if pv and all(ch in _WITHHOLD_PHONE_ALLOWED_CHARS for ch in pv):
                    digits_only = "".join(ch for ch in pv if "0" <= ch <= "9")
                    if digits_only:
                        first_d = next((idx for idx, ch in enumerate(pv) if "0" <= ch <= "9"), 0)
                        collapsed = ("+" + digits_only) if ("+" in pv[:first_d]) else digits_only
                        if self.matches(collapsed, kind="phone"):
                            return True
                        if collapsed == digits_only and len(digits_only) >= 8:
                            if self.matches("+" + digits_only, kind="phone"):
                                return True
        return False

    def primary_ref(self) -> str:
        """Stable primary canonical reference for commitments (prefers `handle:`)."""
        if self.stable_member_ref is not None:
            return self.stable_member_ref
        handles = sorted(r for r in self.canonical_refs if r.startswith("handle:"))
        if handles:
            return handles[0]
        return sorted(self.canonical_refs)[0]


def _unwrap_outer_balanced_parens(raw_tok: str) -> str:
    """Strip matching outer balanced `(...)` wrapping the ENTIRE token (never
    stripping a leading `(area)` in `(area) local` or foreign `+CC(...)`)."""
    s = raw_tok
    while len(s) >= 2 and s[0] == "(" and s[-1] == ")":
        depth = 0
        wraps_all = True
        for idx, ch in enumerate(s):
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0 and idx < len(s) - 1:
                    wraps_all = False
                    break
        if wraps_all and depth == 0:
            s = s[1:-1].strip()
        else:
            break
    return s


def _strip_unmatched_outer_phone_brackets(raw_tok: str) -> str:
    """Strip strictly unmatched leading wrapper chars (`(`, `[`, `{`, `<`, `\\u3010`)
    or trailing close chars from a phone token in strict O(len(raw_tok)) time when
    no foreign digits precede them (e.g. `(+1-201-555-0101` or `{+1-201-555-0101`),
    while never stripping a balanced `(area)` prefix or any leading digits."""
    n = len(raw_tok)
    if n == 0:
        return raw_tok
    counts_open = {op: raw_tok.count(op) for op in _GROUP_CLOSE_FOR}
    counts_close = {cl: raw_tok.count(cl) for cl in _GROUP_CLOSE_CHARS}
    close_to_open = {cl: op for op, cl in _GROUP_CLOSE_FOR.items()}
    lo = 0
    hi = n
    while lo < hi:
        ch_l = raw_tok[lo]
        if ch_l in _GROUP_CLOSE_FOR and counts_open[ch_l] > counts_close[_GROUP_CLOSE_FOR[ch_l]]:
            counts_open[ch_l] -= 1
            lo += 1
            while lo < hi and raw_tok[lo] == " ":
                lo += 1
            continue
        ch_r = raw_tok[hi - 1]
        if ch_r in _GROUP_CLOSE_CHARS and counts_close[ch_r] > counts_open[close_to_open[ch_r]]:
            counts_close[ch_r] -= 1
            hi -= 1
            while lo < hi and raw_tok[hi - 1] == " ":
                hi -= 1
            continue
        break
    return raw_tok if (lo == 0 and hi == n) else raw_tok[lo:hi]


def _phone_token_matches_requester(raw_tok: str, requester: RequesterIdentity) -> bool:
    """True iff `raw_tok` (or its outer-balanced-paren / unmatched-outer-bracket
    unwrapped form) canonically matches one of `requester`'s own phones/handles."""
    if requester.matches(raw_tok, kind="phone"):
        return True
    if raw_tok.startswith("(") and raw_tok.endswith(")"):
        inner = _unwrap_outer_balanced_parens(raw_tok)
        if inner and inner != raw_tok and requester.matches(inner, kind="phone"):
            return True
    if len(raw_tok) >= 2 and raw_tok[0] in ("\"", "'", "`") and raw_tok[-1] == raw_tok[0]:
        inner_q = raw_tok[1:-1].strip()
        if inner_q and requester.matches(inner_q, kind="phone"):
            return True
    if raw_tok and (raw_tok[0] in _GROUP_OPEN_CHARS or raw_tok[-1] in _GROUP_CLOSE_CHARS):
        trimmed = _strip_unmatched_outer_phone_brackets(raw_tok)
        if trimmed and trimmed != raw_tok:
            if requester.matches(trimmed, kind="phone"):
                return True
            if trimmed.startswith("(") and trimmed.endswith(")"):
                inner = _unwrap_outer_balanced_parens(trimmed)
                if inner and inner != trimmed and requester.matches(inner, kind="phone"):
                    return True
    return False


# ── Part A: Deterministic Third-Party Redaction & Fail-Closed Verifier ───────
def _predecode_semicolonless_email_entities(span: str) -> str:
    text = _SEMICOLONLESS_AT_ENTITY_RE.sub("@", span)
    text = _SEMICOLONLESS_DOT_ENTITY_RE.sub(".", text)
    return text


def _canonicalize_obfuscated_email(span: str) -> str | None:
    text = _safe_html_unescape(
        urllib.parse.unquote(urllib.parse.unquote(_predecode_semicolonless_email_entities(span)))
    )
    # Collapse arbitrary whitespace runs to a single space BEFORE regex substitution
    # so `_OBF_AT_SUB_RE` / `_OBF_DOT_SUB_RE` stay strictly O(len(span)) even on
    # 40KB whitespace-padded obfuscated emails.
    text = _WS_SUB_RE.sub(" ", text)
    text = _OBF_AT_SUB_RE.sub("@", text)
    text = _OBF_DOT_SUB_RE.sub(".", text)
    text = _UNICODE_DOT_SUB_RE.sub(".", text)
    text = _WS_SUB_RE.sub("", text)
    if "@" in text:
        lhs, rhs = text.split("@", 1)
        lhs_u = _strip_all_unicode_wrappers(lhs)
        rhs_u = _strip_all_unicode_wrappers(rhs)
        if lhs_u and rhs_u:
            text = f"{lhs_u}@{rhs_u}"
    return _try_canonical_identity(text.strip(), kind="email")


def _canonicalize_pct_email(span: str) -> str | None:
    decoded = _safe_html_unescape(
        urllib.parse.unquote(urllib.parse.unquote(_predecode_semicolonless_email_entities(span)))
    )
    return _try_canonical_identity(decoded.strip(), kind="email")


def _extract_known_ref_patterns(
    known_third_party_refs: Iterable[str],
    requester: RequesterIdentity,
) -> tuple[str, ...]:
    """Return deduplicated, longest-first literal third-party refs safe to match in prose."""
    tokens: set[str] = set()
    for raw in known_third_party_refs:
        if not isinstance(raw, str):
            continue
        cleaned = _strip_invisible_spoof(raw).strip()
        if not cleaned or len(cleaned) < 2:
            continue
        if requester.matches(cleaned):
            continue
        tokens.add(cleaned)
        if cleaned.startswith("@") and len(cleaned) > 2:
            bare = cleaned[1:]
            if not requester.matches(bare):
                tokens.add(bare)
        # Expand parseable UUIDs (hyphenated, 32-hex, braced, urn:uuid:) so
        # hyphenless <-> hyphenated forms redact symmetrically in prose & fields.
        try:
            u = uuid.UUID(cleaned)
        except ValueError:
            u = None
        if u is not None:
            for u_form in (str(u).lower(), u.hex.lower()):
                if not requester.matches(u_form):
                    tokens.add(u_form)
    return tuple(sorted(tokens, key=lambda s: (-len(s), s.casefold())))


def _whole_token_span(
    text: str,
    start: int,
    end: int,
    *,
    requester: RequesterIdentity | None = None,
) -> tuple[int, int]:
    """Expand `(start, end)` to the whole surrounding non-whitespace token,
    trimming ONLY outer punctuation/quote wrappers."""
    n = len(text)
    raw_start = start
    while raw_start > 0 and not text[raw_start - 1].isspace():
        raw_start -= 1
    raw_end = end
    while raw_end < n and not text[raw_end].isspace():
        raw_end += 1
    tok_start = raw_start
    while tok_start < raw_end and text[tok_start] in _LEFT_WRAPPERS:
        tok_start += 1
    preserve_colon = text[start:end].endswith(":")
    tok_end = raw_end
    while tok_end > tok_start and text[tok_end - 1] in _RIGHT_WRAPPERS:
        if preserve_colon and tok_end == end and text[tok_end - 1] == ":":
            break
        tok_end -= 1
    if requester is not None and requester._wrapper_handles:
        if text[raw_start:raw_end] in requester._wrapper_handle_set:
            return raw_start, raw_end
        for h, lh, rh in requester._wrapper_handles:
            cand_s = tok_start - lh
            cand_e = tok_end + rh
            if (
                cand_s >= raw_start
                and cand_e <= raw_end
                and (cand_e - cand_s) == len(h)
                and text[cand_s:cand_e] == h
            ):
                return cand_s, cand_e
    return tok_start, tok_end


_WS_SCAN_RE = re.compile(r"\s")
_OWN_DECODED_MAX_TOKEN_LEN = _MAX_IDENTITY_LENGTH + 32


def _is_own_decoded_span(
    part: str,
    span_map: list[tuple[int, int]],
    ds: int,
    de: int,
    requester: RequesterIdentity,
) -> bool:
    if ds >= de or de > len(span_map):
        return False
    os_i, oe_i = span_map[ds][0], span_map[de - 1][1]
    if os_i >= oe_i or oe_i > len(part) or (oe_i - os_i) > _OWN_DECODED_MAX_TOKEN_LEN:
        return False
    n = len(part)
    limit_left = max(0, os_i - _OWN_DECODED_MAX_TOKEN_LEN)
    raw_start = os_i
    while raw_start > limit_left and not part[raw_start - 1].isspace():
        raw_start -= 1
    if raw_start > 0 and not part[raw_start - 1].isspace():
        return False
    limit_right = min(n, raw_start + _OWN_DECODED_MAX_TOKEN_LEN)
    raw_end = oe_i
    while raw_end < limit_right and not part[raw_end].isspace():
        raw_end += 1
    if raw_end < n and not part[raw_end].isspace():
        return False
    ws, we = _whole_token_span(part, os_i, oe_i, requester=requester)
    return ws < we and requester.matches(part[ws:we], kind="handle")


def _mask_own_encoded_handles_in_raw(text: str, requester: RequesterIdentity) -> str:
    if not requester._encoded_handles or not text:
        return text

    def _mask_one(seg: str) -> str:
        n = len(seg)
        chunks: list[str] = []
        cursor = 0
        changed = False
        i = 0
        while i < n:
            if seg[i].isspace():
                i += 1
                continue
            tok_s = i
            while i < n and not seg[i].isspace():
                i += 1
            tok_e = i
            ws, we = _whole_token_span(seg, tok_s, tok_e, requester=requester)
            if ws < we and seg[ws:we] in requester._encoded_handles:
                chunks.append(seg[cursor:ws])
                chunks.append(" \ue004 ")
                cursor = we
                changed = True
        if not changed:
            return seg
        chunks.append(seg[cursor:])
        return "".join(chunks)

    if REDACTION_MARKER not in text:
        return _mask_one(text)
    return REDACTION_MARKER.join(_mask_one(part) for part in text.split(REDACTION_MARKER))


def _may_contain_dialling_uri(text: str) -> bool:
    if ":" in text or "\u2236" in text or "\uff1a" in text or "\ufe55" in text:
        return True
    low = text.lower()
    return (
        "wa.me/" in low
        or "whatsapp.com/" in low
        or "t.me/+" in low
        or "signal.me/" in low
    )


def _may_contain_obfuscated_email(text: str) -> bool:
    if "@" in text or "%40" in text or "%2540" in text or "&#" in text:
        return True
    scan = text if text.isascii() else text.translate(_CONFUSABLE_LATIN_TRANS)
    return "at" in scan.lower()


def _own_obfuscated_email_spans(text: str, requester: RequesterIdentity) -> tuple[tuple[int, int], ...]:
    if not _may_contain_obfuscated_email(text):
        return ()
    out: list[tuple[int, int]] = []
    last_end = 0
    for m_s, m_e in _scan_obfuscated_email_spans(text):
        if m_e <= last_end:
            continue
        s, e = _whole_token_span(text, m_s, m_e, requester=requester)
        last_end = max(last_end, e)
        if s >= e:
            continue
        c = _canonicalize_obfuscated_email(text[s:e])
        if c is not None and c in requester.canonical_refs:
            if out and s <= out[-1][1]:
                out[-1] = (out[-1][0], max(out[-1][1], e))
            else:
                out.append((s, e))
    return tuple(out)


def _known_ref_regex(ref: str) -> re.Pattern[str]:
    folded = _fold_unicode_dashes(ref)
    left = r"(?<![A-Za-z0-9_])" if folded and (folded[0].isalnum() or folded[0] == "_") else ""
    right = r"(?![A-Za-z0-9_])" if folded and (folded[-1].isalnum() or folded[-1] == "_") else ""
    return re.compile(f"{left}{re.escape(folded)}{right}", re.IGNORECASE)


def _is_contained_in_spans(spans: tuple[tuple[int, int], ...], start: int, end: int) -> bool:
    if not spans:
        return False
    idx = bisect_right(spans, (start, 1 << 62)) - 1
    return idx >= 0 and spans[idx][0] <= start and end <= spans[idx][1]


def _own_requester_spans(text: str, requester: RequesterIdentity) -> tuple[tuple[int, int], ...]:
    spans: list[tuple[int, int]] = []
    folded_phone = _fold_unicode_digits(text)
    phone_safe_spans = _safe_token_spans(folded_phone)

    def _collect(
        pattern: Any,
        *,
        match_kind: str | None,
        canonicalizer=None,
    ) -> None:
        last_end = 0
        for m in pattern.finditer(text):
            if m.end() <= last_end:
                continue
            s, e = _whole_token_span(text, m.start(), m.end(), requester=requester)
            last_end = max(last_end, e)
            if s >= e:
                continue
            raw_tok = text[s:e]
            if canonicalizer is not None:
                c = canonicalizer(raw_tok)
                is_own = (c is not None and c in requester.canonical_refs) or requester.matches(
                    raw_tok, kind="handle"
                )
            else:
                is_own = requester.matches(raw_tok, kind=match_kind)
            if is_own:
                spans.append((s, e))

    if _may_contain_dialling_uri(text):
        _collect(_DIALLING_URI_RE, match_kind=None)
    if "%40" in text or "%2540" in text or "&#" in text:
        _collect(_PCT_EMAIL_RE, match_kind="email", canonicalizer=_canonicalize_pct_email)
    if _may_contain_obfuscated_email(text):
        _collect(_OBFUSCATED_EMAIL_RE, match_kind="email", canonicalizer=_canonicalize_obfuscated_email)
    if "@" in text:
        _collect(_EMAIL_RE, match_kind="email")
    for s, e in _scan_phone_spans(folded_phone, phone_safe_spans, raw_text=text):
        if s < e and _phone_token_matches_requester(text[s:e], requester):
            spans.append((s, e))
    if "@" in text:
        _collect(_HANDLE_RE, match_kind="handle")

    folded_text = _fold_unicode_dashes(text)
    bare_handles = sorted(
        (r[len("handle:"):] for r in requester.canonical_refs if r.startswith("handle:")),
        key=len,
        reverse=True,
    )
    for h in bare_handles:
        if not h:
            continue
        folded_h = _fold_unicode_dashes(h)
        left = r"(?<![A-Za-z0-9_.\-:/@])"
        right = r"(?![A-Za-z0-9_\-/@])(?![.:/][A-Za-z0-9_])"
        h_pat = re.compile(f"{left}{re.escape(folded_h)}{right}")
        for m in h_pat.finditer(folded_text):
            if requester.matches(text[m.start():m.end()], kind="handle"):
                spans.append((m.start(), m.end()))
    folded_rep = _fold_for_reporter_of_scan(text)
    for m in _REPORTER_OF_UUID_RE.finditer(folded_rep):
        norm_u = _norm_id(m.group(1))
        if norm_u is not None and requester.matches(f"reporter-of:{norm_u}"):
            spans.append((m.start(), m.end()))

    if not spans:
        return ()
    spans.sort()
    merged: list[tuple[int, int]] = [spans[0]]
    for s, e in spans[1:]:
        if s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    return tuple(merged)


def _redact_reporter_of_refs_on_text(
    text: str,
    *,
    requester: RequesterIdentity,
    counts: dict[str, int],
) -> str:
    parts = text.split(REDACTION_MARKER) if REDACTION_MARKER in text else [text]
    new_parts: list[str] = []
    for part in parts:
        if len(part) < 40 or ":" not in part:
            new_parts.append(part)
            continue
        scan_text = _fold_for_reporter_of_scan(part)
        hit_spans: list[tuple[int, int]] = []
        for m in _REPORTER_OF_UUID_RE.finditer(scan_text):
            norm_u = _norm_id(m.group(1))
            if norm_u is not None and requester.matches(f"reporter-of:{norm_u}"):
                continue
            hit_spans.append((m.start(), m.end()))
        if not hit_spans:
            new_parts.append(part)
            continue
        chunks: list[str] = []
        cursor = 0
        for s, e in hit_spans:
            chunks.append(part[cursor:s])
            counts["known_third_party_refs_redacted"] += 1
            chunks.append(REDACTION_MARKER)
            cursor = e
        chunks.append(part[cursor:])
        new_parts.append("".join(chunks))
    return REDACTION_MARKER.join(new_parts)


def _redact_known_refs_on_text(
    text: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
    counts: dict[str, int],
) -> str:
    if not known_refs:
        return text
    min_ref_len = min(len(ref) for ref in known_refs)
    compiled_refs = tuple(_known_ref_regex(ref) for ref in known_refs)
    parts = text.split(REDACTION_MARKER) if REDACTION_MARKER in text else [text]
    new_parts: list[str] = []
    for part in parts:
        if len(part) < min_ref_len:
            new_parts.append(part)
            continue
        own_spans = _own_requester_spans(part, requester)
        scan_text = _fold_unicode_dashes(part)
        iso_spans = _iso_timestamp_spans(scan_text)
        masked_scan = _mask_spans_with_spaces(scan_text, own_spans) if own_spans else scan_text
        hit_spans: list[tuple[int, int]] = []
        for pat in compiled_refs:
            for m in pat.finditer(masked_scan):
                ms, me = m.start(), m.end()
                if _is_contained_in_spans(own_spans, ms, me) or _is_contained_in_spans(iso_spans, ms, me):
                    continue
                if requester.matches(part[ms:me]):
                    continue
                hit_spans.append((ms, me))
        if not hit_spans:
            new_parts.append(part)
            continue
        hit_spans.sort(key=lambda sp: (sp[0], -(sp[1] - sp[0])))
        merged: list[tuple[int, int]] = []
        for s, e in hit_spans:
            if merged and s < merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], e))
            else:
                merged.append((s, e))
        chunks: list[str] = []
        cursor = 0
        for s, e in merged:
            chunks.append(part[cursor:s])
            counts["known_third_party_refs_redacted"] += 1
            chunks.append(REDACTION_MARKER)
            cursor = e
        chunks.append(part[cursor:])
        new_parts.append("".join(chunks))
    return REDACTION_MARKER.join(new_parts)


def _redact_decoded_layer(
    text: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
    counts: dict[str, int],
) -> str:
    parts = text.split(REDACTION_MARKER) if REDACTION_MARKER in text else [text]
    new_parts: list[str] = []
    for part in parts:
        if not part or (
            part.isascii()
            and "%" not in part
            and "&" not in part
            and not _ASCII_CTRL_SPOOF_RE.search(part)
        ):
            new_parts.append(part)
            continue
        decoded, span_map = _decode_with_span_map(part)
        if decoded == part or not decoded:
            new_parts.append(part)
            continue

        # Mask requester's own decoded `reporter-of:<own_uuid>` spans 1-to-1 with
        # spaces symmetrically with `_redact_text` and `_mask_segment` so encoded
        # own refs (`reporter-of%3A<OWN_HEX>555-0199`, `reporter-of&#58;<OWN_HEX>`)
        # neither swallow adjacent third-party PII nor trigger verifier drift.
        if ":" in decoded and len(decoded) >= 40:
            folded_dec_own_rep = _fold_for_reporter_of_scan(decoded)
            own_dec_rep_spans = tuple(
                (m.start(), m.end())
                for m in _REPORTER_OF_UUID_RE.finditer(folded_dec_own_rep)
                if (norm_u := _norm_id(m.group(1))) is not None
                and requester.matches(f"reporter-of:{norm_u}")
            )
            if own_dec_rep_spans:
                decoded = _mask_spans_with_spaces(decoded, own_dec_rep_spans)

        own_obf_spans = _own_obfuscated_email_spans(decoded, requester)
        own_req_spans = _own_requester_spans(decoded, requester) if known_refs else ()
        folded_dec_phone = _fold_unicode_digits(decoded)
        dec_safe_spans = _safe_token_spans(folded_dec_phone)
        orig_hits: list[tuple[int, int, str]] = []
        n_part = len(part)
        cache_tok_s = -1
        cache_tok_e = -1
        cache_tok_own = False

        def _is_own_decoded_cached(ds: int, de: int) -> bool:
            nonlocal cache_tok_s, cache_tok_e, cache_tok_own
            if ds >= de or de > len(span_map):
                return False
            os_i, oe_i = span_map[ds][0], span_map[de - 1][1]
            if os_i >= oe_i or oe_i > n_part:
                return False
            if cache_tok_s <= os_i and oe_i <= cache_tok_e:
                return cache_tok_own
            if (oe_i - os_i) > _OWN_DECODED_MAX_TOKEN_LEN:
                m_ws = _WS_SCAN_RE.search(part, oe_i)
                cache_tok_s = os_i
                cache_tok_e = m_ws.start() if m_ws is not None else n_part
                cache_tok_own = False
                return False
            limit_left = max(0, os_i - _OWN_DECODED_MAX_TOKEN_LEN)
            raw_start = os_i
            while raw_start > limit_left and not part[raw_start - 1].isspace():
                raw_start -= 1
            m_ws = _WS_SCAN_RE.search(part, oe_i)
            raw_end = m_ws.start() if m_ws is not None else n_part
            if (raw_start > 0 and not part[raw_start - 1].isspace()) or (
                raw_end - raw_start > _OWN_DECODED_MAX_TOKEN_LEN
            ):
                cache_tok_s = raw_start
                cache_tok_e = raw_end
                cache_tok_own = False
                return False
            ws, we = _whole_token_span(part, os_i, oe_i, requester=requester)
            is_own_tok = ws < we and requester.matches(part[ws:we], kind="handle")
            cache_tok_s = raw_start
            cache_tok_e = raw_end
            cache_tok_own = is_own_tok
            return is_own_tok

        def _collect_decoded(
            pattern: Any,
            *,
            match_kind: str | None,
            count_key: str,
            canonicalizer=None,
            skip_own_obf: bool = False,
        ) -> None:
            last_end = 0
            for m in pattern.finditer(decoded):
                if m.end() <= last_end:
                    continue
                if skip_own_obf and _is_inside_safe_token(own_obf_spans, m.start(), m.end()):
                    continue
                ds, de = _whole_token_span(decoded, m.start(), m.end(), requester=requester)
                last_end = max(last_end, de)
                if ds >= de or de > len(span_map):
                    continue
                dec_tok = decoded[ds:de]
                if canonicalizer is not None:
                    c = canonicalizer(dec_tok)
                    is_own = (
                        (c is not None and c in requester.canonical_refs)
                        or requester.matches(dec_tok, kind="handle")
                    )
                else:
                    is_own = requester.matches(dec_tok, kind=match_kind)
                if not is_own and _is_own_decoded_cached(ds, de):
                    is_own = True
                if not is_own:
                    os_i, oe_i = span_map[ds][0], span_map[de - 1][1]
                    if os_i < oe_i:
                        orig_hits.append((os_i, oe_i, count_key))

        if _may_contain_obfuscated_email(decoded):
            _collect_decoded(
                _OBFUSCATED_EMAIL_RE,
                match_kind="email",
                count_key="emails_redacted",
                canonicalizer=_canonicalize_obfuscated_email,
            )
        if _may_contain_dialling_uri(decoded):
            _collect_decoded(_DIALLING_URI_RE, match_kind=None, count_key="dialling_uris_redacted")
        if "@" in decoded:
            _collect_decoded(_EMAIL_RE, match_kind="email", count_key="emails_redacted")
        for ds, de in _scan_phone_spans(folded_dec_phone, dec_safe_spans, raw_text=decoded):
            if ds >= de or de > len(span_map):
                continue
            dec_tok = decoded[ds:de]
            if not _phone_token_matches_requester(dec_tok, requester) and not _is_own_decoded_cached(
                ds, de
            ):
                os_i, oe_i = span_map[ds][0], span_map[de - 1][1]
                if os_i < oe_i:
                    orig_hits.append((os_i, oe_i, "phones_redacted"))
        if "@" in decoded:
            _collect_decoded(_HANDLE_RE, match_kind="handle", count_key="handles_redacted")

        folded_dec = _fold_unicode_dashes(decoded)
        folded_dec_rep = _fold_for_reporter_of_scan(decoded)
        iso_dec_spans = _iso_timestamp_spans(folded_dec)
        masked_folded_dec = (
            _mask_spans_with_spaces(folded_dec, own_req_spans) if own_req_spans else folded_dec
        )
        for m in _REPORTER_OF_UUID_RE.finditer(folded_dec_rep):
            ds, de = m.start(), m.end()
            if de > len(span_map):
                continue
            norm_u = _norm_id(m.group(1))
            if norm_u is not None and requester.matches(f"reporter-of:{norm_u}"):
                continue
            os_i, oe_i = span_map[ds][0], span_map[de - 1][1]
            if os_i < oe_i:
                orig_hits.append((os_i, oe_i, "known_third_party_refs_redacted"))
        for ref in known_refs:
            pat = _known_ref_regex(ref)
            for m in pat.finditer(masked_folded_dec):
                ds, de = m.start(), m.end()
                if (
                    de > len(span_map)
                    or _is_contained_in_spans(own_req_spans, ds, de)
                    or _is_contained_in_spans(iso_dec_spans, ds, de)
                ):
                    continue
                if requester.matches(decoded[ds:de]) or _is_own_decoded_cached(ds, de):
                    continue
                os_i, oe_i = span_map[ds][0], span_map[de - 1][1]
                if os_i < oe_i:
                    orig_hits.append((os_i, oe_i, "known_third_party_refs_redacted"))

        if "@" in decoded:
            _collect_decoded(
                _STRAY_AT_TOKEN_RE,
                match_kind=None,
                count_key="stray_at_redacted",
                skip_own_obf=True,
            )

        if not orig_hits:
            new_parts.append(part)
            continue

        orig_hits.sort(key=lambda item: (item[0], -(item[1] - item[0])))
        merged: list[tuple[int, int, str]] = []
        for s, e, ck in orig_hits:
            if merged and s < merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], e), merged[-1][2])
            else:
                merged.append((s, e, ck))
        chunks: list[str] = []
        cursor = 0
        for s, e, ck in merged:
            chunks.append(part[cursor:s])
            counts[ck] += 1
            chunks.append(REDACTION_MARKER)
            cursor = e
        chunks.append(part[cursor:])
        new_parts.append("".join(chunks))
    return REDACTION_MARKER.join(new_parts)


def _apply_whole_token_redaction(
    text: str,
    pattern: Any,
    *,
    requester: RequesterIdentity,
    match_kind: str | None,
    count_key: str,
    counts: dict[str, int],
    canonicalizer=None,
    skip_own_obf_emails: bool = False,
    skip_dialling_prefix: bool = False,
) -> str:
    parts = text.split(REDACTION_MARKER) if REDACTION_MARKER in text else [text]
    n_parts = len(parts)
    new_parts: list[str] = []
    for part_idx, part in enumerate(parts):
        own_obf_spans = _own_obfuscated_email_spans(part, requester) if skip_own_obf_emails else ()
        spans: list[tuple[int, int]] = []
        last_end = 0
        raw_matches = list(pattern.finditer(part)) if pattern is _OBFUSCATED_EMAIL_RE else None
        match_iter = raw_matches if raw_matches is not None else pattern.finditer(part)
        for m_idx, m in enumerate(match_iter):
            if m.end() <= last_end:
                continue
            if skip_own_obf_emails and _is_inside_safe_token(own_obf_spans, m.start(), m.end()):
                continue
            s, e = _whole_token_span(part, m.start(), m.end(), requester=requester)
            if raw_matches is not None and m_idx + 1 < len(raw_matches):
                next_ms = raw_matches[m_idx + 1].start()
                if m.end() <= next_ms < e:
                    # Do not let `_whole_token_span` on a preceding obfuscated email
                    # consume the glued local-part of an immediately following obfuscated
                    # email (`bob [at] example [dot] orgbob [at] example [dot] org`).
                    e = next_ms
            if (
                pattern is _OBFUSCATED_EMAIL_RE
                and part_idx + 1 < n_parts
                and m.end() < e == len(part)
                and "0" <= part[m.end()] <= "9"
            ):
                # Preserve trailing digit prefix right before `REDACTION_MARKER`
                # (e.g. `bob at example. org555[REDACTED_THIRD_PARTY]0199`) so the
                # immediately following `_redact_marker_bridged_layer` sees the
                # intact bridged phone (`555...0199`) instead of stranding `0199`.
                e = m.end()
            last_end = max(last_end, e)
            if s >= e:
                continue
            if skip_dialling_prefix:
                head_low = part[s : min(e, s + 8)].lower()
                if head_low.startswith("mailto:") and not any(ch.isspace() for ch in part[s:e]):
                    continue
            if spans and s < spans[-1][1]:
                spans[-1] = (spans[-1][0], max(spans[-1][1], e))
            else:
                spans.append((s, e))

        if not spans:
            new_parts.append(part)
            continue

        out_chunks: list[str] = []
        cursor = 0
        for s, e in spans:
            out_chunks.append(part[cursor:s])
            raw_token = part[s:e]
            if canonicalizer is not None:
                c = canonicalizer(raw_token)
                is_own = (c is not None and c in requester.canonical_refs) or requester.matches(
                    raw_token, kind="handle"
                )
            else:
                is_own = requester.matches(raw_token, kind=match_kind)
            if is_own:
                out_chunks.append(raw_token)
            else:
                counts[count_key] += 1
                out_chunks.append(REDACTION_MARKER)
            cursor = e
        out_chunks.append(part[cursor:])
        new_parts.append("".join(out_chunks))
    return REDACTION_MARKER.join(new_parts)


def _apply_phone_redaction(
    text: str,
    *,
    requester: RequesterIdentity,
    counts: dict[str, int],
) -> str:
    parts = text.split(REDACTION_MARKER) if REDACTION_MARKER in text else [text]
    new_parts: list[str] = []
    for part in parts:
        folded = _fold_unicode_digits(part)
        safe_spans = _safe_token_spans(folded)
        spans = _scan_phone_spans(folded, safe_spans, raw_text=part)
        if not spans:
            new_parts.append(part)
            continue
        out_chunks: list[str] = []
        cursor = 0
        for s, e in spans:
            out_chunks.append(part[cursor:s])
            raw_token = part[s:e]
            if _phone_token_matches_requester(raw_token, requester):
                out_chunks.append(raw_token)
            else:
                counts["phones_redacted"] += 1
                out_chunks.append(REDACTION_MARKER)
            cursor = e
        out_chunks.append(part[cursor:])
        new_parts.append("".join(out_chunks))
    return REDACTION_MARKER.join(new_parts)


# ── Single-Pass O(N) Stack-Based Nested Marker Collapser ─────────────────────
_MARKER_CHARS = list(REDACTION_MARKER)
_MARKER_LEN = len(REDACTION_MARKER)


def _record_marker_span(marker_spans: list[tuple[int, int]], start: int, end: int) -> None:
    """Append `(start, end)` to `marker_spans`, merging any prior inner/adjacent
    spans enclosed or overlapped by `(start, end)` so the list stays strictly
    sorted and disjoint in amortized O(1)."""
    while marker_spans and marker_spans[-1][1] >= start:
        prev_s, prev_e = marker_spans.pop()
        start = min(start, prev_s)
        end = max(end, prev_e)
    marker_spans.append((start, end))


def _collapse_redaction_markers(
    text: str,
    *,
    drop_adjacent_space: bool = False,
) -> tuple[str, list[tuple[int, int]], list[tuple[int, int]]]:
    """Single-pass O(N) stack-based collapser for contiguous AND arbitrarily
    nested bridge-attached `REDACTION_MARKER` runs (e.g.
    `[REDACTED_[REDACTED_THIRD_PARTY]THIRD_PARTY]`).

    Every character of `text` is pushed at most once and popped at most once,
    guaranteeing strict O(N) time even on deep nested marker bombs.
    """
    m_cnt = text.count(REDACTION_MARKER)
    if m_cnt > 0 and text.count("[") == m_cnt and text.count("]") == m_cnt:
        # Fast O(N) non-nested path: every `[` and `]` belongs to an intact
        # `REDACTION_MARKER`, so collapsing a marker can never synthesize a new one.
        stack_chars: list[str] = []
        stack_spans: list[tuple[int, int]] = []
        marker_spans: list[tuple[int, int]] = []
        n = len(text)
        i = 0
        while i < n:
            pos = text.find(REDACTION_MARKER, i)
            if pos == -1:
                stack_chars.extend(text[i:])
                stack_spans.extend((j, j + 1) for j in range(i, n))
                break
            if pos > i:
                stack_chars.extend(text[i:pos])
                stack_spans.extend((j, j + 1) for j in range(i, pos))
            run_orig_start = pos
            peek = pos + _MARKER_LEN
            while peek < n and text.startswith(REDACTION_MARKER, peek):
                peek += _MARKER_LEN
            run_orig_end = peek
            left_attached = bool(stack_chars) and not stack_chars[-1].isspace()
            right_attached = peek < n and not text[peek].isspace()
            if left_attached or right_attached:
                i = peek
                eff_start, eff_end = run_orig_start, run_orig_end
                if drop_adjacent_space:
                    if left_attached and not right_attached:
                        while i < n and text[i] in (" ", "\t"):
                            i += 1
                        eff_end = i
                    elif right_attached and not left_attached:
                        right_is_trailing_punct = (
                            text[peek] in _RIGHT_WRAPPERS
                            and (peek + 1 == n or text[peek + 1].isspace())
                        )
                        if not right_is_trailing_punct:
                            while stack_chars and stack_chars[-1] in (" ", "\t"):
                                stack_chars.pop()
                                popped_s, _ = stack_spans.pop()
                                eff_start = min(eff_start, popped_s)
                _record_marker_span(marker_spans, eff_start, eff_end)
            else:
                stack_chars.extend(text[pos:peek])
                stack_spans.extend((j, j + 1) for j in range(pos, peek))
                i = peek
        return "".join(stack_chars), stack_spans, marker_spans

    stack_chars = []
    stack_spans = []
    marker_spans = []
    n = len(text)
    i = 0

    while i < n:
        ch = text[i]
        stack_chars.append(ch)
        stack_spans.append((i, i + 1))
        i += 1

        if ch != "]" or len(stack_chars) < _MARKER_LEN:
            continue
        if stack_chars[-_MARKER_LEN:] != _MARKER_CHARS:
            continue

        # We have a complete `REDACTION_MARKER` at the top of the stack.
        # Consume any immediately following consecutive `REDACTION_MARKER`s
        # so contiguous runs are judged as one bridge unit.
        run_orig_start = stack_spans[-_MARKER_LEN][0]
        run_orig_end = stack_spans[-1][1]
        extra_markers = 0
        peek = i
        while peek < n and text.startswith(REDACTION_MARKER, peek):
            peek += _MARKER_LEN
            run_orig_end = peek
            extra_markers += 1

        left_attached = (
            len(stack_chars) > _MARKER_LEN
            and not stack_chars[-_MARKER_LEN - 1].isspace()
        )
        right_attached = peek < n and not text[peek].isspace()

        if left_attached or right_attached:
            del stack_chars[-_MARKER_LEN:]
            del stack_spans[-_MARKER_LEN:]
            i = peek
            eff_start, eff_end = run_orig_start, run_orig_end
            if drop_adjacent_space:
                if left_attached and not right_attached:
                    while i < n and text[i] in (" ", "\t"):
                        i += 1
                    eff_end = i
                elif right_attached and not left_attached:
                    right_is_trailing_punct = (
                        text[peek] in _RIGHT_WRAPPERS
                        and (peek + 1 == n or text[peek + 1].isspace())
                    )
                    if not right_is_trailing_punct:
                        while stack_chars and stack_chars[-1] in (" ", "\t"):
                            stack_chars.pop()
                            popped_s, _ = stack_spans.pop()
                            eff_start = min(eff_start, popped_s)
            _record_marker_span(marker_spans, eff_start, eff_end)
        elif extra_markers > 0:
            # Standalone multi-marker run with spaces on both sides: push extras verbatim.
            for j in range(i, peek):
                stack_chars.append(text[j])
                stack_spans.append((j, j + 1))
            i = peek

    return "".join(stack_chars), stack_spans, marker_spans


def _straddles_marker(
    orig_start: int,
    orig_end: int,
    marker_spans: list[tuple[int, int]],
) -> bool:
    if not marker_spans:
        return False
    idx = bisect_right(marker_spans, (orig_start, 1 << 62))
    return (
        idx < len(marker_spans)
        and orig_start < marker_spans[idx][0]
        and marker_spans[idx][1] < orig_end
    )


def _has_bridge_attached_marker(text: str) -> bool:
    """O(markers) C-speed pre-gate for bridge-attached `REDACTION_MARKER`s."""
    n = len(text)
    pos = text.find(REDACTION_MARKER)
    while pos != -1:
        end = pos + _MARKER_LEN
        while end < n and text.startswith(REDACTION_MARKER, end):
            end += _MARKER_LEN
        left_attached = pos > 0 and not text[pos - 1].isspace()
        right_attached = end < n and not text[end].isspace()
        if left_attached:
            return True
        if right_attached:
            right_is_trailing_punct = (
                text[end] in _RIGHT_WRAPPERS
                and (end + 1 == n or text[end + 1].isspace())
            )
            if not right_is_trailing_punct:
                return True
        pos = text.find(REDACTION_MARKER, end)
    return False


def _find_marker_bridged_hits_on_source(
    src_text: str,
    orig_spans: list[tuple[int, int]] | None,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
) -> list[tuple[int, int, str]]:
    if not _has_bridge_attached_marker(src_text):
        return []
    collapsed_variants: list[tuple[str, list[tuple[int, int]], list[tuple[int, int]]]] = []
    c_plain, sm_plain, ms_plain = _collapse_redaction_markers(src_text, drop_adjacent_space=False)
    if c_plain and ms_plain:
        collapsed_variants.append((c_plain, sm_plain, ms_plain))
    c_tight, sm_tight, ms_tight = _collapse_redaction_markers(src_text, drop_adjacent_space=True)
    if c_tight and ms_tight and c_tight != c_plain:
        collapsed_variants.append((c_tight, sm_tight, ms_tight))
    if not collapsed_variants:
        return []
    hits: list[tuple[int, int, str]] = []

    def _to_orig(src_s: int, src_e: int) -> tuple[int, int] | None:
        if src_s >= src_e:
            return None
        if orig_spans is None:
            return src_s, src_e
        if src_e > len(orig_spans):
            return None
        os_i, oe_i = orig_spans[src_s][0], orig_spans[src_e - 1][1]
        return (os_i, oe_i) if os_i < oe_i else None

    def _scan_view(
        view: str,
        v_spans: list[tuple[int, int]],
        marker_spans: list[tuple[int, int]],
    ) -> None:
        if not view:
            return
        # Mask requester's own `reporter-of:<own_uuid>` spans 1-to-1 with spaces
        # symmetrically between redactor and verifier so glued bridged phones
        # (`reporter-of%3A<OWN_HEX>555[REDACTED_THIRD_PARTY]0199`) are never
        # swallowed into 39-hex `_SAFE_TOKEN_RE`, and own refs adjacent to
        # `[REDACTED_THIRD_PARTY]mailto:<own>` never cause `marker_bridged_pii` drift.
        if ":" in view and len(view) >= 40:
            folded_v_own_rep = _fold_for_reporter_of_scan(view)
            own_v_rep_spans = tuple(
                (m.start(), m.end())
                for m in _REPORTER_OF_UUID_RE.finditer(folded_v_own_rep)
                if (norm_u := _norm_id(m.group(1))) is not None
                and requester.matches(f"reporter-of:{norm_u}")
            )
            if own_v_rep_spans:
                view = _mask_spans_with_spaces(view, own_v_rep_spans)
        own_obf_spans = _own_obfuscated_email_spans(view, requester)
        own_req_spans = _own_requester_spans(view, requester)
        folded_v_phone = _fold_unicode_digits(view)
        v_safe_spans = _safe_token_spans(folded_v_phone)

        def _scan_pat(
            pattern: Any,
            *,
            match_kind: str | None,
            count_key: str,
            canonicalizer=None,
            skip_own_obf: bool = False,
        ) -> None:
            last_end = 0
            for m in pattern.finditer(view):
                ms, me = m.start(), m.end()
                if me <= last_end or me > len(v_spans):
                    continue
                if skip_own_obf and _is_inside_safe_token(own_obf_spans, ms, me):
                    continue
                core_s, core_e = v_spans[ms][0], v_spans[me - 1][1]
                if not _straddles_marker(core_s, core_e, marker_spans):
                    continue
                ds, de = _whole_token_span(view, ms, me, requester=requester)
                last_end = max(last_end, de)
                if ds >= de or de > len(v_spans):
                    continue
                src_s, src_e = v_spans[ds][0], v_spans[de - 1][1]
                tok = view[ds:de]
                if canonicalizer is not None:
                    c = canonicalizer(tok)
                    is_own = (c is not None and c in requester.canonical_refs) or requester.matches(
                        tok, kind="handle"
                    )
                else:
                    is_own = requester.matches(tok, kind=match_kind)
                if not is_own:
                    mapped = _to_orig(src_s, src_e)
                    if mapped is not None:
                        hits.append((mapped[0], mapped[1], count_key))

        if _may_contain_dialling_uri(view):
            _scan_pat(_DIALLING_URI_RE, match_kind=None, count_key="dialling_uris_redacted")
        if "%40" in view or "%2540" in view or "&#" in view:
            _scan_pat(
                _PCT_EMAIL_RE,
                match_kind="email",
                count_key="emails_redacted",
                canonicalizer=_canonicalize_pct_email,
            )
        if _may_contain_obfuscated_email(view):
            _scan_pat(
                _OBFUSCATED_EMAIL_RE,
                match_kind="email",
                count_key="emails_redacted",
                canonicalizer=_canonicalize_obfuscated_email,
            )
        if "@" in view:
            _scan_pat(_EMAIL_RE, match_kind="email", count_key="emails_redacted")
        for ds, de, core_ds, core_de in _scan_phone_spans_with_core(
            folded_v_phone, v_safe_spans, raw_text=view
        ):
            if ds >= de or de > len(v_spans) or core_ds >= core_de or core_de > len(v_spans):
                continue
            core_s, core_e = v_spans[core_ds][0], v_spans[core_de - 1][1]
            if not _straddles_marker(core_s, core_e, marker_spans):
                continue
            src_s, src_e = v_spans[ds][0], v_spans[de - 1][1]
            if not _phone_token_matches_requester(view[ds:de], requester):
                mapped = _to_orig(src_s, src_e)
                if mapped is not None:
                    hits.append((mapped[0], mapped[1], "phones_redacted"))
        if "@" in view:
            _scan_pat(_HANDLE_RE, match_kind="handle", count_key="handles_redacted")
            _scan_pat(_STRAY_AT_TOKEN_RE, match_kind=None, count_key="stray_at_redacted", skip_own_obf=True)

        folded_v = _fold_unicode_dashes(view)
        folded_v_rep = _fold_for_reporter_of_scan(view)
        iso_v_spans = _iso_timestamp_spans(folded_v)
        for m in _REPORTER_OF_UUID_RE.finditer(folded_v_rep):
            ds, de = m.start(), m.end()
            if de > len(v_spans):
                continue
            src_s, src_e = v_spans[ds][0], v_spans[de - 1][1]
            norm_u = _norm_id(m.group(1))
            if _straddles_marker(src_s, src_e, marker_spans) and not (
                norm_u is not None and requester.matches(f"reporter-of:{norm_u}")
            ):
                mapped = _to_orig(src_s, src_e)
                if mapped is not None:
                    hits.append((mapped[0], mapped[1], "known_third_party_refs_redacted"))
        for ref in known_refs:
            pat = _known_ref_regex(ref)
            for m in pat.finditer(folded_v):
                ds, de = m.start(), m.end()
                if (
                    de > len(v_spans)
                    or _is_contained_in_spans(own_req_spans, ds, de)
                    or _is_contained_in_spans(iso_v_spans, ds, de)
                ):
                    continue
                src_s, src_e = v_spans[ds][0], v_spans[de - 1][1]
                if _straddles_marker(src_s, src_e, marker_spans) and not requester.matches(view[ds:de]):
                    mapped = _to_orig(src_s, src_e)
                    if mapped is not None:
                        hits.append((mapped[0], mapped[1], "known_third_party_refs_redacted"))

    for collapsed, span_map, marker_spans in collapsed_variants:
        _scan_view(collapsed, span_map, marker_spans)
        dec_collapsed, dec_spans = _decode_with_span_map(collapsed)
        if dec_collapsed != collapsed and dec_collapsed:
            composed_spans = [
                (span_map[ds][0], span_map[de - 1][1])
                for ds, de in dec_spans
                if 0 <= ds < de <= len(span_map)
            ]
            if len(composed_spans) == len(dec_collapsed):
                _scan_view(dec_collapsed, composed_spans, marker_spans)
    return hits


def _find_marker_bridged_hits(
    text: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
) -> list[tuple[int, int, str]]:
    hits: list[tuple[int, int, str]] = []
    if REDACTION_MARKER in text:
        hits.extend(
            _find_marker_bridged_hits_on_source(
                text, None, requester=requester, known_refs=known_refs
            )
        )
    if "&" in text or "%" in text or not text.isascii():
        dec_text, dec_spans = _decode_with_span_map(text)
        if dec_text != text and REDACTION_MARKER in dec_text:
            hits.extend(
                _find_marker_bridged_hits_on_source(
                    dec_text, dec_spans, requester=requester, known_refs=known_refs
                )
            )
    return hits


def _redact_marker_bridged_layer(
    text: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
    counts: dict[str, int],
) -> str:
    cur = text
    for _ in range(8):
        hits = _find_marker_bridged_hits(cur, requester=requester, known_refs=known_refs)
        if not hits:
            break
        hits.sort(key=lambda item: (item[0], -(item[1] - item[0])))
        merged: list[tuple[int, int, str]] = []
        for s, e, ck in hits:
            if merged and s < merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], e), merged[-1][2])
            else:
                merged.append((s, e, ck))
        chunks: list[str] = []
        cursor = 0
        for s, e, ck in merged:
            chunks.append(cur[cursor:s])
            counts[ck] += 1
            chunks.append(REDACTION_MARKER)
            cursor = e
        chunks.append(cur[cursor:])
        nxt = "".join(chunks)
        if nxt == cur:
            break
        cur = nxt
    return cur


def _redact_text_segment(
    out: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
    counts: dict[str, int],
) -> str:
    """Core bounded fixed-point redaction pass over a segment with own
    `reporter-of:<uuid>` tokens already isolated."""
    for _round in range(4):
        # Redact third-party `reporter-of:<uuid>` BEFORE obfuscated-email / bridged /
        # phone / URI / suffix passes so glued forms (`+12015550188/reporter-of:<TP_HEX>)`,
        # `reporter-of:<TP_HEX>555-0199`, `bob at example. orgr\u0435porter-of:<TP_HEX>`)
        # can never be sheared or swallowed.
        if ":" in out and len(out) >= 40:
            out = _redact_reporter_of_refs_on_text(
                out,
                requester=requester,
                counts=counts,
            )

        # Run obfuscated-email redaction BEFORE `_redact_marker_bridged_layer` (at
        # `_round == 0`), dialling-URI, and percent-encoded-email passes (skipping
        # whitespace-free `mailto:` tokens so pure `mailto:` URIs retain their
        # dedicated pass/counter) so `_whole_token_span` on glued bridged/URI/`%40`
        # suffixes never shears the TLD off a preceding complete obfuscated email.
        if _may_contain_obfuscated_email(out):
            out = _apply_whole_token_redaction(
                out,
                _OBFUSCATED_EMAIL_RE,
                requester=requester,
                match_kind="email",
                count_key="emails_redacted",
                counts=counts,
                canonicalizer=_canonicalize_obfuscated_email,
                skip_dialling_prefix=True,
            )

        bridged_checked_for: str | None = None
        if _round == 0 and (REDACTION_MARKER in out or "&" in out or "%" in out or not out.isascii()):
            before_r0_bridge = out
            out = _redact_marker_bridged_layer(
                out, requester=requester, known_refs=known_refs, counts=counts
            )
            bridged_checked_for = out
            if out != before_r0_bridge and _may_contain_obfuscated_email(out):
                out = _apply_whole_token_redaction(
                    out,
                    _OBFUSCATED_EMAIL_RE,
                    requester=requester,
                    match_kind="email",
                    count_key="emails_redacted",
                    counts=counts,
                    canonicalizer=_canonicalize_obfuscated_email,
                    skip_dialling_prefix=True,
                )

        if _may_contain_dialling_uri(out):
            out = _apply_whole_token_redaction(
                out,
                _DIALLING_URI_RE,
                requester=requester,
                match_kind=None,
                count_key="dialling_uris_redacted",
                counts=counts,
            )

        if "%40" in out or "%2540" in out or "&#" in out:
            out = _apply_whole_token_redaction(
                out,
                _PCT_EMAIL_RE,
                requester=requester,
                match_kind="email",
                count_key="emails_redacted",
                counts=counts,
                canonicalizer=_canonicalize_pct_email,
            )

        if "@" in out:
            out = _apply_whole_token_redaction(
                out,
                _EMAIL_RE,
                requester=requester,
                match_kind="email",
                count_key="emails_redacted",
                counts=counts,
            )

        decoded_checked_for: str | None = None
        decoded_changed = False
        if "&" in out or "%" in out or not out.isascii():
            before_decoded_out = out
            out = _redact_decoded_layer(
                out,
                requester=requester,
                known_refs=known_refs,
                counts=counts,
            )
            decoded_checked_for = out
            decoded_changed = out != before_decoded_out

        before_phone_out = out
        out = _apply_phone_redaction(
            out,
            requester=requester,
            counts=counts,
        )
        after_phone_out = out

        if "@" in out:
            out = _apply_whole_token_redaction(
                out,
                _HANDLE_RE,
                requester=requester,
                match_kind="handle",
                count_key="handles_redacted",
                counts=counts,
            )

        before_late_refs = out
        out = _redact_reporter_of_refs_on_text(
            out,
            requester=requester,
            counts=counts,
        )

        out = _redact_known_refs_on_text(
            out,
            requester=requester,
            known_refs=known_refs,
            counts=counts,
        )

        if "@" in out:
            out = _apply_whole_token_redaction(
                out,
                _STRAY_AT_TOKEN_RE,
                requester=requester,
                match_kind=None,
                count_key="stray_at_redacted",
                counts=counts,
                skip_own_obf_emails=True,
            )
        late_refs_changed = out != before_late_refs

        # If handle / known-ref / stray-@ redaction sheared a previously own-matched
        # composite token (e.g. `@bob.(201) 555-0101` -> `[REDACTED_THIRD_PARTY] 555-0101`),
        # re-run phone redaction once so orphaned fragments are redacted symmetrically.
        if out != after_phone_out:
            out = _apply_phone_redaction(
                out,
                requester=requester,
                counts=counts,
            )

        # If phone / decoded / handle / known-ref redaction exposed a previously glued
        # obfuscated email (e.g. `bob at sub. example. edu555-0199` -> `bob at sub. example. edu[REDACTED_THIRD_PARTY]`,
        # `Café: bob at example. org555-0199`), re-run `_OBFUSCATED_EMAIL_RE` once; also check against
        # requester-own phone boundaries symmetrically with `_mask_requester_contact_spans`.
        if (out != before_phone_out or decoded_changed) and _may_contain_obfuscated_email(out):
            out = _apply_whole_token_redaction(
                out,
                _OBFUSCATED_EMAIL_RE,
                requester=requester,
                match_kind="email",
                count_key="emails_redacted",
                counts=counts,
                canonicalizer=_canonicalize_obfuscated_email,
                skip_dialling_prefix=True,
            )
        if requester._has_phones and _may_contain_obfuscated_email(out) and _DIGIT_RE.search(out):
            parts_obf = out.split(REDACTION_MARKER) if REDACTION_MARKER in out else [out]
            new_parts_obf: list[str] = []
            obf_changed = False
            for part in parts_obf:
                folded_p = _fold_unicode_digits(part)
                safe_p = _safe_token_spans(folded_p)
                own_p_spans = tuple(
                    (ps, pe)
                    for ps, pe in _scan_phone_spans(folded_p, safe_p, raw_text=part)
                    if ps < pe and _phone_token_matches_requester(part[ps:pe], requester)
                )
                if not own_p_spans:
                    new_parts_obf.append(part)
                    continue
                masked_p = _mask_spans_with_spaces(part, own_p_spans)
                spans_o: list[tuple[int, int]] = []
                last_end_o = 0
                for m_s, m_e in _scan_obfuscated_email_spans(masked_p):
                    if m_e <= last_end_o:
                        continue
                    s_o, e_o = _whole_token_span(masked_p, m_s, m_e, requester=requester)
                    last_end_o = max(last_end_o, e_o)
                    if s_o >= e_o:
                        continue
                    if spans_o and s_o < spans_o[-1][1]:
                        spans_o[-1] = (spans_o[-1][0], max(spans_o[-1][1], e_o))
                    else:
                        spans_o.append((s_o, e_o))
                if not spans_o:
                    new_parts_obf.append(part)
                    continue
                chunks_o: list[str] = []
                cursor_o = 0
                for s_o, e_o in spans_o:
                    chunks_o.append(part[cursor_o:s_o])
                    raw_o = part[s_o:e_o]
                    c_o = _canonicalize_obfuscated_email(raw_o)
                    is_own_o = (c_o is not None and c_o in requester.canonical_refs) or requester.matches(
                        raw_o, kind="handle"
                    )
                    if is_own_o:
                        chunks_o.append(raw_o)
                    else:
                        counts["emails_redacted"] += 1
                        chunks_o.append(REDACTION_MARKER)
                        obf_changed = True
                    cursor_o = e_o
                chunks_o.append(part[cursor_o:])
                new_parts_obf.append("".join(chunks_o))
            if obf_changed:
                out = REDACTION_MARKER.join(new_parts_obf)

        before_tail_out = out
        if out != decoded_checked_for and ("&" in out or "%" in out or not out.isascii()):
            out = _redact_decoded_layer(
                out,
                requester=requester,
                known_refs=known_refs,
                counts=counts,
            )

        if out != bridged_checked_for and (
            REDACTION_MARKER in out or "&" in out or "%" in out or not out.isascii()
        ):
            out = _redact_marker_bridged_layer(
                out, requester=requester, known_refs=known_refs, counts=counts
            )

        # Re-run bounded pass iff tail decoded/bridged layers altered `out` (exposing
        # a previously glued prefix like `bob at example. org` or `reporter-of:<uuid>`),
        # mid-round `_redact_decoded_layer` exposed a dialling URI / obfuscated email
        # (`reporter-of%3A<TP_HEX>tel:123`), or late ref passes exposed a dialling URI.
        if (
            out == before_tail_out
            and not (late_refs_changed and _may_contain_dialling_uri(out))
            and not (decoded_changed and (_may_contain_dialling_uri(out) or _may_contain_obfuscated_email(out)))
        ):
            break
    return out


_MAX_CONTAINER_VISITS = 50_000
_ALL_BUNDLE_SECTIONS = (
    "cards",
    "reports",
    "notices",
    "deliveries",
    "appeals",
    "restore_reach_tasks",
    "ride_back_asks",
    "pages",
    "timeline",
)


def _is_embedded_in_at_token(text: str, s: int, e: int) -> bool:
    """True iff span `[s, e)` sits inside an email token (literal `@`,
    bracketed/quoted `@`, `[at]`/`at`, `%40`, `&#64;`, `&#x40;`, e.g.
    `bob.reporter-of:<OWN>@example.org`, `bob.reporter-of:<OWN> [at] example.org`,
    `bob [at] reporter-of:<OWN>.example.org`), so own `reporter-of:` isolation
    never splits an email and leaves third-party parts unredacted."""
    n = len(text)
    ws = max(0, s - 256)
    we = min(n, e + 256)
    win = text[ws:we]
    rel_s = s - ws
    rel_e = e - ws

    def _covers(ms: int, me: int) -> bool:
        ts, te = _whole_token_span(win, ms, me)
        return ts <= rel_s and rel_e <= te

    if "@" in win:
        for m in _EMAIL_RE.finditer(win):
            if _covers(m.start(), m.end()):
                return True
    if "%40" in win or "%2540" in win or "&#" in win:
        for m in _PCT_EMAIL_RE.finditer(win):
            if _covers(m.start(), m.end()):
                return True
    if _may_contain_obfuscated_email(win):
        for os_i, oe_i in _scan_obfuscated_email_spans(win):
            if _covers(os_i, oe_i):
                return True
    return False


def _redact_text(
    text: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
    counts: dict[str, int],
) -> str:
    """Deterministically redact all third-party PII spans from free text."""
    out = _strip_invisible_spoof(text)
    if _UUID_RE.fullmatch(out):
        if not requester.matches(out):
            for ref in known_refs:
                if ref.casefold() == out.casefold():
                    counts["known_third_party_refs_redacted"] += 1
                    return REDACTION_MARKER
        return out

    # Isolate requester's own `reporter-of:<own_uuid>` spans symmetrically with
    # `_mask_requester_contact_spans_with_phone_state` so glued third-party PII
    # (`reporter-of:<OWN_HEX>555-0199`, `bob at example. churchreporter-of:<OWN_HEX>`,
    # `reporter-of:<OWN_HEX>tel:`) is cleanly redacted around the preserved own ref,
    # while skipping spans embedded inside an `@` email (`bob.reporter-of:<OWN>@example.org`).
    if ":" in out and len(out) >= 40:
        out = _redact_reporter_of_refs_on_text(
            out,
            requester=requester,
            counts=counts,
        )
        folded_rep = _fold_for_reporter_of_scan(out)
        own_rep_spans = [
            (m.start(), m.end())
            for m in _REPORTER_OF_UUID_RE.finditer(folded_rep)
            if (norm_u := _norm_id(m.group(1))) is not None
            and requester.matches(f"reporter-of:{norm_u}")
            and not _is_embedded_in_at_token(out, m.start(), m.end())
        ]
        if own_rep_spans:
            rebuilt: list[str] = []
            cursor = 0
            for s, e in own_rep_spans:
                if s > cursor:
                    rebuilt.append(
                        _redact_text_segment(
                            out[cursor:s],
                            requester=requester,
                            known_refs=known_refs,
                            counts=counts,
                        )
                    )
                rebuilt.append(out[s:e])
                cursor = e
            if cursor < len(out):
                rebuilt.append(
                    _redact_text_segment(
                        out[cursor:],
                        requester=requester,
                        known_refs=known_refs,
                        counts=counts,
                    )
                )
            joined = "".join(rebuilt)
            if REDACTION_MARKER in joined or "&" in joined or "%" in joined or not joined.isascii():
                joined = _redact_marker_bridged_layer(
                    joined, requester=requester, known_refs=known_refs, counts=counts
                )
            return joined

    return _redact_text_segment(
        out,
        requester=requester,
        known_refs=known_refs,
        counts=counts,
    )


# ── Value Redaction (Complete `_PERSON_FIELD_KEYS` Coverage Across All Types) ─
def _safe_error_segment(key: Any, idx: int) -> str:
    if isinstance(key, str) and key in _ALLOWED_ERROR_PATH_KEYS:
        return f".{key}"
    return f".<key[{idx}]>"


def _norm_id(val: Any) -> str | None:
    """Canonicalize a UUID (`uuid.UUID`, hyphenated, hyphenless, `{braced}`,
    `urn:uuid:`) to lowercase hyphenated form, or spoof-strip+lowercase non-UUID strings."""
    if isinstance(val, uuid.UUID):
        return str(val).lower()
    if not isinstance(val, str):
        return None
    stripped = _strip_invisible_spoof(val).strip()
    if not stripped:
        return None
    try:
        return str(uuid.UUID(stripped)).lower()
    except ValueError:
        return stripped.lower()


def _norm_key_name(key: str) -> str:
    """Spoof-stripped, trimmed, lowercase key name for fail-closed schema checks."""
    return _strip_invisible_spoof(key).strip().lower()


def _norm_has_key(mapping: Any, key: str) -> bool:
    """True iff `mapping` is a dict containing any key normalizing to lowercase `key`."""
    if not isinstance(mapping, dict) or not mapping:
        return False
    if key in mapping:
        return True
    return any(isinstance(k, str) and _norm_key_name(k) == key for k in mapping)


def _norm_values(mapping: Any, key: str) -> list[Any]:
    """Return all values in `mapping` whose key normalizes to lowercase `key`."""
    if not isinstance(mapping, dict) or not mapping:
        return []
    return [
        v
        for k, v in mapping.items()
        if isinstance(k, str) and _norm_key_name(k) == key
    ]


def _norm_get(mapping: Any, key: str, default: Any = None) -> Any:
    """Lookup lowercase `key` in `mapping` using `_norm_key_name()` (last alias wins,
    matching dict key-normalization overwrite semantics)."""
    if not isinstance(mapping, dict) or not mapping:
        return default
    found = False
    result = default
    for k, v in mapping.items():
        if isinstance(k, str) and _norm_key_name(k) == key:
            result = v
            found = True
    return result if found else default


def _norm_is_true(mapping: Any, key: str) -> bool:
    """True iff ANY key normalizing to `key` in `mapping` has value `True`."""
    return any(v is True for v in _norm_values(mapping, key))


def _norm_iter_section(mapping: Any, key: str) -> list[Any]:
    """Collect elements across all list/tuple values whose key normalizes to `key`."""
    out: list[Any] = []
    for v in _norm_values(mapping, key):
        if isinstance(v, (list, tuple)):
            out.extend(v)
    return out


def _is_non_finite_float(val: Any) -> bool:
    return isinstance(val, float) and not math.isfinite(val)


def _is_own_person_field_value(
    key_name: str | None,
    value: Any,
    requester: RequesterIdentity,
    own_report_ids: set[str] | frozenset[str] = frozenset(),
) -> bool:
    if not isinstance(value, str):
        return False
    if requester.matches(value):
        return True
    key_low = key_name.strip().lower() if isinstance(key_name, str) else None
    if key_low == "report_ref":
        norm_v = _norm_id(value)
        return (norm_v is not None and norm_v in own_report_ids) or requester.matches(f"reporter-of:{value}")
    return False


def _validate_json_container(value: Any, *, start_depth: int, path: str) -> None:
    """Iteratively validate that `value` contains only strict RFC 8259 JSON types
    (rejecting non-finite floats NaN/Inf, cycles, and nesting beyond `MAX_NESTING_DEPTH`)."""
    ancestors: set[int] = set()
    visits = 0
    stack: list[tuple[Any, int, str, bool]] = [(value, start_depth, path, False)]
    while stack:
        node, cur_depth, cur_path, exiting = stack.pop()
        if exiting:
            ancestors.discard(id(node))
            continue
        visits += 1
        if visits > _MAX_CONTAINER_VISITS:
            raise RedactionVerificationError(kinds=("container_visit_limit_exceeded",), path=cur_path)
        if cur_depth > MAX_NESTING_DEPTH:
            raise RedactionVerificationError(kinds=("nesting_depth_exceeded",), path=cur_path)
        if _is_non_finite_float(node):
            raise RedactionVerificationError(kinds=("non_finite_float",), path=cur_path)
        if node is None or isinstance(node, (bool, int, float, str)):
            continue
        if isinstance(node, (list, tuple, dict)):
            nid = id(node)
            if nid in ancestors:
                raise RedactionVerificationError(kinds=("circular_reference",), path=cur_path)
            visits += len(node)
            if visits > _MAX_CONTAINER_VISITS:
                raise RedactionVerificationError(
                    kinds=("container_size_exceeded",), path=cur_path
                )
            ancestors.add(nid)
            stack.append((node, cur_depth, cur_path, True))
            if isinstance(node, (list, tuple)):
                for idx, item in enumerate(node):
                    stack.append((item, cur_depth + 1, f"{cur_path}[{idx}]", False))
            else:
                for idx, (k, v) in enumerate(node.items()):
                    if not isinstance(k, str):
                        raise RedactionVerificationError(
                            kinds=("unsupported_key_type",), path=f"{cur_path}.<key[{idx}]>"
                        )
                    seg = _safe_error_segment(k, idx)
                    stack.append((v, cur_depth + 1, f"{cur_path}{seg}", False))
            continue
        raise RedactionVerificationError(kinds=("unsupported_value_type",), path=cur_path)


def _redact_own_person_field_str(
    key_low: str | None,
    value: str,
    *,
    raw_requester: RequesterIdentity,
    effective_requester: RequesterIdentity,
    known_refs: tuple[str, ...],
    counts: dict[str, int],
) -> str:
    """Shared sanitizer for own string values in `_PERSON_FIELD_KEYS` and
    `timeline[*].actor_ref`: redacts embedded PII inside non-UUID `report_ref`
    and non-UUID report-bound `reporter-of:<own_report_id>` handles symmetrically
    with `reports[*].report_id` so redactor and verifier never drift."""
    if key_low == "report_ref" and not _UUID_RE.fullmatch(_norm_id(value) or ""):
        return _redact_text(
            value,
            requester=effective_requester,
            known_refs=known_refs,
            counts=counts,
        )
    if not raw_requester.matches(value) and ":" in value:
        rep_prefix, rep_tail = value.split(":", 1)
        if _norm_key_name(rep_prefix) == "reporter-of" and not _UUID_RE.fullmatch(
            _norm_id(rep_tail) or ""
        ):
            safe_tail = _redact_text(
                rep_tail,
                requester=effective_requester,
                known_refs=known_refs,
                counts=counts,
            )
            return f"reporter-of:{safe_tail}"
    return _strip_invisible_spoof(value)


def _redact_value(
    value: Any,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
    counts: dict[str, int],
    key_name: str | None = None,
    depth: int = 0,
    path: str = "$",
    own_report_ids: set[str] | frozenset[str] = frozenset(),
    in_free_payload: bool = False,
    parent_key: str | None = None,
    event_literal: str | None = None,
    raw_requester: RequesterIdentity | None = None,
    ancestors: set[int] | None = None,
    visit_budget: list[int] | None = None,
) -> Any:
    if depth > MAX_NESTING_DEPTH:
        raise RedactionVerificationError(kinds=("nesting_depth_exceeded",), path=path)
    base_req = raw_requester if raw_requester is not None else requester
    if ancestors is None:
        ancestors = set()
    if visit_budget is None:
        visit_budget = [0]
    visit_budget[0] += 1
    if visit_budget[0] > _MAX_CONTAINER_VISITS:
        raise RedactionVerificationError(kinds=("container_size_exceeded",), path=path)

    key_low = _norm_key_name(key_name) if isinstance(key_name, str) else None

    # D3: Enforce `_PERSON_FIELD_KEYS` BEFORE scalar / dict branches so bool,
    # int, float, dict, list, tuple, and str are handled uniformly in lockstep
    # with `verify_bundle_clean` (including case-variant and spoofed key names).
    if key_low in _PERSON_FIELD_KEYS:
        if value is None:
            return None
        if _is_non_finite_float(value):
            raise RedactionVerificationError(kinds=("non_finite_float",), path=path)
        if isinstance(value, str):
            if _is_own_person_field_value(key_low, value, requester, own_report_ids):
                return _redact_own_person_field_str(
                    key_low,
                    value,
                    raw_requester=base_req,
                    effective_requester=requester,
                    known_refs=known_refs,
                    counts=counts,
                )
            counts["third_party_fields_redacted"] += 1
            return REDACTION_MARKER
        if isinstance(value, (bool, int, float)):
            counts["third_party_fields_redacted"] += 1
            return REDACTION_MARKER
        if isinstance(value, dict):
            _validate_json_container(value, start_depth=depth, path=path)
            counts["third_party_fields_redacted"] += 1
            return REDACTION_MARKER
        if isinstance(value, (list, tuple)):
            nid = id(value)
            if nid in ancestors:
                raise RedactionVerificationError(kinds=("circular_reference",), path=path)
            visit_budget[0] += len(value)
            if visit_budget[0] > _MAX_CONTAINER_VISITS:
                raise RedactionVerificationError(kinds=("container_size_exceeded",), path=path)
            ancestors.add(nid)
            try:
                out_list: list[Any] = []
                for idx, item in enumerate(value):
                    item_path = f"{path}[{idx}]"
                    if _is_non_finite_float(item):
                        raise RedactionVerificationError(kinds=("non_finite_float",), path=item_path)
                    if item is None:
                        out_list.append(None)
                    elif _is_own_person_field_value(key_low, item, requester, own_report_ids):
                        if isinstance(item, str):
                            out_list.append(
                                _redact_own_person_field_str(
                                    key_low,
                                    item,
                                    raw_requester=base_req,
                                    effective_requester=requester,
                                    known_refs=known_refs,
                                    counts=counts,
                                )
                            )
                        else:
                            out_list.append(item)
                    elif isinstance(item, (str, bool, int, float)):
                        counts["third_party_fields_redacted"] += 1
                        out_list.append(REDACTION_MARKER)
                    elif isinstance(item, (dict, list, tuple)):
                        _validate_json_container(item, start_depth=depth + 1, path=item_path)
                        counts["third_party_fields_redacted"] += 1
                        out_list.append(REDACTION_MARKER)
                    else:
                        raise RedactionVerificationError(
                            kinds=("unsupported_value_type",), path=item_path
                        )
                return out_list
            finally:
                ancestors.discard(nid)
        raise RedactionVerificationError(kinds=("unsupported_value_type",), path=path)

    if _is_non_finite_float(value):
        raise RedactionVerificationError(kinds=("non_finite_float",), path=path)

    if value is None or isinstance(value, (bool, int, float)):
        return value

    if isinstance(value, str):
        is_enum = _is_schema_enum_slot(
            key_name,
            value,
            in_free_payload=in_free_payload,
            depth=depth,
            max_enum_depth=3,
            parent_key=parent_key,
            event_literal=event_literal,
        )
        return _redact_text(
            value,
            requester=requester,
            known_refs=() if is_enum else known_refs,
            counts=counts,
        )

    if isinstance(value, (list, tuple)):
        nid = id(value)
        if nid in ancestors:
            raise RedactionVerificationError(kinds=("circular_reference",), path=path)
        visit_budget[0] += len(value)
        if visit_budget[0] > _MAX_CONTAINER_VISITS:
            raise RedactionVerificationError(kinds=("container_size_exceeded",), path=path)
        ancestors.add(nid)
        try:
            return [
                _redact_value(
                    item,
                    requester=requester,
                    known_refs=known_refs,
                    counts=counts,
                    depth=depth + 1,
                    path=f"{path}[{idx}]",
                    own_report_ids=own_report_ids,
                    in_free_payload=in_free_payload,
                    parent_key=key_name,
                    event_literal=event_literal,
                    raw_requester=base_req,
                    ancestors=ancestors,
                    visit_budget=visit_budget,
                )
                for idx, item in enumerate(value)
            ]
        finally:
            ancestors.discard(nid)

    if isinstance(value, dict):
        nid = id(value)
        if nid in ancestors:
            raise RedactionVerificationError(kinds=("circular_reference",), path=path)
        visit_budget[0] += len(value)
        if visit_budget[0] > _MAX_CONTAINER_VISITS:
            raise RedactionVerificationError(kinds=("container_size_exceeded",), path=path)
        ancestors.add(nid)
        try:
            out_dict: dict[str, Any] = {}
            for idx, (k, v) in enumerate(value.items()):
                if not isinstance(k, str):
                    raise RedactionVerificationError(
                        kinds=("unsupported_key_type",), path=f"{path}.<key[{idx}]>"
                    )
                norm_k = _strip_invisible_spoof(k)
                norm_k_low = norm_k.strip().lower()
                if norm_k_low == "_bitemporal_third_party":
                    continue
                if norm_k_low in _STRIP_LIST_KEYS:
                    if isinstance(v, (list, tuple)):
                        counts["third_party_recipients_stripped"] += sum(
                            1 for item in v if not requester.matches(item)
                        )
                    else:
                        counts["third_party_fields_redacted"] += 1
                    continue
                is_fixed_key = (
                    (
                        not in_free_payload
                        and (
                            k in _FIXED_SCHEMA_KEYS
                            or norm_k in _FIXED_SCHEMA_KEYS
                            or norm_k_low in _FIXED_SCHEMA_KEYS
                        )
                    )
                    or (
                        key_low == "payload"
                        and (
                            k in _KNOWN_EVENT_PAYLOAD_SCHEMA_KEYS
                            or norm_k in _KNOWN_EVENT_PAYLOAD_SCHEMA_KEYS
                            or norm_k_low in _KNOWN_EVENT_PAYLOAD_SCHEMA_KEYS
                        )
                    )
                )
                safe_k = _redact_text(
                    k,
                    requester=requester,
                    known_refs=() if is_fixed_key else known_refs,
                    counts=counts,
                )
                safe_k_low = _norm_key_name(safe_k)
                if safe_k_low == "_bitemporal_third_party":
                    continue
                if safe_k_low in _STRIP_LIST_KEYS:
                    if isinstance(v, (list, tuple)):
                        counts["third_party_recipients_stripped"] += sum(
                            1 for item in v if not requester.matches(item)
                        )
                    else:
                        counts["third_party_fields_redacted"] += 1
                    continue
                seg = _safe_error_segment(safe_k, idx)
                effective_key = (
                    safe_k_low
                    if safe_k_low in _PERSON_FIELD_KEYS
                    else (norm_k_low if norm_k_low in _PERSON_FIELD_KEYS else safe_k)
                )
                out_dict[safe_k] = _redact_value(
                    v,
                    requester=requester,
                    known_refs=known_refs,
                    counts=counts,
                    key_name=effective_key,
                    depth=depth + 1,
                    path=f"{path}{seg}",
                    own_report_ids=own_report_ids,
                    in_free_payload=(
                        in_free_payload
                        or (k in _FREE_PAYLOAD_CONTAINER_KEYS)
                        or (safe_k_low in _FREE_PAYLOAD_CONTAINER_KEYS)
                    ),
                    parent_key=key_name,
                    event_literal=event_literal,
                    raw_requester=base_req,
                    ancestors=ancestors,
                    visit_budget=visit_budget,
                )
            return out_dict
        finally:
            ancestors.discard(nid)

    raise RedactionVerificationError(kinds=("unsupported_value_type",), path=path)


# ── Ownership, Timeline Isolation, W6-3 Withholding & Harvesting ─────────────
def _is_member_authored_event(event: dict) -> bool:
    literals = _norm_values(event, "literal")
    for literal in literals:
        if literal in MEMBER_ACT_LITERALS:
            return True
        split = SPLIT_ACT_LITERALS.get(literal) if isinstance(literal, str) else None
        if split is not None:
            payloads = [p for p in _norm_values(event, "payload") if isinstance(p, dict)]
            if not payloads:
                return True
            # Fail-closed: if ANY payload alias carries `member_key` or lacks `seat_key`,
            # classify as member-authored so third-party member acts can never hide behind
            # ZWSP-suffixed or uppercase `payload` / `ask_id` keys.
            if any(
                not (_norm_has_key(p, split["seat_key"]) and not _norm_has_key(p, split["member_key"]))
                for p in payloads
            ):
                return True
    return False


def _is_verified_own_report(
    report: Any,
    requester: RequesterIdentity,
    *,
    require_explicit_tier: bool = False,
) -> bool:
    if not isinstance(report, dict):
        return False
    if _norm_is_true(report, "_bitemporal_third_party"):
        return False
    rep_refs = _norm_values(report, "reporter_ref")
    if not rep_refs or not all(requester.matches(r) for r in rep_refs):
        return False
    tiers = _norm_values(report, "verification_tier")
    if any(t is not None and t not in VERIFIED_REPORT_TIERS for t in tiers):
        return False
    if require_explicit_tier:
        return any(t in VERIFIED_REPORT_TIERS for t in tiers)
    return True


def _is_verified_own_appeal_opened_event(
    event: Any,
    requester: RequesterIdentity,
    *,
    own_report_ids: set[str] | frozenset[str] = frozenset(),
) -> bool:
    if not isinstance(event, dict):
        return False
    literals = _norm_values(event, "literal")
    if not literals or any(lit != "appeal.opened" for lit in literals):
        return False
    if _norm_is_true(event, "_bitemporal_third_party"):
        return False
    actor_refs = _norm_values(event, "actor_ref")
    if not actor_refs or not all(isinstance(a, str) and requester.matches(a) for a in actor_refs):
        return False
    actor_ref = actor_refs[-1]
    payloads = [p for p in _norm_values(event, "payload") if isinstance(p, dict)]
    all_tiers: list[Any] = []
    all_vias: list[Any] = []
    is_uncovered = False
    for payload in payloads:
        all_tiers.extend(_norm_values(payload, "tier"))
        all_tiers.extend(_norm_values(payload, "verification_tier"))
        all_vias.extend(_norm_values(payload, "via"))
        for concerns in _norm_values(payload, "concerns"):
            if isinstance(concerns, dict) and (
                _norm_has_key(concerns, "uncovered_claim")
                or _norm_get(concerns, "kind") == "uncovered_claim"
            ):
                is_uncovered = True
    if any(v == "self_asserted" for v in all_vias):
        return False
    if any(t is not None and t not in VERIFIED_REPORT_TIERS for t in all_tiers):
        return False
    anchored_own = (
        actor_ref.lower().startswith("reporter-of:")
        and _norm_id(actor_ref[len("reporter-of:"):]) in own_report_ids
        and not is_uncovered
    )
    if anchored_own:
        return True
    return any(t in VERIFIED_REPORT_TIERS for t in all_tiers) and not any(
        v == "self_asserted" for v in all_vias
    )


def _is_verified_own_appeal(
    appeal_row: Any,
    requester: RequesterIdentity,
    *,
    own_report_ids: set[str] | frozenset[str] = frozenset(),
    unverified_appeal_ids: set[str] | frozenset[str] = frozenset(),
    require_explicit_verification: bool = False,
) -> bool:
    if not isinstance(appeal_row, dict):
        return False
    if _norm_is_true(appeal_row, "_bitemporal_third_party"):
        return False
    opened_by_vals = _norm_values(appeal_row, "opened_by")
    if not opened_by_vals or not all(isinstance(o, str) and requester.matches(o) for o in opened_by_vals):
        return False
    opened_by = opened_by_vals[-1]
    for raw_aid in _norm_values(appeal_row, "appeal_id"):
        aid = _norm_id(raw_aid)
        if aid is not None and aid in unverified_appeal_ids:
            return False
    vias = _norm_values(appeal_row, "via")
    if any(v == "self_asserted" for v in vias):
        return False
    tiers = _norm_values(appeal_row, "verification_tier") + _norm_values(appeal_row, "tier")
    if any(t is not None and t not in VERIFIED_REPORT_TIERS for t in tiers):
        return False
    is_uncovered = False
    for concerns in _norm_values(appeal_row, "concerns"):
        if isinstance(concerns, dict) and (
            _norm_has_key(concerns, "uncovered_claim")
            or _norm_get(concerns, "kind") == "uncovered_claim"
        ):
            is_uncovered = True
    has_verified_tier = any(t in VERIFIED_REPORT_TIERS for t in tiers)
    if is_uncovered and not has_verified_tier:
        return False
    if require_explicit_verification:
        anchored_own = (
            opened_by.lower().startswith("reporter-of:")
            and _norm_id(opened_by[len("reporter-of:"):]) in own_report_ids
            and not is_uncovered
        )
        if not anchored_own and not (has_verified_tier and not any(v == "self_asserted" for v in vias)):
            return False
    return True


def _norm_card_id(cid: Any) -> str | None:
    """Canonical UUID/lowercase string key for `card_id` comparisons."""
    return _norm_id(cid)


def _norm_card_ids(row: Any) -> list[str]:
    """Return all canonicalized `card_id` values across case/ZWSP key aliases
    at top-level AND nested dicts/lists (e.g. `payload["card_id"]`), with cycle
    protection so elevated-card withholding can never be bypassed or hung."""
    if not isinstance(row, dict):
        return []
    out: list[str] = []
    seen_cids: set[str] = set()
    ancestors: set[int] = set()
    visits = 0
    stack: list[tuple[Any, int, bool]] = [(row, 0, False)]
    while stack:
        obj, depth, exiting = stack.pop()
        if exiting:
            ancestors.discard(id(obj))
            continue
        visits += 1
        if visits > _MAX_CONTAINER_VISITS:
            raise RedactionVerificationError(kinds=("container_visit_limit_exceeded",), path="$.card_id")
        if depth > MAX_NESTING_DEPTH:
            continue
        if isinstance(obj, (dict, list, tuple)):
            oid = id(obj)
            if oid in ancestors:
                raise RedactionVerificationError(kinds=("circular_reference",), path="$.card_id")
            visits += len(obj)
            if visits > _MAX_CONTAINER_VISITS:
                raise RedactionVerificationError(
                    kinds=("container_size_exceeded",), path="$.card_id"
                )
            ancestors.add(oid)
            stack.append((obj, depth, True))
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if isinstance(k, str) and _norm_key_name(k) == "card_id":
                        cid = _norm_card_id(v)
                        if cid is not None and cid not in seen_cids:
                            seen_cids.add(cid)
                            out.append(cid)
                    if isinstance(v, (dict, list, tuple)):
                        stack.append((v, depth + 1, False))
            else:
                for sub in obj:
                    if isinstance(sub, (dict, list, tuple)):
                        stack.append((sub, depth + 1, False))
    return out


def _row_is_withheld(row: Any, withheld_cards: set[str] | frozenset[str]) -> bool:
    """Fail-closed: True iff ANY `card_id` alias (top-level or nested) on `row`
    belongs to `withheld_cards`."""
    return bool(withheld_cards) and any(cid in withheld_cards for cid in _norm_card_ids(row))


def _withheld_elevated_card_ids(raw_bundle: dict, requester: RequesterIdentity) -> set[str]:
    elevated_cards: set[str] = set()
    implicated_by_card: dict[str, set[str]] = {}

    def _add_implicated(cid: Any, refs: Any) -> None:
        norm_cid = _norm_id(cid)
        if norm_cid is None:
            return
        clean_refs: list[str] = []
        ancestors: set[int] = set()
        visits = 0
        stack: list[tuple[Any, int, bool]] = [(refs, 0, False)]
        while stack:
            item, depth, exiting = stack.pop()
            if exiting:
                ancestors.discard(id(item))
                continue
            visits += 1
            if visits > _MAX_CONTAINER_VISITS:
                raise RedactionVerificationError(
                    kinds=("container_visit_limit_exceeded",), path="$.implicated_refs"
                )
            if depth > MAX_NESTING_DEPTH:
                continue
            if isinstance(item, uuid.UUID):
                clean_refs.append(str(item).lower())
            elif isinstance(item, str):
                if has_visible_character(item):
                    clean_refs.append(item.strip())
            elif isinstance(item, (list, tuple, set, frozenset, dict)):
                iid = id(item)
                if iid in ancestors:
                    raise RedactionVerificationError(
                        kinds=("circular_reference",), path="$.implicated_refs"
                    )
                visits += len(item)
                if visits > _MAX_CONTAINER_VISITS:
                    raise RedactionVerificationError(
                        kinds=("container_size_exceeded",), path="$.implicated_refs"
                    )
                ancestors.add(iid)
                stack.append((item, depth, True))
                if isinstance(item, dict):
                    for dk, sub in item.items():
                        stack.append((dk, depth + 1, False))
                        stack.append((sub, depth + 1, False))
                else:
                    for sub in item:
                        stack.append((sub, depth + 1, False))
        if clean_refs:
            elevated_cards.add(norm_cid)
            implicated_by_card.setdefault(norm_cid, set()).update(clean_refs)

    def _ci_values(mapping: dict, target_keys: tuple[str, ...]) -> list[Any]:
        out_vals: list[Any] = []
        for k, v in mapping.items():
            if isinstance(k, str) and _norm_key_name(k) in target_keys:
                out_vals.append(v)
        return out_vals

    def _inspect_row_for_elevation(row: dict) -> None:
        cids = _norm_card_ids(row)
        payloads = [p for p in _norm_values(row, "payload") if isinstance(p, dict)]
        payload_cids: list[str] = []
        for p in payloads:
            for pcid in _norm_card_ids(p):
                if pcid not in cids and pcid not in payload_cids:
                    payload_cids.append(pcid)
        all_cids = cids + payload_cids
        if not all_cids:
            return
        is_elev = (
            any(
                isinstance(v, str) and _norm_key_name(v) == "elevated"
                for v in _norm_values(row, "shield_level")
            )
            or _norm_is_true(row, "elevated")
            or any(
                any(
                    isinstance(v, str) and _norm_key_name(v) == "elevated"
                    for v in _norm_values(p, "shield_level")
                )
                or _norm_is_true(p, "elevated")
                for p in payloads
            )
        )
        imp_vals = _ci_values(row, ("implicated_refs", "implicated_scope"))
        for p in payloads:
            imp_vals.extend(_ci_values(p, ("implicated_refs", "implicated_scope")))
        for norm_cid in all_cids:
            if is_elev:
                elevated_cards.add(norm_cid)
            for refs in imp_vals:
                if refs:
                    _add_implicated(norm_cid, refs)

    for sec in (
        "cards",
        "reports",
        "notices",
        "deliveries",
        "appeals",
        "restore_reach_tasks",
        "ride_back_asks",
        "pages",
        "timeline",
    ):
        for row in _norm_iter_section(raw_bundle, sec):
            if isinstance(row, dict):
                _inspect_row_for_elevation(row)

    return {
        cid
        for cid, refs in implicated_by_card.items()
        if cid in elevated_cards and any(requester.matches_for_withholding(r) for r in refs)
    }


def _collect_own_report_ids(
    reports: Iterable[Any],
    requester: RequesterIdentity,
    *,
    withheld_cards: set[str] | frozenset[str] = frozenset(),
    require_explicit_tier: bool = False,
) -> set[str]:
    out: set[str] = set()
    for report in reports:
        if not _is_verified_own_report(
            report, requester, require_explicit_tier=require_explicit_tier
        ):
            continue
        if _row_is_withheld(report, withheld_cards):
            continue
        for raw_rid in _norm_values(report, "report_id"):
            rid = _norm_id(raw_rid)
            if rid is not None:
                out.add(rid)
    return out


def _bind_own_reporter_handles(
    reports: Iterable[Any],
    requester: RequesterIdentity,
    *,
    withheld_cards: set[str] | frozenset[str] = frozenset(),
    require_explicit_tier: bool = False,
) -> RequesterIdentity:
    extra_handles: set[str] = set()
    for report in reports:
        if not _is_verified_own_report(
            report, requester, require_explicit_tier=require_explicit_tier
        ):
            continue
        if _row_is_withheld(report, withheld_cards):
            continue
        for raw_rid in _norm_values(report, "report_id"):
            norm_rid = _norm_id(raw_rid)
            if norm_rid is not None:
                extra_handles.add(f"reporter-of:{norm_rid}")
            if isinstance(raw_rid, str) and not _has_forbidden_identity_char(raw_rid):
                cleaned_rid = raw_rid.strip()
                if cleaned_rid and cleaned_rid != norm_rid:
                    extra_handles.add(f"reporter-of:{cleaned_rid}")
    return requester.with_extra_handles(sorted(extra_handles))


def _harvest_third_party_refs(
    raw_bundle: dict,
    requester: RequesterIdentity,
    *,
    withheld_cards: set[str] | frozenset[str] = frozenset(),
    own_report_ids: set[str] | frozenset[str] = frozenset(),
    own_appeal_ids: set[str] | frozenset[str] = frozenset(),
    own_delivery_ids: set[str] | frozenset[str] = frozenset(),
    own_task_ids: set[str] | frozenset[str] = frozenset(),
    own_ask_ids: set[str] | frozenset[str] = frozenset(),
    third_party_page_ids: set[str] | frozenset[str] = frozenset(),
) -> set[str]:
    """Iteratively collect third-party identifiers present in `raw_bundle`,
    strictly skipping all rows belonging to W6-3 `withheld_cards` so elevated
    cards can never create an existence or accuser-identity oracle."""
    discovered: set[str] = set()

    def _is_withheld_row(row: dict) -> bool:
        return _row_is_withheld(row, withheld_cards)

    def _maybe_add(val: Any) -> None:
        if isinstance(val, uuid.UUID):
            val = str(val)
        if isinstance(val, str) and has_visible_character(val) and not requester.matches(val):
            trimmed = val.strip()
            norm_t = _norm_id(trimmed)
            if trimmed.casefold() != "anonymous" and (norm_t is None or norm_t not in own_report_ids):
                discovered.add(trimmed)
                if norm_t is not None and norm_t != trimmed:
                    discovered.add(norm_t)

    def _harvest_mapping(root: Any) -> None:
        ancestors: set[int] = set()
        visits = 0
        stack: list[tuple[Any, int, bool]] = [(root, 0, False)]
        while stack:
            obj, depth, exiting = stack.pop()
            if exiting:
                ancestors.discard(id(obj))
                continue
            visits += 1
            if visits > _MAX_CONTAINER_VISITS:
                raise RedactionVerificationError(
                    kinds=("container_visit_limit_exceeded",), path="$.harvest"
                )
            if depth > MAX_NESTING_DEPTH:
                continue
            if isinstance(obj, (dict, list, tuple)):
                oid = id(obj)
                if oid in ancestors:
                    raise RedactionVerificationError(kinds=("circular_reference",), path="$.harvest")
                visits += len(obj)
                if visits > _MAX_CONTAINER_VISITS:
                    raise RedactionVerificationError(
                        kinds=("container_size_exceeded",), path="$.harvest"
                    )
                ancestors.add(oid)
                stack.append((obj, depth, True))
                if isinstance(obj, dict):
                    for k, v in obj.items():
                        norm_k_low = _norm_key_name(k) if isinstance(k, str) else ""
                        if norm_k_low in _STRIP_LIST_KEYS or norm_k_low in _PERSON_FIELD_KEYS:
                            if isinstance(v, (list, tuple)):
                                for item in v:
                                    _maybe_add(item)
                            else:
                                _maybe_add(v)
                        elif isinstance(v, (dict, list, tuple)):
                            stack.append((v, depth + 1, False))
                else:
                    for item in obj:
                        if isinstance(item, (dict, list, tuple)):
                            stack.append((item, depth + 1, False))

    for report in _norm_iter_section(raw_bundle, "reports"):
        if isinstance(report, dict) and not _is_withheld_row(report):
            if not _is_verified_own_report(report, requester):
                for rr in _norm_values(report, "reporter_ref"):
                    _maybe_add(rr)
                for rid in _norm_values(report, "report_id"):
                    norm_rid = _norm_id(rid)
                    if norm_rid is not None and norm_rid not in own_report_ids:
                        _maybe_add(rid)
                        _maybe_add(f"reporter-of:{norm_rid}")
    for section in ("notices", "deliveries"):
        for item in _norm_iter_section(raw_bundle, section):
            if isinstance(item, dict) and not _is_withheld_row(item):
                rec_refs = _norm_values(item, "recipient_ref")
                for rr in rec_refs:
                    _maybe_add(rr)
                for ep in _norm_values(item, "endpoint"):
                    _maybe_add(ep)
                if (
                    _norm_is_true(item, "_bitemporal_third_party")
                    or not rec_refs
                    or not all(requester.matches(r) for r in rec_refs)
                ):
                    for did in _norm_values(item, "delivery_id"):
                        norm_did = _norm_id(did)
                        if norm_did is not None and norm_did not in own_delivery_ids:
                            _maybe_add(did)
                _harvest_mapping(item)
    for app_row in _norm_iter_section(raw_bundle, "appeals"):
        if isinstance(app_row, dict) and not _is_withheld_row(app_row):
            for ob in _norm_values(app_row, "opened_by"):
                _maybe_add(ob)
            for aid in _norm_values(app_row, "appeal_id"):
                norm_aid = _norm_id(aid)
                if norm_aid is not None and norm_aid not in own_appeal_ids:
                    _maybe_add(aid)
    for rr_task in _norm_iter_section(raw_bundle, "restore_reach_tasks"):
        if isinstance(rr_task, dict) and not _is_withheld_row(rr_task):
            mrefs = _norm_values(rr_task, "member_ref")
            for mref in mrefs:
                _maybe_add(mref)
            if not mrefs or not all(requester.matches(m) for m in mrefs):
                for tid in _norm_values(rr_task, "task_id"):
                    norm_tid = _norm_id(tid)
                    if norm_tid is not None and norm_tid not in own_task_ids:
                        _maybe_add(tid)
    for ask_row in _norm_iter_section(raw_bundle, "ride_back_asks"):
        if isinstance(ask_row, dict) and not _is_withheld_row(ask_row):
            rids = _norm_values(ask_row, "report_id")
            if not rids or any(_norm_id(r) not in own_report_ids for r in rids):
                for ask_id in _norm_values(ask_row, "ask_id"):
                    norm_ask = _norm_id(ask_id)
                    if norm_ask is not None and norm_ask not in own_ask_ids:
                        _maybe_add(ask_id)
    for pid in third_party_page_ids:
        _maybe_add(pid)
    for event in _norm_iter_section(raw_bundle, "timeline"):
        if not isinstance(event, dict) or _is_withheld_row(event):
            continue
        literals = _norm_values(event, "literal")
        payloads = [p for p in _norm_values(event, "payload") if isinstance(p, dict)]
        if _is_member_authored_event(event):
            for ar in _norm_values(event, "actor_ref"):
                _maybe_add(ar)
            if "appeal.opened" in literals:
                for payload in payloads:
                    for aid in _norm_values(payload, "appeal_id"):
                        norm_aid = _norm_id(aid)
                        if norm_aid is not None and norm_aid not in own_appeal_ids:
                            _maybe_add(aid)
        if any(isinstance(lit, str) and lit.startswith("restore_reach.") for lit in literals):
            for payload in payloads:
                mrefs = _norm_values(payload, "member_ref")
                for mref in mrefs:
                    _maybe_add(mref)
                if not mrefs or not all(requester.matches(m) for m in mrefs):
                    for tid in _norm_values(payload, "task_id"):
                        norm_tid = _norm_id(tid)
                        if norm_tid is not None and norm_tid not in own_task_ids:
                            _maybe_add(tid)
        if any(lit in _VERIFICATION_ASK_LITERALS for lit in literals):
            for payload in payloads:
                for ask_id in _norm_values(payload, "ask_id"):
                    norm_ask = _norm_id(ask_id)
                    if norm_ask is not None and norm_ask not in own_ask_ids:
                        _maybe_add(ask_id)
        if "redirect.deflection_sealed" in literals:
            for payload in payloads:
                for rref in _norm_values(payload, "report_ref"):
                    norm_rref = _norm_id(rref)
                    if norm_rref is not None and norm_rref not in own_report_ids:
                        _maybe_add(rref)
        if any(isinstance(lit, str) and lit.startswith("page.") for lit in literals):
            for payload in payloads:
                sks = _norm_values(payload, "subject_kind")
                sids = _norm_values(payload, "subject_id")
                pids = _norm_values(payload, "page_id")
                if "restore_reach_high_need" in sks:
                    for sid in sids:
                        if _norm_id(sid) not in own_task_ids:
                            _maybe_add(sid)
                            for pid in pids:
                                _maybe_add(pid)
                if "appeal_unanswered" in sks:
                    for sid in sids:
                        if _norm_id(sid) not in own_appeal_ids:
                            _maybe_add(sid)
                            for pid in pids:
                                _maybe_add(pid)
        for payload in payloads:
            _harvest_mapping(payload)
    return discovered


# ── Post-Redaction Verifier ──────────────────────────────────────────────────
def _mask_requester_contact_spans(
    text: str,
    requester: RequesterIdentity,
) -> str:
    """Replace ONLY exact whole-token canonical occurrences of the requester's own
    structured contacts with neutral placeholders."""
    masked, _ = _mask_requester_contact_spans_with_phone_state(text, requester)
    return masked


def _mask_requester_contact_spans_with_phone_state(
    text: str,
    requester: RequesterIdentity,
) -> tuple[str, bool | None]:
    """Same as `_mask_requester_contact_spans`, also returning whether an
    unmasked third-party phone was already observed when no subsequent pass
    altered `out` (`None` if callers must re-scan `residual`).

    Splits on `REDACTION_MARKER` symmetrically with `_redact_text` so a
    requester's own contact immediately adjacent to `[REDACTED_THIRD_PARTY]`
    (e.g. `alice@example.edu[REDACTED_THIRD_PARTY]` or
    `alice@campus!,[REDACTED_THIRD_PARTY]`) is masked cleanly while
    marker-bridged third-party PII is still enforced separately by
    `_find_marker_bridged_hits`.
    """
    cleaned = _strip_invisible_spoof(text)

    def _mask_pattern(
        src: str,
        pattern: Any,
        *,
        match_kind: str | None,
        placeholder: str,
        canonicalizer=None,
    ) -> str:
        spans: list[tuple[int, int]] = []
        last_end = 0
        for m in pattern.finditer(src):
            if m.end() <= last_end:
                continue
            s, e = _whole_token_span(src, m.start(), m.end(), requester=requester)
            last_end = max(last_end, e)
            if s >= e:
                continue
            if spans and s < spans[-1][1]:
                spans[-1] = (spans[-1][0], max(spans[-1][1], e))
            else:
                spans.append((s, e))
        if not spans:
            return src
        chunks: list[str] = []
        cursor = 0
        for s, e in spans:
            chunks.append(src[cursor:s])
            raw_token = src[s:e]
            if canonicalizer is not None:
                c = canonicalizer(raw_token)
                is_own = (c is not None and c in requester.canonical_refs) or requester.matches(
                    raw_token, kind="handle"
                )
            else:
                is_own = requester.matches(raw_token, kind=match_kind)
            if is_own:
                chunks.append(placeholder)
            else:
                chunks.append(raw_token)
            cursor = e
        chunks.append(src[cursor:])
        return "".join(chunks)

    def _mask_segment(seg: str) -> tuple[str, bool | None]:
        if not seg:
            return seg, False
        out = seg
        # Mask requester's own `reporter-of:<own_uuid>` spans FIRST symmetrically
        # with `_redact_text` so glued third-party PII (`reporter-of:<OWN_HEX>555-0199`,
        # `bob at example. churchreporter-of:<OWN_HEX>`, `reporter-of:<OWN_HEX>tel:`)
        # is exposed cleanly to verifier detectors while own refs remain neutral.
        if ":" in out and len(out) >= 40:
            folded_out_rep = _fold_for_reporter_of_scan(out)
            rep_spans = [
                (m.start(), m.end())
                for m in _REPORTER_OF_UUID_RE.finditer(folded_out_rep)
                if (norm_u := _norm_id(m.group(1))) is not None
                and requester.matches(f"reporter-of:{norm_u}")
                and not _is_embedded_in_at_token(out, m.start(), m.end())
            ]
            if rep_spans:
                chunks = []
                cursor = 0
                for s, e in rep_spans:
                    chunks.append(out[cursor:s])
                    chunks.append(" \ue005 ")
                    cursor = e
                chunks.append(out[cursor:])
                out = "".join(chunks)
        if _may_contain_obfuscated_email(out):
            out = _mask_pattern(
                out,
                _OBFUSCATED_EMAIL_RE,
                match_kind="email",
                placeholder=" \ue002 ",
                canonicalizer=_canonicalize_obfuscated_email,
            )
        if _may_contain_dialling_uri(out):
            out = _mask_pattern(out, _DIALLING_URI_RE, match_kind=None, placeholder=" \ue001 ")
        if "%40" in out or "%2540" in out or "&#" in out:
            out = _mask_pattern(
                out,
                _PCT_EMAIL_RE,
                match_kind="email",
                placeholder=" \ue002 ",
                canonicalizer=_canonicalize_pct_email,
            )
        if "@" in out:
            out = _mask_pattern(out, _EMAIL_RE, match_kind="email", placeholder=" \ue002 ")
        folded_phone = _fold_unicode_digits(out)
        safe_phone_spans = _safe_token_spans(folded_phone)
        phone_spans = _scan_phone_spans(folded_phone, safe_phone_spans, raw_text=out)
        has_third_party_phone = False
        phone_masked = False
        if phone_spans:
            chunks = []
            cursor = 0
            for s, e in phone_spans:
                chunks.append(out[cursor:s])
                raw_tok = out[s:e]
                if _phone_token_matches_requester(raw_tok, requester):
                    chunks.append(" \ue003 ")
                    phone_masked = True
                else:
                    has_third_party_phone = True
                    chunks.append(raw_tok)
                cursor = e
            chunks.append(out[cursor:])
            out = "".join(chunks)
        out_after_phone = out
        if "@" in out:
            out = _mask_pattern(out, _HANDLE_RE, match_kind="handle", placeholder=" \ue004 ")
            out = _mask_pattern(out, _STRAY_AT_TOKEN_RE, match_kind="handle", placeholder=" \ue004 ")
        seg_state: bool | None = (
            has_third_party_phone if (not phone_masked and out == out_after_phone) else None
        )
        return out, seg_state

    if REDACTION_MARKER not in cleaned:
        return _mask_segment(cleaned)

    parts = cleaned.split(REDACTION_MARKER)
    masked_parts: list[str] = []
    agg_state: bool | None = False
    for part in parts:
        m_part, p_state = _mask_segment(part)
        masked_parts.append(m_part)
        if p_state is True:
            agg_state = True
        elif p_state is None and agg_state is not True:
            agg_state = None
    return REDACTION_MARKER.join(masked_parts), agg_state


def _detect_surviving_on_single_view(
    view: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
) -> set[str]:
    kinds: set[str] = set()
    if _UUID_RE.fullmatch(view):
        if not requester.matches(view):
            for ref in known_refs:
                if ref.casefold() == view.casefold():
                    return {"known_third_party_ref"}
        return kinds
    residual, prechecked_tp_phone = _mask_requester_contact_spans_with_phone_state(view, requester)
    folded_residual = _fold_unicode_digits(residual)

    safe_neutral_residual = _SAFE_TOKEN_RE.sub(" SAFE_TOKEN ", residual)
    safe_neutral_folded = _SAFE_TOKEN_RE.sub(" SAFE_TOKEN ", folded_residual)
    if pii.addresses_a_person(safe_neutral_residual) or pii.addresses_a_person(safe_neutral_folded):
        kinds.add("person_addressing_pii")

    if _may_contain_dialling_uri(residual):
        last_end = 0
        for m in _DIALLING_URI_RE.finditer(residual):
            if m.end() <= last_end:
                continue
            s, e = _whole_token_span(residual, m.start(), m.end(), requester=requester)
            last_end = max(last_end, e)
            if s < e and not requester.matches(residual[s:e]):
                kinds.add("dialling_uri")
                break
    if "%40" in residual or "%2540" in residual or "&#" in residual:
        last_end = 0
        for m in _PCT_EMAIL_RE.finditer(residual):
            if m.end() <= last_end:
                continue
            s, e = _whole_token_span(residual, m.start(), m.end(), requester=requester)
            last_end = max(last_end, e)
            if s >= e:
                continue
            tok = residual[s:e]
            c = _canonicalize_pct_email(tok)
            if (c is None or c not in requester.canonical_refs) and not requester.matches(tok, kind="handle"):
                kinds.add("percent_encoded_email")
                break
    if _may_contain_obfuscated_email(residual):
        last_end = 0
        for m_s, m_e in _scan_obfuscated_email_spans(residual):
            if m_e <= last_end:
                continue
            s, e = _whole_token_span(residual, m_s, m_e, requester=requester)
            last_end = max(last_end, e)
            if s >= e:
                continue
            tok = residual[s:e]
            c = _canonicalize_obfuscated_email(tok)
            if (c is None or c not in requester.canonical_refs) and not requester.matches(tok, kind="handle"):
                kinds.add("obfuscated_email")
                break
    if prechecked_tp_phone is True:
        kinds.add("phone")
    elif prechecked_tp_phone is None:
        safe_spans = _safe_token_spans(folded_residual)
        for s, e in _scan_phone_spans(folded_residual, safe_spans, raw_text=residual):
            if s < e and not _phone_token_matches_requester(residual[s:e], requester):
                kinds.add("phone")
                break
    if "@" in residual:
        if _HANDLE_RE.search(residual):
            kinds.add("handle")
        last_end = 0
        for m in _STRAY_AT_TOKEN_RE.finditer(residual):
            if m.end() <= last_end:
                continue
            s, e = _whole_token_span(residual, m.start(), m.end(), requester=requester)
            last_end = max(last_end, e)
            if s < e and not requester.matches(residual[s:e]):
                kinds.add("stray_at")
                break

    residual_no_markers_raw = residual.replace(REDACTION_MARKER, " \ue000 ")
    residual_no_markers = _fold_unicode_dashes(residual_no_markers_raw)
    reporter_scan = _fold_for_reporter_of_scan(residual_no_markers_raw)
    for m in _REPORTER_OF_UUID_RE.finditer(reporter_scan):
        norm_u = _norm_id(m.group(1))
        if norm_u is None or not requester.matches(f"reporter-of:{norm_u}"):
            kinds.add("third_party_reporter_ref")
            break

    if known_refs:
        own_spans = _own_requester_spans(residual_no_markers, requester)
        iso_spans = _iso_timestamp_spans(residual_no_markers)
        for ref in known_refs:
            pat = _known_ref_regex(ref)
            for m in pat.finditer(residual_no_markers):
                ms, me = m.start(), m.end()
                if _is_contained_in_spans(own_spans, ms, me) or _is_contained_in_spans(iso_spans, ms, me):
                    continue
                if not requester.matches(residual_no_markers[ms:me]):
                    kinds.add("known_third_party_ref")
                    break
            if "known_third_party_ref" in kinds:
                break

    return kinds


def _detect_surviving_third_party_kinds(
    text: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
) -> list[str]:
    cleaned = _strip_invisible_spoof(text)
    kinds = _detect_surviving_on_single_view(
        cleaned, requester=requester, known_refs=known_refs
    )
    cleaned_for_decode = _mask_own_encoded_handles_in_raw(cleaned, requester)
    decoded_view, _ = _decode_with_span_map(cleaned_for_decode)
    if decoded_view != cleaned_for_decode:
        kinds |= _detect_surviving_on_single_view(
            decoded_view, requester=requester, known_refs=known_refs
        )
    if REDACTION_MARKER in cleaned or REDACTION_MARKER in decoded_view:
        if (
            _find_marker_bridged_hits(cleaned, requester=requester, known_refs=known_refs)
            or (
                decoded_view != cleaned_for_decode
                and cleaned_for_decode != cleaned
                and REDACTION_MARKER in decoded_view
                and _find_marker_bridged_hits(decoded_view, requester=requester, known_refs=known_refs)
            )
        ):
            kinds.add("marker_bridged_pii")
    return sorted(kinds)


def _is_admitted_page_subject(
    payload: dict,
    *,
    own_report_ids: set[str] | frozenset[str] = frozenset(),
    own_appeal_ids: set[str] | frozenset[str] = frozenset(),
    own_task_ids: set[str] | frozenset[str] = frozenset(),
    third_party_entity_ids: set[str] | frozenset[str] = frozenset(),
) -> bool:
    sks = _norm_values(payload, "subject_kind")
    sids_raw = _norm_values(payload, "subject_id")
    sids = [_norm_id(s) for s in sids_raw]
    classes = _norm_values(payload, "class")
    is_high_need_class = any(c == "high_need_unreached" for c in classes)
    if not sks and not is_high_need_class:
        return False
    if is_high_need_class:
        if not sids or any(sid is None or sid not in own_task_ids for sid in sids):
            return False
    for sk in sks:
        if sk == "restore_reach_high_need":
            if not sids or any(sid is None or sid not in own_task_ids for sid in sids):
                return False
        elif sk == "appeal_unanswered":
            if not sids or any(sid is None or sid not in own_appeal_ids for sid in sids):
                return False
        elif sk in _CARD_LEVEL_PAGE_SUBJECT_KINDS:
            if any(sid is not None and sid in third_party_entity_ids for sid in sids):
                return False
            if _norm_has_key(payload, "report_ref") and any(
                _norm_id(rr) not in own_report_ids for rr in _norm_values(payload, "report_ref")
            ):
                return False
        else:
            return False
    return True


def _is_third_party_timeline_event(
    event: dict,
    requester: RequesterIdentity,
    *,
    own_report_ids: set[str] | frozenset[str] = frozenset(),
    own_appeal_ids: set[str] | frozenset[str] = frozenset(),
    own_delivery_ids: set[str] | frozenset[str] = frozenset(),
    third_party_delivery_ids: set[str] | frozenset[str] = frozenset(),
    own_task_ids: set[str] | frozenset[str] = frozenset(),
    own_ask_ids: set[str] | frozenset[str] = frozenset(),
    own_page_ids: set[str] | frozenset[str] = frozenset(),
    third_party_page_ids: set[str] | frozenset[str] = frozenset(),
    third_party_entity_ids: set[str] | frozenset[str] = frozenset(),
) -> bool:
    if _norm_is_true(event, "_bitemporal_third_party"):
        return True
    literals = _norm_values(event, "literal")
    if not literals or any(not isinstance(lit, str) for lit in literals):
        return True
    # Fail-closed on conflicting duplicate `literal` aliases (e.g. `literal` vs `LITERAL`).
    if len(set(literals)) > 1:
        return True
    literal = literals[0]
    raw_payloads = _norm_values(event, "payload")
    all_payloads = [p for p in raw_payloads if isinstance(p, dict)]
    has_non_dict_payload = any(not isinstance(p, dict) for p in raw_payloads)

    if _is_member_authored_event(event):
        if literal == "appeal.opened":
            return not _is_verified_own_appeal_opened_event(
                event, requester, own_report_ids=own_report_ids
            )
        actor_refs = _norm_values(event, "actor_ref")
        if not actor_refs or not all(requester.matches(a) for a in actor_refs):
            return True
        if literal == "report.received":
            for p in all_payloads:
                for tier in _norm_values(p, "tier") + _norm_values(p, "verification_tier"):
                    if tier is not None and tier not in VERIFIED_REPORT_TIERS:
                        return True
        return False

    if literal in _APPEAL_LIFECYCLE_LITERALS:
        if not all_payloads or has_non_dict_payload:
            return True
        for p in all_payloads:
            aids = _norm_values(p, "appeal_id")
            if not aids or any((aid := _norm_id(a)) is None or aid not in own_appeal_ids for a in aids):
                return True
        return False

    if literal.startswith("restore_reach."):
        if not all_payloads or has_non_dict_payload:
            return True
        for p in all_payloads:
            mrefs = _norm_values(p, "member_ref")
            if not mrefs or not all(requester.matches(m) for m in mrefs):
                return True
            tids = _norm_values(p, "task_id")
            if any((tid := _norm_id(t)) is not None and tid in third_party_entity_ids for t in tids):
                return True
        return False

    if literal.startswith("delivery."):
        if not all_payloads or has_non_dict_payload:
            return True
        for p in all_payloads:
            dids = [_norm_id(d) for d in _norm_values(p, "delivery_id")]
            non_null_dids = [d for d in dids if d is not None]
            has_own_did = False
            if non_null_dids:
                if any(d in third_party_delivery_ids for d in non_null_dids):
                    return True
                if all(d in own_delivery_ids for d in non_null_dids):
                    has_own_did = True
                elif own_delivery_ids or third_party_delivery_ids:
                    return True
            person_vals: list[Any] = []
            for key in ("recipient_ref", "member_ref", "person_ref"):
                for val in _norm_values(p, key):
                    if isinstance(val, str) and val:
                        person_vals.append(val)
            if person_vals and not all(requester.matches(val) for val in person_vals):
                return True
            ep_vals = [ep for ep in _norm_values(p, "endpoint") if isinstance(ep, str) and ep]
            if ep_vals and not all(requester.matches(ep) for ep in ep_vals):
                return True
            if not (has_own_did or person_vals or ep_vals):
                return True
        return False

    if literal in _REPORT_SCOPED_LITERALS:
        if not all_payloads or has_non_dict_payload:
            return True
        for p in all_payloads:
            rrefs = _norm_values(p, "report_ref")
            rids = _norm_values(p, "report_id")
            all_refs = rrefs + rids
            if not all_refs or any((rid := _norm_id(r)) is None or rid not in own_report_ids for r in all_refs):
                return True
        return False

    if literal == "report.stale_escalated":
        if not all_payloads or has_non_dict_payload:
            return True
        for p in all_payloads:
            kinds = _norm_values(p, "kind")
            if (
                any(isinstance(k, str) and _norm_key_name(k) == "appeal_unanswered" for k in kinds)
                or _norm_has_key(p, "appeal_id")
                or _norm_has_key(p, "appeal_unanswered")
            ):
                aids = _norm_values(p, "appeal_id")
                if not aids or any((aid := _norm_id(a)) is None or aid not in own_appeal_ids for a in aids):
                    return True
            if _norm_has_key(p, "report_id") or _norm_has_key(p, "report_ref"):
                all_refs = _norm_values(p, "report_id") + _norm_values(p, "report_ref")
                if not all_refs or any((rid := _norm_id(r)) is None or rid not in own_report_ids for r in all_refs):
                    return True
        return False

    if literal.startswith("page."):
        if not all_payloads or has_non_dict_payload:
            return True
        for p in all_payloads:
            pids = [_norm_id(v) for v in _norm_values(p, "page_id")]
            non_null_pids = [pid for pid in pids if pid is not None]
            if any(pid in third_party_page_ids for pid in non_null_pids):
                return True
            sks = _norm_values(p, "subject_kind")
            classes = _norm_values(p, "class")
            if any(sk is not None for sk in sks) or any(c == "high_need_unreached" for c in classes):
                if not _is_admitted_page_subject(
                    p,
                    own_report_ids=own_report_ids,
                    own_appeal_ids=own_appeal_ids,
                    own_task_ids=own_task_ids,
                    third_party_entity_ids=third_party_entity_ids,
                ):
                    return True
            elif not (
                non_null_pids
                and all(pid in own_page_ids and pid not in third_party_page_ids for pid in non_null_pids)
            ):
                return True
        return False

    if literal in _VERIFICATION_ASK_LITERALS:
        if not all_payloads or has_non_dict_payload:
            return True
        for p in all_payloads:
            asks = _norm_values(p, "ask_id")
            rids = _norm_values(p, "report_id")
            rrefs = _norm_values(p, "report_ref")
            if not (asks or rids or rrefs):
                return True
            if any((aid := _norm_id(a)) is None or aid not in own_ask_ids for a in asks):
                return True
            if any((rid := _norm_id(r)) is None or rid not in own_report_ids for r in rids + rrefs):
                return True
        return False

    if literal in _SAFE_CARD_LEVEL_LITERALS or literal in SPLIT_ACT_LITERALS:
        return False

    return True


_REDACTED_TIMELINE_STUB_KEYS = frozenset({
    "seq",
    "event_id",
    "card_id",
    "literal",
    "actor_ref",
    "row_hash",
    "prev_hash",
    "payload",
    "third_party_event_redacted",
})


def verify_bundle_clean(
    bundle: dict,
    *,
    requester: RequesterIdentity,
    known_third_party_refs: Iterable[str] = (),
    own_task_ids: Iterable[str] = (),
    own_ask_ids: Iterable[str] = (),
    own_page_ids: Iterable[str] = (),
    third_party_page_ids: Iterable[str] = (),
    third_party_delivery_ids: Iterable[str] = (),
) -> None:
    """Fail-closed post-redaction verifier over the entire handover bundle."""
    if not isinstance(bundle, dict):
        raise RedactionVerificationError(kinds=("invalid_bundle_type",), path="$")

    for sec in _ALL_BUNDLE_SECTIONS:
        sec_vals = _norm_values(bundle, sec)
        if len(sec_vals) > 1 or any(not isinstance(sv, list) for sv in sec_vals):
            raise RedactionVerificationError(
                kinds=("invalid_section_type",), path=f"$.{sec}"
            )

    all_reports = _norm_iter_section(bundle, "reports")
    for idx, report in enumerate(all_reports):
        rep_refs = _norm_values(report, "reporter_ref") if isinstance(report, dict) else []
        if (
            not isinstance(report, dict)
            or _norm_is_true(report, "_bitemporal_third_party")
            or not rep_refs
            or not all(requester.matches(r) for r in rep_refs)
        ):
            raise RedactionVerificationError(
                kinds=("third_party_report",), path=f"$.reports[{idx}]"
            )
        for tier in _norm_values(report, "verification_tier"):
            if tier is not None and tier not in VERIFIED_REPORT_TIERS:
                raise RedactionVerificationError(
                    kinds=("unverified_report",), path=f"$.reports[{idx}]"
                )

    own_report_ids = _collect_own_report_ids(all_reports, requester)
    effective_requester = _bind_own_reporter_handles(all_reports, requester)
    known_refs = _extract_known_ref_patterns(known_third_party_refs, effective_requester)

    own_delivery_ids: set[str] = set()
    for section in ("notices", "deliveries"):
        for idx, item in enumerate(_norm_iter_section(bundle, section)):
            rec_refs = _norm_values(item, "recipient_ref") if isinstance(item, dict) else []
            if (
                not isinstance(item, dict)
                or _norm_is_true(item, "_bitemporal_third_party")
                or not rec_refs
                or not all(effective_requester.matches(r) for r in rec_refs)
            ):
                raise RedactionVerificationError(
                    kinds=("third_party_recipient",), path=f"$.{section}[{idx}]"
                )
            for raw_did in _norm_values(item, "delivery_id"):
                did = _norm_id(raw_did)
                if did is not None:
                    own_delivery_ids.add(did)

    all_timeline = _norm_iter_section(bundle, "timeline")
    unverified_appeal_ids: set[str] = set()
    for event in all_timeline:
        if (
            isinstance(event, dict)
            and _norm_get(event, "literal") == "appeal.opened"
            and not _norm_is_true(event, "third_party_event_redacted")
            and not _is_verified_own_appeal_opened_event(
                event, effective_requester, own_report_ids=own_report_ids
            )
        ):
            for payload in _norm_values(event, "payload"):
                if isinstance(payload, dict):
                    for raw_aid in _norm_values(payload, "appeal_id"):
                        aid_u = _norm_id(raw_aid)
                        if aid_u is not None:
                            unverified_appeal_ids.add(aid_u)

    own_appeal_ids: set[str] = set()
    for idx, appeal_row in enumerate(_norm_iter_section(bundle, "appeals")):
        opened_by_vals = _norm_values(appeal_row, "opened_by") if isinstance(appeal_row, dict) else []
        if (
            not isinstance(appeal_row, dict)
            or not opened_by_vals
            or not all(effective_requester.matches(o) for o in opened_by_vals)
        ):
            raise RedactionVerificationError(
                kinds=("third_party_appeal",), path=f"$.appeals[{idx}]"
            )
        if not _is_verified_own_appeal(
            appeal_row,
            effective_requester,
            own_report_ids=own_report_ids,
            unverified_appeal_ids=unverified_appeal_ids,
        ):
            raise RedactionVerificationError(
                kinds=("unverified_appeal",), path=f"$.appeals[{idx}]"
            )
        for raw_aid in _norm_values(appeal_row, "appeal_id"):
            aid = _norm_id(raw_aid)
            if aid is not None:
                own_appeal_ids.add(aid)

    effective_own_task_ids: set[str] = {nid for t in own_task_ids if (nid := _norm_id(t)) is not None}
    effective_own_ask_ids: set[str] = {nid for a in own_ask_ids if (nid := _norm_id(a)) is not None}
    effective_own_page_ids: set[str] = {nid for p in own_page_ids if (nid := _norm_id(p)) is not None}
    effective_tp_page_ids: set[str] = {nid for p in third_party_page_ids if (nid := _norm_id(p)) is not None}
    effective_tp_delivery_ids: set[str] = {nid for d in third_party_delivery_ids if (nid := _norm_id(d)) is not None}
    for event in all_timeline:
        if not isinstance(event, dict) or _norm_is_true(event, "third_party_event_redacted"):
            continue
        lits = _norm_values(event, "literal")
        if len(set(lits)) != 1 or not isinstance(lits[0], str):
            continue
        lit = lits[0]
        payloads = [p for p in _norm_values(event, "payload") if isinstance(p, dict)]
        if lit == "appeal.opened" and _is_verified_own_appeal_opened_event(
            event, effective_requester, own_report_ids=own_report_ids
        ):
            for payload in payloads:
                for raw_aid in _norm_values(payload, "appeal_id"):
                    aid_ev = _norm_id(raw_aid)
                    if aid_ev is not None:
                        own_appeal_ids.add(aid_ev)
        elif lit.startswith("restore_reach."):
            for payload in payloads:
                mrefs = _norm_values(payload, "member_ref")
                if mrefs and all(effective_requester.matches(m) for m in mrefs):
                    for raw_tid in _norm_values(payload, "task_id"):
                        tid_ev = _norm_id(raw_tid)
                        if tid_ev is not None:
                            effective_own_task_ids.add(tid_ev)
        elif lit in ("verification.confirmed", "verification.negative") and _is_member_authored_event(event):
            actor_refs = _norm_values(event, "actor_ref")
            if actor_refs and all(effective_requester.matches(a) for a in actor_refs):
                for payload in payloads:
                    for raw_ask in _norm_values(payload, "ask_id"):
                        ask_ev = _norm_id(raw_ask)
                        if ask_ev is not None:
                            effective_own_ask_ids.add(ask_ev)

    for event in all_timeline:
        if not isinstance(event, dict) or _norm_is_true(event, "third_party_event_redacted"):
            continue
        lits = _norm_values(event, "literal")
        if any(isinstance(lit, str) and lit.startswith("page.") for lit in lits):
            for payload in _norm_values(event, "payload"):
                if not isinstance(payload, dict):
                    continue
                pids = [_norm_id(v) for v in _norm_values(payload, "page_id")]
                non_null_pids = [pid for pid in pids if pid is not None]
                sks = _norm_values(payload, "subject_kind")
                classes = _norm_values(payload, "class")
                if non_null_pids and (
                    any(sk is not None for sk in sks) or any(c == "high_need_unreached" for c in classes)
                ):
                    if _is_admitted_page_subject(
                        payload,
                        own_report_ids=own_report_ids,
                        own_appeal_ids=own_appeal_ids,
                        own_task_ids=effective_own_task_ids,
                    ):
                        effective_own_page_ids.update(non_null_pids)
                    else:
                        effective_tp_page_ids.update(non_null_pids)
    effective_own_page_ids -= effective_tp_page_ids

    for idx, event in enumerate(all_timeline):
        if not isinstance(event, dict):
            raise RedactionVerificationError(
                kinds=("invalid_timeline_entry",), path=f"$.timeline[{idx}]"
            )
        literals = _norm_values(event, "literal")
        literal = literals[-1] if literals else None
        actor_refs = _norm_values(event, "actor_ref")
        actor_ref = actor_refs[-1] if actor_refs else None
        is_redacted_tp = _norm_is_true(event, "third_party_event_redacted")
        payload_vals = _norm_values(event, "payload")
        if _is_member_authored_event(event):
            if not actor_refs or any(
                ar != REDACTION_MARKER and not effective_requester.matches(ar) for ar in actor_refs
            ):
                raise RedactionVerificationError(
                    kinds=("third_party_timeline_actor",),
                    path=f"$.timeline[{idx}].actor_ref",
                )
            if any(ar == REDACTION_MARKER for ar in actor_refs) and (
                is_redacted_tp or not effective_requester.matches(actor_ref)
            ):
                if (
                    not payload_vals
                    or any(p != {} for p in payload_vals)
                    or _norm_has_key(event, "recorded_at")
                ):
                    raise RedactionVerificationError(
                        kinds=("third_party_timeline_payload",),
                        path=f"$.timeline[{idx}].payload",
                    )
            elif "report.received" in literals:
                for payload in payload_vals:
                    if isinstance(payload, dict):
                        for tier in _norm_values(payload, "tier") + _norm_values(payload, "verification_tier"):
                            if tier is not None and tier not in VERIFIED_REPORT_TIERS:
                                raise RedactionVerificationError(
                                    kinds=("unverified_report_event",),
                                    path=f"$.timeline[{idx}].payload",
                                )
            elif "appeal.opened" in literals:
                if not _is_verified_own_appeal_opened_event(
                    event, effective_requester, own_report_ids=own_report_ids
                ):
                    raise RedactionVerificationError(
                        kinds=("unverified_appeal_event",),
                        path=f"$.timeline[{idx}].payload",
                    )
        if is_redacted_tp:
            stub_norm_keys = [
                _norm_key_name(ek) if isinstance(ek, str) else None
                for ek in event.keys()
            ]
            actor_vals = _norm_values(event, "actor_ref")
            if (
                any(
                    nk is None or nk not in _REDACTED_TIMELINE_STUB_KEYS
                    for nk in stub_norm_keys
                )
                or len(set(stub_norm_keys)) != len(stub_norm_keys)
                or actor_vals != [REDACTION_MARKER]
                or payload_vals != [{}]
                or _norm_has_key(event, "recorded_at")
            ):
                raise RedactionVerificationError(
                    kinds=("third_party_timeline_payload",),
                    path=f"$.timeline[{idx}].payload",
                )
        elif _is_third_party_timeline_event(
            event,
            effective_requester,
            own_report_ids=own_report_ids,
            own_appeal_ids=own_appeal_ids,
            own_delivery_ids=own_delivery_ids,
            third_party_delivery_ids=effective_tp_delivery_ids,
            own_task_ids=effective_own_task_ids,
            own_ask_ids=effective_own_ask_ids,
            own_page_ids=effective_own_page_ids,
            third_party_page_ids=effective_tp_page_ids,
        ):
            raise RedactionVerificationError(
                kinds=("third_party_timeline_event",),
                path=f"$.timeline[{idx}].payload",
            )
        else:
            for ev_payload in payload_vals:
                if isinstance(ev_payload, dict):
                    for pk, pv in ev_payload.items():
                        if not isinstance(pk, str):
                            continue
                        pk_low = _norm_key_name(pk)
                        if pk_low == "reached_at_end":
                            if not isinstance(pv, list) or any(
                                not isinstance(did, str)
                                or (nd := _norm_id(did)) is None
                                or nd not in own_delivery_ids
                                for did in pv
                            ):
                                raise RedactionVerificationError(
                                    kinds=("third_party_delivery_id",),
                                    path=f"$.timeline[{idx}].payload",
                                )
                        if (
                            isinstance(literal, str)
                            and literal.startswith("verification.")
                            and pk_low == "ask_id"
                        ):
                            if (
                                pv is not None
                                and pv != REDACTION_MARKER
                                and (
                                    not isinstance(pv, str)
                                    or (na := _norm_id(pv)) is None
                                    or na not in effective_own_ask_ids
                                )
                            ):
                                raise RedactionVerificationError(
                                    kinds=("third_party_ask_id",),
                                    path=f"$.timeline[{idx}].payload",
                                )

    summaries = _norm_values(bundle, "redaction_summary")
    if len(summaries) > 1:
        raise RedactionVerificationError(
            kinds=("invalid_redaction_summary",), path="$.redaction_summary"
        )
    if len(summaries) == 1 and summaries[0] is not None:
        summary = summaries[0]
        if not isinstance(summary, dict) or any(
            not isinstance(k, str)
            or k not in REDACTION_SUMMARY_KEYS
            or type(v) is not int
            or v < 0
            for k, v in summary.items()
        ):
            raise RedactionVerificationError(
                kinds=("invalid_redaction_summary",), path="$.redaction_summary"
            )

    walk_ancestors: set[int] = set()
    walk_visits = 0

    def _verify_own_person_str_clean(eff_k: str, val: str, field_path: str) -> None:
        if _has_lone_surrogate(val):
            raise RedactionVerificationError(kinds=("lone_surrogate",), path=field_path)
        if val == REDACTION_MARKER:
            return
        if eff_k == "report_ref" and not _UUID_RE.fullmatch(_norm_id(val) or ""):
            ref_hits = _detect_surviving_third_party_kinds(
                val, requester=effective_requester, known_refs=known_refs
            )
            if ref_hits:
                raise RedactionVerificationError(kinds=ref_hits, path=field_path)
        elif not requester.matches(val) and ":" in val:
            rep_prefix, rep_tail = val.split(":", 1)
            if _norm_key_name(rep_prefix) == "reporter-of" and not _UUID_RE.fullmatch(
                _norm_id(rep_tail) or ""
            ):
                tail_hits = _detect_surviving_third_party_kinds(
                    rep_tail, requester=effective_requester, known_refs=known_refs
                )
                if tail_hits:
                    raise RedactionVerificationError(kinds=tail_hits, path=field_path)

    def _walk(
        node: Any,
        path: str,
        depth: int,
        *,
        in_free_payload: bool = False,
        parent_key: str | None = None,
        event_literal: str | None = None,
    ) -> None:
        nonlocal walk_visits
        walk_visits += 1
        if walk_visits > _MAX_CONTAINER_VISITS:
            raise RedactionVerificationError(kinds=("container_size_exceeded",), path=path)
        if depth > MAX_NESTING_DEPTH:
            raise RedactionVerificationError(kinds=("nesting_depth_exceeded",), path=path)
        if node is None or isinstance(node, (bool, int)):
            return
        if isinstance(node, float):
            if _is_non_finite_float(node):
                raise RedactionVerificationError(kinds=("non_finite_float",), path=path)
            return
        if isinstance(node, str):
            if _has_lone_surrogate(node):
                raise RedactionVerificationError(kinds=("lone_surrogate",), path=path)
            found = _detect_surviving_third_party_kinds(
                node, requester=effective_requester, known_refs=known_refs
            )
            if found:
                raise RedactionVerificationError(kinds=found, path=path)
            return
        if isinstance(node, list):
            nid = id(node)
            if nid in walk_ancestors:
                raise RedactionVerificationError(kinds=("circular_reference",), path=path)
            walk_visits += len(node)
            if walk_visits > _MAX_CONTAINER_VISITS:
                raise RedactionVerificationError(kinds=("container_size_exceeded",), path=path)
            walk_ancestors.add(nid)
            try:
                for idx, item in enumerate(node):
                    _walk(
                        item,
                        f"{path}[{idx}]",
                        depth + 1,
                        in_free_payload=in_free_payload,
                        parent_key=parent_key,
                        event_literal=event_literal,
                    )
            finally:
                walk_ancestors.discard(nid)
            return
        if isinstance(node, dict):
            nid = id(node)
            if nid in walk_ancestors:
                raise RedactionVerificationError(kinds=("circular_reference",), path=path)
            walk_visits += len(node)
            if walk_visits > _MAX_CONTAINER_VISITS:
                raise RedactionVerificationError(kinds=("container_size_exceeded",), path=path)
            walk_ancestors.add(nid)
            try:
                parent_key_low = _norm_key_name(parent_key) if isinstance(parent_key, str) else None
                cur_event_literal = event_literal
                ev_lit_val = _norm_get(node, "literal")
                if parent_key_low == "timeline" and isinstance(ev_lit_val, str):
                    cur_event_literal = ev_lit_val
                for idx, (k, v) in enumerate(node.items()):
                    walk_visits += 1
                    if walk_visits > _MAX_CONTAINER_VISITS:
                        raise RedactionVerificationError(
                            kinds=("container_size_exceeded",), path=f"{path}.<key[{idx}]>"
                        )
                    if not isinstance(k, str):
                        raise RedactionVerificationError(
                            kinds=("unsupported_key_type",), path=f"{path}.<key[{idx}]>"
                        )
                    if _has_lone_surrogate(k):
                        raise RedactionVerificationError(
                            kinds=("lone_surrogate",), path=f"{path}.<key[{idx}]>"
                        )
                    seg = _safe_error_segment(k, idx)
                    norm_k_low = _norm_key_name(k)
                    if (
                        k in _STRIP_LIST_KEYS
                        or k == "_bitemporal_third_party"
                        or norm_k_low in _STRIP_LIST_KEYS
                        or norm_k_low == "_bitemporal_third_party"
                    ):
                        raise RedactionVerificationError(
                            kinds=("forbidden_recipient_or_scope_key",),
                            path=f"{path}{seg}",
                        )
                    is_fixed_key = (
                        (not in_free_payload and (k in _FIXED_SCHEMA_KEYS or norm_k_low in _FIXED_SCHEMA_KEYS))
                        or (
                            parent_key_low == "payload"
                            and (k in _KNOWN_EVENT_PAYLOAD_SCHEMA_KEYS or norm_k_low in _KNOWN_EVENT_PAYLOAD_SCHEMA_KEYS)
                        )
                    )
                    key_hits = _detect_surviving_third_party_kinds(
                        k,
                        requester=effective_requester,
                        known_refs=() if is_fixed_key else known_refs,
                    )
                    if key_hits:
                        raise RedactionVerificationError(
                            kinds=key_hits, path=f"{path}.<key[{idx}]>"
                        )
                    if parent_key_low == "timeline" and norm_k_low == "actor_ref":
                        if isinstance(v, str) and (
                            v == REDACTION_MARKER or effective_requester.matches(v)
                        ):
                            _verify_own_person_str_clean("actor_ref", v, f"{path}{seg}")
                            continue
                    if k in _PERSON_FIELD_KEYS or norm_k_low in _PERSON_FIELD_KEYS:
                        eff_k = k if k in _PERSON_FIELD_KEYS else norm_k_low
                        if v is None:
                            continue
                        if _is_non_finite_float(v):
                            raise RedactionVerificationError(
                                kinds=("non_finite_float",),
                                path=f"{path}{seg}",
                            )
                        if isinstance(v, str):
                            if v != REDACTION_MARKER and not _is_own_person_field_value(
                                eff_k, v, effective_requester, own_report_ids
                            ):
                                raise RedactionVerificationError(
                                    kinds=("third_party_person_field",),
                                    path=f"{path}{seg}",
                                )
                            _verify_own_person_str_clean(eff_k, v, f"{path}{seg}")
                            continue
                        if isinstance(v, list):
                            for item_idx, item in enumerate(v):
                                if item is None or item == REDACTION_MARKER:
                                    continue
                                if _is_non_finite_float(item):
                                    raise RedactionVerificationError(
                                        kinds=("non_finite_float",),
                                        path=f"{path}{seg}[{item_idx}]",
                                    )
                                if not _is_own_person_field_value(
                                    eff_k, item, effective_requester, own_report_ids
                                ):
                                    raise RedactionVerificationError(
                                        kinds=("third_party_person_field",),
                                        path=f"{path}{seg}[{item_idx}]",
                                    )
                                if isinstance(item, str):
                                    _verify_own_person_str_clean(
                                        eff_k, item, f"{path}{seg}[{item_idx}]"
                                    )
                            continue
                        raise RedactionVerificationError(
                            kinds=("third_party_person_field",),
                            path=f"{path}{seg}",
                        )
                    if isinstance(v, str) and _is_schema_enum_slot(
                        k,
                        v,
                        in_free_payload=in_free_payload,
                        depth=depth,
                        max_enum_depth=2,
                        parent_key=parent_key,
                        event_literal=cur_event_literal,
                    ):
                        if _has_lone_surrogate(v):
                            raise RedactionVerificationError(
                                kinds=("lone_surrogate",), path=f"{path}{seg}"
                            )
                        enum_hits = _detect_surviving_third_party_kinds(
                            v, requester=effective_requester, known_refs=()
                        )
                        if enum_hits:
                            raise RedactionVerificationError(kinds=enum_hits, path=f"{path}{seg}")
                        continue
                    _walk(
                        v,
                        f"{path}{seg}",
                        depth + 1,
                        in_free_payload=(
                            in_free_payload
                            or (k in _FREE_PAYLOAD_CONTAINER_KEYS)
                            or (norm_k_low in _FREE_PAYLOAD_CONTAINER_KEYS)
                        ),
                        parent_key=k,
                        event_literal=cur_event_literal,
                    )
            finally:
                walk_ancestors.discard(nid)
            return
        raise RedactionVerificationError(kinds=("unsupported_value_type",), path=path)

    _walk(bundle, "$", 0)


def redact_subject_access_bundle(
    raw_bundle: dict,
    *,
    requester: RequesterIdentity,
    known_third_party_refs: Iterable[str] = (),
) -> dict:
    """Assemble a deterministically third-party-redacted handover bundle and
    verify it fail-closed via `verify_bundle_clean` before returning."""
    if not isinstance(raw_bundle, dict):
        raise ValueError("raw_bundle must be a dict")
    raw_tenant = _norm_get(raw_bundle, "tenant_id") if _norm_has_key(raw_bundle, "tenant_id") else raw_bundle["tenant_id"]
    tenant_id = canonical_tenant_id(raw_tenant)

    for sec in _ALL_BUNDLE_SECTIONS:
        for sv in _norm_values(raw_bundle, sec):
            if not isinstance(sv, (list, tuple)):
                raise RedactionVerificationError(
                    kinds=("invalid_section_type",), path=f"$.{sec}"
                )

    raw_reports = _norm_iter_section(raw_bundle, "reports")
    raw_notices = _norm_iter_section(raw_bundle, "notices")
    has_deliveries = _norm_has_key(raw_bundle, "deliveries")
    raw_deliveries = _norm_iter_section(raw_bundle, "deliveries") if has_deliveries else []
    raw_appeals = _norm_iter_section(raw_bundle, "appeals")
    raw_rr_tasks = _norm_iter_section(raw_bundle, "restore_reach_tasks")
    raw_asks = _norm_iter_section(raw_bundle, "ride_back_asks")
    raw_pages = _norm_iter_section(raw_bundle, "pages")
    raw_timeline = _norm_iter_section(raw_bundle, "timeline")

    # Pre-bind requester's own `reporter-of:<own_report_id>` handles BEFORE
    # computing W6-3 withheld cards so elevated cards implicating `reporter-of:<own>`
    # are withheld cleanly, then recompute post-withholding `own_report_ids` and
    # `effective_requester` strictly excluding withheld-card reports.
    pre_withholding_requester = _bind_own_reporter_handles(
        raw_reports,
        requester,
    )
    withheld_cards = _withheld_elevated_card_ids(raw_bundle, pre_withholding_requester)
    own_report_ids = _collect_own_report_ids(
        raw_reports,
        requester,
        withheld_cards=withheld_cards,
    )
    effective_requester = _bind_own_reporter_handles(
        raw_reports,
        requester,
        withheld_cards=withheld_cards,
    )

    own_delivery_ids: set[str] = set()
    third_party_delivery_ids: set[str] = set()
    for section_items in (raw_notices, raw_deliveries):
        for item in section_items:
            if not isinstance(item, dict):
                continue
            if _row_is_withheld(item, withheld_cards):
                continue
            rec_refs = _norm_values(item, "recipient_ref")
            is_own_delivery = (
                not _norm_is_true(item, "_bitemporal_third_party")
                and bool(rec_refs)
                and all(effective_requester.matches(r) for r in rec_refs)
            )
            for raw_did in _norm_values(item, "delivery_id"):
                did = _norm_id(raw_did)
                if did is not None:
                    if is_own_delivery:
                        own_delivery_ids.add(did)
                    else:
                        third_party_delivery_ids.add(did)
    # Fail closed on conflicting duplicate delivery IDs (matching own_task_ids /
    # own_ask_ids / own_page_ids): any delivery_id claimed by both own and
    # third-party rows is treated as third-party.
    own_delivery_ids -= third_party_delivery_ids

    unverified_appeal_ids: set[str] = set()
    for event in raw_timeline:
        if not isinstance(event, dict) or _row_is_withheld(event, withheld_cards):
            continue
        if "appeal.opened" in _norm_values(event, "literal"):
            if not _is_verified_own_appeal_opened_event(
                event, effective_requester, own_report_ids=own_report_ids
            ):
                for payload in _norm_values(event, "payload"):
                    if isinstance(payload, dict):
                        for raw_aid in _norm_values(payload, "appeal_id"):
                            aid_u = _norm_id(raw_aid)
                            if aid_u is not None:
                                unverified_appeal_ids.add(aid_u)

    own_appeal_ids: set[str] = set()
    for app_row in raw_appeals:
        if not isinstance(app_row, dict) or _row_is_withheld(app_row, withheld_cards):
            continue
        if _is_verified_own_appeal(
            app_row,
            effective_requester,
            own_report_ids=own_report_ids,
            unverified_appeal_ids=unverified_appeal_ids,
        ):
            for raw_aid in _norm_values(app_row, "appeal_id"):
                aid = _norm_id(raw_aid)
                if aid is not None:
                    own_appeal_ids.add(aid)
    for event in raw_timeline:
        if not isinstance(event, dict) or _row_is_withheld(event, withheld_cards):
            continue
        if _is_verified_own_appeal_opened_event(
            event, effective_requester, own_report_ids=own_report_ids
        ):
            for payload in _norm_values(event, "payload"):
                if isinstance(payload, dict):
                    for raw_aid in _norm_values(payload, "appeal_id"):
                        aid_ev = _norm_id(raw_aid)
                        if aid_ev is not None:
                            own_appeal_ids.add(aid_ev)

    own_task_ids: set[str] = set()
    third_party_entity_ids: set[str] = set()
    for rr_task in raw_rr_tasks:
        if not isinstance(rr_task, dict):
            continue
        if _row_is_withheld(rr_task, withheld_cards):
            continue
        mrefs = _norm_values(rr_task, "member_ref")
        is_own_task = bool(mrefs) and all(effective_requester.matches(m) for m in mrefs)
        for raw_tid in _norm_values(rr_task, "task_id"):
            tid = _norm_id(raw_tid)
            if tid is not None:
                if is_own_task:
                    own_task_ids.add(tid)
                else:
                    third_party_entity_ids.add(tid)
    for event in raw_timeline:
        if not isinstance(event, dict) or _row_is_withheld(event, withheld_cards):
            continue
        lits = _norm_values(event, "literal")
        if len(set(lits)) == 1 and isinstance(lits[0], str) and lits[0].startswith("restore_reach."):
            for payload in _norm_values(event, "payload"):
                if not isinstance(payload, dict):
                    continue
                mrefs = _norm_values(payload, "member_ref")
                is_own_task = bool(mrefs) and all(effective_requester.matches(m) for m in mrefs)
                for raw_tid in _norm_values(payload, "task_id"):
                    tid = _norm_id(raw_tid)
                    if tid is not None:
                        if is_own_task:
                            own_task_ids.add(tid)
                        else:
                            third_party_entity_ids.add(tid)
    own_task_ids -= third_party_entity_ids

    own_ask_ids: set[str] = set()
    for ask_row in raw_asks:
        if not isinstance(ask_row, dict) or _row_is_withheld(ask_row, withheld_cards):
            continue
        rids = [_norm_id(r) for r in _norm_values(ask_row, "report_id")]
        is_own_ask = bool(rids) and all(r is not None and r in own_report_ids for r in rids)
        for raw_ask_id in _norm_values(ask_row, "ask_id"):
            ask_id = _norm_id(raw_ask_id)
            if ask_id is not None:
                if is_own_ask:
                    own_ask_ids.add(ask_id)
                else:
                    third_party_entity_ids.add(ask_id)
    for event in raw_timeline:
        if not isinstance(event, dict) or _row_is_withheld(event, withheld_cards):
            continue
        lits = _norm_values(event, "literal")
        if (
            len(set(lits)) == 1
            and lits[0] in ("verification.confirmed", "verification.negative")
            and _is_member_authored_event(event)
        ):
            actor_refs = _norm_values(event, "actor_ref")
            if actor_refs and all(effective_requester.matches(a) for a in actor_refs):
                for payload in _norm_values(event, "payload"):
                    if isinstance(payload, dict):
                        for raw_ask_id in _norm_values(payload, "ask_id"):
                            ask_id = _norm_id(raw_ask_id)
                            if ask_id is not None:
                                own_ask_ids.add(ask_id)
    own_ask_ids -= third_party_entity_ids

    own_page_ids: set[str] = set()
    third_party_page_ids: set[str] = set()
    for page_row in raw_pages:
        if not isinstance(page_row, dict):
            continue
        if _row_is_withheld(page_row, withheld_cards):
            continue
        pids = [_norm_id(v) for v in _norm_values(page_row, "page_id")]
        non_null_pids = [pid for pid in pids if pid is not None]
        if not non_null_pids:
            continue
        if _is_admitted_page_subject(
            page_row,
            own_report_ids=own_report_ids,
            own_appeal_ids=own_appeal_ids,
            own_task_ids=own_task_ids,
            third_party_entity_ids=third_party_entity_ids,
        ):
            own_page_ids.update(non_null_pids)
        else:
            third_party_page_ids.update(non_null_pids)
    for event in raw_timeline:
        if not isinstance(event, dict) or _row_is_withheld(event, withheld_cards):
            continue
        lits = _norm_values(event, "literal")
        if any(isinstance(lit, str) and lit.startswith("page.") for lit in lits):
            for payload in _norm_values(event, "payload"):
                if not isinstance(payload, dict):
                    continue
                pids = [_norm_id(v) for v in _norm_values(payload, "page_id")]
                non_null_pids = [pid for pid in pids if pid is not None]
                sks = _norm_values(payload, "subject_kind")
                classes = _norm_values(payload, "class")
                if non_null_pids and (
                    any(sk is not None for sk in sks) or any(c == "high_need_unreached" for c in classes)
                ):
                    if _is_admitted_page_subject(
                        payload,
                        own_report_ids=own_report_ids,
                        own_appeal_ids=own_appeal_ids,
                        own_task_ids=own_task_ids,
                        third_party_entity_ids=third_party_entity_ids,
                    ):
                        own_page_ids.update(non_null_pids)
                    else:
                        third_party_page_ids.update(non_null_pids)
    own_page_ids -= third_party_page_ids

    discovered = _harvest_third_party_refs(
        raw_bundle,
        effective_requester,
        withheld_cards=withheld_cards,
        own_report_ids=own_report_ids,
        own_appeal_ids=own_appeal_ids,
        own_delivery_ids=own_delivery_ids,
        own_task_ids=own_task_ids,
        own_ask_ids=own_ask_ids,
        third_party_page_ids=third_party_page_ids,
    )
    all_third_party = set(discovered)
    for ref in known_third_party_refs:
        if isinstance(ref, str) and has_visible_character(ref):
            all_third_party.add(ref.strip())
    known_refs = _extract_known_ref_patterns(all_third_party, effective_requester)

    counts: dict[str, int] = {
        "third_party_reports_stripped": 0,
        "third_party_recipients_stripped": 0,
        "third_party_appeals_stripped": 0,
        "third_party_timeline_events_redacted": 0,
        "third_party_fields_redacted": 0,
        "emails_redacted": 0,
        "phones_redacted": 0,
        "dialling_uris_redacted": 0,
        "handles_redacted": 0,
        "known_third_party_refs_redacted": 0,
        "stray_at_redacted": 0,
    }

    own_reports: list[dict] = []
    for idx, report in enumerate(raw_reports):
        if not isinstance(report, dict):
            counts["third_party_reports_stripped"] += 1
            continue
        if _row_is_withheld(report, withheld_cards):
            continue
        if not _is_verified_own_report(report, requester):
            counts["third_party_reports_stripped"] += 1
            continue
        own_reports.append(
            _redact_value(
                report,
                requester=effective_requester,
                known_refs=known_refs,
                counts=counts,
                depth=2,
                path=f"$.reports[{idx}]",
                own_report_ids=own_report_ids,
                raw_requester=requester,
            )
        )

    own_notices: list[dict] = []
    for idx, notice in enumerate(raw_notices):
        if not isinstance(notice, dict):
            counts["third_party_recipients_stripped"] += 1
            continue
        if _row_is_withheld(notice, withheld_cards):
            continue
        rec_refs = _norm_values(notice, "recipient_ref")
        if (
            _norm_is_true(notice, "_bitemporal_third_party")
            or not rec_refs
            or not all(effective_requester.matches(r) for r in rec_refs)
        ):
            counts["third_party_recipients_stripped"] += 1
            continue
        own_notices.append(
            _redact_value(
                notice,
                requester=effective_requester,
                known_refs=known_refs,
                counts=counts,
                depth=2,
                path=f"$.notices[{idx}]",
                own_report_ids=own_report_ids,
                raw_requester=requester,
            )
        )

    own_deliveries: list[dict] | None = None
    if has_deliveries:
        own_deliveries = []
        for idx, delivery in enumerate(raw_deliveries):
            if not isinstance(delivery, dict):
                counts["third_party_recipients_stripped"] += 1
                continue
            if _row_is_withheld(delivery, withheld_cards):
                continue
            rec_refs = _norm_values(delivery, "recipient_ref")
            if (
                _norm_is_true(delivery, "_bitemporal_third_party")
                or not rec_refs
                or not all(effective_requester.matches(r) for r in rec_refs)
            ):
                counts["third_party_recipients_stripped"] += 1
                continue
            own_deliveries.append(
                _redact_value(
                    delivery,
                    requester=effective_requester,
                    known_refs=known_refs,
                    counts=counts,
                    depth=2,
                    path=f"$.deliveries[{idx}]",
                    own_report_ids=own_report_ids,
                    raw_requester=requester,
                )
            )

    own_appeals: list[dict] = []
    for idx, appeal_row in enumerate(raw_appeals):
        if not isinstance(appeal_row, dict):
            counts["third_party_appeals_stripped"] += 1
            continue
        if _row_is_withheld(appeal_row, withheld_cards):
            continue
        if not _is_verified_own_appeal(
            appeal_row,
            effective_requester,
            own_report_ids=own_report_ids,
            unverified_appeal_ids=unverified_appeal_ids,
        ):
            counts["third_party_appeals_stripped"] += 1
            continue
        own_appeals.append(
            _redact_value(
                appeal_row,
                requester=effective_requester,
                known_refs=known_refs,
                counts=counts,
                depth=2,
                path=f"$.appeals[{idx}]",
                own_report_ids=own_report_ids,
                raw_requester=requester,
            )
        )

    # Timeline: shallow-copy top-level event & payload dicts only (NEVER
    # `copy.deepcopy`, avoiding RecursionError on depth-1500 payloads before
    # `MAX_NESTING_DEPTH = 64` runs).
    safe_timeline: list[dict] = []
    for idx, event in enumerate(raw_timeline):
        if not isinstance(event, dict):
            continue
        if _row_is_withheld(event, withheld_cards):
            continue
        if _is_third_party_timeline_event(
            event,
            effective_requester,
            own_report_ids=own_report_ids,
            own_appeal_ids=own_appeal_ids,
            own_delivery_ids=own_delivery_ids,
            third_party_delivery_ids=third_party_delivery_ids,
            own_task_ids=own_task_ids,
            own_ask_ids=own_ask_ids,
            own_page_ids=own_page_ids,
            third_party_page_ids=third_party_page_ids,
            third_party_entity_ids=third_party_entity_ids,
        ):
            counts["third_party_timeline_events_redacted"] += 1
            raw_lit = _norm_get(event, "literal")
            if isinstance(raw_lit, str) and raw_lit in _ALL_KNOWN_EVENT_LITERALS:
                safe_lit: Any = _redact_text(
                    raw_lit,
                    requester=effective_requester,
                    known_refs=(),
                    counts=counts,
                )
            else:
                safe_lit = _redact_value(
                    raw_lit,
                    requester=effective_requester,
                    known_refs=known_refs,
                    counts=counts,
                    depth=3,
                    path=f"$.timeline[{idx}].literal",
                    own_report_ids=own_report_ids,
                )
            stripped_ev: dict[str, Any] = {
                "seq": _redact_value(
                    _norm_get(event, "seq"),
                    requester=effective_requester,
                    known_refs=known_refs,
                    counts=counts,
                    depth=3,
                    path=f"$.timeline[{idx}].seq",
                    own_report_ids=own_report_ids,
                ),
                "event_id": _redact_value(
                    _norm_get(event, "event_id"),
                    requester=effective_requester,
                    known_refs=known_refs,
                    counts=counts,
                    depth=3,
                    path=f"$.timeline[{idx}].event_id",
                    own_report_ids=own_report_ids,
                ),
                "card_id": _redact_value(
                    _norm_get(event, "card_id"),
                    requester=effective_requester,
                    known_refs=known_refs,
                    counts=counts,
                    depth=3,
                    path=f"$.timeline[{idx}].card_id",
                    own_report_ids=own_report_ids,
                ),
                "literal": safe_lit,
                "actor_ref": REDACTION_MARKER,
                "row_hash": _redact_value(
                    _norm_get(event, "row_hash"),
                    requester=effective_requester,
                    known_refs=known_refs,
                    counts=counts,
                    depth=3,
                    path=f"$.timeline[{idx}].row_hash",
                    own_report_ids=own_report_ids,
                ),
                "payload": {},
                "third_party_event_redacted": True,
            }
            if _norm_has_key(event, "prev_hash"):
                stripped_ev["prev_hash"] = _redact_value(
                    _norm_get(event, "prev_hash"),
                    requester=effective_requester,
                    known_refs=known_refs,
                    counts=counts,
                    depth=3,
                    path=f"$.timeline[{idx}].prev_hash",
                    own_report_ids=own_report_ids,
                )
            safe_timeline.append(stripped_ev)
            continue

        ev_copy = dict(event)
        for ev_drop_k in list(ev_copy.keys()):
            if isinstance(ev_drop_k, str) and _norm_key_name(ev_drop_k) in (
                "_bitemporal_third_party",
                "third_party_event_redacted",
            ):
                ev_copy.pop(ev_drop_k, None)
        ev_lit_raw = _norm_get(ev_copy, "literal")
        ev_literal = ev_lit_raw if isinstance(ev_lit_raw, str) else None
        for ev_pk in list(ev_copy.keys()):
            if not isinstance(ev_pk, str) or _norm_key_name(ev_pk) != "payload":
                continue
            ev_payload_raw = ev_copy[ev_pk]
            if isinstance(ev_payload_raw, dict):
                ev_payload = dict(ev_payload_raw)
                ev_copy[ev_pk] = ev_payload
                for pk in list(ev_payload.keys()):
                    if not isinstance(pk, str):
                        continue
                    pk_low = _norm_key_name(pk)
                    if pk_low == "reached_at_end":
                        raw_reached = ev_payload[pk]
                        if isinstance(raw_reached, list):
                            own_reached = [
                                d
                                for d in raw_reached
                                if isinstance(d, str)
                                and (nd := _norm_id(d)) is not None
                                and nd in own_delivery_ids
                            ]
                            stripped_cnt = len(raw_reached) - len(own_reached)
                            if stripped_cnt > 0:
                                counts["third_party_recipients_stripped"] += stripped_cnt
                            if own_reached:
                                ev_payload[pk] = own_reached
                            else:
                                ev_payload.pop(pk, None)
                        else:
                            counts["third_party_fields_redacted"] += 1
                            ev_payload.pop(pk, None)
                    elif (
                        ev_literal is not None
                        and ev_literal.startswith("verification.")
                        and pk_low == "ask_id"
                    ):
                        ask_val = ev_payload[pk]
                        if ask_val is not None and (
                            not isinstance(ask_val, str)
                            or (na := _norm_id(ask_val)) is None
                            or na not in own_ask_ids
                        ):
                            counts["third_party_fields_redacted"] += 1
                            ev_payload.pop(pk, None)
        redacted_ev: dict[str, Any] = {}
        for k_idx, (k, v) in enumerate(ev_copy.items()):
            if not isinstance(k, str):
                raise RedactionVerificationError(
                    kinds=("unsupported_key_type",),
                    path=f"$.timeline[{idx}].<key[{k_idx}]>",
                )
            norm_ev_k = _strip_invisible_spoof(k)
            norm_ev_k_low = _norm_key_name(k)
            if (
                k == "_bitemporal_third_party"
                or norm_ev_k == "_bitemporal_third_party"
                or norm_ev_k_low == "_bitemporal_third_party"
            ):
                continue
            if (
                k in _STRIP_LIST_KEYS
                or norm_ev_k in _STRIP_LIST_KEYS
                or norm_ev_k_low in _STRIP_LIST_KEYS
            ):
                if isinstance(v, (list, tuple)):
                    counts["third_party_recipients_stripped"] += sum(
                        1 for item in v if not effective_requester.matches(item)
                    )
                else:
                    counts["third_party_fields_redacted"] += 1
                continue
            is_fixed_ev_key = (
                k in _FIXED_SCHEMA_KEYS
                or norm_ev_k in _FIXED_SCHEMA_KEYS
                or norm_ev_k_low in _FIXED_SCHEMA_KEYS
            )
            safe_ev_k = _redact_text(
                k,
                requester=effective_requester,
                known_refs=() if is_fixed_ev_key else known_refs,
                counts=counts,
            )
            safe_ev_k_low = _norm_key_name(safe_ev_k)
            if safe_ev_k == "_bitemporal_third_party" or safe_ev_k_low == "_bitemporal_third_party":
                continue
            if safe_ev_k in _STRIP_LIST_KEYS or safe_ev_k_low in _STRIP_LIST_KEYS:
                if isinstance(v, (list, tuple)):
                    counts["third_party_recipients_stripped"] += sum(
                        1 for item in v if not effective_requester.matches(item)
                    )
                else:
                    counts["third_party_fields_redacted"] += 1
                continue
            if safe_ev_k_low == "actor_ref" and isinstance(v, str):
                if effective_requester.matches(v):
                    redacted_ev[safe_ev_k] = _redact_own_person_field_str(
                        "actor_ref",
                        v,
                        raw_requester=requester,
                        effective_requester=effective_requester,
                        known_refs=known_refs,
                        counts=counts,
                    )
                else:
                    redacted_ev[safe_ev_k] = _redact_text(
                        v,
                        requester=effective_requester,
                        known_refs=known_refs,
                        counts=counts,
                    )
            else:
                seg = _safe_error_segment(safe_ev_k, k_idx)
                if safe_ev_k in _PERSON_FIELD_KEYS:
                    eff_ev_key = safe_ev_k
                elif safe_ev_k_low in _PERSON_FIELD_KEYS:
                    eff_ev_key = safe_ev_k_low
                elif norm_ev_k_low in _PERSON_FIELD_KEYS:
                    eff_ev_key = norm_ev_k_low
                else:
                    eff_ev_key = safe_ev_k
                redacted_ev[safe_ev_k] = _redact_value(
                    v,
                    requester=effective_requester,
                    known_refs=known_refs,
                    counts=counts,
                    key_name=eff_ev_key,
                    depth=3,
                    path=f"$.timeline[{idx}]{seg}",
                    own_report_ids=own_report_ids,
                    in_free_payload=(
                        k in _FREE_PAYLOAD_CONTAINER_KEYS
                        or safe_ev_k in _FREE_PAYLOAD_CONTAINER_KEYS
                        or norm_ev_k_low in _FREE_PAYLOAD_CONTAINER_KEYS
                    ),
                    parent_key="timeline",
                    event_literal=ev_literal,
                    raw_requester=requester,
                )
        safe_timeline.append(redacted_ev)

    total = sum(counts.values())
    redaction_summary = {**counts, "total_redactions": total}

    out: dict[str, Any] = {
        "bundle_version": BUNDLE_VERSION,
        "tenant_id": tenant_id,
        "reports": own_reports,
        "notices": own_notices,
        "appeals": own_appeals,
        "timeline": safe_timeline,
        "redaction_summary": redaction_summary,
    }
    if own_deliveries is not None:
        out["deliveries"] = own_deliveries

    verify_bundle_clean(
        out,
        requester=requester,
        known_third_party_refs=all_third_party,
        own_task_ids=own_task_ids,
        own_ask_ids=own_ask_ids,
        own_page_ids=own_page_ids,
        third_party_page_ids=third_party_page_ids,
        third_party_delivery_ids=third_party_delivery_ids,
    )
    return out


def canonical_bundle_bytes(bundle: dict) -> bytes:
    """Deterministic UTF-8 canonical JSON encoding of a redacted subject-access bundle.

    Strictly rejects cyclic structures, nesting beyond `MAX_NESTING_DEPTH`,
    non-string dict keys, lone surrogates (`Cs`), and non-finite floats (NaN/Inf).
    """
    ancestors: set[int] = set()
    visits = 0
    # Explicit iterative DFS with (node, depth, exiting) frames to avoid recursion
    # limits while accurately tracking active ancestor containers for cycle detection
    # and bounding total visited nodes to block exponential shared-DAG DoS.
    stack: list[tuple[Any, int, bool]] = [(bundle, 0, False)]
    while stack:
        node, depth, exiting = stack.pop()
        if exiting:
            ancestors.discard(id(node))
            continue
        visits += 1
        if visits > _MAX_CONTAINER_VISITS:
            raise ValueError("canonical_bundle_bytes exceeded _MAX_CONTAINER_VISITS")
        if depth > MAX_NESTING_DEPTH:
            raise ValueError("canonical_bundle_bytes exceeded MAX_NESTING_DEPTH")
        if isinstance(node, str):
            if _has_lone_surrogate(node):
                raise ValueError("canonical_bundle_bytes encountered a lone surrogate")
            continue
        if isinstance(node, (dict, list, tuple)):
            nid = id(node)
            if nid in ancestors:
                raise ValueError("canonical_bundle_bytes encountered a circular reference")
            visits += len(node)
            if visits > _MAX_CONTAINER_VISITS:
                raise ValueError("canonical_bundle_bytes exceeded _MAX_CONTAINER_VISITS")
            ancestors.add(nid)
            stack.append((node, depth, True))
            if isinstance(node, dict):
                for k, v in node.items():
                    if not isinstance(k, str):
                        raise TypeError("canonical_bundle_bytes requires string dict keys")
                    if _has_lone_surrogate(k):
                        raise ValueError("canonical_bundle_bytes encountered a lone surrogate")
                    if isinstance(v, str):
                        if _has_lone_surrogate(v):
                            raise ValueError("canonical_bundle_bytes encountered a lone surrogate")
                    elif isinstance(v, (dict, list, tuple)):
                        stack.append((v, depth + 1, False))
            else:
                for item in node:
                    if isinstance(item, str):
                        if _has_lone_surrogate(item):
                            raise ValueError("canonical_bundle_bytes encountered a lone surrogate")
                    elif isinstance(item, (dict, list, tuple)):
                        stack.append((item, depth + 1, False))
    return json.dumps(
        bundle,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def canonical_bundle_sha256(bundle: dict) -> bytes:
    """32-byte SHA-256 digest over the canonical redacted bundle bytes."""
    return hashlib.sha256(canonical_bundle_bytes(bundle)).digest()


__all__ = [
    "BUNDLE_VERSION",
    "KNOWN_ANSWER_CLASSES",
    "MAX_NESTING_DEPTH",
    "MEMBER_ACT_LITERALS",
    "REDACTION_MARKER",
    "REDACTION_SUMMARY_KEYS",
    "SPLIT_ACT_LITERALS",
    "VERIFIED_REPORT_TIERS",
    "InvalidIdentityError",
    "RedactionVerificationError",
    "RequesterIdentity",
    "SubjectAccessError",
    "canonical_bundle_bytes",
    "canonical_bundle_sha256",
    "canonical_identity",
    "canonical_tenant_id",
    "redact_subject_access_bundle",
    "verify_bundle_clean",
]
