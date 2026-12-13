"""Phase 3 [P1] Subject-Access Third-Party Redaction & Libration-Direct Refusal Road (#504).

3_Engineering.md §7 (line 248):
    "The affected may see their own record, redacted of other people's data,
     honoured directly by us if the institution will not."

This module implements both halves of that promise, fail-closed:

Part A — Deterministic Third-Party Redaction on Subject-Access Handover:
  * Canonical identity matching (`canonical_identity`, `RequesterIdentity`):
    NFKC normalization, ASCII space strip, casefold, kind-namespaced
    (`email:`, `phone:`, `handle:`), and strict rejection of invisible,
    control, bidi override, Mongolian Free Variation Selector (`U+180B..U+180F`),
    Braille Pattern Blank (`U+2800`), Hangul filler, Default_Ignorable `Mn`
    (`U+034F`, `U+17B4`, `U+17B5`, `U+1D159`), and `"anonymous"` spoofing.
  * Deterministic stripping of third-party reports, third-party notice
    recipients/audiences, third-party appeals, and third-party timeline event
    payloads/metadata on shared/merged/linked cards, while preserving the
    requester's OWN reports, receipts, card statuses, redacted-safe timeline,
    and proof chain references (`seq`, `event_id`, `row_hash`, `prev_hash`).
  * Exhaustive redaction of third-party PII embedded inside free text, JSON
    payloads, tuples (normalized to lists), and operator notes — stripping
    invisible spoofing characters and folding non-ASCII Unicode digits on
    scan, applying whole-token requester exemption boundaries so substring
    smuggling can never exempt third-party data, and replacing every third-
    party span deterministically with `[REDACTED_THIRD_PARTY]` plus a
    counts-only `redaction_summary` carrying ZERO redacted values.
  * Bounded JSON nesting (`MAX_NESTING_DEPTH = 64`) and fail-closed
    post-redaction verification (`verify_bundle_clean`) rejecting any
    surviving third-party identifier, non-JSON container, or excessive depth
    with allowlisted-path-only, value-free `RedactionVerificationError`.

Part B — Libration-Direct Fulfillment Road When an Institution Refuses or Stalls:
  * Bounded, audited trigger conditions (`DIRECT_TRIGGER_KINDS`):
      - `institutional_refusal` (explicit refusal or unfulfilled closure),
      - `institutional_deadline_elapsed` (explicit timezone-aware `now` clock,
        zero wall-clock calls),
      - `institution_unavailable` (zero active shield seats or Gate-7 refusal /
        suspension).
  * Gate-2 restraint: `answered_after_proof` ALWAYS takes precedence (refusing
    direct bypass even if `institution_refused=True` is passed); strict `bool`
    and closed-class validation; refuses direct bypass while an active
    institution is within its statutory/policy response window.
  * Dual-proof authenticated requester ownership: `fulfill_direct_subject_access`
    requires BOTH an active authenticated `session_token` (bound to a single
    `member_ref` in `spine.member_sign_ins`) AND the matching `request_token`
    capability for `(tenant_id, request_id)` — never accepting caller-supplied
    unauthenticated requester overrides.
  * Concurrency-safe, idempotent append-only audit trail
    (`spine.subject_access_direct_fulfillments`, migration 0153): locks the
    parent `spine.record_requests` row `FOR UPDATE`, derives a stable
    `member_ref`-based `requester_commitment`, inserts with `ON CONFLICT DO
    NOTHING`, and replays using an `as_of = existing.fulfilled_at` cutoff with
    fail-closed SHA-256 digest parity verification.
"""
from __future__ import annotations

from bisect import bisect_right
import copy
import hashlib
import hmac
import html
import json
import re
import secrets
import unicodedata
import urllib.parse
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Iterable

from packages.spine import access, pii, record_requests, roles
from packages.spine.notify.freeze import send_frozen
from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

#: Explicit machine-readable replacement marker for redacted third-party spans.
REDACTION_MARKER = "[REDACTED_THIRD_PARTY]"
#: Schema version stamped onto every subject-access bundle.
BUNDLE_VERSION = "subject-access-v1"
#: Maximum allowed JSON nesting depth in redaction and post-verification.
MAX_NESTING_DEPTH = 64

#: Closed set of lawful triggers for Libration-direct subject-access fulfillment.
DIRECT_TRIGGER_KINDS = (
    "institutional_refusal",
    "institutional_deadline_elapsed",
    "institution_unavailable",
)
#: Institutional final classes that close a request WITHOUT fulfilling it.
UNFULFILLED_CLOSURE_CLASSES = frozenset({"not_proved", "not_a_record_request"})
#: Institutional final class representing completed fulfillment.
FULFILLED_FINAL_CLASS = "answered_after_proof"
#: Closed set of known answer classes on `spine.record_requests`.
KNOWN_ANSWER_CLASSES = frozenset(record_requests.ANSWER_CLASSES)

#: Default statutory/policy response window (30 days, in minutes).
DEFAULT_STATUTORY_DEADLINE_MINUTES = 30 * 24 * 60
MIN_DEADLINE_MINUTES = 1
MAX_DEADLINE_MINUTES = 525600  # 365 days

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

#: Closed set of allowlisted redaction_summary counter keys (matches 0153 trigger).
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

#: Actor pattern required for Libration-direct fulfillment acts (matches 0153 CHECK).
_DIRECT_ACTOR_RE = re.compile(r"\Alibration-direct:[A-Za-z0-9._-]{1,64}\Z")
#: Commitment HMAC domain separator (NUL-separated).
_COMMITMENT_DOMAIN = b"libration:subject-access-direct"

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

#: Dictionary keys whose string values hold a person identifier or contact endpoint.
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
#: matching schema enums (`authenticated_member`, `subject-access-v1`, etc.)
#: cannot DoS-crash clean handovers.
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

#: Closed vocabulary of all registered spine event literals (used to guard
#: `literal` / `last_sealed_literal` enum slots without admitting arbitrary handles).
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

#: Closed exact enum value sets admitted in schema enum slots (populated from real
#: schema/model vocabularies 0003/0004/0070/0078/0148/appeal/record_requests so an
#: arbitrary third-party handle like `bob.smith` in `state` or `last_sealed_literal`
#: can NEVER bypass redaction or verification).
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
        # 0003 / 0148 notice states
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
        # 0070 delivery states
        "queued",
        "sending",
        "dispatched",
        "gateway_accepted",
        "carrier_delivered",
        "confirmed_read",
        "outcome_ambiguous",
        "endpoint_suppressed",
        "failed",
        # 0004 appeal states
        "opened",
        "routed",
        "answered",
        # 0003 card base states & auxiliary projection states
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
        # appeal.OUTCOMES
        "covered",
        "should_have_been",
        "correctly_not_covered",
        "record_expired",
        "handling_stands",
        "handling_was_wrong",
        # auxiliary/legacy labels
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

#: Fixed top-level/record/event structural keys exempt from `known_refs` key renaming
#: (PII detectors still run; prevents hostile third-party `member_ref` colliding with
#: fixed schema keys like `reports`, `seq`, `content_text`, `payload` from DoS-crashing).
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

#: Known static spine event payload schema field names (exempt ONLY as dict keys
#: inside `event.payload` from `known_refs` renaming; values are still scanned!).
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

#: Unicode combining & format categories stripped during spoof-resistant scanning.
_COMBINING_OR_FORMAT_CATEGORIES = frozenset({"Mn", "Mc", "Me", "Cf"})

#: Leading-zero normalizer for numeric HTML entities (prevents Python 3.12's
#: 4300-digit `int()` ValueError DoS inside `html.unescape`).
_HTML_NUMERIC_LEADING_ZERO_RE = re.compile(r"&#([xX]?)0+([0-9A-Fa-f])")
_HTML_OVERFLOW_ENTITY_RE = re.compile(r"&#(?:[xX][0-9A-Fa-f]{8,}|[0-9]{9,})(;?)")


def _safe_html_unescape(text: str) -> str:
    """Decode HTML5 entities safely without hitting Python 3.12's 4300-digit int() limit."""
    if "&" not in text:
        return text
    norm = _HTML_NUMERIC_LEADING_ZERO_RE.sub(r"&#\1\2", text)
    # Any remaining numeric entity with >= 9 decimal or >= 8 hex significant digits
    # exceeds max Unicode (0x10FFFF); clamp to 0x110000 so html.unescape returns U+FFFD
    # without calling int() on an arbitrarily long digit run.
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
    # Closed timeline payload enum slots on verified own report.received / appeal.opened / page.*
    if in_free_payload:
        if parent_key == "payload":
            if event_literal == "report.received" and key_name == "tier":
                return value in _CLOSED_SCHEMA_ENUM_VALUES["verification_tier"]
            if event_literal == "appeal.opened" and key_name == "tier":
                return value in _CLOSED_SCHEMA_ENUM_VALUES["verification_tier"]
            if event_literal == "appeal.opened" and key_name == "via":
                return value in _CLOSED_SCHEMA_ENUM_VALUES["via"]
            if isinstance(event_literal, str) and event_literal.startswith("page."):
                if key_name == "subject_kind":
                    return value in _PAGE_SUBJECT_KINDS
                if key_name == "class":
                    return value == "high_need_unreached"
        return False
    if key_name not in _SCHEMA_ENUM_KEYS:
        return False
    allowed_vals = _CLOSED_SCHEMA_ENUM_VALUES.get(key_name)
    if allowed_vals is None or value not in allowed_vals:
        return False
    if depth <= max_enum_depth:
        return True
    if (
        key_name == "last_sealed_literal"
        and parent_key == "card_status"
        and depth == max_enum_depth + 1
    ):
        return True
    return False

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

#: Unicode dash/minus codepoints folded 1-to-1 to ASCII '-' during phone scan.
_UNICODE_DASH_CODEPOINTS = frozenset({
    0x2010,  # Hyphen
    0x2011,  # Non-breaking hyphen
    0x2012,  # Figure dash
    0x2013,  # En dash
    0x2014,  # Em dash
    0x2015,  # Horizontal bar
    0x2212,  # Minus sign
    0xFE58,  # Small em dash
    0xFE63,  # Small hyphen-minus
    0xFF0D,  # Fullwidth hyphen-minus
})

#: Unicode middle-dot separator codepoints folded 1-to-1 to ASCII '.' during phone scan.
_UNICODE_DOT_CODEPOINTS = frozenset({
    0x00B7,  # Middle dot
    0x2024,  # One dot leader
    0x2027,  # Hyphenation point
    0x2219,  # Bullet operator
    0x30FB,  # Katakana middle dot
})

#: Maximum length of a canonical identity string.
_MAX_IDENTITY_LENGTH = 254

#: Outer wrappers allowed around a requester's own identity token in prose.
_LEFT_WRAPPERS = "([{<\"'"
_RIGHT_WRAPPERS = ".,;:!?)]}>\"'"

# ── Compiled PII detection patterns & 2-stage O(N) linear scanners ───────────
# Zero nested-quantifier / backtracking regexes: dialling URIs, obfuscated
# emails, and all phone shapes are scanned by strict O(N) linear scanners.

_DIALLING_SCHEME_RE = re.compile(
    r"(?<![A-Za-z0-9])(mailto|tel|sms|callto):",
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
_OBF_AT_EXPLICIT_ANCHOR_RE = re.compile(
    r"\[\s{0,3}at\s{0,3}\]|\(\s{0,3}at\s{0,3}\)|\{\s{0,3}at\s{0,3}\}"
    r"|<\s{0,3}at\s{0,3}>|\u3010\s{0,3}at\s{0,3}\u3011"
    r"|@|%40|%2540|&#0{0,8}64;?|&#[Xx]0{0,8}40;?",
    re.IGNORECASE,
)
_OBF_AT_WORD_ANCHOR_RE = re.compile(r"(?<=\s)at(?=\s)", re.IGNORECASE)
_OBF_DOT_HTML_RIGHT_RE = re.compile(r"&#0{0,8}46;?|&#[Xx]0{0,8}2[Ee];?")
_OBF_DOT_HTML_LEFT_RE = re.compile(r"(?:&#0{0,8}46;?|&#[Xx]0{0,8}2[Ee];?)\Z")
_OBF_DOT_BRACKET_RIGHT_RE = re.compile(
    r"(?:\[\s{0,3}dot\s{0,3}\]|\(\s{0,3}dot\s{0,3}\)|\{\s{0,3}dot\s{0,3}\}"
    r"|<\s{0,3}dot\s{0,3}>|\u3010\s{0,3}dot\s{0,3}\u3011)",
    re.IGNORECASE,
)
_OBF_DOT_BRACKET_LEFT_RE = re.compile(
    r"(?:\[\s{0,3}dot\s{0,3}\]|\(\s{0,3}dot\s{0,3}\)|\{\s{0,3}dot\s{0,3}\}"
    r"|<\s{0,3}dot\s{0,3}>|\u3010\s{0,3}dot\s{0,3}\u3011)\Z",
    re.IGNORECASE,
)
_OBF_AT_SUB_RE = re.compile(
    r"(?:\s{0,4}(?:\[\s{0,3}at\s{0,3}\]|\(\s{0,3}at\s{0,3}\)|\{\s{0,3}at\s{0,3}\}"
    r"|<\s{0,3}at\s{0,3}>|\u3010\s{0,3}at\s{0,3}\u3011"
    r"|@|%40|%2540|&#0{0,8}64;?|&#[Xx]0{0,8}40;?)\s{0,4}|\s{1,4}at\s{1,4})",
    re.IGNORECASE,
)
_OBF_DOT_SUB_RE = re.compile(
    r"(?:\s{0,4}(?:\[\s{0,3}dot\s{0,3}\]|\(\s{0,3}dot\s{0,3}\)|\{\s{0,3}dot\s{0,3}\}"
    r"|<\s{0,3}dot\s{0,3}>|\u3010\s{0,3}dot\s{0,3}\u3011|"
    + _UNICODE_DOT_CLASS
    + r")\s{0,4}|\s{1,4}(?:dot\s{1,4}|\.+\s{0,4})|\.+|(?:%2[Ee]|%252[Ee])+"
    r"|&#0{0,8}46;?|&#[Xx]0{0,8}2[Ee];?)",
    re.IGNORECASE,
)
_UNICODE_DOT_SUB_RE = re.compile(_UNICODE_DOT_CLASS)
_WS_SUB_RE = re.compile(r"\s+")
_SEMICOLONLESS_AT_ENTITY_RE = re.compile(r"&#0*64;?|&#[Xx]0*40;?")
_SEMICOLONLESS_DOT_ENTITY_RE = re.compile(r"&#0*46;?|&#[Xx]0*2[Ee];?")
_PAREN_CC_PREFIX_RE = re.compile(r"\A\(\s*\+\s*([1-9]\d{0,2})\s*\)(.*)\Z")

# Non-phone structured token spans (UUIDs, 32+-char hex digests, ISO-8601 timestamps)
# excluded from phone matching so hex-letter-adjacent phones like `call555-0142a`
# are caught without false-positiving on UUIDs/digests/timestamps.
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
# Benign non-phone numeric literals (calendar dates YYYY-MM-DD, clock times HH:MM(:SS),
# IPv4 dotted quads) excluded by the Stage-1 phone lexer outside explicit +/00/011 runs.
_NON_PHONE_BENIGN_RE = re.compile(
    r"(?<![+\d])(?:19|20|21)\d{2}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])(?!\d)"
    r"|(?<![:+\d])(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?![:\d])"
    r"|(?<![+.\d])(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(?:\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}(?![.\d])"
)
_REPORTER_OF_UUID_RE = re.compile(
    r"(?i)reporter(?:\s{0,3}[-_]\s{0,3}|\s{0,3})of\s{0,3}:\s{0,3}"
    r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})(?![A-Za-z0-9_])"
)

_HANDLE_RE = re.compile(r"(?<![A-Za-z0-9._%+-])@[A-Za-z0-9_][A-Za-z0-9._-]{1,63}")
_STRAY_AT_TOKEN_RE = re.compile(
    r"(?<![^\s,;\"'<>()\[\]{}])[^\s,;\"'<>()\[\]{}]*@[^\s,;\"'<>()\[\]{}]*"
)
_ASCII_WS_TO_SPACE_TRANS = str.maketrans("\t\n\r\x0b\x0c\x1c\x1d\x1e\x1f", " " * 9)
_ASCII_CTRL_SPOOF_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_ASCII_FORBIDDEN_IDENTITY_RE = re.compile(r"[\x00-\x1f\x7f]")
_DIGIT_RE = re.compile(r"\d")
_PLAIN_DIGITS_RE = re.compile(r"\d+")
_PHONE_ATOM_START_RE = re.compile(
    r"\d|\+ {0,2}[\d(]|\( {0,2}(?:\( {0,2})?\+? {0,2}\d|\[ {0,2}\+? {0,2}\d|%2[bB]\d"
)
_PHONE_SEP_RE = re.compile(r"[ ._:/-]{0,4}")
_PHONE_LEX_RE = re.compile(
    r"(?P<pct>%2[bB](?P<pct_d>\d+))"
    r"|(?P<pplus>\+ {0,2}\( {0,2}(?P<pplus_d>\d{1,6}(?:[ .:/-]{1,3}\d{1,6}){0,4}) {0,2}\))"
    r"|(?P<plus>\+ {0,2}(?P<plus_d>\d+))"
    r"|(?P<nested_paren>\( {0,2}\( {0,2}(?P<nested_paren_d>\+? {0,2}\d{1,6}(?:[ .:/-]{1,3}\d{1,6}){0,3}) {0,2}\) {0,2}\))"
    r"|(?P<paren_plus>\( {0,2}\+ {0,2}(?P<paren_plus_d>\d{1,6}(?:[ .:/-]{1,3}\d{1,6}){0,4}) {0,2}\))"
    r"|(?P<paren>\( {0,2}(?P<paren_d>\d{1,6}(?:[ .:/-]{1,3}\d{1,6}){0,5}) {0,2}\))"
    r"|(?P<bracket>\[ {0,2}(?P<bracket_d>\+ {0,2}\d{1,5}(?:[ .:/-]{1,3}\d{1,5}){0,3}|\d{1,6}(?:[ .:/-]{1,3}\d{1,6}){0,3}) {0,2}\])"
    r"|(?P<plain>\d+)"
)
_URI_PAREN_PLUS_RE = re.compile(
    r"\(\s{0,2}\(\s{0,2}\+?\s{0,2}\d{1,6}(?:[ \t.:/-]{1,3}\d{1,6}){0,3}\s{0,2}\)\s{0,2}\)"
    r"|\(\s{0,2}\+?\s{0,2}\d{1,6}(?:[ \t.:/-]{1,3}\d{1,6}){0,5}\s{0,2}\)"
    r"|\[\s{0,2}\+?\s{0,2}\d{1,6}(?:[ \t.:/-]{1,3}\d{1,6}){0,3}\s{0,2}\]"
)
_URI_PAREN_NOPLUS_RE = re.compile(
    r"\(\s{0,2}\d{1,6}(?:[ \t.:/-]{1,3}\d{1,6}){0,5}\s{0,2}\)"
    r"|\[\s{0,2}\d{1,6}(?:[ \t.:/-]{1,3}\d{1,6}){0,3}\s{0,2}\]"
)
# All 29 Unicode single-digit punctuated codepoints whose NFKC/NFKD expansion
# injects punctuation (U+2474..U+247C `(1)..(9)`, U+2488..U+2490 `1...9.`,
# U+1F100 `0.`, U+1F101..U+1F10A `0,..9,`), folded 1:1 to ASCII digits before NFKC.
_PUNCTUATED_UNICODE_DIGIT_TRANS = str.maketrans({
    **{0x2474 + i: str(i + 1) for i in range(9)},
    **{0x2488 + i: str(i + 1) for i in range(9)},
    0x1F100: "0",
    **{0x1F101 + i: str(i) for i in range(10)},
})
_PHONE_EXT_RE = re.compile(r";[A-Za-z0-9._=-]+")
_PHONE_SEP_CHARS = frozenset(" ._:/-")
_URI_DELIM_CHARS = frozenset(",;\"'<>()[]{}")
_OBF_LOCAL_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_+-"
)
_OBF_DOMAIN_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-"
)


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


def _scan_dialling_uri_spans(text: str) -> list[tuple[int, int]]:
    """Strict O(N) linear scanner for `mailto:`, `tel:`, `sms:`, and `callto:` URIs
    with zero nested quantifiers or regex backtracking.

    Extends `mailto:` across obfuscated email tails (`mailto:bob [at] example [dot] org`)
    and `tel:`/`sms:`/`callto:` across multi-group parenthesized and bracketed
    phone segments (`tel:(+44 20) 7946 0188`, `tel:+44 [0] (201) 555-0100`)."""
    if ":" not in text:
        return []
    n = len(text)
    spans: list[tuple[int, int]] = []
    last_end = 0
    # Pre-scan obfuscated emails at most once in O(N) only if a `mailto:` scheme is present
    obf_spans: list[tuple[int, int]] | None = None
    obf_checked = False
    obf_idx = 0

    for m in _DIALLING_SCHEME_RE.finditer(text):
        s = m.start()
        if s < last_end:
            continue
        pos = m.end()
        scheme = m.group(1).lower()
        if scheme == "mailto":
            ws_pos = pos
            while ws_pos < n and ws_pos - pos < 3 and text[ws_pos].isspace():
                ws_pos += 1
            if ws_pos < n and not text[ws_pos].isspace() and text[ws_pos] not in _URI_DELIM_CHARS:
                pos = ws_pos
                while pos < n and not text[pos].isspace() and text[pos] not in _URI_DELIM_CHARS:
                    pos += 1
            # Extend across an obfuscated email starting at or immediately inside
            # the mailto body (including wrapped forms like `mailto:(bob [at] example [dot] org)`).
            if ws_pos < n and (
                pos > m.end() or text[ws_pos] in _LEFT_WRAPPERS
            ):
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

        # tel: / sms: / callto:
        ws_pos = pos
        while ws_pos < n and ws_pos - pos < 3 and text[ws_pos].isspace():
            ws_pos += 1

        has_body = False
        paren_m = _URI_PAREN_PLUS_RE.match(text, ws_pos) if ws_pos < n and text[ws_pos] in "([" else None
        if paren_m is not None:
            pos = paren_m.end()
            has_body = True
        elif ws_pos < n and not text[ws_pos].isspace() and text[ws_pos] not in _URI_DELIM_CHARS:
            pos = ws_pos
            while pos < n and not text[pos].isspace() and text[pos] not in _URI_DELIM_CHARS:
                pos += 1
            has_body = True

        if has_body:
            while pos < n:
                saved = pos
                sep_end = pos
                while sep_end < n and sep_end - pos < 4 and text[sep_end] in _PHONE_SEP_CHARS:
                    sep_end += 1
                if sep_end < n and text[sep_end] in "([":
                    p_m = _URI_PAREN_NOPLUS_RE.match(text, sep_end)
                    if p_m is not None:
                        pos = p_m.end()
                        continue
                if sep_end < n and text[sep_end].isdigit():
                    pos = sep_end
                    while pos < n and text[pos].isdigit():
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
    return spans


class _LinearDiallingUriScanner:
    """Drop-in O(N) linear scanner replacing nested-quantifier `_DIALLING_URI_RE`."""

    def finditer(self, text: str):
        for s, e in _scan_dialling_uri_spans(text):
            yield _LinearSpanMatch(text, s, e)

    def findall(self, text: str) -> list[str]:
        return [text[s:e] for s, e in _scan_dialling_uri_spans(text)]

    def search(self, text: str) -> _LinearSpanMatch | None:
        spans = _scan_dialling_uri_spans(text)
        return _LinearSpanMatch(text, spans[0][0], spans[0][1]) if spans else None


_DIALLING_URI_RE = _LinearDiallingUriScanner()


def _consume_obf_dot_left(
    text: str,
    pos: int,
    floor: int,
    *,
    allow_leading_space_free_trailing_space: bool = False,
) -> int | None:
    """Try to consume ONE obfuscated dot separator immediately to the left of `pos`
    (without crossing `floor`). Returns new left position or None."""
    p = pos
    # Track trailing whitespace (up to 4 chars) immediately before `pos`
    trail_ws = 0
    while p > floor and trail_ws < 4 and text[p - 1].isspace():
        p -= 1
        trail_ws += 1
    if p <= floor:
        return None
    ch = text[p - 1]

    # 1. Bracketed [dot] / (dot) / {dot} / <dot> / 【dot】
    if ch in "])}>\u3011":
        win_s = max(floor, p - 16)
        bm = _OBF_DOT_BRACKET_LEFT_RE.search(text[win_s:p])
        if bm:
            new_p = win_s + bm.start()
            lead_ws = 0
            while new_p > floor and lead_ws < 4 and text[new_p - 1].isspace():
                new_p -= 1
                lead_ws += 1
            return new_p

    # 2. Unicode dot character
    if ch in _UNICODE_OBF_DOT_SET:
        new_p = p - 1
        lead_ws = 0
        while new_p > floor and lead_ws < 4 and text[new_p - 1].isspace():
            new_p -= 1
            lead_ws += 1
        return new_p

    # 3. Word `dot` (must have whitespace on both sides: `\s{1,4}dot\s{1,4}`)
    if trail_ws >= 1 and p - 3 >= floor and text[p - 3:p].lower() == "dot":
        new_p = p - 3
        lead_ws = 0
        while new_p > floor and lead_ws < 4 and text[new_p - 1].isspace():
            new_p -= 1
            lead_ws += 1
        if lead_ws >= 1:
            return new_p

    # 4. Plain ASCII `.` run (one or more dots; unlimited length)
    if ch == ".":
        new_p = p
        while new_p > floor and text[new_p - 1] == ".":
            new_p -= 1
        lead_ws = 0
        while new_p > floor and lead_ws < 4 and text[new_p - 1].isspace():
            new_p -= 1
            lead_ws += 1
        if trail_ws == 0 or lead_ws >= 1 or allow_leading_space_free_trailing_space:
            return new_p
        return None

    # 5. Percent-encoded dot (%2e / %252e) — allow 0..4 surrounding whitespace
    if p - 5 >= floor and text[p - 5:p].lower() == "%252e":
        new_p = p - 5
        while new_p - 5 >= floor and text[new_p - 5:new_p].lower() == "%252e":
            new_p -= 5
        lead_ws = 0
        while new_p > floor and lead_ws < 4 and text[new_p - 1].isspace():
            new_p -= 1
            lead_ws += 1
        return new_p
    if p - 3 >= floor and text[p - 3:p].lower() == "%2e":
        new_p = p - 3
        while new_p - 3 >= floor and text[new_p - 3:new_p].lower() == "%2e":
            new_p -= 3
        lead_ws = 0
        while new_p > floor and lead_ws < 4 and text[new_p - 1].isspace():
            new_p -= 1
            lead_ws += 1
        return new_p

    # 6. HTML numeric dot entity (&#46; / &#x2e;) — allow 0..4 surrounding whitespace
    if ch in ";6eE":
        win_s = max(floor, p - 16)
        hm = _OBF_DOT_HTML_LEFT_RE.search(text[win_s:p])
        if hm:
            new_p = win_s + hm.start()
            lead_ws = 0
            while new_p > floor and lead_ws < 4 and text[new_p - 1].isspace():
                new_p -= 1
                lead_ws += 1
            return new_p

    return None


def _consume_obf_dot_right(
    text: str,
    pos: int,
    ceil: int,
    *,
    allow_trailing_space_after_plain_dot: bool = False,
) -> int | None:
    """Try to consume ONE obfuscated dot separator starting at `pos`
    (without crossing `ceil`). Returns new right position or None."""
    p = pos
    lead_ws = 0
    while p < ceil and lead_ws < 4 and text[p].isspace():
        p += 1
        lead_ws += 1
    if p >= ceil:
        return None
    ch = text[p]

    # 1. Bracketed [dot] / (dot) / {dot} / <dot> / 【dot】
    if ch in "[({<\u3010":
        bm = _OBF_DOT_BRACKET_RIGHT_RE.match(text, p, min(ceil, p + 16))
        if bm:
            new_p = bm.end()
            trail_ws = 0
            while new_p < ceil and trail_ws < 4 and text[new_p].isspace():
                new_p += 1
                trail_ws += 1
            return new_p

    # 2. Unicode dot character
    if ch in _UNICODE_OBF_DOT_SET:
        new_p = p + 1
        trail_ws = 0
        while new_p < ceil and trail_ws < 4 and text[new_p].isspace():
            new_p += 1
            trail_ws += 1
        return new_p

    # 3. Word `dot` (`\s{1,4}dot\s{1,4}`)
    if lead_ws >= 1 and p + 3 <= ceil and text[p:p + 3].lower() == "dot":
        new_p = p + 3
        trail_ws = 0
        while new_p < ceil and trail_ws < 4 and text[new_p].isspace():
            new_p += 1
            trail_ws += 1
        if trail_ws >= 1:
            return new_p

    # 4. Plain ASCII `.` run
    if ch == ".":
        new_p = p
        while new_p < ceil and text[new_p] == ".":
            new_p += 1
        if lead_ws >= 1 or allow_trailing_space_after_plain_dot:
            trail_ws = 0
            while new_p < ceil and trail_ws < 4 and text[new_p].isspace():
                new_p += 1
                trail_ws += 1
        return new_p

    # 5. Percent-encoded dot (%2e / %252e) — allow 0..4 surrounding whitespace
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
            trail_ws = 0
            while new_p < ceil and trail_ws < 4 and text[new_p].isspace():
                new_p += 1
                trail_ws += 1
            return new_p

    # 6. HTML numeric dot entity (&#46; / &#x2e;) — allow 0..4 surrounding whitespace
    if ch == "&":
        hm = _OBF_DOT_HTML_RIGHT_RE.match(text, p, min(ceil, p + 16))
        if hm:
            new_p = hm.end()
            trail_ws = 0
            while new_p < ceil and trail_ws < 4 and text[new_p].isspace():
                new_p += 1
                trail_ws += 1
            return new_p

    return None


def _consume_obf_local_atom_left(text: str, pos: int, floor: int) -> int:
    """Greedily scan a single local-part atom leftwards from `pos` down to `floor`,
    stopping cleanly before `%2e`/`%252e`/`%40`/`%2540` and HTML dot entities."""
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
        if ch in _OBF_LOCAL_CHARS:
            p -= 1
            continue
        if ch == "%":
            # Bare `%` (not starting %2e/%252e/%40/%2540) allowed in local-part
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
    blocked_spans: list[tuple[int, int]] = (),
) -> list[tuple[int, int]]:
    """Run the pairwise-disjoint O(N) anchor scan over `anchors` (skipping any
    anchor overlapping `blocked_spans` and clamping at `blocked_spans` boundaries)."""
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
        lp = at_s
        ws_cnt = 0
        while lp > left_floor and ws_cnt < 4 and text[lp - 1].isspace():
            lp -= 1
            ws_cnt += 1
        # Consume optional trailing dot-separators immediately before AT-anchor
        # (e.g. `bob . [at] example.org`, `bob [dot] [at] example.org`, `bob.. [at] ...`)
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
        # Unlimited dot-separated local-part segments (consuming repeated obf dots!)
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
                # Leading dots before local-part (e.g. `...bob [at] ...`): stop cleanly at `bob`
                break
            local_start = next_atom_s

        # ── Right scan: domain labels + TLD ──────────────────────────────
        rp = at_e
        ws_cnt = 0
        while rp < right_ceil and ws_cnt < 4 and text[rp].isspace():
            rp += 1
            ws_cnt += 1
        # Optional leading dot-separator immediately after AT-anchor
        while rp < right_ceil:
            d_next = _consume_obf_dot_right(
                text, rp, right_ceil, allow_trailing_space_after_plain_dot=True
            )
            if d_next is None or d_next <= rp:
                break
            rp = d_next

        lbl_start = rp
        while rp < right_ceil and text[rp] in _OBF_DOMAIN_CHARS:
            rp += 1
        if rp == lbl_start:
            continue

        best_end: int | None = None
        # Unlimited domain labels (consuming repeated obf dots!)
        while rp < right_ceil:
            d_pos = rp
            while d_pos < right_ceil:
                d_next = _consume_obf_dot_right(
                    text,
                    d_pos,
                    right_ceil,
                    allow_trailing_space_after_plain_dot=False,
                )
                if d_next is None or d_next <= d_pos:
                    break
                d_pos = d_next
            if d_pos == rp:
                break
            lbl_s = d_pos
            lbl_e = lbl_s
            while lbl_e < right_ceil and text[lbl_e] in _OBF_DOMAIN_CHARS:
                lbl_e += 1
            if lbl_e == lbl_s:
                break
            rp = lbl_e
            # Match `_EMAIL_RE` TLD semantics: 2+ leading ASCII letters `[A-Za-z]{2,}`,
            # never rejecting adjacent non-Latin scripts (`orgです`, `orgконец`) or
            # suffixes (`org_notes`, `org123`, `org-1`).
            alpha_end = lbl_s
            while alpha_end < lbl_e and text[alpha_end].isascii() and text[alpha_end].isalpha():
                alpha_end += 1
            if alpha_end - lbl_s >= 2:
                best_end = lbl_e

        if best_end is not None:
            spans.append((local_start, best_end))
            last_end = best_end

    return spans


def _scan_obfuscated_email_spans(text: str) -> list[tuple[int, int]]:
    """2-stage O(N) anchor-driven linear scanner for obfuscated emails.

    Pass 1 scans ONLY explicit AT-anchors (`[at]`, `(at)`, `{at}`, `<at>`, `【at】`,
    `@`, `%40`, `%2540`, `&#64;`, `&#x40;`), collapsing consecutive explicit AT
    runs (e.g. `bob [at] [at] example [dot] org`) so bare-word `at` (e.g. Austrian
    `.at` TLD or `at` subdomain/local segment) can NEVER clamp explicit anchors.
    Pass 2 scans bare-word `(?<=\\s)at(?=\\s)` anchors strictly outside Pass-1 spans
    (skipping `at` tokens immediately preceded by an obfuscated dot separator so
    `bob at example dot at ` matches cleanly). Total runtime is strict O(N).
    """
    if not text:
        return []

    # Pass 1: Explicit AT-anchors (collapse consecutive whitespace-separated explicit ATs)
    explicit_anchors: list[tuple[int, int]] = []
    for m in _OBF_AT_EXPLICIT_ANCHOR_RE.finditer(text):
        ms, me = m.start(), m.end()
        if explicit_anchors:
            prev_s, prev_e = explicit_anchors[-1]
            gap = text[prev_e:ms]
            if len(gap) <= 4 and (not gap or gap.isspace()):
                explicit_anchors[-1] = (prev_s, me)
                continue
        explicit_anchors.append((ms, me))

    pass1_spans = _scan_obf_email_anchors(text, explicit_anchors)

    # Pass 2: Bare-word `at` anchors strictly outside Pass-1 spans
    word_anchors: list[tuple[int, int]] = []
    if "at" in text.lower():
        for m in _OBF_AT_WORD_ANCHOR_RE.finditer(text):
            ms, me = m.start(), m.end()
            # A bare-word `at` immediately preceded by an obfuscated dot separator
            # (e.g. `bob at example dot at `) is a domain/TLD label, not an AT-anchor.
            if _consume_obf_dot_left(text, ms, max(0, ms - 24)) is not None:
                continue
            word_anchors.append((ms, me))

    if not word_anchors:
        return pass1_spans
    pass2_spans = _scan_obf_email_anchors(text, word_anchors, blocked_spans=pass1_spans)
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
    """Drop-in O(N) linear scanner replacing `_OBFUSCATED_EMAIL_RE`."""

    def finditer(self, text: str):
        for s, e in _scan_obfuscated_email_spans(text):
            yield _LinearSpanMatch(text, s, e)

    def findall(self, text: str) -> list[str]:
        return [text[s:e] for s, e in _scan_obfuscated_email_spans(text)]

    def search(self, text: str) -> _LinearSpanMatch | None:
        spans = _scan_obfuscated_email_spans(text)
        return _LinearSpanMatch(text, spans[0][0], spans[0][1]) if spans else None


_OBFUSCATED_EMAIL_RE = _LinearObfuscatedEmailScanner()


# ── 2-Stage O(N) Canonical Linear Phone Scanner ──────────────────────────────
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
    """Try to lex ONE phone atom at `pos` in C-speed O(len(atom)) with zero backtracking."""
    if pos >= n:
        return None
    if folded[pos].isdigit():
        dm = _PLAIN_DIGITS_RE.match(folded, pos)
        if dm is not None:
            return _PhoneAtom(pos, dm.end(), dm.group(0), "plain", False, sep_before)
    m = _PHONE_LEX_RE.match(folded, pos)
    if m is None:
        return None
    end = m.end()
    kind = m.lastgroup
    if kind == "plain":
        return _PhoneAtom(pos, end, m.group(0), "plain", False, sep_before)
    if kind == "paren":
        raw_d = m.group("paren_d")
        if ("." in raw_d or "-" in raw_d or ":" in raw_d) and _NON_PHONE_BENIGN_RE.fullmatch(raw_d):
            return None
        digits = raw_d if raw_d.isdigit() else "".join(c for c in raw_d if c.isdigit())
        return _PhoneAtom(pos, end, digits, "paren", False, sep_before)
    if kind == "plus":
        return _PhoneAtom(pos, end, m.group("plus_d"), "plus_plain", True, sep_before)
    if kind == "paren_plus":
        raw_d = m.group("paren_plus_d")
        digits = raw_d if raw_d.isdigit() else "".join(c for c in raw_d if c.isdigit())
        return _PhoneAtom(pos, end, digits, "paren_plus", True, sep_before)
    if kind == "nested_paren":
        raw_d = m.group("nested_paren_d")
        has_p = raw_d.startswith("+")
        digits = raw_d if raw_d.isdigit() else "".join(c for c in raw_d if c.isdigit())
        return _PhoneAtom(pos, end, digits, "paren_plus" if has_p else "paren", has_p, sep_before)
    if kind == "pplus":
        raw_d = m.group("pplus_d")
        digits = raw_d if raw_d.isdigit() else "".join(c for c in raw_d if c.isdigit())
        return _PhoneAtom(pos, end, digits, "paren_plus", True, sep_before)
    if kind == "bracket":
        raw_d = m.group("bracket_d")
        has_p = raw_d.startswith("+")
        if not has_p and ("." in raw_d or "-" in raw_d or ":" in raw_d) and _NON_PHONE_BENIGN_RE.fullmatch(raw_d):
            return None
        digits = raw_d if raw_d.isdigit() else "".join(c for c in raw_d if c.isdigit())
        return _PhoneAtom(pos, end, digits, "paren_plus" if has_p else "paren", has_p, sep_before)
    return _PhoneAtom(pos, end, m.group("pct_d"), "pct_plus", True, sep_before)


def _is_valid_phone_atoms(atoms: list[_PhoneAtom], folded: str = "") -> bool:
    """Stage-2 canonical predicate deciding whether a lexed atom run is a phone."""
    if not atoms:
        return False
    digits = "".join(a.digits for a in atoms)
    n_digits = len(digits)
    if n_digits < 7:
        return False
    n_atoms = len(atoms)
    has_plus = atoms[0].has_plus_prefix
    has_paren = any(a.kind in ("paren", "paren_plus") for a in atoms)
    single_digit_parens = sum(1 for a in atoms if a.kind == "paren" and len(a.digits) == 1)

    # Rule 1: Explicit international `+` / `(+CC)` / `%2B`
    if has_plus:
        if n_digits >= 8:
            return True
        if atoms[0].kind == "pct_plus" and n_digits >= 7 and digits[0] != "0":
            return True
        return False

    # Rule 2: Explicit international exit code `00` or `011`
    if digits.startswith("00") and n_digits >= 10 and digits[2] != "0":
        return True
    if digits.startswith("011") and n_digits >= 10 and digits[3] != "0":
        return True

    # Rule 3: Fictional local 7-digit NANP `555-01xx` (any separators/parens/spacing)
    #         or spaced 3-4 with explicit punctuation separator (`d d d - d d d d`)
    if n_digits == 7:
        if digits.startswith("55501"):
            return True
        if (
            n_atoms == 7
            and all(len(a.digits) == 1 for a in atoms)
            and atoms[3].sep_before.strip() != ""
        ):
            return True
        return False

    # Rule 4: Obfuscated parenthesized single-digit runs or single-digit separated runs
    if single_digit_parens >= 3 and n_digits >= 10:
        return True
    if n_digits >= 10 and sum(1 for a in atoms if len(a.digits) == 1) >= 8:
        return True

    # Rule 5: Parenthesized area/group phone shapes (multi-paren, trunk-0, intl CC+paren,
    #         Brazil `(<2d>) <5d>-<4d>`, UK/DE/CH `(0xx) ...`, NANP `(201) ...`,
    #         multi-group `(020 7946) 0188`, `(01.42.68) 53.00`, `(201-794) 0188`)
    if has_paren:
        if n_atoms == 1 and folded and atoms[0].kind == "paren":
            # Guard benign parenthesized IPv4/date literals like `(192.168.10.20)`
            inner = folded[atoms[0].start + 1:atoms[0].end - 1].strip()
            if _NON_PHONE_BENIGN_RE.fullmatch(inner):
                return False
        if n_digits >= 10:
            return True
        if n_digits >= 8 and digits[0] == "0" and digits[1] != "0":
            return True
        return False

    # Rule 6: National leading-0 phones (no `+`, no parens)
    if digits[0] == "0" and digits[1] != "0":
        if n_atoms == 1:
            return 10 <= n_digits <= 12
        if n_digits >= 9:
            return True
        if n_digits == 8:
            # Guard DD-MM-YYYY / MM-DD-YYYY calendar dates (`01-02-2026`)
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

    # Any remaining 0-prefixed run (e.g. `00000000-...` non-hex UUIDs) is not a phone.
    if digits[0] == "0":
        return False

    # Rule 7: Non-zero national & NANP phones (no `+`, no parens)
    if n_atoms == 1:
        if n_digits == 10 and digits[0] in "23456789":
            return True
        if n_digits == 11 and digits[0] == "1" and digits[1] in "23456789":
            return True
        return False

    # Separated non-zero 10+ digit phones (`3-3-4`, `1-3-3-4`, `3-7`, `5-5`,
    # `3+4+4`, `2+4+4`, `2+5+4`, bare `CC ...`, etc.). IPv4/dates/UUIDs are
    # already excluded in Stage 1.
    if n_digits >= 10:
        # Extra IPv4 guard in case an IPv4 was adjacent to a separator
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
    return False


def _split_glued_phone_run(run: list[_PhoneAtom]) -> list[list[_PhoneAtom]]:
    """Split two complete phones glued directly at a multi-digit area paren
    (e.g. `201-555-0100(201)794-0188`, total > 18 digits) without ever splitting
    single compound international/trunk-zero numbers (`+44(0)(201)555-0100`,
    `0044(0)(201)555-0100`, `01144(0)(201)555-0100`, `(201)(555)(0199)`)."""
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
    # Fail-closed invariant: only commit a split when EVERY resulting sub-run is
    # itself a valid phone (never drop an invalid prefix like `44207946(0)` and
    # expose a requester's local digits in `44207946(0)(201)555-0100`!).
    if len(parts) > 1 and all(_is_valid_phone_atoms(part) for part in parts):
        return parts
    return [run]


def _scan_phone_spans_with_core(
    folded: str,
    safe_spans: tuple[tuple[int, int], ...],
) -> list[tuple[int, int, int, int]]:
    """2-stage O(N) canonical linear phone scanner returning
    `(exp_start, exp_end, core_start, core_end)` tuples.

    Stage 1 lexes `folded` in a single left-to-right pass into maximal phone-atom
    runs (jumping over non-phone text at C speed, skipping UUIDs/digests/ISO
    timestamps in `safe_spans`, and skipping standalone calendar dates, clock
    times, and IPv4 addresses outside explicit `+`/`00`/`011` runs).
    Stage 2 validates each run with deterministic rules and emits disjoint, sorted
    spans with tight outer attachment (`;ext=...`, trailing non-wrapper suffix)
    and zero backtracking.
    """
    n = len(folded)
    if n < 7 or not _DIGIT_RE.search(folded):
        return []
    benign_spans = tuple((m.start(), m.end()) for m in _NON_PHONE_BENIGN_RE.finditer(folded))
    n_safe = len(safe_spans)
    n_benign = len(benign_spans)
    safe_idx = 0
    benign_idx = 0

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

    def _in_benign(pos: int) -> int | None:
        nonlocal benign_idx
        while benign_idx < n_benign and benign_spans[benign_idx][1] <= pos:
            benign_idx += 1
        if benign_idx < n_benign and benign_spans[benign_idx][0] <= pos < benign_spans[benign_idx][1]:
            return benign_spans[benign_idx][1]
        return None

    def _run_is_explicit_intl() -> bool:
        if not cur_run:
            return False
        if cur_run[0].has_plus_prefix:
            return True
        d0 = cur_run[0].digits
        return d0.startswith(("00", "011"))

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
        if not _run_is_explicit_intl():
            benign_end = _in_benign(i)
            if benign_end is not None:
                _flush_run()
                i = benign_end
                continue

        atom = _try_lex_phone_atom(folded, i, n, sep_before="")
        if atom is None:
            _flush_run()
            i += 1
            continue

        # If starting a new explicit +/%2B/(+CC) atom while a run is open, split first
        if atom.has_plus_prefix and cur_run:
            _flush_run()
        cur_run.append(atom)
        i = atom.end

        # Continue greedily within the same run across 0..4 phone separators
        while i < n:
            sep_m = _PHONE_SEP_RE.match(folded, i)
            sep_end = sep_m.end() if sep_m is not None else i
            sep_str = folded[i:sep_end]

            # Check safe/benign spans at sep_end before attempting next atom.
            # Inside an active phone run, only yield to a benign date/time/IPv4
            # span when `cur_run` is a standalone single-digit list marker like
            # `(1) ` or `(2) ` — never abort `(201) 2026-01-15`, `01-2026-01-15`,
            # `(201) 12:34-5678`, `201 12:34 5678`, `0207 12:34:56`, or `(201) 10.20.30.40`.
            if _in_safe(sep_end) is not None:
                _flush_run()
                i = sep_end
                break
            is_list_marker_prefix = (
                len(cur_run) == 1
                and cur_run[0].kind == "paren"
                and len(cur_run[0].digits) == 1
                and bool(sep_str)
                and sep_str.isspace()
            )
            if is_list_marker_prefix and _in_benign(sep_end) is not None:
                _flush_run()
                i = sep_end
                break

            # Zero-length separator only connects when at least one side is parenthesized/bracketed
            if not sep_str:
                prev_is_paren = cur_run[-1].kind in ("paren", "paren_plus")
                next_is_paren = sep_end < n and folded[sep_end] in ("(", "[")
                if not (prev_is_paren or next_is_paren):
                    _flush_run()
                    break

            next_atom = _try_lex_phone_atom(folded, sep_end, n, sep_before=sep_str)
            if next_atom is None or next_atom.has_plus_prefix:
                _flush_run()
                # Advance past pure separator chars (none can start a phone atom)
                i = sep_end
                break

            cur_run.append(next_atom)
            i = next_atom.end

    _flush_run()

    # Stage 2: Normalize, split glued multi-paren runs, validate, and attach tight suffixes
    out_spans: list[tuple[int, int, int, int]] = []
    for run in raw_runs:
        # Drop letter-glued single `1` before area paren (`Ref1(201)794-0188` -> preserve `Ref1`)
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

        for sub in _split_glued_phone_run(run):
            if not _is_valid_phone_atoms(sub, folded):
                continue
            core_s = sub[0].start
            core_e = sub[-1].end
            s, e = core_s, core_e
            # Attach immediately following non-whitespace non-wrapper phone suffix
            # (e.g. `call555-0142a`, `201-555-0141/secret`, `2015550188Z`), stopping
            # cleanly at `(`, whitespace, and outer wrappers.
            while (
                e < n
                and not folded[e].isspace()
                and folded[e] not in _RIGHT_WRAPPERS
                and folded[e] not in "([{<\"'"
            ):
                e += 1
            # Consume trailing `;ext=...` parameters attached directly
            while e < n and folded[e] == ";":
                ext_m = _PHONE_EXT_RE.match(folded, e)
                if not ext_m:
                    break
                e = ext_m.end()
            if out_spans and s < out_spans[-1][1]:
                prev = out_spans[-1]
                out_spans[-1] = (prev[0], max(prev[1], e), prev[2], max(prev[3], core_e))
            else:
                out_spans.append((s, e, core_s, core_e))

    return out_spans


def _scan_phone_spans(
    folded: str,
    safe_spans: tuple[tuple[int, int], ...],
) -> list[tuple[int, int]]:
    """Return disjoint `(start, end)` spans of all phones in `folded` (strict O(N))."""
    return [(s, e) for s, e, _, _ in _scan_phone_spans_with_core(folded, safe_spans)]

#: Patterns for span-preserving percent and HTML entity decoding (Finding 5 + P1-1).
_PCT_RUN_RE = re.compile(r"(?:%[0-9A-Fa-f]{2})+")
_HTML_ENTITY_RE = re.compile(
    r"&(?:#0*(?:[1-9][0-9]{0,6}|0);?|#[xX]0*(?:[1-9A-Fa-f][0-9A-Fa-f]{0,5}|0);?|[A-Za-z][A-Za-z0-9]{1,31};?)"
)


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


class DirectFulfillmentNotEligibleError(SubjectAccessError):
    """Institution has not refused, stalled past deadline, or become unavailable."""

    def __init__(self, reason_code: str):
        self.reason_code = reason_code
        super().__init__(
            f"Libration-direct subject-access fulfillment refused ({reason_code})"
        )


class OwnershipVerificationError(SubjectAccessError):
    """Requester ownership or tenant binding could not be verified."""


class ReplayDigestMismatchError(SubjectAccessError):
    """Re-assembled replay bundle diverged from the recorded durable bundle_sha256."""


class CausalTimestampError(SubjectAccessError, ValueError):
    """Fulfillment timestamp violates causal ordering against request creation."""


# ── Helpers: tenant, clocks, Unicode spoofing, canonical identity ────────────
def canonical_tenant_id(tenant_id: Any) -> str:
    """Return canonical lowercase UUID string for a tenant id, or raise ValueError."""
    if not isinstance(tenant_id, (str, uuid.UUID)):
        raise ValueError("tenant_id must be a UUID")
    try:
        return str(uuid.UUID(str(tenant_id)))
    except (ValueError, AttributeError, TypeError) as exc:
        raise ValueError("tenant_id is not a valid UUID") from exc


def _canonical_uuid(value: Any, *, label: str) -> str:
    if not isinstance(value, (str, uuid.UUID)):
        raise ValueError(f"{label} must be a UUID")
    try:
        return str(uuid.UUID(str(value)))
    except (ValueError, AttributeError, TypeError) as exc:
        raise ValueError(f"{label} is not a valid UUID") from exc


def _require_aware_datetime(value: datetime, *, label: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{label} must be a timezone-aware datetime")
    return value


def _validate_direct_actor(fulfilled_by: str) -> str:
    if not isinstance(fulfilled_by, str) or not _DIRECT_ACTOR_RE.fullmatch(fulfilled_by):
        raise ValueError(
            "fulfilled_by must match 'libration-direct:<actor>' (1..64 safe ASCII chars)"
        )
    return fulfilled_by


def _validate_commitment_key(key: bytes) -> bytes:
    if not isinstance(key, (bytes, bytearray)) or len(key) < 16:
        raise ValueError("commitment_key must be bytes of at least 16 bytes")
    return bytes(key)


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
    if cat in ("Cf", "Co"):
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
    """Strip non-whitespace Cc/Cf/invisible spoofing chars and Unicode combining/
    enclosing marks (`Mn`, `Mc`, `Me`, `Cf`), apply NFKC, and drop any remaining
    invisible/combining marks."""
    if text.isascii():
        return _ASCII_CTRL_SPOOF_RE.sub("", text)

    def _drop(ch: str) -> bool:
        return (
            _is_invisible_spoof_char(ch)
            or unicodedata.category(ch) in _COMBINING_OR_FORMAT_CATEGORIES
        )

    pre = "".join(ch for ch in text if not _drop(ch)) if any(_drop(ch) for ch in text) else text
    if not pre.isascii():
        pre = pre.translate(_PUNCTUATED_UNICODE_DIGIT_TRANS)
    normalized = unicodedata.normalize("NFKC", pre)
    if not any(_drop(ch) for ch in normalized):
        return normalized
    return "".join(ch for ch in normalized if not _drop(ch))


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


def _decode_with_span_map(
    text: str,
    *,
    max_rounds: int = 32,
) -> tuple[str, list[tuple[int, int]]]:
    """Iteratively decode percent-escapes, HTML5 named/leading-zero numeric
    entities (with or without trailing semicolon), and NFKD+combining-mark/Cc/
    `Mn`/`Mc`/`Me`/`Cf` stripping INSIDE each round (up to convergence or
    `max_rounds`, with bounded length guard) while preserving exact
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
        # Pass A: Percent-decoding (%XX), ASCII bytes 1-to-1 and UTF-8 multi-byte runs grouped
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

        # Pass B: HTML5 named and leading-zero numeric entities (with or without ';')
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

        # Pass C (inside round): strip invisible/Cc spoof chars and NFKD Mn combining
        # marks so HTML-encoded ZWSP smuggled inside another entity (e.g.
        # `&com&#x200b;mat;`) collapses before the next decode round.
        if not (cur_text.isascii() and not _ASCII_CTRL_SPOOF_RE.search(cur_text)):
            strip_changed = False
            step_chars: list[str] = []
            step_spans: list[tuple[int, int]] = []
            for ch, sp in zip(cur_text, span_map):
                if _is_invisible_spoof_char(ch):
                    strip_changed = True
                    continue
                if ch.isascii():
                    step_chars.append(ch)
                    step_spans.append(sp)
                    continue
                folded_digit = _PUNCTUATED_UNICODE_DIGIT_TRANS.get(ord(ch))
                if folded_digit is not None:
                    strip_changed = True
                    step_chars.append(folded_digit)
                    step_spans.append(sp)
                    continue
                decomp = unicodedata.normalize("NFKD", ch)
                emitted = [
                    c for c in decomp
                    if not _is_invisible_spoof_char(c)
                    and unicodedata.category(c) not in _COMBINING_OR_FORMAT_CATEGORIES
                ]
                if len(emitted) != 1 or emitted[0] != ch:
                    strip_changed = True
                for c in emitted:
                    step_chars.append(c)
                    step_spans.append(sp)
            if strip_changed:
                cur_text = "".join(step_chars)
                span_map = step_spans
                changed = True

        if not changed:
            break

    return cur_text, span_map


def _fold_unicode_digits(text: str) -> str:
    """Fold non-ASCII Unicode decimal digits 1-to-1 into ASCII '0'..'9',
    Unicode dashes (`U+2010..2015`, `U+2212`, etc.) 1-to-1 into ASCII '-',
    Unicode middle-dot separators (`U+00B7`, etc.) 1-to-1 into ASCII '.',
    and any whitespace character 1-to-1 into ASCII ' ' without shifting
    character indices."""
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
            d = unicodedata.digit(ch, None)
            if d is not None:
                trans[cp] = str(d)
    return text.translate(trans) if trans else text


def _safe_token_spans(text: str) -> tuple[tuple[int, int], ...]:
    """Return spans of genuine UUIDs, 32+-char hex digests, and ISO timestamps
    that must not be mistaken for phone numbers."""
    return tuple((m.start(), m.end()) for m in _SAFE_TOKEN_RE.finditer(text))


def _iso_timestamp_spans(text: str) -> tuple[tuple[int, int], ...]:
    """Return spans of genuine ISO-8601 timestamps so short numeric third-party
    refs (e.g. `2026`) do not corrupt `received_at` / `recorded_at` timestamps."""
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


def _canonicalize_phone_digits(raw_phone: str) -> str | None:
    """Normalize a phone string (after scheme stripping) to canonical form, or None."""
    text = raw_phone.strip()
    if text.lower().startswith("%2b"):
        text = "+" + text[3:]
    # Normalize parenthesized international country code `(+44) 20 ...` -> `+44 20 ...`
    paren_cc = _PAREN_CC_PREFIX_RE.match(text)
    if paren_cc:
        text = "+" + paren_cc.group(1) + paren_cc.group(2)
    has_plus = text.startswith("+")
    body = text[1:] if has_plus else text
    # Fold Unicode dash/dot separators to ASCII '-' / '.' while preserving ASCII-digit gate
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
    # Only ASCII digits and standard phone punctuation allowed in phone canonicalization
    if any(not (c.isascii() and (c.isdigit() or c in " -()./_:")) for c in body):
        return None
    digits = "".join(c for c in body if c.isdigit())
    if not digits:
        return None
    if has_plus:
        if 8 <= len(digits) <= 15:
            return "+" + digits
        return None
    # Local 7-digit NANP fictional range 55501xx
    if len(digits) == 7 and digits.startswith("55501"):
        return digits
    # 10-digit NANP
    if len(digits) == 10 and digits[0] in "23456789":
        return "+1" + digits
    # 11-digit NANP with leading 1
    if len(digits) == 11 and digits[0] == "1" and digits[1] in "23456789":
        return "+" + digits
    # 00-prefixed international
    if digits.startswith("00") and 10 <= len(digits) <= 17:
        return "+" + digits[2:]
    # 011-prefixed international (NANP exit code)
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
    """Canonicalize an email, phone number, or handle/person_ref fail-closed.

    Applies NFKC normalization and ASCII space strip after rejecting
    invisible, control, bidi override, Mongolian FVS, Braille blank, Hangul
    filler, Default_Ignorable `Mn` (`U+034F`, `U+17B4`, `U+17B5`, `U+1D159`),
    and non-ASCII whitespace characters both before and after NFKC.
    Emails are casefolded; `handle:` / `member_ref` identifiers preserve exact
    case (matching PostgreSQL's binary `^[!-~]{1,64}$` equality).
    Returns a kind-namespaced canonical string (`email:...`, `phone:...`, or
    `handle:...`) so distinct identity classes never collide.
    """
    if not isinstance(raw, str):
        raise InvalidIdentityError("identity must be a string")
    if not raw or len(raw) > _MAX_IDENTITY_LENGTH:
        raise InvalidIdentityError("identity is empty or exceeds length bound")
    if _has_forbidden_identity_char(raw):
        raise InvalidIdentityError("identity contains forbidden invisible or control characters")

    if raw.isascii():
        normalized = raw
    else:
        normalized = unicodedata.normalize("NFKC", raw)
        if _has_forbidden_identity_char(normalized):
            raise InvalidIdentityError("normalized identity contains forbidden characters")

    stripped = normalized.strip(" ")
    if not stripped or len(stripped) > _MAX_IDENTITY_LENGTH:
        raise InvalidIdentityError("identity is blank after normalization")

    low = stripped.casefold()
    if kind is not None and kind not in ("email", "phone", "handle"):
        raise InvalidIdentityError("unknown identity kind")

    # Strip explicit URI schemes before classification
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
        if " " in body or body.count("@") != 1:
            raise InvalidIdentityError("malformed email identity")
        local, domain = body.casefold().split("@", 1)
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

    # handle / person_ref — case-sensitive (exact match with PostgreSQL `^[!-~]{1,64}$`),
    # preserving leading '@' (e.g. `@alice` != `alice`) and permitting EPPN handles
    # containing '@' (e.g. `alice.sso@example.edu`).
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
        # Precompute schema-valid handles that start/end with outer wrapper chars
        # (e.g. `alice@campus!`, `[alice@campus]`) or carry percent/HTML encodings
        # (`alice%40campus`, `alice&#64;campus`) for O(1) exact whole-token checks.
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
        """Return a new `RequesterIdentity` adding derived handles (e.g.,
        `reporter-of:<own_report_id>`) without altering `stable_member_ref`."""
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
        """True iff `candidate` canonically matches one of the requester's own identities.

        Strictly exact on `handle:` ownership (`handle:alice` NEVER matches distinct
        `handle:@alice`, and vice versa).
        """
        if not self._has_phones and kind == "phone":
            # Fast-path when requester has no phone refs: only check exact handle match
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
        # A numeric `member_ref` (10-digit campus ID) or EPPN `member_ref`
        # (`alice.sso@example.edu`) is stored under `handle:<exact>` when loaded
        # from `spine.memberships`/`member_sign_ins`, whereas `kind=None` infers
        # `phone:` or `email:`. Check the exact `handle:` namespace too whenever
        # `candidate` is not a dialling URI.
        if isinstance(candidate, str) and kind in (None, "email", "phone"):
            cand_low = candidate.strip(" ").lower()
            if not cand_low.startswith(("mailto:", "tel:", "sms:", "callto:")):
                h = _try_canonical_identity(candidate, kind="handle")
                if h is not None and h in self.canonical_refs:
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


# ── Part A: Deterministic Third-Party Redaction & Fail-Closed Verifier ───────
def _predecode_semicolonless_email_entities(span: str) -> str:
    text = _SEMICOLONLESS_AT_ENTITY_RE.sub("@", span)
    text = _SEMICOLONLESS_DOT_ENTITY_RE.sub(".", text)
    return text


def _canonicalize_obfuscated_email(span: str) -> str | None:
    text = _safe_html_unescape(urllib.parse.unquote(urllib.parse.unquote(_predecode_semicolonless_email_entities(span))))
    text = _OBF_AT_SUB_RE.sub("@", text)
    text = _OBF_DOT_SUB_RE.sub(".", text)
    text = _UNICODE_DOT_SUB_RE.sub(".", text)
    text = _WS_SUB_RE.sub("", text)
    return _try_canonical_identity(text.strip(), kind="email")


def _canonicalize_pct_email(span: str) -> str | None:
    decoded = _safe_html_unescape(urllib.parse.unquote(urllib.parse.unquote(_predecode_semicolonless_email_entities(span))))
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
    return tuple(sorted(tokens, key=lambda s: (-len(s), s.casefold())))


def _whole_token_span(
    text: str,
    start: int,
    end: int,
    *,
    requester: RequesterIdentity | None = None,
) -> tuple[int, int]:
    """Expand `(start, end)` to the whole surrounding non-whitespace token,
    trimming ONLY outer punctuation/quote wrappers (preserving internal
    punctuation like `!extra`, `/secret`, `;ext=99`, preserving a trailing
    `:` when the match itself is a bare dialling URI scheme like `mailto:`,
    and preserving exact schema-valid requester handles that begin/end with
    wrapper characters such as `alice@campus!` or `[alice@campus]`)."""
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


def _is_own_decoded_span(
    part: str,
    span_map: list[tuple[int, int]],
    ds: int,
    de: int,
    requester: RequesterIdentity,
) -> bool:
    """True iff the original non-whitespace token in `part` backing decoded span
    `[ds, de)` is an exact whole-token match of one of `requester`'s own handles
    (e.g. schema-valid `alice%40campus`, `alice&#64;campus`, `alice%40campus!`)."""
    if ds >= de or de > len(span_map):
        return False
    os_i, oe_i = span_map[ds][0], span_map[de - 1][1]
    if os_i >= oe_i or oe_i > len(part):
        return False
    ws, we = _whole_token_span(part, os_i, oe_i, requester=requester)
    return ws < we and requester.matches(part[ws:we], kind="handle")


def _mask_own_encoded_handles_in_raw(text: str, requester: RequesterIdentity) -> str:
    """Replace exact whole-token occurrences of `requester`'s own schema-valid
    encoded handles (`alice%40campus`, `alice&#64;campus`, etc.) in `text` with
    a neutral placeholder before decoded-view verification, so percent/HTML
    decoding of the requester's own handle cannot trigger false `stray_at`
    crashes while any third-party or smuggled token (`bob%40campus`,
    `alice%40campus.evil`) remains untouched and fails closed."""
    if not requester._encoded_handles or not text:
        return text
    n = len(text)
    chunks: list[str] = []
    cursor = 0
    changed = False
    i = 0
    while i < n:
        if text[i].isspace():
            i += 1
            continue
        tok_s = i
        while i < n and not text[i].isspace():
            i += 1
        tok_e = i
        ws, we = _whole_token_span(text, tok_s, tok_e, requester=requester)
        if ws < we and text[ws:we] in requester._encoded_handles:
            chunks.append(text[cursor:ws])
            chunks.append(" \ue004 ")
            cursor = we
            changed = True
    if not changed:
        return text
    chunks.append(text[cursor:])
    return "".join(chunks)


def _may_contain_obfuscated_email(text: str) -> bool:
    """O(N) C-level substring pre-gate: every match of `_OBFUSCATED_EMAIL_RE`
    must contain `_OBF_AT` (`@`, case-insensitive `at`, `%40`, `%2540`, or `&#`)."""
    if "@" in text or "%40" in text or "%2540" in text or "&#" in text:
        return True
    return "at" in text.lower()


def _own_obfuscated_email_spans(text: str, requester: RequesterIdentity) -> tuple[tuple[int, int], ...]:
    """Return sorted disjoint spans in `text` that are exact obfuscated spellings
    of `requester`'s own email (strict O(N) via monotonic `last_end`)."""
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
    """Compile an identifier-bounded regex for a known third-party ref.

    Uses ASCII identifier boundaries (`[A-Za-z0-9_]`) — NEVER sentence `.`, `:`,
    or `/` — so e.g. `usr.1` never corrupts `usr.10`, while sentence-final
    `bob.smith.`, `bob.smith:`, `folder/bob.smith`, `sso:bob.`, and
    `ref:reporter-of:<id>` are all matched and redacted cleanly.
    """
    folded = _fold_unicode_dashes(ref)
    left = r"(?<![A-Za-z0-9_])" if folded and (folded[0].isalnum() or folded[0] == "_") else ""
    right = r"(?![A-Za-z0-9_])" if folded and (folded[-1].isalnum() or folded[-1] == "_") else ""
    return re.compile(f"{left}{re.escape(folded)}{right}", re.IGNORECASE)


def _is_contained_in_spans(spans: tuple[tuple[int, int], ...], start: int, end: int) -> bool:
    """True iff `(start, end)` is strictly contained inside a wider-or-equal span
    in sorted disjoint `spans` (O(log K))."""
    if not spans:
        return False
    idx = bisect_right(spans, (start, 1 << 62)) - 1
    return idx >= 0 and spans[idx][0] <= start and end <= spans[idx][1]


def _own_requester_spans(text: str, requester: RequesterIdentity) -> tuple[tuple[int, int], ...]:
    """Return all spans in `text` that are exact whole-token matches of the
    requester's own canonical identities (URIs, emails, phones, @handles, and
    exact bare handles on strict identifier boundaries excluding `[A-Za-z0-9_.\\-:/@]`)
    so known third-party refs that collide with a segment of the requester's own
    identity (e.g. third-party `jones` inside `alice.jones@example.edu`) NEVER
    corrupt the requester's own identity, while wider compound third-party handles
    (e.g. `member-alice-2`, `bob.alice`, `sso:alice`, `dept/alice`) are NEVER
    shielded by a narrower requester handle prefix/suffix."""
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

    if ":" in text:
        _collect(_DIALLING_URI_RE, match_kind=None)
    if "%40" in text or "%2540" in text or "&#" in text:
        _collect(_PCT_EMAIL_RE, match_kind="email", canonicalizer=_canonicalize_pct_email)
    if _may_contain_obfuscated_email(text):
        _collect(_OBFUSCATED_EMAIL_RE, match_kind="email", canonicalizer=_canonicalize_obfuscated_email)
    if "@" in text:
        _collect(_EMAIL_RE, match_kind="email")
    for s, e in _scan_phone_spans(folded_phone, phone_safe_spans):
        if s < e and requester.matches(text[s:e], kind="phone"):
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
    """Redact any `reporter-of:<uuid>` handle whose UUID does NOT belong to `requester`
    (even when the referenced report lives on another campus card and was never harvested)."""
    parts = text.split(REDACTION_MARKER) if REDACTION_MARKER in text else [text]
    new_parts: list[str] = []
    for part in parts:
        scan_text = _fold_unicode_dashes(part)
        hit_spans: list[tuple[int, int]] = []
        for m in _REPORTER_OF_UUID_RE.finditer(scan_text):
            if requester.matches(f"reporter-of:{m.group(1).lower()}"):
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
    """Redact known third-party refs (with Unicode dash folding and identifier
    boundaries) outside `REDACTION_MARKER` and outside the requester's own
    identity spans."""
    if not known_refs:
        return text
    parts = text.split(REDACTION_MARKER) if REDACTION_MARKER in text else [text]
    new_parts: list[str] = []
    for part in parts:
        own_spans = _own_requester_spans(part, requester)
        scan_text = _fold_unicode_dashes(part)
        iso_spans = _iso_timestamp_spans(scan_text)
        hit_spans: list[tuple[int, int]] = []
        for ref in known_refs:
            pat = _known_ref_regex(ref)
            for m in pat.finditer(scan_text):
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
    """Run all PII & known-ref detectors on the span-mapped decoded view
    (iterative percent-unquote + HTML5 named/numeric entity unescape + NFKD/Mn
    stripping) and redact any non-own original span cleanly back in `text`."""
    parts = text.split(REDACTION_MARKER) if REDACTION_MARKER in text else [text]
    new_parts: list[str] = []
    for part in parts:
        if not part:
            new_parts.append(part)
            continue
        decoded, span_map = _decode_with_span_map(part)
        if decoded == part or not decoded:
            new_parts.append(part)
            continue

        own_obf_spans = _own_obfuscated_email_spans(decoded, requester)
        own_req_spans = _own_requester_spans(decoded, requester)
        folded_dec_phone = _fold_unicode_digits(decoded)
        dec_safe_spans = _safe_token_spans(folded_dec_phone)
        orig_hits: list[tuple[int, int, str]] = []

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
                if not is_own and _is_own_decoded_span(part, span_map, ds, de, requester):
                    is_own = True
                if not is_own:
                    os_i, oe_i = span_map[ds][0], span_map[de - 1][1]
                    if os_i < oe_i:
                        orig_hits.append((os_i, oe_i, count_key))

        if ":" in decoded:
            _collect_decoded(_DIALLING_URI_RE, match_kind=None, count_key="dialling_uris_redacted")
        if _may_contain_obfuscated_email(decoded):
            _collect_decoded(
                _OBFUSCATED_EMAIL_RE,
                match_kind="email",
                count_key="emails_redacted",
                canonicalizer=_canonicalize_obfuscated_email,
            )
        if "@" in decoded:
            _collect_decoded(_EMAIL_RE, match_kind="email", count_key="emails_redacted")
        for ds, de in _scan_phone_spans(folded_dec_phone, dec_safe_spans):
            if ds >= de or de > len(span_map):
                continue
            dec_tok = decoded[ds:de]
            if not requester.matches(dec_tok, kind="phone") and not _is_own_decoded_span(
                part, span_map, ds, de, requester
            ):
                os_i, oe_i = span_map[ds][0], span_map[de - 1][1]
                if os_i < oe_i:
                    orig_hits.append((os_i, oe_i, "phones_redacted"))
        if "@" in decoded:
            _collect_decoded(_HANDLE_RE, match_kind="handle", count_key="handles_redacted")

        folded_dec = _fold_unicode_dashes(decoded)
        iso_dec_spans = _iso_timestamp_spans(folded_dec)
        for m in _REPORTER_OF_UUID_RE.finditer(folded_dec):
            ds, de = m.start(), m.end()
            if de > len(span_map):
                continue
            if requester.matches(f"reporter-of:{m.group(1).lower()}"):
                continue
            os_i, oe_i = span_map[ds][0], span_map[de - 1][1]
            if os_i < oe_i:
                orig_hits.append((os_i, oe_i, "known_third_party_refs_redacted"))
        for ref in known_refs:
            pat = _known_ref_regex(ref)
            for m in pat.finditer(folded_dec):
                ds, de = m.start(), m.end()
                if (
                    de > len(span_map)
                    or _is_contained_in_spans(own_req_spans, ds, de)
                    or _is_contained_in_spans(iso_dec_spans, ds, de)
                ):
                    continue
                if requester.matches(decoded[ds:de]) or _is_own_decoded_span(
                    part, span_map, ds, de, requester
                ):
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
) -> str:
    """Apply `pattern` outside `REDACTION_MARKER` with whole-token boundary checks
    and strict O(N) monotonic `last_end` advancement.

    Only preserves a match if the ENTIRE expanded surrounding token canonically
    matches `requester`; otherwise redacts the ENTIRE expanded span.
    """
    parts = text.split(REDACTION_MARKER) if REDACTION_MARKER in text else [text]
    new_parts: list[str] = []
    for part in parts:
        own_obf_spans = _own_obfuscated_email_spans(part, requester) if skip_own_obf_emails else ()
        spans: list[tuple[int, int]] = []
        last_end = 0
        for m in pattern.finditer(part):
            if m.end() <= last_end:
                continue
            if skip_own_obf_emails and _is_inside_safe_token(own_obf_spans, m.start(), m.end()):
                continue
            s, e = _whole_token_span(part, m.start(), m.end(), requester=requester)
            last_end = max(last_end, e)
            if s >= e:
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
            # Preserve ONLY if the exact raw (unfolded) whole token matches requester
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
    """Apply the 2-stage O(N) canonical linear phone scanner outside `REDACTION_MARKER`."""
    parts = text.split(REDACTION_MARKER) if REDACTION_MARKER in text else [text]
    new_parts: list[str] = []
    for part in parts:
        folded = _fold_unicode_digits(part)
        safe_spans = _safe_token_spans(folded)
        spans = _scan_phone_spans(folded, safe_spans)
        if not spans:
            new_parts.append(part)
            continue
        out_chunks: list[str] = []
        cursor = 0
        for s, e in spans:
            out_chunks.append(part[cursor:s])
            raw_token = part[s:e]
            if requester.matches(raw_token, kind="phone"):
                out_chunks.append(raw_token)
            else:
                counts["phones_redacted"] += 1
                out_chunks.append(REDACTION_MARKER)
            cursor = e
        out_chunks.append(part[cursor:])
        new_parts.append("".join(out_chunks))
    return REDACTION_MARKER.join(new_parts)


def _collapse_redaction_markers(
    text: str,
    *,
    drop_adjacent_space: bool = False,
) -> tuple[str, list[tuple[int, int]], list[tuple[int, int]]]:
    """Group contiguous runs `[run_start, run_end)` of 1+ adjacent
    `REDACTION_MARKER`s and collapse a run iff at least one flanking character
    is non-whitespace (`(run_start > 0 and not text[run_start - 1].isspace())`
    or `(run_end < len(text) and not text[run_end].isspace())`).

    When `drop_adjacent_space=True`, a one-sided horizontal space immediately
    adjacent to a bridge-attached marker run is also collapsed (excluding
    benign sentence/clause punctuation followed by whitespace/end on the right)
    so marker-split phones/domains like `bob@exam[REDACTED_THIRD_PARTY] ple.edu`
    and `201-55 [REDACTED_THIRD_PARTY]5-0188` leave zero fragments."""
    collapsed_chars: list[str] = []
    span_map: list[tuple[int, int]] = []
    marker_spans: list[tuple[int, int]] = []
    mlen = len(REDACTION_MARKER)
    i = 0
    n = len(text)
    while i < n:
        if text.startswith(REDACTION_MARKER, i):
            run_start = i
            while i < n and text.startswith(REDACTION_MARKER, i):
                i += mlen
            run_end = i
            left_attached = run_start > 0 and not text[run_start - 1].isspace()
            right_attached = run_end < n and not text[run_end].isspace()
            bridge_attached = left_attached or right_attached
            if bridge_attached:
                eff_start, eff_end = run_start, run_end
                if drop_adjacent_space:
                    if left_attached and not right_attached:
                        while i < n and text[i] in (" ", "\t"):
                            i += 1
                        eff_end = i
                    elif right_attached and not left_attached:
                        right_is_trailing_punct = (
                            text[run_end] in _RIGHT_WRAPPERS
                            and (run_end + 1 == n or text[run_end + 1].isspace())
                        )
                        if not right_is_trailing_punct:
                            while collapsed_chars and collapsed_chars[-1] in (" ", "\t"):
                                collapsed_chars.pop()
                                popped_s, _ = span_map.pop()
                                eff_start = popped_s
                marker_spans.append((eff_start, eff_end))
                continue
            for j in range(run_start, run_end):
                collapsed_chars.append(text[j])
                span_map.append((j, j + 1))
            continue
        collapsed_chars.append(text[i])
        span_map.append((i, i + 1))
        i += 1
    return "".join(collapsed_chars), span_map, marker_spans


def _straddles_marker(
    orig_start: int,
    orig_end: int,
    marker_spans: list[tuple[int, int]],
) -> bool:
    """True iff some sorted disjoint `(ms, me)` in `marker_spans` satisfies
    `orig_start < ms and me < orig_end` (O(log M))."""
    if not marker_spans:
        return False
    idx = bisect_right(marker_spans, (orig_start, 1 << 62))
    return idx < len(marker_spans) and orig_start < marker_spans[idx][0] and marker_spans[idx][1] < orig_end


def _has_bridge_attached_marker(text: str) -> bool:
    """O(markers) C-speed pre-gate: True iff at least one `REDACTION_MARKER`
    occurrence in `text` is immediately flanked by a non-whitespace character
    that could genuinely bridge a PII token (excluding standalone markers
    followed only by trailing sentence/clause punctuation + whitespace/end)."""
    mlen = len(REDACTION_MARKER)
    n = len(text)
    pos = text.find(REDACTION_MARKER)
    while pos != -1:
        end = pos + mlen
        while end < n and text.startswith(REDACTION_MARKER, end):
            end += mlen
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
    """Scan `src_text` (optionally mapped back to an outer string via `orig_spans`)
    for any non-own PII / `reporter-of:<uuid>` / known-ref straddling a
    bridge-attached `REDACTION_MARKER` run across plain, one-sided-space-collapsed,
    and decoded views."""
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

        if ":" in view:
            _scan_pat(_DIALLING_URI_RE, match_kind=None, count_key="dialling_uris_redacted")
        if "%40" in view or "%2540" in view or "&#" in view:
            _scan_pat(_PCT_EMAIL_RE, match_kind="email", count_key="emails_redacted", canonicalizer=_canonicalize_pct_email)
        if _may_contain_obfuscated_email(view):
            _scan_pat(_OBFUSCATED_EMAIL_RE, match_kind="email", count_key="emails_redacted", canonicalizer=_canonicalize_obfuscated_email)
        if "@" in view:
            _scan_pat(_EMAIL_RE, match_kind="email", count_key="emails_redacted")
        for ds, de, core_ds, core_de in _scan_phone_spans_with_core(folded_v_phone, v_safe_spans):
            if ds >= de or de > len(v_spans) or core_ds >= core_de or core_de > len(v_spans):
                continue
            core_s, core_e = v_spans[core_ds][0], v_spans[core_de - 1][1]
            if not _straddles_marker(core_s, core_e, marker_spans):
                continue
            src_s, src_e = v_spans[ds][0], v_spans[de - 1][1]
            if not requester.matches(view[ds:de], kind="phone"):
                mapped = _to_orig(src_s, src_e)
                if mapped is not None:
                    hits.append((mapped[0], mapped[1], "phones_redacted"))
        if "@" in view:
            _scan_pat(_HANDLE_RE, match_kind="handle", count_key="handles_redacted")
            _scan_pat(_STRAY_AT_TOKEN_RE, match_kind=None, count_key="stray_at_redacted", skip_own_obf=True)

        folded_v = _fold_unicode_dashes(view)
        iso_v_spans = _iso_timestamp_spans(folded_v)
        for m in _REPORTER_OF_UUID_RE.finditer(folded_v):
            ds, de = m.start(), m.end()
            if de > len(v_spans):
                continue
            src_s, src_e = v_spans[ds][0], v_spans[de - 1][1]
            if _straddles_marker(src_s, src_e, marker_spans) and not requester.matches(f"reporter-of:{m.group(1).lower()}"):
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
    """Find any non-own PII / `reporter-of:<uuid>` / known-ref match in `text`
    that straddles a bridge-attached `REDACTION_MARKER` run — including markers
    introduced by HTML/percent/double-encoded/fullwidth bracket decoding."""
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
    hits = _find_marker_bridged_hits(text, requester=requester, known_refs=known_refs)
    if not hits:
        return text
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
        chunks.append(text[cursor:s])
        counts[ck] += 1
        chunks.append(REDACTION_MARKER)
        cursor = e
    chunks.append(text[cursor:])
    return "".join(chunks)


def _redact_text(
    text: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
    counts: dict[str, int],
) -> str:
    """Deterministically redact all third-party PII spans from free text."""
    # Apply NFKC and strip invisible/format/combining-mark spoofing characters before matching.
    out = _strip_invisible_spoof(text)
    if _UUID_RE.fullmatch(out):
        # Check known third-party refs (e.g., third-party SSO UUID member_ref)
        # BEFORE early-returning on canonical UUIDs.
        if not requester.matches(out):
            for ref in known_refs:
                if ref.casefold() == out.casefold():
                    counts["known_third_party_refs_redacted"] += 1
                    return REDACTION_MARKER
        return out

    # 0. Marker-bridged PII (including HTML/percent/double-encoded markers) redacted whole before segment splits.
    bridged_checked_for: str | None = None
    if REDACTION_MARKER in out or "&" in out or "%" in out or not out.isascii():
        out = _redact_marker_bridged_layer(
            out, requester=requester, known_refs=known_refs, counts=counts
        )
        bridged_checked_for = out

    # 1. Dialling URIs (mailto:, tel:, sms:, callto: — linear O(N) scanner)
    if ":" in out:
        out = _apply_whole_token_redaction(
            out,
            _DIALLING_URI_RE,
            requester=requester,
            match_kind=None,
            count_key="dialling_uris_redacted",
            counts=counts,
        )

    # 2a. Percent-encoded emails (`%40`, `%2E`)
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

    # 2b. Obfuscated emails (`[at]`, `(at)`, `{at}`, `<at>`, `【at】`, local-part `[dot]`, etc.)
    #     Run BEFORE `_EMAIL_RE` so `bob [dot] jones@example.edu` is redacted whole.
    if _may_contain_obfuscated_email(out):
        out = _apply_whole_token_redaction(
            out,
            _OBFUSCATED_EMAIL_RE,
            requester=requester,
            match_kind="email",
            count_key="emails_redacted",
            counts=counts,
            canonicalizer=_canonicalize_obfuscated_email,
        )

    # 3. Standard emails (with whole-token boundary expansion)
    if "@" in out:
        out = _apply_whole_token_redaction(
            out,
            _EMAIL_RE,
            requester=requester,
            match_kind="email",
            count_key="emails_redacted",
            counts=counts,
        )

    # 3b. Span-mapped decoded layer BEFORE raw phone scanning when entities,
    #     percent-escapes, or non-ASCII characters are present, so HTML/percent-
    #     encoded prefixes (`&#00000043;44 20 7946 0188`, `0&#x2489;0 7946 0188`)
    #     are redacted whole rather than having only their plain tail sheared off.
    decoded_checked_for: str | None = None
    if "&" in out or "%" in out or not out.isascii():
        out = _redact_decoded_layer(
            out,
            requester=requester,
            known_refs=known_refs,
            counts=counts,
        )
        decoded_checked_for = out

    # 4. Phone numbers (single-pass 2-stage O(N) canonical linear scanner)
    out = _apply_phone_redaction(
        out,
        requester=requester,
        counts=counts,
    )

    # 5. @handles (with whole-token boundary expansion)
    if "@" in out:
        out = _apply_whole_token_redaction(
            out,
            _HANDLE_RE,
            requester=requester,
            match_kind="handle",
            count_key="handles_redacted",
            counts=counts,
        )

    # 6a. Cross-card / unknown `reporter-of:<uuid>` handles (even when not harvested)
    out = _redact_reporter_of_refs_on_text(
        out,
        requester=requester,
        counts=counts,
    )

    # 6b. Known third-party refs (identifier-bounded, Unicode-dash-aware, skipping requester's own spans)
    out = _redact_known_refs_on_text(
        out,
        requester=requester,
        known_refs=known_refs,
        counts=counts,
    )

    # 7. Any stray '@' token that is NOT the requester's exact whole email/handle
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

    # 8. Span-mapped decoded layer (HTML5 named/semicolon-less entities, multi-percent
    #    encodings, NFKD combining-mark smuggling) catching any remaining obfuscated PII.
    if out != decoded_checked_for and ("&" in out or "%" in out or not out.isascii()):
        out = _redact_decoded_layer(
            out,
            requester=requester,
            known_refs=known_refs,
            counts=counts,
        )

    # 9. Re-run marker-bridged layer after steps 1-8 so redactor & verifier always agree.
    if out != bridged_checked_for and (
        REDACTION_MARKER in out or "&" in out or "%" in out or not out.isascii()
    ):
        out = _redact_marker_bridged_layer(
            out, requester=requester, known_refs=known_refs, counts=counts
        )
    return out


def _safe_error_segment(key: Any, idx: int) -> str:
    """Return an allowlisted schema key name or an opaque `<key[idx]>` placeholder."""
    if isinstance(key, str) and key in _ALLOWED_ERROR_PATH_KEYS:
        return f".{key}"
    return f".<key[{idx}]>"


def _is_own_person_field_value(
    key_name: str | None,
    value: Any,
    requester: RequesterIdentity,
    own_report_ids: set[str] | frozenset[str] = frozenset(),
) -> bool:
    """True iff `value` in a `_PERSON_FIELD_KEYS` slot belongs to `requester`."""
    if not isinstance(value, str):
        return False
    if requester.matches(value):
        return True
    if key_name == "report_ref":
        return value in own_report_ids or requester.matches(f"reporter-of:{value}")
    return False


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
) -> Any:
    if depth > MAX_NESTING_DEPTH:
        raise RedactionVerificationError(kinds=("nesting_depth_exceeded",), path=path)

    if value is None or isinstance(value, (bool, int, float)):
        return value

    if isinstance(value, str):
        if key_name in _PERSON_FIELD_KEYS:
            if _is_own_person_field_value(key_name, value, requester, own_report_ids):
                return value
            counts["third_party_fields_redacted"] += 1
            return REDACTION_MARKER
        is_enum = _is_schema_enum_slot(
            key_name,
            value,
            in_free_payload=in_free_payload,
            depth=depth,
            max_enum_depth=2,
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
        if key_name in _PERSON_FIELD_KEYS:
            out_list = []
            for item in value:
                if item is None:
                    out_list.append(None)
                elif _is_own_person_field_value(key_name, item, requester, own_report_ids):
                    out_list.append(item)
                else:
                    counts["third_party_fields_redacted"] += 1
                    out_list.append(REDACTION_MARKER)
            return out_list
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
            )
            for idx, item in enumerate(value)
        ]

    if isinstance(value, dict):
        out_dict: dict[str, Any] = {}
        for idx, (k, v) in enumerate(value.items()):
            if not isinstance(k, str):
                raise RedactionVerificationError(
                    kinds=("unsupported_key_type",), path=f"{path}.<key[{idx}]>"
                )
            if k == "_bitemporal_third_party":
                continue
            if k in _STRIP_LIST_KEYS:
                if isinstance(v, (list, tuple)):
                    counts["third_party_recipients_stripped"] += sum(
                        1 for item in v if not requester.matches(item)
                    )
                else:
                    counts["third_party_fields_redacted"] += 1
                continue
            is_fixed_key = (
                (not in_free_payload and k in _FIXED_SCHEMA_KEYS)
                or (key_name == "payload" and k in _KNOWN_EVENT_PAYLOAD_SCHEMA_KEYS)
            )
            safe_k = _redact_text(
                k,
                requester=requester,
                known_refs=() if is_fixed_key else known_refs,
                counts=counts,
            )
            seg = _safe_error_segment(k, idx)
            out_dict[safe_k] = _redact_value(
                v,
                requester=requester,
                known_refs=known_refs,
                counts=counts,
                key_name=k,
                depth=depth + 1,
                path=f"{path}{seg}",
                own_report_ids=own_report_ids,
                in_free_payload=in_free_payload or (k in _FREE_PAYLOAD_CONTAINER_KEYS),
                parent_key=key_name,
                event_literal=event_literal,
            )
        return out_dict

    raise RedactionVerificationError(kinds=("unsupported_value_type",), path=path)


def _is_member_authored_event(event: dict) -> bool:
    """True iff `event` is a member-authored act (mirroring `console/ledger.py`'s
    `MEMBER_ACT_LITERALS` + `SPLIT_ACT_LITERALS` classification, fail-closed)."""
    literal = event.get("literal")
    if literal in MEMBER_ACT_LITERALS:
        return True
    split = SPLIT_ACT_LITERALS.get(literal) if isinstance(literal, str) else None
    if split is not None:
        payload = event.get("payload")
        keys = payload if isinstance(payload, dict) else {}
        # Seat operator attestation carries `reason_code` and NOT `ask_id`;
        # every other shape (member ride-back answer or unknown) is member-authored.
        return not (split["seat_key"] in keys and split["member_key"] not in keys)
    return False


def _is_verified_own_report(
    report: Any,
    requester: RequesterIdentity,
    *,
    require_explicit_tier: bool = False,
) -> bool:
    """True iff `report` belongs to `requester` under a verified `verification_tier`."""
    if not isinstance(report, dict):
        return False
    if report.get("_bitemporal_third_party") is True:
        return False
    if not requester.matches(report.get("reporter_ref")):
        return False
    tier = report.get("verification_tier")
    if require_explicit_tier:
        return tier in VERIFIED_REPORT_TIERS
    return tier is None or tier in VERIFIED_REPORT_TIERS


def _is_verified_own_appeal_opened_event(
    event: Any,
    requester: RequesterIdentity,
    *,
    own_report_ids: set[str] | frozenset[str] = frozenset(),
) -> bool:
    """True iff an `appeal.opened` timeline event is verified-owned by `requester`.

    Rejects unverified / `self_asserted` un-anchored appeals (even if a stranger
    supplies Alice's email, handle, phone, or `reporter-of:<alice_report_id>`!).
    An `appeal.opened` event is owned ONLY if:
      (a) it is anchored to a verified own report (`actor_ref == reporter-of:<own_rid>`,
          not `via == "self_asserted"`, not `tier not in VERIFIED_REPORT_TIERS`,
          and not `concerns.kind == "uncovered_claim"`), OR
      (b) its payload explicitly carries `tier in VERIFIED_REPORT_TIERS` and
          `via != "self_asserted"` AND `requester.matches(actor_ref)`.
    """
    if not isinstance(event, dict) or event.get("literal") != "appeal.opened":
        return False
    if event.get("_bitemporal_third_party") is True:
        return False
    actor_ref = event.get("actor_ref")
    if not isinstance(actor_ref, str) or not requester.matches(actor_ref):
        return False
    payload = event.get("payload")
    tier = payload.get("tier") if isinstance(payload, dict) else None
    via = payload.get("via") if isinstance(payload, dict) else None
    concerns = payload.get("concerns") if isinstance(payload, dict) else None
    is_uncovered = isinstance(concerns, dict) and concerns.get("kind") == "uncovered_claim"
    if via == "self_asserted":
        return False
    if tier is not None and tier not in VERIFIED_REPORT_TIERS:
        return False
    anchored_own = (
        actor_ref.startswith("reporter-of:")
        and actor_ref[len("reporter-of:"):] in own_report_ids
        and not is_uncovered
    )
    if anchored_own:
        return True
    return tier in VERIFIED_REPORT_TIERS and via != "self_asserted"


def _is_verified_own_appeal(
    appeal_row: Any,
    requester: RequesterIdentity,
    *,
    own_report_ids: set[str] | frozenset[str] = frozenset(),
    unverified_appeal_ids: set[str] | frozenset[str] = frozenset(),
    require_explicit_verification: bool = False,
) -> bool:
    """True iff an appeal row in `appeals` is verified-owned by `requester`."""
    if not isinstance(appeal_row, dict):
        return False
    if appeal_row.get("_bitemporal_third_party") is True:
        return False
    opened_by = appeal_row.get("opened_by")
    if not isinstance(opened_by, str) or not requester.matches(opened_by):
        return False
    aid = appeal_row.get("appeal_id")
    if isinstance(aid, str) and aid in unverified_appeal_ids:
        return False
    via = appeal_row.get("via")
    if via == "self_asserted":
        return False
    tier = appeal_row.get("verification_tier")
    if tier is None:
        tier = appeal_row.get("tier")
    if tier is not None and tier not in VERIFIED_REPORT_TIERS:
        return False
    concerns = appeal_row.get("concerns")
    is_uncovered = isinstance(concerns, dict) and (
        "uncovered_claim" in concerns or concerns.get("kind") == "uncovered_claim"
    )
    if is_uncovered and tier not in VERIFIED_REPORT_TIERS:
        return False
    if require_explicit_verification:
        anchored_own = (
            opened_by.startswith("reporter-of:")
            and opened_by[len("reporter-of:"):] in own_report_ids
            and not is_uncovered
        )
        if not anchored_own and not (tier in VERIFIED_REPORT_TIERS and via != "self_asserted"):
            return False
    return True


def _withheld_elevated_card_ids(raw_bundle: dict, requester: RequesterIdentity) -> set[str]:
    """Return `card_id`s of elevated cards that implicate `requester` (W6-3, 0038).

    Per 0038, even the existence of an elevated card must be withheld from any
    person in its `implicated_refs` / `implicated_scope`.
    """
    elevated_cards: set[str] = set()
    implicated_by_card: dict[str, set[str]] = {}

    def _add_implicated(cid: Any, refs: Any) -> None:
        if not isinstance(cid, str) or not cid:
            return
        if isinstance(refs, (list, tuple, set)):
            clean_refs = [r.strip() for r in refs if isinstance(r, str) and has_visible_character(r)]
            if clean_refs:
                elevated_cards.add(cid)
                implicated_by_card.setdefault(cid, set()).update(clean_refs)

    for card in raw_bundle.get("cards", ()):
        if not isinstance(card, dict):
            continue
        cid = card.get("card_id")
        if isinstance(cid, str) and cid:
            if card.get("shield_level") == "elevated" or card.get("elevated") is True:
                elevated_cards.add(cid)
            _add_implicated(cid, card.get("implicated_refs"))
            _add_implicated(cid, card.get("implicated_scope"))

    for report in raw_bundle.get("reports", ()):
        if not isinstance(report, dict):
            continue
        cid = report.get("card_id")
        if isinstance(cid, str) and cid:
            if report.get("shield_level") == "elevated":
                elevated_cards.add(cid)
            _add_implicated(cid, report.get("implicated_refs"))

    for event in raw_bundle.get("timeline", ()):
        if not isinstance(event, dict):
            continue
        cid = event.get("card_id")
        payload = event.get("payload")
        if isinstance(cid, str) and cid and isinstance(payload, dict):
            for key in ("implicated_scope", "implicated_refs"):
                refs = payload.get(key)
                if isinstance(refs, (list, tuple)) and refs:
                    elevated_cards.add(cid)
                    _add_implicated(cid, refs)

    return {
        cid
        for cid, refs in implicated_by_card.items()
        if cid in elevated_cards and any(requester.matches(r) for r in refs)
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
        cid = report.get("card_id")
        if isinstance(cid, str) and cid in withheld_cards:
            continue
        rid = report.get("report_id")
        if isinstance(rid, str) and rid:
            out.add(rid)
    return out


def _bind_own_reporter_handles(
    reports: Iterable[Any],
    requester: RequesterIdentity,
    *,
    withheld_cards: set[str] | frozenset[str] = frozenset(),
    require_explicit_tier: bool = False,
) -> RequesterIdentity:
    """Bind `reporter-of:<own_report_id>` for the requester's verified non-withheld reports."""
    own_rids = _collect_own_report_ids(
        reports,
        requester,
        withheld_cards=withheld_cards,
        require_explicit_tier=require_explicit_tier,
    )
    return requester.with_extra_handles(f"reporter-of:{rid}" for rid in sorted(own_rids))


def _harvest_third_party_refs(
    raw_bundle: dict,
    requester: RequesterIdentity,
    *,
    own_report_ids: set[str] | frozenset[str] = frozenset(),
    own_appeal_ids: set[str] | frozenset[str] = frozenset(),
    own_delivery_ids: set[str] | frozenset[str] = frozenset(),
    own_task_ids: set[str] | frozenset[str] = frozenset(),
    own_ask_ids: set[str] | frozenset[str] = frozenset(),
    third_party_page_ids: set[str] | frozenset[str] = frozenset(),
) -> set[str]:
    """Collect third-party identifiers (including bare third-party report/appeal/
    delivery/task/ask/page IDs) present in the raw bundle before filtering."""
    discovered: set[str] = set()

    def _maybe_add(val: Any) -> None:
        if isinstance(val, str) and has_visible_character(val) and not requester.matches(val):
            trimmed = val.strip()
            if trimmed.casefold() != "anonymous" and trimmed not in own_report_ids:
                discovered.add(trimmed)

    def _harvest_mapping(obj: Any, depth: int = 0) -> None:
        if depth > MAX_NESTING_DEPTH:
            return
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in _STRIP_LIST_KEYS:
                    if isinstance(v, (list, tuple)):
                        for item in v:
                            _maybe_add(item)
                    else:
                        _maybe_add(v)
                elif k in _PERSON_FIELD_KEYS:
                    if isinstance(v, (list, tuple)):
                        for item in v:
                            _maybe_add(item)
                    else:
                        _maybe_add(v)
                elif isinstance(v, (dict, list, tuple)):
                    _harvest_mapping(v, depth + 1)
        elif isinstance(obj, (list, tuple)):
            for item in obj:
                if isinstance(item, (dict, list, tuple)):
                    _harvest_mapping(item, depth + 1)

    for report in raw_bundle.get("reports", ()):
        if isinstance(report, dict):
            if not _is_verified_own_report(report, requester):
                _maybe_add(report.get("reporter_ref"))
                rid = report.get("report_id")
                if isinstance(rid, str) and rid and rid not in own_report_ids:
                    _maybe_add(rid)
                    _maybe_add(f"reporter-of:{rid}")
    for section in ("notices", "deliveries"):
        for item in raw_bundle.get(section, ()):
            if isinstance(item, dict):
                _maybe_add(item.get("recipient_ref"))
                _maybe_add(item.get("endpoint"))
                if item.get("_bitemporal_third_party") is True or not requester.matches(item.get("recipient_ref")):
                    did = item.get("delivery_id")
                    if isinstance(did, str) and did and did not in own_delivery_ids:
                        _maybe_add(did)
                _harvest_mapping(item)
    for app_row in raw_bundle.get("appeals", ()):
        if isinstance(app_row, dict):
            _maybe_add(app_row.get("opened_by"))
            aid = app_row.get("appeal_id")
            if isinstance(aid, str) and aid and aid not in own_appeal_ids:
                _maybe_add(aid)
    for rr_task in raw_bundle.get("restore_reach_tasks", ()):
        if isinstance(rr_task, dict):
            tid = rr_task.get("task_id")
            mref = rr_task.get("member_ref")
            if not requester.matches(mref):
                _maybe_add(mref)
                if isinstance(tid, str) and tid and tid not in own_task_ids:
                    _maybe_add(tid)
    for ask_row in raw_bundle.get("ride_back_asks", ()):
        if isinstance(ask_row, dict):
            ask_id = ask_row.get("ask_id")
            rep_id = ask_row.get("report_id")
            if rep_id not in own_report_ids:
                if isinstance(ask_id, str) and ask_id and ask_id not in own_ask_ids:
                    _maybe_add(ask_id)
    for pid in third_party_page_ids:
        _maybe_add(pid)
    for event in raw_bundle.get("timeline", ()):
        if not isinstance(event, dict):
            continue
        literal = event.get("literal")
        payload = event.get("payload")
        if _is_member_authored_event(event):
            _maybe_add(event.get("actor_ref"))
            if literal == "appeal.opened" and isinstance(payload, dict):
                aid = payload.get("appeal_id")
                if isinstance(aid, str) and aid and aid not in own_appeal_ids:
                    _maybe_add(aid)
        if isinstance(literal, str) and literal.startswith("restore_reach."):
            if isinstance(payload, dict) and not requester.matches(payload.get("member_ref")):
                _maybe_add(payload.get("member_ref"))
                tid = payload.get("task_id")
                if isinstance(tid, str) and tid and tid not in own_task_ids:
                    _maybe_add(tid)
        if literal in _VERIFICATION_ASK_LITERALS and isinstance(payload, dict):
            ask_id = payload.get("ask_id")
            if isinstance(ask_id, str) and ask_id and ask_id not in own_ask_ids:
                _maybe_add(ask_id)
        if literal == "redirect.deflection_sealed" and isinstance(payload, dict):
            rref = payload.get("report_ref")
            if isinstance(rref, str) and rref and rref not in own_report_ids:
                _maybe_add(rref)
        if isinstance(literal, str) and literal.startswith("page.") and isinstance(payload, dict):
            sk = payload.get("subject_kind")
            sid = payload.get("subject_id")
            pid = payload.get("page_id")
            if sk == "restore_reach_high_need" and sid not in own_task_ids:
                _maybe_add(sid)
                _maybe_add(pid)
            elif sk == "appeal_unanswered" and sid not in own_appeal_ids:
                _maybe_add(sid)
                _maybe_add(pid)
        _harvest_mapping(payload)
    return discovered


def _mask_requester_contact_spans(text: str, requester: RequesterIdentity) -> str:
    """Replace ONLY exact whole-token canonical occurrences of the requester's own
    structured contacts (URIs, emails, phones, @handles, and own `reporter-of:<uuid>`)
    with neutral placeholders — NEVER bare handles (`555`, `example`, `reporter`, `of`)
    so short requester handles can NEVER blind contact/PII/`reporter-of:<uuid>` checks."""
    out = _strip_invisible_spoof(text)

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

    if ":" in out:
        out = _mask_pattern(out, _DIALLING_URI_RE, match_kind=None, placeholder=" \ue001 ")
    if "%40" in out or "%2540" in out or "&#" in out:
        out = _mask_pattern(
            out,
            _PCT_EMAIL_RE,
            match_kind="email",
            placeholder=" \ue002 ",
            canonicalizer=_canonicalize_pct_email,
        )
    if _may_contain_obfuscated_email(out):
        out = _mask_pattern(
            out,
            _OBFUSCATED_EMAIL_RE,
            match_kind="email",
            placeholder=" \ue002 ",
            canonicalizer=_canonicalize_obfuscated_email,
        )
    if "@" in out:
        out = _mask_pattern(out, _EMAIL_RE, match_kind="email", placeholder=" \ue002 ")
    folded_phone = _fold_unicode_digits(out)
    safe_phone_spans = _safe_token_spans(folded_phone)
    phone_spans = _scan_phone_spans(folded_phone, safe_phone_spans)
    if phone_spans:
        chunks = []
        cursor = 0
        for s, e in phone_spans:
            chunks.append(out[cursor:s])
            raw_tok = out[s:e]
            if requester.matches(raw_tok, kind="phone"):
                chunks.append(" \ue003 ")
            else:
                chunks.append(raw_tok)
            cursor = e
        chunks.append(out[cursor:])
        out = "".join(chunks)
    if "@" in out:
        out = _mask_pattern(out, _HANDLE_RE, match_kind="handle", placeholder=" \ue004 ")
        out = _mask_pattern(out, _STRAY_AT_TOKEN_RE, match_kind="handle", placeholder=" \ue004 ")
    folded_out = _fold_unicode_dashes(out)
    rep_spans = [
        (m.start(), m.end())
        for m in _REPORTER_OF_UUID_RE.finditer(folded_out)
        if requester.matches(f"reporter-of:{m.group(1).lower()}")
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
    return out


def _detect_surviving_on_single_view(
    view: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
) -> set[str]:
    """Run all third-party PII & known-ref detectors on a single canonicalized view.

    Two-stage masking prevents short bare handles (`555`, `example`, `reporter`, `of`)
    from blinding structured contact/PII/`reporter-of:<uuid>` checks, while strict
    containment (`_is_contained_in_spans`) prevents narrower bare handles (`alice`,
    `member-alice`) from shielding wider compound third-party handles (`member-alice-2`,
    `bob.alice`, `sso:alice`, `dept/alice`).
    """
    kinds: set[str] = set()
    if _UUID_RE.fullmatch(view):
        if not requester.matches(view):
            for ref in known_refs:
                if ref.casefold() == view.casefold():
                    return {"known_third_party_ref"}
        return kinds
    residual = _mask_requester_contact_spans(view, requester)
    folded_residual = _fold_unicode_digits(residual)

    safe_neutral_residual = _SAFE_TOKEN_RE.sub(" SAFE_TOKEN ", residual)
    safe_neutral_folded = _SAFE_TOKEN_RE.sub(" SAFE_TOKEN ", folded_residual)
    if pii.addresses_a_person(safe_neutral_residual) or pii.addresses_a_person(safe_neutral_folded):
        kinds.add("person_addressing_pii")

    if ":" in residual:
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
    safe_spans = _safe_token_spans(folded_residual)
    for s, e in _scan_phone_spans(folded_residual, safe_spans):
        if s < e and not requester.matches(residual[s:e], kind="phone"):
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

    residual_no_markers = _fold_unicode_dashes(residual.replace(REDACTION_MARKER, " \ue000 "))
    for m in _REPORTER_OF_UUID_RE.finditer(residual_no_markers):
        if not requester.matches(f"reporter-of:{m.group(1).lower()}"):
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
    """Return sorted value-free class names of any third-party PII surviving in `text`
    across the plain spoof-stripped view, the iteratively decoded (percent, HTML5
    named/leading-zero numeric entities, NFKD+`Mn`/`Mc`/`Me`/`Cf`-stripped) view,
    and any marker-bridged span straddling an embedded `REDACTION_MARKER` run."""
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
    """Positive allowlist for `page.*` subject ownership (fail-closed on unknown
    `subject_kind` values and third-party subjects)."""
    sk = payload.get("subject_kind")
    sid = payload.get("subject_id")
    if sk == "restore_reach_high_need" or payload.get("class") == "high_need_unreached":
        return isinstance(sid, str) and sid in own_task_ids
    if sk == "appeal_unanswered":
        return isinstance(sid, str) and sid in own_appeal_ids
    if sk in _CARD_LEVEL_PAGE_SUBJECT_KINDS:
        if isinstance(sid, str) and sid in third_party_entity_ids:
            return False
        if "report_ref" in payload and payload.get("report_ref") not in own_report_ids:
            return False
        return True
    return False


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
    """Fail-closed classifier for shared-card timeline events across ALL 95
    registered platform literals plus unknown literals.

    Returns True whenever an event belongs to a third party (or carries
    unproven/unknown person-scoped ownership) and must be isolated to an
    empty-payload proof-chain stub (`payload == {}`, `third_party_event_redacted=True`).
    """
    if event.get("_bitemporal_third_party") is True:
        return True
    literal = event.get("literal")
    actor_ref = event.get("actor_ref")
    payload = event.get("payload")

    if _is_member_authored_event(event):
        if literal == "appeal.opened":
            return not _is_verified_own_appeal_opened_event(
                event, requester, own_report_ids=own_report_ids
            )
        if not requester.matches(actor_ref):
            return True
        if literal == "report.received" and isinstance(payload, dict):
            tier = payload.get("tier")
            if tier is not None and tier not in VERIFIED_REPORT_TIERS:
                return True
        return False

    if literal in _APPEAL_LIFECYCLE_LITERALS:
        if not isinstance(payload, dict):
            return True
        aid = payload.get("appeal_id")
        return not (isinstance(aid, str) and aid in own_appeal_ids)

    if isinstance(literal, str) and literal.startswith("restore_reach."):
        if not isinstance(payload, dict):
            return True
        return not requester.matches(payload.get("member_ref"))

    if isinstance(literal, str) and literal.startswith("delivery."):
        if not isinstance(payload, dict):
            return True
        did = payload.get("delivery_id")
        if isinstance(did, str) and did:
            if did in third_party_delivery_ids:
                return True
            if did in own_delivery_ids:
                return False
            if own_delivery_ids or third_party_delivery_ids:
                return True
        # Person-handle keys take strict precedence over reassigned endpoints:
        # if member_ref / recipient_ref / person_ref is present and third-party,
        # NEVER fall through to `endpoint`.
        person_keys_present = False
        for key in ("recipient_ref", "member_ref", "person_ref"):
            val = payload.get(key)
            if isinstance(val, str) and val:
                person_keys_present = True
                if requester.matches(val):
                    return False
        if person_keys_present:
            return True
        ep = payload.get("endpoint")
        if isinstance(ep, str) and requester.matches(ep):
            return False
        return True

    if literal in _REPORT_SCOPED_LITERALS:
        if not isinstance(payload, dict):
            return True
        rref = payload.get("report_ref")
        rid = payload.get("report_id")
        return not (
            (isinstance(rref, str) and rref in own_report_ids)
            or (isinstance(rid, str) and rid in own_report_ids)
        )

    if literal == "report.stale_escalated":
        if not isinstance(payload, dict):
            return True
        if payload.get("kind") == "appeal_unanswered" or "appeal_id" in payload:
            aid = payload.get("appeal_id")
            return not (isinstance(aid, str) and aid in own_appeal_ids)
        if "report_id" in payload or "report_ref" in payload:
            rref = payload.get("report_ref")
            rid = payload.get("report_id")
            return not (
                (isinstance(rref, str) and rref in own_report_ids)
                or (isinstance(rid, str) and rid in own_report_ids)
            )
        return False

    if isinstance(literal, str) and literal.startswith("page."):
        if not isinstance(payload, dict):
            return True
        pid = payload.get("page_id")
        if isinstance(pid, str) and pid in third_party_page_ids:
            return True
        sk = payload.get("subject_kind")
        if sk is not None or payload.get("class") == "high_need_unreached":
            return not _is_admitted_page_subject(
                payload,
                own_report_ids=own_report_ids,
                own_appeal_ids=own_appeal_ids,
                own_task_ids=own_task_ids,
                third_party_entity_ids=third_party_entity_ids,
            )
        # Follow-up page.delivery_attempted / page.manual_fallback_recorded carry
        # page_id only: fail CLOSED unless page_id is positively proven admitted.
        return not (isinstance(pid, str) and pid in own_page_ids and pid not in third_party_page_ids)

    if literal in _VERIFICATION_ASK_LITERALS:
        if not isinstance(payload, dict):
            return True
        ask_id = payload.get("ask_id")
        rid = payload.get("report_id")
        rref = payload.get("report_ref")
        return not (
            (isinstance(ask_id, str) and ask_id in own_ask_ids)
            or (isinstance(rid, str) and rid in own_report_ids)
            or (isinstance(rref, str) and rref in own_report_ids)
        )

    if literal in _SAFE_CARD_LEVEL_LITERALS or literal in SPLIT_ACT_LITERALS:
        return False

    # Fail closed on any access.*, anchor.*, or unknown future literal
    return True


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
    """Fail-closed post-redaction verifier over the entire handover bundle.

    Raises `RedactionVerificationError` (with allowlisted path segments and
    value-free kind labels ONLY — never echoing PII or dynamic dict keys) if
    ANY third-party identifier, unverified report/appeal, third-party shared-card
    timeline event, forbidden recipient/scope key, third-party person field,
    non-JSON container, or excessive nesting survives.
    """
    if not isinstance(bundle, dict):
        raise RedactionVerificationError(kinds=("invalid_bundle_type",), path="$")

    # Structural ownership checks (reports first so own verified `reporter-of:` binds cleanly)
    for idx, report in enumerate(bundle.get("reports", ())):
        if not isinstance(report, dict) or report.get("_bitemporal_third_party") is True or not requester.matches(report.get("reporter_ref")):
            raise RedactionVerificationError(
                kinds=("third_party_report",), path=f"$.reports[{idx}]"
            )
        tier = report.get("verification_tier")
        if tier is not None and tier not in VERIFIED_REPORT_TIERS:
            raise RedactionVerificationError(
                kinds=("unverified_report",), path=f"$.reports[{idx}]"
            )

    own_report_ids = _collect_own_report_ids(bundle.get("reports", ()), requester)
    effective_requester = _bind_own_reporter_handles(
        bundle.get("reports", ()), requester
    )
    known_refs = _extract_known_ref_patterns(known_third_party_refs, effective_requester)

    own_delivery_ids: set[str] = set()
    for section in ("notices", "deliveries"):
        for idx, item in enumerate(bundle.get(section, ())):
            if (
                not isinstance(item, dict)
                or item.get("_bitemporal_third_party") is True
                or not effective_requester.matches(item.get("recipient_ref"))
            ):
                raise RedactionVerificationError(
                    kinds=("third_party_recipient",), path=f"$.{section}[{idx}]"
                )
            did = item.get("delivery_id")
            if isinstance(did, str) and did:
                own_delivery_ids.add(did)

    # Detect any unverified appeal.opened events first so appeals cannot contradict them
    unverified_appeal_ids: set[str] = set()
    for event in bundle.get("timeline", ()):
        if (
            isinstance(event, dict)
            and event.get("literal") == "appeal.opened"
            and event.get("third_party_event_redacted") is not True
            and not _is_verified_own_appeal_opened_event(
                event, effective_requester, own_report_ids=own_report_ids
            )
        ):
            payload = event.get("payload")
            if isinstance(payload, dict) and isinstance(payload.get("appeal_id"), str):
                unverified_appeal_ids.add(payload["appeal_id"])

    own_appeal_ids: set[str] = set()
    for idx, appeal_row in enumerate(bundle.get("appeals", ())):
        if not isinstance(appeal_row, dict) or not effective_requester.matches(appeal_row.get("opened_by")):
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
        aid = appeal_row.get("appeal_id")
        if isinstance(aid, str) and aid:
            own_appeal_ids.add(aid)

    # Harvest own appeal_ids, own_task_ids, own_ask_ids, own_page_ids from verified own unredacted timeline entries
    effective_own_task_ids: set[str] = {t for t in own_task_ids if isinstance(t, str) and t}
    effective_own_ask_ids: set[str] = {a for a in own_ask_ids if isinstance(a, str) and a}
    effective_own_page_ids: set[str] = {p for p in own_page_ids if isinstance(p, str) and p}
    effective_tp_page_ids: set[str] = {p for p in third_party_page_ids if isinstance(p, str) and p}
    effective_tp_delivery_ids: set[str] = {d for d in third_party_delivery_ids if isinstance(d, str) and d}
    for event in bundle.get("timeline", ()):
        if not isinstance(event, dict) or event.get("third_party_event_redacted") is True:
            continue
        lit = event.get("literal")
        payload = event.get("payload")
        if lit == "appeal.opened" and _is_verified_own_appeal_opened_event(
            event, effective_requester, own_report_ids=own_report_ids
        ):
            if isinstance(payload, dict) and isinstance(payload.get("appeal_id"), str):
                own_appeal_ids.add(payload["appeal_id"])
        elif isinstance(lit, str) and lit.startswith("restore_reach.") and isinstance(payload, dict):
            if effective_requester.matches(payload.get("member_ref")) and isinstance(payload.get("task_id"), str):
                effective_own_task_ids.add(payload["task_id"])
        elif lit in ("verification.confirmed", "verification.negative") and _is_member_authored_event(event):
            if effective_requester.matches(event.get("actor_ref")) and isinstance(payload, dict):
                if isinstance(payload.get("ask_id"), str):
                    effective_own_ask_ids.add(payload["ask_id"])

    # Second pass: admit page_ids ONLY from unredacted page.* events whose subject is positively admitted
    for event in bundle.get("timeline", ()):
        if not isinstance(event, dict) or event.get("third_party_event_redacted") is True:
            continue
        lit = event.get("literal")
        payload = event.get("payload")
        if isinstance(lit, str) and lit.startswith("page.") and isinstance(payload, dict):
            pid = payload.get("page_id")
            if isinstance(pid, str) and pid and (
                payload.get("subject_kind") is not None or payload.get("class") == "high_need_unreached"
            ):
                if _is_admitted_page_subject(
                    payload,
                    own_report_ids=own_report_ids,
                    own_appeal_ids=own_appeal_ids,
                    own_task_ids=effective_own_task_ids,
                ):
                    effective_own_page_ids.add(pid)
                else:
                    effective_tp_page_ids.add(pid)
    effective_own_page_ids -= effective_tp_page_ids

    for idx, event in enumerate(bundle.get("timeline", ())):
        if not isinstance(event, dict):
            raise RedactionVerificationError(
                kinds=("invalid_timeline_entry",), path=f"$.timeline[{idx}]"
            )
        literal = event.get("literal")
        actor_ref = event.get("actor_ref")
        is_redacted_tp = event.get("third_party_event_redacted") is True
        if _is_member_authored_event(event):
            if actor_ref != REDACTION_MARKER and not effective_requester.matches(actor_ref):
                raise RedactionVerificationError(
                    kinds=("third_party_timeline_actor",),
                    path=f"$.timeline[{idx}].actor_ref",
                )
            if actor_ref == REDACTION_MARKER and (
                is_redacted_tp or not effective_requester.matches(actor_ref)
            ):
                if event.get("payload") != {} or "recorded_at" in event:
                    raise RedactionVerificationError(
                        kinds=("third_party_timeline_payload",),
                        path=f"$.timeline[{idx}].payload",
                    )
            elif literal == "report.received":
                payload = event.get("payload")
                if isinstance(payload, dict):
                    tier = payload.get("tier")
                    if tier is not None and tier not in VERIFIED_REPORT_TIERS:
                        raise RedactionVerificationError(
                            kinds=("unverified_report_event",),
                            path=f"$.timeline[{idx}].payload",
                        )
            elif literal == "appeal.opened":
                if not _is_verified_own_appeal_opened_event(
                    event, effective_requester, own_report_ids=own_report_ids
                ):
                    raise RedactionVerificationError(
                        kinds=("unverified_appeal_event",),
                        path=f"$.timeline[{idx}].payload",
                    )
        if is_redacted_tp:
            if event.get("payload") != {} or "recorded_at" in event:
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
            ev_payload = event.get("payload")
            if isinstance(ev_payload, dict):
                if "reached_at_end" in ev_payload:
                    reached = ev_payload["reached_at_end"]
                    if not isinstance(reached, list) or any(
                        not isinstance(did, str) or did not in own_delivery_ids
                        for did in reached
                    ):
                        raise RedactionVerificationError(
                            kinds=("third_party_delivery_id",),
                            path=f"$.timeline[{idx}].payload",
                        )
                if (
                    isinstance(literal, str)
                    and literal.startswith("verification.")
                    and "ask_id" in ev_payload
                ):
                    aid_val = ev_payload["ask_id"]
                    if (
                        aid_val is not None
                        and aid_val != REDACTION_MARKER
                        and (not isinstance(aid_val, str) or aid_val not in effective_own_ask_ids)
                    ):
                        raise RedactionVerificationError(
                            kinds=("third_party_ask_id",),
                            path=f"$.timeline[{idx}].payload",
                        )

    # Redaction summary must carry allowlisted non-negative integer counts only (never leaked values)
    summary = bundle.get("redaction_summary")
    if summary is not None:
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

    # Recursive walk with bounded depth, forbidden-key & person-field checks, and strict JSON primitives
    def _walk(
        node: Any,
        path: str,
        depth: int,
        *,
        in_free_payload: bool = False,
        parent_key: str | None = None,
        event_literal: str | None = None,
    ) -> None:
        if depth > MAX_NESTING_DEPTH:
            raise RedactionVerificationError(kinds=("nesting_depth_exceeded",), path=path)
        if node is None or isinstance(node, (bool, int, float)):
            return
        if isinstance(node, str):
            found = _detect_surviving_third_party_kinds(
                node, requester=effective_requester, known_refs=known_refs
            )
            if found:
                raise RedactionVerificationError(kinds=found, path=path)
            return
        if isinstance(node, list):
            for idx, item in enumerate(node):
                _walk(
                    item,
                    f"{path}[{idx}]",
                    depth + 1,
                    in_free_payload=in_free_payload,
                    parent_key=parent_key,
                    event_literal=event_literal,
                )
            return
        if isinstance(node, dict):
            cur_event_literal = event_literal
            if parent_key == "timeline" and isinstance(node.get("literal"), str):
                cur_event_literal = node["literal"]
            for idx, (k, v) in enumerate(node.items()):
                if not isinstance(k, str):
                    raise RedactionVerificationError(
                        kinds=("unsupported_key_type",), path=f"{path}.<key[{idx}]>"
                    )
                seg = _safe_error_segment(k, idx)
                if k in _STRIP_LIST_KEYS or k == "_bitemporal_third_party":
                    raise RedactionVerificationError(
                        kinds=("forbidden_recipient_or_scope_key",),
                        path=f"{path}{seg}",
                    )
                is_fixed_key = (
                    (not in_free_payload and k in _FIXED_SCHEMA_KEYS)
                    or (parent_key == "payload" and k in _KNOWN_EVENT_PAYLOAD_SCHEMA_KEYS)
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
                if parent_key == "timeline" and k == "actor_ref":
                    if isinstance(v, str) and (
                        v == REDACTION_MARKER or effective_requester.matches(v)
                    ):
                        continue
                if k in _PERSON_FIELD_KEYS:
                    if v is None:
                        continue
                    if isinstance(v, str):
                        if v != REDACTION_MARKER and not _is_own_person_field_value(
                            k, v, effective_requester, own_report_ids
                        ):
                            raise RedactionVerificationError(
                                kinds=("third_party_person_field",),
                                path=f"{path}{seg}",
                            )
                        continue
                    if isinstance(v, list):
                        for item_idx, item in enumerate(v):
                            if item is None or item == REDACTION_MARKER:
                                continue
                            if not _is_own_person_field_value(
                                k, item, effective_requester, own_report_ids
                            ):
                                raise RedactionVerificationError(
                                    kinds=("third_party_person_field",),
                                    path=f"{path}{seg}[{item_idx}]",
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
                    in_free_payload=in_free_payload or (k in _FREE_PAYLOAD_CONTAINER_KEYS),
                    parent_key=k,
                    event_literal=cur_event_literal,
                )
            return
        raise RedactionVerificationError(kinds=("unsupported_value_type",), path=path)

    _walk(bundle, "$", 0)


def redact_subject_access_bundle(
    raw_bundle: dict,
    *,
    requester: RequesterIdentity,
    known_third_party_refs: Iterable[str] = (),
) -> dict:
    """Assemble a deterministically third-party-redacted handover bundle.

    Preserves the requester's own verified reports, receipts, card statuses,
    verified appeals (including `reporter-of:<own_report_id>` anchored appeals),
    and proof chain references; withholds W6-3 elevated cards implicating the
    requester; strips all third-party & unverified reports/recipients/appeals
    and isolates all third-party shared-card timeline events across every
    platform literal family; redacts embedded third-party PII; runs
    `verify_bundle_clean` fail-closed before returning.
    """
    if not isinstance(raw_bundle, dict):
        raise ValueError("raw_bundle must be a dict")
    tenant_id = canonical_tenant_id(raw_bundle["tenant_id"])

    # W6-3 (0038): withhold elevated cards implicating requester completely
    withheld_cards = _withheld_elevated_card_ids(raw_bundle, requester)
    own_report_ids = _collect_own_report_ids(
        raw_bundle.get("reports", ()),
        requester,
        withheld_cards=withheld_cards,
    )
    effective_requester = _bind_own_reporter_handles(
        raw_bundle.get("reports", ()),
        requester,
        withheld_cards=withheld_cards,
    )

    # Identify requester's own non-withheld delivery_ids, third_party_delivery_ids,
    # appeal_ids, task_ids, ask_ids, and page_ids up front
    own_delivery_ids: set[str] = set()
    third_party_delivery_ids: set[str] = set()
    for section in ("notices", "deliveries"):
        for item in raw_bundle.get(section, ()):
            if not isinstance(item, dict):
                continue
            did = item.get("delivery_id")
            if item.get("card_id") in withheld_cards:
                if isinstance(did, str) and did:
                    third_party_delivery_ids.add(did)
                continue
            if item.get("_bitemporal_third_party") is not True and effective_requester.matches(item.get("recipient_ref")):
                if isinstance(did, str) and did:
                    own_delivery_ids.add(did)
            else:
                if isinstance(did, str) and did:
                    third_party_delivery_ids.add(did)
    third_party_delivery_ids -= own_delivery_ids

    # Detect unverified appeal.opened events before admitting appeals
    unverified_appeal_ids: set[str] = set()
    for event in raw_bundle.get("timeline", ()):
        if not isinstance(event, dict) or event.get("card_id") in withheld_cards:
            continue
        if event.get("literal") == "appeal.opened":
            if not _is_verified_own_appeal_opened_event(
                event, effective_requester, own_report_ids=own_report_ids
            ):
                payload = event.get("payload")
                if isinstance(payload, dict) and isinstance(payload.get("appeal_id"), str):
                    unverified_appeal_ids.add(payload["appeal_id"])

    own_appeal_ids: set[str] = set()
    for app_row in raw_bundle.get("appeals", ()):
        if not isinstance(app_row, dict):
            continue
        if app_row.get("card_id") in withheld_cards:
            continue
        if _is_verified_own_appeal(
            app_row,
            effective_requester,
            own_report_ids=own_report_ids,
            unverified_appeal_ids=unverified_appeal_ids,
        ):
            aid = app_row.get("appeal_id")
            if isinstance(aid, str) and aid:
                own_appeal_ids.add(aid)
    for event in raw_bundle.get("timeline", ()):
        if not isinstance(event, dict) or event.get("card_id") in withheld_cards:
            continue
        if event.get("literal") == "appeal.opened" and _is_verified_own_appeal_opened_event(
            event, effective_requester, own_report_ids=own_report_ids
        ):
            payload = event.get("payload")
            if isinstance(payload, dict) and isinstance(payload.get("appeal_id"), str):
                own_appeal_ids.add(payload["appeal_id"])

    own_task_ids: set[str] = set()
    third_party_entity_ids: set[str] = set()
    for rr_task in raw_bundle.get("restore_reach_tasks", ()):
        if not isinstance(rr_task, dict):
            continue
        tid = rr_task.get("task_id")
        if isinstance(tid, str) and tid:
            if effective_requester.matches(rr_task.get("member_ref")):
                own_task_ids.add(tid)
            else:
                third_party_entity_ids.add(tid)
    for event in raw_bundle.get("timeline", ()):
        if not isinstance(event, dict) or event.get("card_id") in withheld_cards:
            continue
        lit = event.get("literal")
        payload = event.get("payload")
        if isinstance(lit, str) and lit.startswith("restore_reach.") and isinstance(payload, dict):
            tid = payload.get("task_id")
            if isinstance(tid, str) and tid:
                if effective_requester.matches(payload.get("member_ref")):
                    own_task_ids.add(tid)
                else:
                    third_party_entity_ids.add(tid)

    own_ask_ids: set[str] = set()
    for ask_row in raw_bundle.get("ride_back_asks", ()):
        if not isinstance(ask_row, dict) or ask_row.get("card_id") in withheld_cards:
            continue
        ask_id = ask_row.get("ask_id")
        if isinstance(ask_id, str) and ask_id:
            if ask_row.get("report_id") in own_report_ids:
                own_ask_ids.add(ask_id)
            else:
                third_party_entity_ids.add(ask_id)
    for event in raw_bundle.get("timeline", ()):
        if not isinstance(event, dict) or event.get("card_id") in withheld_cards:
            continue
        lit = event.get("literal")
        payload = event.get("payload")
        if lit in ("verification.confirmed", "verification.negative") and _is_member_authored_event(event):
            if effective_requester.matches(event.get("actor_ref")) and isinstance(payload, dict):
                ask_id = payload.get("ask_id")
                if isinstance(ask_id, str) and ask_id:
                    own_ask_ids.add(ask_id)

    # Positive allowlist for page ownership: ANY unknown or third-party subject_kind
    # enters third_party_page_ids and is excluded from own_page_ids (fail-closed).
    own_page_ids: set[str] = set()
    third_party_page_ids: set[str] = set()
    for page_row in raw_bundle.get("pages", ()):
        if not isinstance(page_row, dict):
            continue
        pid = page_row.get("page_id")
        if not isinstance(pid, str) or not pid:
            continue
        if _is_admitted_page_subject(
            page_row,
            own_report_ids=own_report_ids,
            own_appeal_ids=own_appeal_ids,
            own_task_ids=own_task_ids,
            third_party_entity_ids=third_party_entity_ids,
        ):
            own_page_ids.add(pid)
        else:
            third_party_page_ids.add(pid)
    for event in raw_bundle.get("timeline", ()):
        if not isinstance(event, dict):
            continue
        lit = event.get("literal")
        payload = event.get("payload")
        if isinstance(lit, str) and lit.startswith("page.") and isinstance(payload, dict):
            pid = payload.get("page_id")
            if isinstance(pid, str) and pid and (
                payload.get("subject_kind") is not None or payload.get("class") == "high_need_unreached"
            ):
                if _is_admitted_page_subject(
                    payload,
                    own_report_ids=own_report_ids,
                    own_appeal_ids=own_appeal_ids,
                    own_task_ids=own_task_ids,
                    third_party_entity_ids=third_party_entity_ids,
                ):
                    own_page_ids.add(pid)
                else:
                    third_party_page_ids.add(pid)
    own_page_ids -= third_party_page_ids

    discovered = _harvest_third_party_refs(
        raw_bundle,
        effective_requester,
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

    # 1. Reports: preserve ONLY requester's own verified, non-withheld reports
    own_reports: list[dict] = []
    for idx, report in enumerate(raw_bundle.get("reports", ())):
        if not isinstance(report, dict):
            counts["third_party_reports_stripped"] += 1
            continue
        if report.get("card_id") in withheld_cards:
            continue
        if not _is_verified_own_report(report, effective_requester):
            counts["third_party_reports_stripped"] += 1
            continue
        own_reports.append(
            _redact_value(
                report,
                requester=effective_requester,
                known_refs=known_refs,
                counts=counts,
                depth=1,
                path=f"$.reports[{idx}]",
                own_report_ids=own_report_ids,
            )
        )

    # 2. Notices / deliveries: preserve ONLY those directed to requester on non-withheld cards
    own_notices: list[dict] = []
    for idx, notice in enumerate(raw_bundle.get("notices", ())):
        if not isinstance(notice, dict):
            counts["third_party_recipients_stripped"] += 1
            continue
        if notice.get("card_id") in withheld_cards:
            continue
        if notice.get("_bitemporal_third_party") is True or not effective_requester.matches(notice.get("recipient_ref")):
            counts["third_party_recipients_stripped"] += 1
            continue
        own_notices.append(
            _redact_value(
                notice,
                requester=effective_requester,
                known_refs=known_refs,
                counts=counts,
                depth=1,
                path=f"$.notices[{idx}]",
                own_report_ids=own_report_ids,
            )
        )

    own_deliveries: list[dict] | None = None
    if "deliveries" in raw_bundle:
        own_deliveries = []
        for idx, delivery in enumerate(raw_bundle.get("deliveries", ())):
            if not isinstance(delivery, dict):
                counts["third_party_recipients_stripped"] += 1
                continue
            if delivery.get("card_id") in withheld_cards:
                continue
            if delivery.get("_bitemporal_third_party") is True or not effective_requester.matches(delivery.get("recipient_ref")):
                counts["third_party_recipients_stripped"] += 1
                continue
            own_deliveries.append(
                _redact_value(
                    delivery,
                    requester=effective_requester,
                    known_refs=known_refs,
                    counts=counts,
                    depth=1,
                    path=f"$.deliveries[{idx}]",
                    own_report_ids=own_report_ids,
                )
            )

    # 3. Appeals: preserve ONLY requester's own verified appeals on non-withheld cards
    own_appeals: list[dict] = []
    for idx, appeal_row in enumerate(raw_bundle.get("appeals", ())):
        if not isinstance(appeal_row, dict):
            counts["third_party_appeals_stripped"] += 1
            continue
        if appeal_row.get("card_id") in withheld_cards:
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
                depth=1,
                path=f"$.appeals[{idx}]",
                own_report_ids=own_report_ids,
            )
        )

    # 4. Timeline: drop withheld elevated cards; isolate ALL third-party & unknown events
    safe_timeline: list[dict] = []
    for idx, event in enumerate(raw_bundle.get("timeline", ())):
        if not isinstance(event, dict):
            continue
        if event.get("card_id") in withheld_cards:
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
            stripped_ev: dict[str, Any] = {
                "seq": event.get("seq"),
                "event_id": event.get("event_id"),
                "card_id": event.get("card_id"),
                "literal": event.get("literal"),
                "actor_ref": REDACTION_MARKER,
                "row_hash": event.get("row_hash"),
                "payload": {},
                "third_party_event_redacted": True,
            }
            if "prev_hash" in event:
                stripped_ev["prev_hash"] = event["prev_hash"]
            safe_timeline.append(stripped_ev)
            continue

        ev_copy = copy.deepcopy(event)
        ev_copy.pop("_bitemporal_third_party", None)
        ev_literal = ev_copy.get("literal") if isinstance(ev_copy.get("literal"), str) else None
        ev_payload = ev_copy.get("payload")
        if isinstance(ev_payload, dict):
            if "reached_at_end" in ev_payload:
                raw_reached = ev_payload["reached_at_end"]
                if isinstance(raw_reached, list):
                    own_reached = [
                        d for d in raw_reached if isinstance(d, str) and d in own_delivery_ids
                    ]
                    stripped_cnt = len(raw_reached) - len(own_reached)
                    if stripped_cnt > 0:
                        counts["third_party_recipients_stripped"] += stripped_cnt
                    if own_reached:
                        ev_payload["reached_at_end"] = own_reached
                    else:
                        ev_payload.pop("reached_at_end", None)
                else:
                    counts["third_party_fields_redacted"] += 1
                    ev_payload.pop("reached_at_end", None)
            if (
                ev_literal is not None
                and ev_literal.startswith("verification.")
                and "ask_id" in ev_payload
            ):
                ask_val = ev_payload["ask_id"]
                if ask_val is not None and (not isinstance(ask_val, str) or ask_val not in own_ask_ids):
                    counts["third_party_fields_redacted"] += 1
                    ev_payload.pop("ask_id", None)
        actor_ref = ev_copy.get("actor_ref")
        if isinstance(actor_ref, str) and not effective_requester.matches(actor_ref):
            ev_copy["actor_ref"] = _redact_text(
                actor_ref, requester=effective_requester, known_refs=known_refs, counts=counts
            )
        redacted_ev: dict[str, Any] = {}
        for k_idx, (k, v) in enumerate(ev_copy.items()):
            if k == "actor_ref":
                redacted_ev[k] = v
            else:
                seg = _safe_error_segment(k, k_idx)
                is_fixed_ev_key = isinstance(k, str) and k in _FIXED_SCHEMA_KEYS
                safe_ev_k = (
                    _redact_text(
                        k,
                        requester=effective_requester,
                        known_refs=() if is_fixed_ev_key else known_refs,
                        counts=counts,
                    )
                    if isinstance(k, str)
                    else k
                )
                redacted_ev[safe_ev_k] = _redact_value(
                    v,
                    requester=effective_requester,
                    known_refs=known_refs,
                    counts=counts,
                    key_name=k if isinstance(k, str) else None,
                    depth=2,
                    path=f"$.timeline[{idx}]{seg}",
                    own_report_ids=own_report_ids,
                    in_free_payload=(isinstance(k, str) and k in _FREE_PAYLOAD_CONTAINER_KEYS),
                    event_literal=ev_literal,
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

    # Fail-closed final verification: refuse handover rather than leak
    verify_bundle_clean(
        out,
        requester=effective_requester,
        known_third_party_refs=all_third_party,
        own_task_ids=own_task_ids,
        own_ask_ids=own_ask_ids,
        own_page_ids=own_page_ids,
        third_party_page_ids=third_party_page_ids,
        third_party_delivery_ids=third_party_delivery_ids,
    )
    return out


def canonical_bundle_bytes(bundle: dict) -> bytes:
    """Deterministic UTF-8 canonical JSON encoding of a redacted subject-access bundle."""
    return json.dumps(
        bundle,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def canonical_bundle_sha256(bundle: dict) -> bytes:
    """32-byte SHA-256 digest over the canonical redacted bundle bytes."""
    return hashlib.sha256(canonical_bundle_bytes(bundle)).digest()


def requester_commitment(key: bytes, tenant_id: str, requester: RequesterIdentity) -> bytes:
    """32-byte keyed HMAC commitment to the requester's stable canonical identity.

    Derived from the requester's stable `member_ref` (`handle:...`) when present
    so adding/updating an email or phone contact never invalidates replay ownership.
    """
    checked_key = _validate_commitment_key(key)
    canon_tenant = canonical_tenant_id(tenant_id)
    msg = b"\x00".join((
        _COMMITMENT_DOMAIN,
        canon_tenant.encode("ascii"),
        requester.primary_ref().encode("utf-8"),
    ))
    return hmac.new(checked_key, msg, hashlib.sha256).digest()


# ── Part B: Libration-Direct Fulfillment Eligibility & Pure Assembly ─────────
@dataclass(frozen=True)
class DirectRoadEligibility:
    """Audited decision on whether Libration-direct fulfillment is lawful."""

    eligible: bool
    trigger_kind: str | None
    reason_code: str
    deadline_minutes: int | None = None


@dataclass(frozen=True)
class PreparedDirectFulfillment:
    """Verified, redacted direct-road handover ready for durable audit recording."""

    tenant_id: str
    request_id: str
    requester_commitment: bytes
    trigger_kind: str
    fulfilled_by: str
    requested_at: datetime
    fulfilled_at: datetime
    deadline_minutes: int | None
    bundle: dict
    bundle_sha256: bytes
    redaction_count: int
    redaction_summary: dict[str, int]

    def audit_dict(self) -> dict[str, Any]:
        """Value-free audit dictionary containing ZERO PII."""
        return {
            "tenant_id": self.tenant_id,
            "request_id": self.request_id,
            "requester_commitment_hex": self.requester_commitment.hex(),
            "trigger_kind": self.trigger_kind,
            "fulfilled_by": self.fulfilled_by,
            "requested_at": self.requested_at.isoformat(),
            "fulfilled_at": self.fulfilled_at.isoformat(),
            "deadline_minutes": self.deadline_minutes,
            "bundle_sha256_hex": self.bundle_sha256.hex(),
            "redaction_count": self.redaction_count,
            "redaction_summary": dict(self.redaction_summary),
        }


@dataclass(frozen=True)
class DirectFulfillmentRecord:
    """Durable append-only audit row from `spine.subject_access_direct_fulfillments`."""

    fulfillment_id: str
    tenant_id: str
    request_id: str
    requester_commitment: bytes
    trigger_kind: str
    fulfilled_by: str
    requested_at: datetime
    fulfilled_at: datetime
    deadline_minutes: int | None
    bundle_sha256: bytes
    redaction_count: int
    redaction_summary: dict[str, int]
    recorded_at: datetime


@dataclass(frozen=True)
class DirectFulfillmentResult:
    """Outcome of a Libration-direct subject-access fulfillment call."""

    record: DirectFulfillmentRecord
    bundle: dict
    idempotent_replay: bool


def evaluate_direct_road_eligibility(
    *,
    requested_at: datetime,
    now: datetime,
    institutional_final_class: str | None = None,
    institutional_final_at: datetime | None = None,
    institution_refused: bool = False,
    active_shield_seat_count: int = 1,
    institution_suspended_or_refused: bool = False,
    deadline_minutes: int = DEFAULT_STATUTORY_DEADLINE_MINUTES,
) -> DirectRoadEligibility:
    """Decide fail-closed whether Libration may fulfill a subject-access request directly.

    All timestamps MUST be explicit timezone-aware datetimes; wall clock is never
    read here. Causal ordering (`now >= requested_at`, and `now >= institutional_final_at`
    for `institutional_refusal`), strict `bool` flags, closed
    `institutional_final_class` vocabulary, and `answered_after_proof`
    precedence are strictly enforced.
    """
    req_at = _require_aware_datetime(requested_at, label="requested_at")
    now_at = _require_aware_datetime(now, label="now")
    final_at = (
        _require_aware_datetime(institutional_final_at, label="institutional_final_at")
        if institutional_final_at is not None
        else None
    )
    if now_at < req_at:
        raise CausalTimestampError("now cannot predate requested_at")
    if type(institution_refused) is not bool:
        raise ValueError("institution_refused must be a bool")
    if type(institution_suspended_or_refused) is not bool:
        raise ValueError("institution_suspended_or_refused must be a bool")
    if institutional_final_class is not None and institutional_final_class not in KNOWN_ANSWER_CLASSES:
        raise ValueError("unknown institutional_final_class")
    if type(deadline_minutes) is not int or not (
        MIN_DEADLINE_MINUTES <= deadline_minutes <= MAX_DEADLINE_MINUTES
    ):
        raise ValueError(
            f"deadline_minutes must be an integer between {MIN_DEADLINE_MINUTES} "
            f"and {MAX_DEADLINE_MINUTES}"
        )
    if type(active_shield_seat_count) is not int or active_shield_seat_count < 0:
        raise ValueError("active_shield_seat_count must be a non-negative integer")

    # 1. Completed institutional fulfillment ALWAYS takes precedence (Gate-2 restraint)
    if institutional_final_class == FULFILLED_FINAL_CLASS:
        return DirectRoadEligibility(
            eligible=False,
            trigger_kind=None,
            reason_code="already_fulfilled_by_institution",
            deadline_minutes=None,
        )

    # 2. Explicit institutional refusal or unfulfilled closure
    if institution_refused or institutional_final_class in UNFULFILLED_CLOSURE_CLASSES:
        if final_at is not None and now_at < final_at:
            raise CausalTimestampError(
                "institutional_refusal fulfillment cannot predate record_requests.final_at"
            )
        return DirectRoadEligibility(
            eligible=True,
            trigger_kind="institutional_refusal",
            reason_code="institutional_refusal",
            deadline_minutes=None,
        )

    # 3. Institution unavailable (Gate-7 refusal/suspension or zero active shield seats)
    if institution_suspended_or_refused or active_shield_seat_count == 0:
        return DirectRoadEligibility(
            eligible=True,
            trigger_kind="institution_unavailable",
            reason_code="institution_unavailable",
            deadline_minutes=None,
        )

    # 4. Institutional statutory/policy response deadline elapsed without fulfillment
    if (now_at - req_at) >= timedelta(minutes=deadline_minutes):
        return DirectRoadEligibility(
            eligible=True,
            trigger_kind="institutional_deadline_elapsed",
            reason_code="institutional_deadline_elapsed",
            deadline_minutes=deadline_minutes,
        )

    # Gate-2 restraint: active institution within its response window
    return DirectRoadEligibility(
        eligible=False,
        trigger_kind=None,
        reason_code="institution_within_deadline",
        deadline_minutes=None,
    )


def prepare_direct_fulfillment(
    *,
    tenant_id: str,
    request_id: str,
    requester: RequesterIdentity,
    raw_bundle: dict,
    requested_at: datetime,
    now: datetime,
    fulfilled_by: str,
    commitment_key: bytes,
    known_third_party_refs: Iterable[str] = (),
    institutional_final_class: str | None = None,
    institutional_final_at: datetime | None = None,
    institution_refused: bool = False,
    active_shield_seat_count: int = 1,
    institution_suspended_or_refused: bool = False,
    deadline_minutes: int = DEFAULT_STATUTORY_DEADLINE_MINUTES,
) -> PreparedDirectFulfillment:
    """Validate eligibility, bind tenant/requester, and redact the direct-road bundle.

    Institutional refusal NEVER bypasses Part A's fail-closed third-party redaction.
    """
    canon_tenant = canonical_tenant_id(tenant_id)
    canon_req = _canonical_uuid(request_id, label="request_id")
    actor = _validate_direct_actor(fulfilled_by)
    key = _validate_commitment_key(commitment_key)

    if not isinstance(raw_bundle, dict) or "tenant_id" not in raw_bundle:
        raise ValueError("raw_bundle must be a dict carrying tenant_id")
    bundle_tenant = canonical_tenant_id(raw_bundle["tenant_id"])
    if bundle_tenant != canon_tenant:
        raise OwnershipVerificationError(
            "raw_bundle tenant does not match requested tenant"
        )

    decision = evaluate_direct_road_eligibility(
        requested_at=requested_at,
        now=now,
        institutional_final_class=institutional_final_class,
        institutional_final_at=institutional_final_at,
        institution_refused=institution_refused,
        active_shield_seat_count=active_shield_seat_count,
        institution_suspended_or_refused=institution_suspended_or_refused,
        deadline_minutes=deadline_minutes,
    )
    if not decision.eligible or decision.trigger_kind is None:
        raise DirectFulfillmentNotEligibleError(decision.reason_code)

    # Unconditionally run Part A's fail-closed third-party redactor & verifier
    redacted = redact_subject_access_bundle(
        raw_bundle,
        requester=requester,
        known_third_party_refs=known_third_party_refs,
    )
    digest = canonical_bundle_sha256(redacted)
    commit = requester_commitment(key, canon_tenant, requester)
    summary = dict(redacted["redaction_summary"])

    return PreparedDirectFulfillment(
        tenant_id=canon_tenant,
        request_id=canon_req,
        requester_commitment=commit,
        trigger_kind=decision.trigger_kind,
        fulfilled_by=actor,
        requested_at=requested_at,
        fulfilled_at=now,
        deadline_minutes=decision.deadline_minutes,
        bundle=redacted,
        bundle_sha256=digest,
        redaction_count=int(summary["total_redactions"]),
        redaction_summary=summary,
    )


# ── Bitemporal Contact & Delivery Receipt Helpers ────────────────────────────
def _build_bitemporal_contact_index(
    contact_rows: Iterable[tuple[Any, Any, Any, datetime, datetime | None]],
) -> dict[str, list[tuple[str, datetime, datetime | None]]]:
    """Index `(member_ref, channel, endpoint, mirrored_at, superseded_at)` rows
    by canonical email/phone endpoint for bitemporal ownership evaluation."""
    index: dict[str, list[tuple[str, datetime, datetime | None]]] = {}
    for m_ref, ch, ep, mir_at, sup_at in contact_rows:
        if not isinstance(m_ref, str) or not isinstance(ep, str):
            continue
        kind = "email" if ch == "email" else ("phone" if ch == "sms" else None)
        canon = _try_canonical_identity(ep, kind=kind)
        if canon is None:
            canon = _try_canonical_identity(ep)
        if canon is not None and canon.startswith(("email:", "phone:")):
            index.setdefault(canon, []).append((m_ref, mir_at, sup_at))
    return index


def _endpoint_matches_requester_at(
    candidate: Any,
    ts: datetime,
    requester: RequesterIdentity,
    contact_index: dict[str, list[tuple[str, datetime, datetime | None]]],
) -> bool:
    """Evaluate ownership of `candidate` bitemporally at timestamp `ts`.

    * Direct handles (`member_ref`, `reporter-of:<own_report_id>`, numeric
      member handles) are bound to the single member and never reassigned.
    * Email/phone endpoints tracked in `spine.member_contacts` match `requester`
      at `ts` ONLY if `requester`'s `member_ref` held that endpoint at `ts`
      (`mirrored_at <= ts AND (superseded_at IS NULL OR superseded_at > ts)`):
      - A phone reassigned from Bob (`superseded_at = T1`) to Alice (`mirrored_at = T2`)
        NEVER matches Alice for Bob's prior report at `T_bob < T1`.
      - Alice's own superseded historical email (`[T0, T1)`) STILL matches Alice
        for Alice's historical report at `T_old < T1`.
    """
    if not isinstance(candidate, str) or not candidate:
        return False

    # 1. Exact handle / EPPN / leading-'@' member_ref / reporter-of / numeric handle match
    low = candidate.strip(" ").lower()
    if not low.startswith(("mailto:", "tel:", "sms:", "callto:")):
        h = _try_canonical_identity(candidate, kind="handle")
        if h is not None and h in requester.canonical_refs:
            return True

    # 2. Email / phone endpoint — evaluate bitemporally against member_contacts when tracked
    canon = _try_canonical_identity(candidate)
    if canon is None:
        return False
    if canon.startswith("handle:"):
        return canon in requester.canonical_refs

    req_member_ref = (
        requester.stable_member_ref[len("handle:"):]
        if requester.stable_member_ref is not None and requester.stable_member_ref.startswith("handle:")
        else None
    )
    holders = contact_index.get(canon)
    if holders is not None and req_member_ref is not None:
        return any(
            m_ref == req_member_ref and mir_at <= ts and (sup_at is None or sup_at > ts)
            for m_ref, mir_at, sup_at in holders
        )
    return requester.matches(candidate)


def _resolve_delivery_receipt_ref(
    db_receipt_ref: str | None,
    accepted_at: datetime | None,
    sealed_receipt_ref: str | None,
    *,
    as_of: datetime | None,
) -> str | None:
    """Resolve immutable `receipt_ref` as of `as_of` (Finding 8).

    Real `notify/send.py` writes `receipt_ref` and `accepted_at` write-once onto
    `spine.delivery_projections` (0089) rather than inside `delivery.state_changed`.
    Gating on `accepted_at IS NOT NULL AND accepted_at <= as_of` preserves real
    provider receipts while guaranteeing replay parity when an accept lands after `as_of`.
    """
    if accepted_at is not None:
        if as_of is not None and accepted_at > as_of:
            return None
        return db_receipt_ref if db_receipt_ref is not None else sealed_receipt_ref
    return sealed_receipt_ref


def _parse_iso_datetime(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if dt.tzinfo is None or dt.utcoffset() is None:
            return None
        return dt
    except ValueError:
        return None


# ── Live PostgreSQL Seams (assert_session_tenant + FORCE RLS) ────────────────
def _stage_direct_member_view(
    cur,
    *,
    tenant_id: str,
    request_id: str,
    fulfilled_by: str,
    viewed_at: datetime,
    is_replay: bool,
    seal_salt: bytes | None = None,
) -> None:
    """Atomically stage an `access.member_view` proof-chain event via `access.stage`.

    Emits ONLY a per-request salted commitment (`record_requests.seal_ref(...)`
    under `record_requests.seal_salt`, or a fresh random 32-byte salt if the
    request row has already been scrubbed) — NEVER cross-card `card`/`report`/
    `appeal`/`notice` ID lists and NEVER a static per-member HMAC pseudonym — so
    globally exported tenant chains (`export_card`) preserve `#675` cross-card
    non-linkability and `#528` post-scrub unlinkability.
    """
    salt = bytes(seal_salt) if seal_salt is not None else secrets.token_bytes(32)
    request_tie = record_requests.seal_ref(salt, tenant_id, request_id)
    subjects = {"record_request": [request_tie]}
    access.stage(
        cur,
        tenant_id=tenant_id,
        literal=access.MEMBER_VIEW,
        card_id=None,
        actor={"type": "system_job", "ref": fulfilled_by},
        payload={
            "scope": "subject_access.direct",
            "route": "subject_access.direct_fulfillment",
            "purpose": "direct_fulfillment_replay" if is_replay else "direct_fulfillment",
            "seat": None,
            "subjects": subjects,
            "count": 1,
            "at": viewed_at.isoformat(),
        },
    )


def verify_member_session_ownership(
    conn,
    *,
    tenant_id: str,
    session_token: str,
    now: datetime,
) -> RequesterIdentity:
    """Verify an active, unended, unexpired member session AND live campus
    membership at explicit clock `now` (departed members are refused by the
    stricter door).

    Returns the authenticated `RequesterIdentity` bound strictly to that single
    member's case-exact `member_ref` and all `member_contacts` endpoints ever
    held by that `member_ref` up to `now` (`mirrored_at <= now`); bitemporal
    ownership against `mirrored_at`/`superseded_at` is enforced per row in
    `assemble_member_record_from_db`.
    """
    tenant_id = canonical_tenant_id(tenant_id)
    now_at = _require_aware_datetime(now, label="now")
    if not isinstance(session_token, str) or not session_token:
        raise OwnershipVerificationError("missing member session token")
    token_hash = hashlib.sha256(session_token.encode("utf-8")).digest()

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT member_ref, started_at, ends_at, ended_at "
            "FROM spine.member_sign_ins "
            "WHERE tenant_id = %s AND kind = 'session' AND token_hash = %s",
            (tenant_id, token_hash),
        )
        row = cur.fetchone()
        if row is None:
            raise OwnershipVerificationError("no matching member session on this campus")
        member_ref, started_at, ends_at, ended_at = row
        if ended_at is not None or now_at < started_at or now_at >= ends_at:
            raise OwnershipVerificationError("member session is ended or expired")

        # Enforce live campus membership at explicit clock `now`: the stricter
        # door still applies to departed members (#504).
        cur.execute(
            "SELECT EXISTS ("
            "  SELECT 1 FROM spine.memberships m "
            "  WHERE m.tenant_id = %s "
            "    AND m.member_ref = %s "
            "    AND m.superseded_at IS NULL "
            "    AND m.valid_from <= %s "
            "    AND (m.valid_to IS NULL OR m.valid_to > %s)"
            ")",
            (tenant_id, member_ref, now_at, now_at),
        )
        if not cur.fetchone()[0]:
            raise OwnershipVerificationError(
                "member has no active campus membership; stricter door applies"
            )

        # Include all contacts mirrored for this member_ref up to `now` (active +
        # superseded) so historical reports filed under superseded contacts stay
        # accessible while bitemporal matching blocks reassigned third-party rows.
        cur.execute(
            "SELECT channel, endpoint FROM spine.member_contacts "
            "WHERE tenant_id = %s AND member_ref = %s "
            "AND mirrored_at <= %s "
            "ORDER BY contact_id",
            (tenant_id, member_ref, now_at),
        )
        contacts = cur.fetchall()

    emails = [ep for ch, ep in contacts if ch == "email" and isinstance(ep, str)]
    phones = [ep for ch, ep in contacts if ch == "sms" and isinstance(ep, str)]
    return RequesterIdentity.from_values(
        handles=(member_ref,),
        emails=emails,
        phones=phones,
    )


def verify_request_token_ownership(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    request_token: str,
) -> None:
    """Verify in constant time that `request_token` opens `(tenant_id, request_id)`."""
    tenant_id = canonical_tenant_id(tenant_id)
    canon_req = _canonical_uuid(request_id, label="request_id")
    digest = record_requests.hash_of(request_token) if isinstance(request_token, str) else None
    if digest is None:
        raise OwnershipVerificationError("invalid record request token shape")

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT token_hash FROM spine.record_requests "
            "WHERE tenant_id = %s AND request_id = %s",
            (tenant_id, canon_req),
        )
        row = cur.fetchone()
    if row is None or not hmac.compare_digest(bytes(row[0]), digest):
        raise OwnershipVerificationError("record request token does not match request")


def assemble_member_record_from_db(
    conn,
    *,
    tenant_id: str,
    requester: RequesterIdentity,
    as_of: datetime | None = None,
) -> tuple[dict, tuple[str, ...]]:
    """Read raw tenant-scoped records touching `requester` plus known third-party refs.

    Derives card status, delivery status, and appeal status strictly from
    immutable append-only rows, write-once `delivery_projections.receipt_ref`/
    `accepted_at <= as_of`, and sealed `spine.events` (`recorded_at <= as_of`),
    so post-fulfillment updates NEVER break idempotent replay. Enforces:
      * Bitemporal contact ownership (`mirrored_at <= ts AND (superseded_at IS NULL
        OR superseded_at > ts)`) on endpoint-matched reports, deliveries, appeals,
        and timeline acts.
      * Verified `verification_tier` on `spine.reports` AND verified ownership on
        `spine.appeals` / `appeal.opened` (rejecting unverified `self_asserted`
        appeals and preventing their birthed cards from entering the handover).
      * W6-3 elevated-card withholding.
      * Exhaustive third-party ID harvesting across `reports`, `delivery_projections`,
        `appeals`, `restore_reach_tasks`, `ride_back_asks`, `pages`,
        `member_contacts`, `memberships`, and `declared_dependencies`.
    """
    tenant_id = canonical_tenant_id(tenant_id)
    as_of_at = _require_aware_datetime(as_of, label="as_of") if as_of is not None else None
    third_party_refs: set[str] = set()

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)

        if as_of_at is not None:
            cur.execute(
                "SELECT member_ref, channel, endpoint, mirrored_at, superseded_at "
                "FROM spine.member_contacts "
                "WHERE tenant_id = %s AND mirrored_at <= %s "
                "ORDER BY contact_id",
                (tenant_id, as_of_at),
            )
            contact_rows = cur.fetchall()
            cur.execute(
                "SELECT DISTINCT member_ref FROM spine.memberships "
                "WHERE tenant_id = %s AND mirrored_at <= %s",
                (tenant_id, as_of_at),
            )
            membership_rows = cur.fetchall()
            cur.execute(
                "SELECT DISTINCT member_ref FROM spine.declared_dependencies "
                "WHERE tenant_id = %s AND placed_at <= %s",
                (tenant_id, as_of_at),
            )
            declared_rows = cur.fetchall()

            cur.execute(
                "SELECT report_id, card_id, reporter_ref, source_channel, "
                "verification_tier, shield_level, content_text, occurred_at, "
                "received_at, provenance "
                "FROM spine.reports WHERE tenant_id = %s AND received_at <= %s "
                "ORDER BY received_at, report_id",
                (tenant_id, as_of_at),
            )
            all_reports = cur.fetchall()

            cur.execute(
                "SELECT d.delivery_id, d.notice_id, n.card_id, d.recipient_ref, "
                "d.channel, d.endpoint, d.created_at, d.receipt_ref, d.accepted_at "
                "FROM spine.delivery_projections d "
                "JOIN spine.notices n ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
                "WHERE d.tenant_id = %s AND d.created_at <= %s "
                "ORDER BY d.created_at, d.delivery_id",
                (tenant_id, as_of_at),
            )
            all_deliveries = cur.fetchall()

            cur.execute(
                "SELECT appeal_id, card_id, opened_by, concerns, created_at "
                "FROM spine.appeals WHERE tenant_id = %s AND created_at <= %s "
                "ORDER BY created_at, appeal_id",
                (tenant_id, as_of_at),
            )
            all_appeals = cur.fetchall()

            cur.execute(
                "SELECT payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'appeal.opened' AND created_at <= %s "
                "ORDER BY created_at, staging_seq",
                (tenant_id, as_of_at),
            )
            staged_appeal_opened = cur.fetchall()
            cur.execute(
                "SELECT payload FROM spine.events "
                "WHERE tenant_id = %s AND literal = 'appeal.opened' AND recorded_at <= %s "
                "ORDER BY seq ASC",
                (tenant_id, as_of_at),
            )
            sealed_appeal_opened = cur.fetchall()

            cur.execute(
                "SELECT task_id, member_ref FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND opened_at <= %s "
                "ORDER BY opened_at, task_id",
                (tenant_id, as_of_at),
            )
            all_rr_tasks = cur.fetchall()
            cur.execute(
                "SELECT ask_id, card_id, report_id FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND created_at <= %s "
                "ORDER BY created_at, ask_id",
                (tenant_id, as_of_at),
            )
            all_ride_back_asks = cur.fetchall()
            cur.execute(
                "SELECT page_id, subject_kind, subject_id, card_id FROM spine.pages "
                "WHERE tenant_id = %s AND sent_at <= %s "
                "ORDER BY sent_at, page_id",
                (tenant_id, as_of_at),
            )
            all_pages = cur.fetchall()
        else:
            cur.execute(
                "SELECT member_ref, channel, endpoint, mirrored_at, superseded_at "
                "FROM spine.member_contacts "
                "WHERE tenant_id = %s ORDER BY contact_id",
                (tenant_id,),
            )
            contact_rows = cur.fetchall()
            cur.execute(
                "SELECT DISTINCT member_ref FROM spine.memberships "
                "WHERE tenant_id = %s",
                (tenant_id,),
            )
            membership_rows = cur.fetchall()
            cur.execute(
                "SELECT DISTINCT member_ref FROM spine.declared_dependencies "
                "WHERE tenant_id = %s",
                (tenant_id,),
            )
            declared_rows = cur.fetchall()

            cur.execute(
                "SELECT report_id, card_id, reporter_ref, source_channel, "
                "verification_tier, shield_level, content_text, occurred_at, "
                "received_at, provenance "
                "FROM spine.reports WHERE tenant_id = %s "
                "ORDER BY received_at, report_id",
                (tenant_id,),
            )
            all_reports = cur.fetchall()

            cur.execute(
                "SELECT d.delivery_id, d.notice_id, n.card_id, d.recipient_ref, "
                "d.channel, d.endpoint, d.created_at, d.receipt_ref, d.accepted_at "
                "FROM spine.delivery_projections d "
                "JOIN spine.notices n ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
                "WHERE d.tenant_id = %s "
                "ORDER BY d.created_at, d.delivery_id",
                (tenant_id,),
            )
            all_deliveries = cur.fetchall()

            cur.execute(
                "SELECT appeal_id, card_id, opened_by, concerns, created_at "
                "FROM spine.appeals WHERE tenant_id = %s "
                "ORDER BY created_at, appeal_id",
                (tenant_id,),
            )
            all_appeals = cur.fetchall()

            cur.execute(
                "SELECT payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'appeal.opened' "
                "ORDER BY created_at, staging_seq",
                (tenant_id,),
            )
            staged_appeal_opened = cur.fetchall()
            cur.execute(
                "SELECT payload FROM spine.events "
                "WHERE tenant_id = %s AND literal = 'appeal.opened' "
                "ORDER BY seq ASC",
                (tenant_id,),
            )
            sealed_appeal_opened = cur.fetchall()

            cur.execute(
                "SELECT task_id, member_ref FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s ORDER BY opened_at, task_id",
                (tenant_id,),
            )
            all_rr_tasks = cur.fetchall()
            cur.execute(
                "SELECT ask_id, card_id, report_id FROM spine.ride_back_asks "
                "WHERE tenant_id = %s ORDER BY created_at, ask_id",
                (tenant_id,),
            )
            all_ride_back_asks = cur.fetchall()
            cur.execute(
                "SELECT page_id, subject_kind, subject_id, card_id FROM spine.pages "
                "WHERE tenant_id = %s ORDER BY sent_at, page_id",
                (tenant_id,),
            )
            all_pages = cur.fetchall()

        contact_index = _build_bitemporal_contact_index(contact_rows)

        # Build authoritative appeal.opened metadata by appeal_id (staging + sealed)
        appeal_opened_meta: dict[str, dict[str, Any]] = {}
        for (pl,) in (*staged_appeal_opened, *sealed_appeal_opened):
            if isinstance(pl, dict) and isinstance(pl.get("appeal_id"), str):
                appeal_opened_meta[pl["appeal_id"]] = pl

        # Bind `reporter-of:<own_report_id>` ONLY for bitemporally verified own reports
        own_verified_report_ids: set[str] = set()
        own_reporter_handles: list[str] = []
        elevated_cards: set[str] = set()
        candidate_card_ids: set[str] = set()
        for rep_id, cid, rep_ref, _ch, tier, shield_level, _txt, _occ, rec_at, _prov in all_reports:
            cid_s = str(cid)
            if shield_level == "elevated":
                elevated_cards.add(cid_s)
            if tier in VERIFIED_REPORT_TIERS and _endpoint_matches_requester_at(
                rep_ref, rec_at, requester, contact_index
            ):
                rid_s = str(rep_id)
                own_verified_report_ids.add(rid_s)
                candidate_card_ids.add(cid_s)
                own_reporter_handles.append(f"reporter-of:{rid_s}")

        effective_requester = requester.with_extra_handles(own_reporter_handles)

        own_verified_delivery_ids: set[str] = set()
        for del_id, _nid, cid, rec_ref, _ch, _ep, cr_at, _rcpt, _acc_at in all_deliveries:
            if _endpoint_matches_requester_at(rec_ref, cr_at, effective_requester, contact_index):
                own_verified_delivery_ids.add(str(del_id))
                candidate_card_ids.add(str(cid))

        def _is_db_appeal_verified_own(
            app_s: str, opened_by: Any, concerns: Any, cr_at: datetime
        ) -> tuple[bool, str, str]:
            """Return `(is_own, verification_tier, via)` for a DB `spine.appeals` row."""
            meta = appeal_opened_meta.get(app_s)
            meta_tier = meta.get("tier") if isinstance(meta, dict) else None
            meta_via = meta.get("via") if isinstance(meta, dict) else None
            meta_concerns = meta.get("concerns") if isinstance(meta, dict) else None
            is_uncovered = (
                (isinstance(concerns, dict) and "uncovered_claim" in concerns)
                or (isinstance(meta_concerns, dict) and meta_concerns.get("kind") == "uncovered_claim")
            )
            if meta_via == "self_asserted":
                return False, str(meta_tier or "unverified"), "self_asserted"
            if meta_tier is not None and meta_tier not in VERIFIED_REPORT_TIERS:
                return False, str(meta_tier), str(meta_via or "self_asserted")
            if isinstance(opened_by, str) and opened_by.startswith("reporter-of:"):
                ref_rid = opened_by[len("reporter-of:"):]
                if ref_rid in own_verified_report_ids and not is_uncovered:
                    return True, str(meta_tier or "authenticated_member"), str(meta_via or "receipt")
                return False, str(meta_tier or "unverified"), str(meta_via or "self_asserted")
            if (
                meta_tier in VERIFIED_REPORT_TIERS
                and meta_via != "self_asserted"
                and _endpoint_matches_requester_at(opened_by, cr_at, effective_requester, contact_index)
            ):
                return True, str(meta_tier), str(meta_via or "verified")
            return False, str(meta_tier or "unverified"), str(meta_via or "self_asserted")

        own_verified_appeal_ids: set[str] = set()
        appeal_verification_by_id: dict[str, tuple[bool, str, str]] = {}
        for app_id, cid, opened_by, concerns, cr_at in all_appeals:
            app_s = str(app_id)
            is_own_app, app_tier, app_via = _is_db_appeal_verified_own(
                app_s, opened_by, concerns, cr_at
            )
            appeal_verification_by_id[app_s] = (is_own_app, app_tier, app_via)
            if is_own_app:
                own_verified_appeal_ids.add(app_s)
                if cid is not None:
                    candidate_card_ids.add(str(cid))

        card_list = sorted(candidate_card_ids)
        card_created_at: dict[str, datetime] = {}
        card_implicated_refs: dict[str, set[str]] = {}
        timeline_rows = []
        if card_list:
            cur.execute(
                "SELECT card_id, created_at, implicated_refs "
                "FROM spine.cards WHERE tenant_id = %s AND card_id = ANY(%s::uuid[])",
                (tenant_id, card_list),
            )
            for cid, cr_at, imp_refs in cur.fetchall():
                cid_s = str(cid)
                card_created_at[cid_s] = cr_at
                if imp_refs:
                    clean_imp = [r for r in imp_refs if isinstance(r, str) and has_visible_character(r)]
                    if clean_imp:
                        elevated_cards.add(cid_s)
                        card_implicated_refs.setdefault(cid_s, set()).update(clean_imp)

            if as_of_at is not None:
                cur.execute(
                    "SELECT seq, event_id, card_id, literal, actor_type, actor_ref, "
                    "payload, encode(row_hash, 'hex'), encode(prev_hash, 'hex'), recorded_at "
                    "FROM spine.events "
                    "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) AND recorded_at <= %s "
                    "ORDER BY seq ASC",
                    (tenant_id, card_list, as_of_at),
                )
            else:
                cur.execute(
                    "SELECT seq, event_id, card_id, literal, actor_type, actor_ref, "
                    "payload, encode(row_hash, 'hex'), encode(prev_hash, 'hex'), recorded_at "
                    "FROM spine.events "
                    "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                    "ORDER BY seq ASC",
                    (tenant_id, card_list),
                )
            timeline_rows = cur.fetchall()

        # Also harvest implicated_scope from sealed timeline events for W6-3 withholding
        for _seq, _ev_id, cid, _lit, _at, _ar, payload, _rh, _ph, _rec_at in timeline_rows:
            cid_s = str(cid) if cid is not None else None
            if cid_s and isinstance(payload, dict):
                for key in ("implicated_scope", "implicated_refs"):
                    refs = payload.get(key)
                    if isinstance(refs, list) and refs:
                        elevated_cards.add(cid_s)
                        card_implicated_refs.setdefault(cid_s, set()).update(
                            r for r in refs if isinstance(r, str)
                        )

        withheld_cards = {
            cid_s
            for cid_s in candidate_card_ids
            if cid_s in elevated_cards
            and any(effective_requester.matches(r) for r in card_implicated_refs.get(cid_s, ()))
        }
        own_card_ids = candidate_card_ids - withheld_cards
        timeline_rows = [
            row for row in timeline_rows
            if row[2] is not None and str(row[2]) in own_card_ids
        ]

        for m_ref, _ch, ep, _mir_at, _sup_at in contact_rows:
            # Never treat the requester's own historical contacts as third-party refs
            if isinstance(m_ref, str) and effective_requester.matches(m_ref):
                continue
            if isinstance(m_ref, str) and not effective_requester.matches(m_ref):
                third_party_refs.add(m_ref)
            if isinstance(ep, str) and not effective_requester.matches(ep):
                third_party_refs.add(ep)
        for (m_ref,) in membership_rows:
            if isinstance(m_ref, str) and not effective_requester.matches(m_ref):
                third_party_refs.add(m_ref)
        for (m_ref,) in declared_rows:
            if isinstance(m_ref, str) and not effective_requester.matches(m_ref):
                third_party_refs.add(m_ref)

    # Derive immutable `as_of` projections strictly from sealed `timeline_rows`
    delivery_id_by_key: dict[tuple[str, str, str], str] = {
        (str(nid), rec_ref, ch): str(del_id)
        for del_id, nid, _cid, rec_ref, ch, _ep, _cr_at, _rcpt, _acc_at in all_deliveries
        if isinstance(rec_ref, str) and isinstance(ch, str)
    }
    card_event_summary: dict[str, dict[str, Any]] = {}
    delivery_state_by_id: dict[str, str] = {}
    delivery_receipt_by_id: dict[str, str | None] = {}
    delivery_status_at_by_id: dict[str, str] = {}
    appeal_state_by_id: dict[str, str] = {}
    appeal_answer_by_id: dict[str, str | None] = {}

    for seq, _ev_id, cid, literal, _at, _ar, payload, _rh, _ph, rec_at in timeline_rows:
        cid_s = str(cid)
        rec_iso = rec_at.isoformat()
        cs = card_event_summary.get(cid_s)
        if cs is None:
            cs = {
                "card_created_at": card_created_at[cid_s].isoformat() if cid_s in card_created_at else None,
                "sealed_event_count": 0,
                "last_sealed_seq": None,
                "last_sealed_literal": None,
            }
            card_event_summary[cid_s] = cs
        cs["sealed_event_count"] += 1
        cs["last_sealed_seq"] = int(seq)
        cs["last_sealed_literal"] = literal

        if isinstance(payload, dict):
            if literal == "delivery.state_changed":
                did = payload.get("delivery_id")
                if isinstance(did, str) and did:
                    if isinstance(payload.get("to"), str):
                        delivery_state_by_id[did] = payload["to"]
                    if "receipt_ref" in payload:
                        delivery_receipt_by_id[did] = payload.get("receipt_ref")
                    delivery_status_at_by_id[did] = rec_iso
            elif literal == "delivery.endpoint_suppressed":
                did = payload.get("delivery_id")
                if not (isinstance(did, str) and did):
                    nid = payload.get("notice_id")
                    mref = payload.get("member_ref")
                    ch = payload.get("channel")
                    if isinstance(nid, str) and isinstance(mref, str) and isinstance(ch, str):
                        did = delivery_id_by_key.get((nid, mref, ch))
                if isinstance(did, str) and did:
                    delivery_state_by_id[did] = "endpoint_suppressed"
                    delivery_status_at_by_id[did] = rec_iso
            elif literal == "appeal.routed":
                aid = payload.get("appeal_id")
                if isinstance(aid, str) and aid and appeal_state_by_id.get(aid) != "answered":
                    appeal_state_by_id[aid] = "routed"
            elif literal == "appeal.answered":
                aid = payload.get("appeal_id")
                if isinstance(aid, str) and aid:
                    appeal_state_by_id[aid] = "answered"
                    appeal_answer_by_id[aid] = payload.get("outcome")

    for cid_s in own_card_ids:
        if cid_s not in card_event_summary:
            card_event_summary[cid_s] = {
                "card_created_at": card_created_at[cid_s].isoformat() if cid_s in card_created_at else None,
                "sealed_event_count": 0,
                "last_sealed_seq": None,
                "last_sealed_literal": None,
            }

    reports_out = []
    for rep_id, cid, rep_ref, ch, tier, _shield_level, text, occ_at, rec_at, prov in all_reports:
        cid_s = str(cid)
        if cid_s in withheld_cards:
            continue
        rid_s = str(rep_id)
        is_own = rid_s in own_verified_report_ids
        if cid_s in own_card_ids or is_own:
            if not is_own:
                if isinstance(rep_ref, str) and not effective_requester.matches(rep_ref):
                    third_party_refs.add(rep_ref)
                third_party_refs.add(rid_s)
                third_party_refs.add(f"reporter-of:{rid_s}")
            rep_entry: dict[str, Any] = {
                "report_id": rid_s,
                "card_id": cid_s,
                "reporter_ref": rep_ref,
                "source_channel": ch,
                "verification_tier": tier,
                "content_text": text,
                "occurred_at": occ_at.isoformat() if occ_at is not None else None,
                "received_at": rec_at.isoformat(),
                "card_status": card_event_summary.get(cid_s),
                "provenance": prov,
            }
            if not is_own:
                rep_entry["_bitemporal_third_party"] = True
            reports_out.append(rep_entry)

    notices_out = []
    for del_id, nid, cid, rec_ref, ch, endpoint, cr_at, db_rcpt_ref, acc_at in all_deliveries:
        cid_s = str(cid)
        if cid_s in withheld_cards:
            continue
        del_s = str(del_id)
        is_own = del_s in own_verified_delivery_ids
        if cid_s in own_card_ids or is_own:
            if not is_own:
                if isinstance(rec_ref, str) and not effective_requester.matches(rec_ref):
                    third_party_refs.add(rec_ref)
                if isinstance(endpoint, str) and not effective_requester.matches(endpoint):
                    third_party_refs.add(endpoint)
                third_party_refs.add(del_s)
            resolved_rcpt = _resolve_delivery_receipt_ref(
                db_rcpt_ref,
                acc_at,
                delivery_receipt_by_id.get(del_s),
                as_of=as_of_at,
            )
            notice_entry: dict[str, Any] = {
                "delivery_id": del_s,
                "notice_id": str(nid),
                "card_id": cid_s,
                "recipient_ref": rec_ref,
                "channel": ch,
                "state": delivery_state_by_id.get(del_s, "recorded"),
                "receipt_ref": resolved_rcpt,
                "endpoint": endpoint,
                "created_at": cr_at.isoformat(),
                "status_at": delivery_status_at_by_id.get(del_s, cr_at.isoformat()),
            }
            if not is_own:
                notice_entry["_bitemporal_third_party"] = True
            notices_out.append(notice_entry)

    appeals_out = []
    for app_id, cid, opened_by, concerns, cr_at in all_appeals:
        cid_s = str(cid) if cid is not None else None
        if cid_s is not None and cid_s in withheld_cards:
            continue
        app_s = str(app_id)
        is_own, app_tier, app_via = appeal_verification_by_id.get(
            app_s, (False, "unverified", "self_asserted")
        )
        if (cid_s is not None and cid_s in own_card_ids) or is_own:
            if not is_own:
                if isinstance(opened_by, str) and not effective_requester.matches(opened_by):
                    third_party_refs.add(opened_by)
                third_party_refs.add(app_s)
            app_entry: dict[str, Any] = {
                "appeal_id": app_s,
                "card_id": cid_s,
                "opened_by": opened_by,
                "verification_tier": app_tier,
                "via": app_via,
                "concerns": concerns,
                "state": appeal_state_by_id.get(app_s, "opened"),
                "answer_class": appeal_answer_by_id.get(app_s),
                "created_at": cr_at.isoformat(),
            }
            if not is_own:
                app_entry["_bitemporal_third_party"] = True
            appeals_out.append(app_entry)

    rr_tasks_out = []
    for task_id, m_ref in all_rr_tasks:
        tid_s = str(task_id)
        if not effective_requester.matches(m_ref):
            third_party_refs.add(tid_s)
            if isinstance(m_ref, str):
                third_party_refs.add(m_ref)
        rr_tasks_out.append({"task_id": tid_s, "member_ref": m_ref})

    ride_back_asks_out = []
    for ask_id, cid, rep_id in all_ride_back_asks:
        ask_s = str(ask_id)
        rep_s = str(rep_id)
        if rep_s not in own_verified_report_ids:
            third_party_refs.add(ask_s)
        ride_back_asks_out.append({
            "ask_id": ask_s,
            "card_id": str(cid),
            "report_id": rep_s,
        })

    pages_out = []
    for page_id, sk, sid, cid in all_pages:
        pages_out.append({
            "page_id": str(page_id),
            "subject_kind": sk,
            "subject_id": str(sid) if sid is not None else None,
            "card_id": str(cid) if cid is not None else None,
        })

    # Precompute authoritative report lookup by report_id and by (card_id, canonical actor)
    # so delayed-fold `report.received` events (even with `provenance={}` and no `report_id`
    # in payload) inherit exact `spine.reports.received_at` bitemporal ownership rather than
    # the fold's later `events.recorded_at`.
    report_received_at_by_id: dict[str, datetime] = {}
    reports_by_card_and_actor: dict[tuple[str, str], list[str]] = {}
    for rep_id, cid, rep_ref, _ch, _tier, _shield, _txt, _occ, r_at, _prov in all_reports:
        rid_s = str(rep_id)
        cid_s = str(cid)
        report_received_at_by_id[rid_s] = r_at
        canon_ref = _try_canonical_identity(rep_ref) if isinstance(rep_ref, str) else None
        if canon_ref is not None:
            reports_by_card_and_actor.setdefault((cid_s, canon_ref), []).append(rid_s)
        reports_by_card_and_actor.setdefault((cid_s, f"handle:reporter-of:{rid_s}"), []).append(rid_s)

    timeline_out = []
    for (
        seq, ev_id, cid, literal, actor_type, actor_ref,
        payload, row_hash_hex, prev_hash_hex, rec_at,
    ) in timeline_rows:
        cid_s = str(cid) if cid is not None else None
        ev_dict: dict[str, Any] = {
            "seq": int(seq),
            "event_id": str(ev_id),
            "card_id": cid_s,
            "literal": literal,
            "actor_type": actor_type,
            "actor_ref": actor_ref,
            "payload": payload,
            "row_hash": row_hash_hex,
            "prev_hash": prev_hash_hex,
            "recorded_at": rec_at.isoformat(),
        }
        if literal == "report.received":
            pl_rid = payload.get("report_id") if isinstance(payload, dict) else None
            if isinstance(pl_rid, str) and pl_rid in report_received_at_by_id:
                if pl_rid not in own_verified_report_ids:
                    ev_dict["_bitemporal_third_party"] = True
            else:
                canon_actor = _try_canonical_identity(actor_ref) if isinstance(actor_ref, str) else None
                matched_rids = (
                    reports_by_card_and_actor.get((cid_s, canon_actor), [])
                    if cid_s is not None and canon_actor is not None
                    else []
                )
                if matched_rids and all(r in own_verified_report_ids for r in matched_rids):
                    pass  # Authoritatively owned own report (even if folded after contact supersession)
                elif matched_rids and not any(r in own_verified_report_ids for r in matched_rids):
                    ev_dict["_bitemporal_third_party"] = True
                else:
                    prov_t = _parse_iso_datetime(
                        payload.get("provenance", {}).get("time")
                        if isinstance(payload, dict) and isinstance(payload.get("provenance"), dict)
                        else None
                    )
                    if prov_t is not None:
                        if not _endpoint_matches_requester_at(
                            actor_ref, prov_t, effective_requester, contact_index
                        ):
                            ev_dict["_bitemporal_third_party"] = True
                    elif matched_rids:
                        # Mixed own + third-party reports for the same (card_id, actor)
                        # with neither report_id nor provenance.time — fail closed so a
                        # delayed-fold third-party report can never leak.
                        ev_dict["_bitemporal_third_party"] = True
                    elif not _endpoint_matches_requester_at(
                        actor_ref, rec_at, effective_requester, contact_index
                    ):
                        ev_dict["_bitemporal_third_party"] = True
        elif literal == "appeal.opened":
            aid = payload.get("appeal_id") if isinstance(payload, dict) else None
            if not (isinstance(aid, str) and aid in own_verified_appeal_ids):
                ev_dict["_bitemporal_third_party"] = True
        elif isinstance(literal, str) and literal.startswith("delivery."):
            if not isinstance(payload, dict):
                ev_dict["_bitemporal_third_party"] = True
            else:
                did = payload.get("delivery_id")
                if not (isinstance(did, str) and did):
                    nid = payload.get("notice_id")
                    mref = payload.get("member_ref") or payload.get("recipient_ref")
                    ch = payload.get("channel")
                    if isinstance(nid, str) and isinstance(mref, str) and isinstance(ch, str):
                        did = delivery_id_by_key.get((nid, mref, ch))
                if isinstance(did, str) and did:
                    if did not in own_verified_delivery_ids:
                        ev_dict["_bitemporal_third_party"] = True
                else:
                    person_keys_present = False
                    matched_own = False
                    for key in ("recipient_ref", "member_ref", "person_ref"):
                        val = payload.get(key)
                        if isinstance(val, str) and val:
                            person_keys_present = True
                            if _endpoint_matches_requester_at(val, rec_at, effective_requester, contact_index):
                                matched_own = True
                    if person_keys_present:
                        if not matched_own:
                            ev_dict["_bitemporal_third_party"] = True
                    else:
                        ep = payload.get("endpoint")
                        if not _endpoint_matches_requester_at(ep, rec_at, effective_requester, contact_index):
                            ev_dict["_bitemporal_third_party"] = True
        elif isinstance(literal, str) and literal.startswith("restore_reach."):
            mref = payload.get("member_ref") if isinstance(payload, dict) else None
            if not _endpoint_matches_requester_at(mref, rec_at, effective_requester, contact_index):
                ev_dict["_bitemporal_third_party"] = True
        elif literal in ("verification.confirmed", "verification.negative") and _is_member_authored_event(ev_dict):
            if not _endpoint_matches_requester_at(actor_ref, rec_at, effective_requester, contact_index):
                ev_dict["_bitemporal_third_party"] = True
        timeline_out.append(ev_dict)

    raw_bundle = {
        "tenant_id": tenant_id,
        "reports": reports_out,
        "notices": notices_out,
        "appeals": appeals_out,
        "timeline": timeline_out,
        "restore_reach_tasks": rr_tasks_out,
        "ride_back_asks": ride_back_asks_out,
        "pages": pages_out,
    }
    return raw_bundle, tuple(sorted(third_party_refs))


def _row_to_record(row) -> DirectFulfillmentRecord:
    (
        fulfillment_id,
        tenant_id,
        request_id,
        req_commit,
        trigger_kind,
        fulfilled_by,
        requested_at,
        fulfilled_at,
        deadline_minutes,
        bundle_sha256,
        redaction_count,
        redaction_summary,
        recorded_at,
    ) = row
    return DirectFulfillmentRecord(
        fulfillment_id=str(fulfillment_id),
        tenant_id=str(tenant_id),
        request_id=str(request_id),
        requester_commitment=bytes(req_commit),
        trigger_kind=trigger_kind,
        fulfilled_by=fulfilled_by,
        requested_at=requested_at,
        fulfilled_at=fulfilled_at,
        deadline_minutes=deadline_minutes,
        bundle_sha256=bytes(bundle_sha256),
        redaction_count=int(redaction_count),
        redaction_summary=dict(redaction_summary),
        recorded_at=recorded_at,
    )


def read_direct_fulfillment_audit(
    conn,
    *,
    tenant_id: str,
    request_id: str,
) -> DirectFulfillmentRecord | None:
    """Read the durable Libration-direct fulfillment audit record, if any (zero PII)."""
    tenant_id = canonical_tenant_id(tenant_id)
    canon_req = _canonical_uuid(request_id, label="request_id")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT fulfillment_id, tenant_id, request_id, requester_commitment, "
            "trigger_kind, fulfilled_by, requested_at, fulfilled_at, "
            "deadline_minutes, bundle_sha256, redaction_count, "
            "redaction_summary, recorded_at "
            "FROM spine.subject_access_direct_fulfillments "
            "WHERE tenant_id = %s AND request_id = %s",
            (tenant_id, canon_req),
        )
        row = cur.fetchone()
    return _row_to_record(row) if row is not None else None


def _build_verified_replay(
    conn,
    *,
    tenant_id: str,
    record: DirectFulfillmentRecord,
    verified_requester: RequesterIdentity,
    commit: bytes,
    fulfilled_by: str,
    viewed_at: datetime,
    seal_salt: bytes | None = None,
) -> DirectFulfillmentResult:
    """Verify causal timestamp, requester ownership, `as_of=record.fulfilled_at`
    digest parity, and atomically stage an unlinkable `access.member_view` seal."""
    viewed_dt = _require_aware_datetime(viewed_at, label="viewed_at")
    if viewed_dt < record.fulfilled_at:
        raise CausalTimestampError(
            "replay timestamp cannot predate original direct fulfillment"
        )
    if not hmac.compare_digest(record.requester_commitment, commit):
        raise OwnershipVerificationError(
            "direct fulfillment already belongs to a different requester"
        )
    # Reconstruct requester's historical+active contacts mirrored at or before
    # `record.fulfilled_at` using exact case-sensitive `member_ref` equality so
    # later contact updates/supersessions NEVER break replay parity.
    replay_requester = verified_requester
    if verified_requester.stable_member_ref is not None and verified_requester.stable_member_ref.startswith("handle:"):
        member_handle = verified_requester.stable_member_ref[len("handle:"):]
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT channel, endpoint FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = %s "
                "AND mirrored_at <= %s "
                "ORDER BY contact_id",
                (tenant_id, member_handle, record.fulfilled_at),
            )
            hist_contacts = cur.fetchall()
        hist_emails = [ep for ch, ep in hist_contacts if ch == "email" and isinstance(ep, str)]
        hist_phones = [ep for ch, ep in hist_contacts if ch == "sms" and isinstance(ep, str)]
        replay_requester = RequesterIdentity.from_values(
            handles=(member_handle,),
            emails=hist_emails,
            phones=hist_phones,
        )

    raw_bundle, known_third_party_refs = assemble_member_record_from_db(
        conn,
        tenant_id=tenant_id,
        requester=replay_requester,
        as_of=record.fulfilled_at,
    )
    replay_bundle = redact_subject_access_bundle(
        raw_bundle,
        requester=replay_requester,
        known_third_party_refs=known_third_party_refs,
    )
    replay_sha = canonical_bundle_sha256(replay_bundle)
    if not hmac.compare_digest(record.bundle_sha256, replay_sha):
        raise ReplayDigestMismatchError(
            "replayed bundle digest diverged from durable direct fulfillment record"
        )

    with conn.cursor() as cur:
        _stage_direct_member_view(
            cur,
            tenant_id=tenant_id,
            request_id=record.request_id,
            fulfilled_by=fulfilled_by,
            viewed_at=viewed_dt,
            is_replay=True,
            seal_salt=seal_salt,
        )

    return DirectFulfillmentResult(
        record=record,
        bundle=replay_bundle,
        idempotent_replay=True,
    )


def fulfill_direct_subject_access(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    fulfilled_by: str,
    commitment_key: bytes,
    now: datetime,
    session_token: str | None = None,
    request_token: str | None = None,
) -> DirectFulfillmentResult:
    """Execute the Libration-direct subject-access road end-to-end against PostgreSQL.

    1. Requires BOTH an active authenticated `session_token` (bound to a single
       live-membership `member_ref`) AND the matching `request_token` capability
       for `(tenant_id, request_id)`.
    2. Locks `spine.tenants` `FOR SHARE` (canonical lock order: `tenants` ->
       `record_requests`), enforces synthetic-campus enclosure, and bounds
       `now <= clock_timestamp() + 1s`.
    3. Derives refusal (including `final_at` causal bound), suspension/freeze,
       and policy deadline strictly from authoritative database state — never
       trusting caller booleans or arbitrary caller deadline overrides.
    4. Replays existing durable fulfillments with `now >= record.fulfilled_at`,
       `as_of = existing.fulfilled_at`, and strict SHA-256 parity over immutable
       records/events.
    5. Atomically stages an unlinkable `access.member_view` proof-chain event
       carrying ONLY a per-request salted commitment (`record_requests.seal_ref`)
       on EVERY initial and replay view (zero cross-card IDs, zero static HMAC).
    """
    tenant_id = canonical_tenant_id(tenant_id)
    canon_req = _canonical_uuid(request_id, label="request_id")
    now_at = _require_aware_datetime(now, label="now")
    _validate_direct_actor(fulfilled_by)
    _validate_commitment_key(commitment_key)

    # 1. Require BOTH authenticated session_token AND valid request_token shape
    if not isinstance(session_token, str) or not session_token:
        raise OwnershipVerificationError(
            "authenticated member session_token is required for direct fulfillment"
        )
    if not isinstance(request_token, str) or not request_token:
        raise OwnershipVerificationError(
            "valid record request_token capability is required for direct fulfillment"
        )
    token_digest = record_requests.hash_of(request_token)
    if token_digest is None:
        raise OwnershipVerificationError("invalid record request token shape")

    # 2. Enforce enclosure (`FOR SHARE` on tenants -> `FOR UPDATE` on record_requests),
    #    clock bound, membership/session ownership, and row lock
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT synthetic, clock_timestamp() FROM spine.tenants "
                "WHERE tenant_id = %s FOR SHARE",
                (tenant_id,),
            )
            t_row = cur.fetchone()
            if t_row is None or t_row[0] is not True:
                raise DirectFulfillmentNotEligibleError("tenant_not_synthetic")
            db_clock = t_row[1]
            if now_at > db_clock + timedelta(seconds=1):
                raise CausalTimestampError("now cannot exceed database clock")

        verified_requester = verify_member_session_ownership(
            conn, tenant_id=tenant_id, session_token=session_token, now=now_at
        )
        commit = requester_commitment(commitment_key, tenant_id, verified_requester)

        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT created_at, interim_class, final_class, final_at, token_hash, seal_salt "
                "FROM spine.record_requests "
                "WHERE tenant_id = %s AND request_id = %s FOR UPDATE",
                (tenant_id, canon_req),
            )
            req_row = cur.fetchone()
            if req_row is None or not hmac.compare_digest(bytes(req_row[4]), token_digest):
                raise OwnershipVerificationError(
                    "record request token does not match request on this campus"
                )
            (
                requested_at,
                interim_class,
                institutional_final_class,
                institutional_final_at,
                _tok_hash,
                raw_seal_salt,
            ) = req_row
            req_seal_salt = bytes(raw_seal_salt) if raw_seal_salt is not None else None

            cur.execute(
                "SELECT fulfillment_id, tenant_id, request_id, requester_commitment, "
                "trigger_kind, fulfilled_by, requested_at, fulfilled_at, "
                "deadline_minutes, bundle_sha256, redaction_count, "
                "redaction_summary, recorded_at "
                "FROM spine.subject_access_direct_fulfillments "
                "WHERE tenant_id = %s AND request_id = %s FOR UPDATE",
                (tenant_id, canon_req),
            )
            existing = cur.fetchone()

        if existing is not None:
            return _build_verified_replay(
                conn,
                tenant_id=tenant_id,
                record=_row_to_record(existing),
                verified_requester=verified_requester,
                commit=commit,
                fulfilled_by=fulfilled_by,
                viewed_at=now_at,
                seal_salt=req_seal_salt,
            )

        # Derive authoritative institution availability & policy deadline strictly from DB
        officers = roles.holders(conn, tenant_id=tenant_id, role="shield_officer")
        backups = roles.holders(conn, tenant_id=tenant_id, role="shield_backup")
        active_shield_seat_count = len(set(officers) | set(backups))

        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            global_frozen, campus_frozen = send_frozen(cur, tenant_id)
            institution_suspended_or_refused = bool(global_frozen or campus_frozen)
            policy_minutes, _policy_ver = record_requests._clock_row(cur)

        effective_deadline_minutes = (
            DEFAULT_STATUTORY_DEADLINE_MINUTES
            if interim_class == "proofing_needed"
            else policy_minutes
        )

        raw_bundle, known_third_party_refs = assemble_member_record_from_db(
            conn, tenant_id=tenant_id, requester=verified_requester, as_of=now_at
        )
        prepared = prepare_direct_fulfillment(
            tenant_id=tenant_id,
            request_id=canon_req,
            requester=verified_requester,
            raw_bundle=raw_bundle,
            known_third_party_refs=known_third_party_refs,
            requested_at=requested_at,
            now=now_at,
            fulfilled_by=fulfilled_by,
            commitment_key=commitment_key,
            institutional_final_class=institutional_final_class,
            institutional_final_at=institutional_final_at,
            institution_refused=False,
            active_shield_seat_count=active_shield_seat_count,
            institution_suspended_or_refused=institution_suspended_or_refused,
            deadline_minutes=effective_deadline_minutes,
        )

        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "INSERT INTO spine.subject_access_direct_fulfillments ("
                "tenant_id, request_id, requester_commitment, trigger_kind, "
                "fulfilled_by, requested_at, fulfilled_at, deadline_minutes, "
                "bundle_sha256, redaction_count, redaction_summary) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb) "
                "ON CONFLICT (tenant_id, request_id) DO NOTHING "
                "RETURNING fulfillment_id, tenant_id, request_id, requester_commitment, "
                "trigger_kind, fulfilled_by, requested_at, fulfilled_at, "
                "deadline_minutes, bundle_sha256, redaction_count, "
                "redaction_summary, recorded_at",
                (
                    prepared.tenant_id,
                    prepared.request_id,
                    prepared.requester_commitment,
                    prepared.trigger_kind,
                    prepared.fulfilled_by,
                    prepared.requested_at,
                    prepared.fulfilled_at,
                    prepared.deadline_minutes,
                    prepared.bundle_sha256,
                    prepared.redaction_count,
                    json.dumps(prepared.redaction_summary, sort_keys=True),
                ),
            )
            inserted_row = cur.fetchone()
            if inserted_row is not None:
                _stage_direct_member_view(
                    cur,
                    tenant_id=tenant_id,
                    request_id=canon_req,
                    fulfilled_by=fulfilled_by,
                    viewed_at=now_at,
                    is_replay=False,
                    seal_salt=req_seal_salt,
                )
                raced = None
            else:
                cur.execute(
                    "SELECT fulfillment_id, tenant_id, request_id, requester_commitment, "
                    "trigger_kind, fulfilled_by, requested_at, fulfilled_at, "
                    "deadline_minutes, bundle_sha256, redaction_count, "
                    "redaction_summary, recorded_at "
                    "FROM spine.subject_access_direct_fulfillments "
                    "WHERE tenant_id = %s AND request_id = %s",
                    (tenant_id, canon_req),
                )
                raced = cur.fetchone()

        if inserted_row is None:
            if raced is None:
                raise OwnershipVerificationError(
                    "direct fulfillment row could not be loaded after conflict"
                )
            return _build_verified_replay(
                conn,
                tenant_id=tenant_id,
                record=_row_to_record(raced),
                verified_requester=verified_requester,
                commit=commit,
                fulfilled_by=fulfilled_by,
                viewed_at=now_at,
                seal_salt=req_seal_salt,
            )

        return DirectFulfillmentResult(
            record=_row_to_record(inserted_row),
            bundle=prepared.bundle,
            idempotent_replay=False,
        )
