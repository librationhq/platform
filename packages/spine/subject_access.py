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

import copy
import hashlib
import hmac
import html
import json
import re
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
    "card_id",
    "reporter_ref",
    "source_channel",
    "verification_tier",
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

# ── Compiled PII detection patterns (str-based, applied after NFKC + spoof strip) ─
_DIALLING_URI_RE = re.compile(
    r"\b(?:mailto|tel|sms|callto):(?:\s*"
    r"[^\s,;\"'<>()\[\]{}]+"
    r"(?:\s*(?:\(\d{2,4}\)|\d{2,5}|[-._:/]\d{2,5}))*"
    r"(?:;[A-Za-z0-9._=-]+)*)?",
    re.IGNORECASE,
)
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PCT_EMAIL_RE = re.compile(
    r"[A-Za-z0-9._%+-]+(?:%40|%2540|&#0*64;|&#[Xx]0*40;)"
    r"[A-Za-z0-9.-]+(?:\.|%2[Ee]|%252[Ee]|&#0*46;|&#[Xx]0*2[Ee];)[A-Za-z]{2,}",
    re.IGNORECASE,
)

_OBF_AT_EXPLICIT = (
    r"(?:\s*(?:\[\s*at\s*\]|\(\s*at\s*\)|\{\s*at\s*\}|<\s*at\s*>)\s*"
    r"|\s*(?:@|%40|%2540|&#0*64;|&#[Xx]0*40;)\s*)"
)
_OBF_AT_WORD = r"(?:\s+at\s+)"
_OBF_DOT_STRICT = (
    r"(?:\s*(?:\[\s*dot\s*\]|\(\s*dot\s*\)|\{\s*dot\s*\}|<\s*dot\s*>)\s*"
    r"|\s+dot\s+|\s+\.\s*|\.|%2[Ee]|%252[Ee]|&#0*46;|&#[Xx]0*2[Ee];)"
)
_OBF_AT = (
    r"(?:\s*(?:\[\s*at\s*\]|\(\s*at\s*\)|\{\s*at\s*\}|<\s*at\s*>)\s*"
    r"|\s+at\s+|\s*(?:@|%40|%2540|&#0*64;|&#[Xx]0*40;)\s*)"
)
_OBF_DOT = _OBF_DOT_STRICT
_OBFUSCATED_EMAIL_RE = re.compile(
    r"\b[A-Za-z0-9._%+-]+(?:" + _OBF_DOT_STRICT + r"[A-Za-z0-9._%+-]+)*"
    r"(?:"
    + _OBF_AT_EXPLICIT +
    r"[A-Za-z0-9-]+(?:" + _OBF_DOT_STRICT + r"[A-Za-z0-9-]+)*"
    + _OBF_DOT_STRICT + r"[A-Za-z]{2,}"
    r"|"
    + _OBF_AT_WORD +
    r"[A-Za-z0-9-]+(?:" + _OBF_DOT_STRICT + r"[A-Za-z0-9-]+)*"
    + _OBF_DOT_STRICT + r"[A-Za-z]{2,}"
    r")\b",
    re.IGNORECASE,
)

# Non-phone structured token spans (UUIDs, 32+-char hex digests, ISO-8601 timestamps)
# excluded from phone matching so phone regexes need NOT use hex-letter lookarounds
# that would otherwise miss hex-letter-adjacent phones like `call555-0142a`/`cafe555-0199`.
_UUID_RE = re.compile(
    r"\A[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z",
    re.IGNORECASE,
)
_SAFE_TOKEN_RE = re.compile(
    r"(?<![0-9A-Za-z-])[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}(?![0-9A-Za-z-])"
    r"|(?<![0-9A-Za-z])[0-9a-fA-F]{32,}(?![0-9A-Za-z])"
    r"|(?<!\d)\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?(?!\d)"
)

# Phone patterns ordered longest / most-specific FIRST so compound international
# or area-coded numbers are matched whole before shorter sub-patterns can carve
# out a requester's local digits from inside a third party's number.
_PCT_E164_RE = re.compile(r"%2[Bb]\d(?:[ ._:/-]?\d){6,14}(?!\d)")
_INTL_TRUNK_OR_GROUPED_RE = re.compile(
    r"\+\s*\d{1,3}(?:[ ._:/-]*\(0\)[ ._:/-]*|[ ._:/-]+)\d{1,6}(?:[ ._:/-]+\d{1,6}){1,5}(?!\d)"
)
_INTL_SINGLE_BLOCK_RE = re.compile(
    r"\+\s*\d{1,3}(?:[ ._:/-]*\(0\)[ ._:/-]*|[ ._:/-]+)\d{5,14}(?!\d)"
)
_E164_COMPACT_RE = re.compile(r"\+\s*\d{8,15}(?!\d)")
_INTL_011_RE = re.compile(
    r"(?<!\d)011[ ._:/-]+[1-9]\d{0,2}(?:[ ._:/-]*\(0\)[ ._:/-]*|[ ._:/-]+)\d{1,6}(?:[ ._:/-]+\d{1,6}){0,5}(?!\d)"
    r"|(?<!\d)011[1-9]\d{6,14}(?!\d)"
)
_INTL_00_RE = re.compile(
    r"(?<!\d)00[ ._:/-]*[1-9]\d{0,2}(?:[ ._:/-]*\(0\)[ ._:/-]*|[ ._:/-]+)\d{1,6}(?:[ ._:/-]+\d{1,6}){1,5}(?!\d)"
    r"|(?<!\d)00[ ._:/-]*[1-9]\d{0,2}[ ._:/-]*\(0\)[ ._:/-]*\d{5,14}(?!\d)"
    r"|(?<!\d)00[1-9]\d{7,14}(?!\d)"
)
_SEP_NANP_RE = re.compile(
    r"(?<!\d)(?:\+\s*1[ ._:/-]+|1[ ._:/-]+)?"
    r"(?:\(\s*\d{3}\s*\)[ ._:/-]*|\d{3}[ ._:/-]+)"
    r"\d{3}[ ._:/-]+\d{4}(?!\d)"
)
_NANP_3_7_RE = re.compile(
    r"(?<!\d)(?:\+\s*1[ ._:/-]+|1[ ._:/-]+)?"
    r"(?:\(\s*\d{3}\s*\)[ ._:/-]*|\d{3}[ ._:/-]+)\d{7}(?!\d)"
)
_NATL_ZERO_GROUPED_RE = re.compile(
    r"(?<!\d)0[1-9]\d{3}[ ._:/-]+\d{6}(?!\d)"
    r"|(?<!\d)0[1-9]\d{3}[ ._:/-]+\d{3}[ ._:/-]+\d{3}(?!\d)"
    r"|(?<!\d)0[1-9]\d{1,3}[ ._:/-]+\d{3,4}[ ._:/-]+\d{3,4}(?!\d)"
    r"|(?<!\d)0[1-9](?:[ ._:/-]+\d{2}){4}(?!\d)"
)
_NANP_ELEVEN_RE = re.compile(r"(?<!\d)1[2-9]\d{9}(?!\d)")
_NANP_TEN_RE = re.compile(r"(?<!\d)[2-9]\d{9}(?!\d)")
_SEP_LOCAL_FICTIONAL_RE = re.compile(
    r"(?<!\d)5[ ._:/-]*5[ ._:/-]*5[ ._:/-]*0[ ._:/-]*1[ ._:/-]*\d[ ._:/-]*\d(?!\d)"
)
_SPACED_PHONE_RE = re.compile(
    r"(?<!\d)(?:(?:\+\s*)?1[ ._:/-]+)?"
    r"(?:\(\s*(?:\d\s+){2}\d\s*\)|(?:\d\s+){2}\d)\s*[-._/:]?\s*"
    r"(?:\d\s+){2}\d\s*[-._/:]?\s*(?:\d\s+){3}\d(?!\d)"
    r"|(?<!\d)(?:\d\s+){2}\d\s*[-._/:]\s*(?:\d\s+){3}\d(?!\d)"
    r"|(?<!\d)5\s+5\s+5\s+0\s+1\s+\d\s+\d(?!\d)"
    r"|(?<!\d)\+\s*\d(?:[ ._:/-]+\d){7,14}(?!\d)"
)
_HANDLE_RE = re.compile(r"(?<![A-Za-z0-9._%+-])@[A-Za-z0-9_][A-Za-z0-9._-]{1,63}")
_STRAY_AT_TOKEN_RE = re.compile(r"[^\s,;\"'<>()\[\]{}]*@[^\s,;\"'<>()\[\]{}]*")

_PHONE_PATTERNS = (
    _PCT_E164_RE,
    _INTL_TRUNK_OR_GROUPED_RE,
    _INTL_SINGLE_BLOCK_RE,
    _E164_COMPACT_RE,
    _INTL_011_RE,
    _INTL_00_RE,
    _SEP_NANP_RE,
    _NANP_3_7_RE,
    _NATL_ZERO_GROUPED_RE,
    _NANP_ELEVEN_RE,
    _NANP_TEN_RE,
    _SEP_LOCAL_FICTIONAL_RE,
    _SPACED_PHONE_RE,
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
    if 0x2060 <= cp <= 0x206F or 0xFE00 <= cp <= 0xFE0F:
        return True
    if 0x1D173 <= cp <= 0x1D17A or 0xE0000 <= cp <= 0xE01EF:
        return True
    return unicodedata.category(ch) == "Cf"


def _has_forbidden_identity_char(text: str) -> bool:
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
    """Apply NFKC and strip invisible/format spoofing characters from free text."""
    normalized = unicodedata.normalize("NFKC", text)
    if not any(_is_invisible_spoof_char(ch) for ch in normalized):
        return normalized
    return "".join(ch for ch in normalized if not _is_invisible_spoof_char(ch))


def _fold_unicode_digits(text: str) -> str:
    """Fold non-ASCII Unicode decimal digits 1-to-1 into ASCII '0'..'9',
    Unicode dashes (`U+2010..2015`, `U+2212`, etc.) 1-to-1 into ASCII '-',
    Unicode middle-dot separators (`U+00B7`, etc.) 1-to-1 into ASCII '.',
    and any whitespace character 1-to-1 into ASCII ' ' without shifting
    character indices."""
    out_chars: list[str] = []
    changed = False
    for ch in text:
        if ch != " " and ch.isspace():
            out_chars.append(" ")
            changed = True
            continue
        if not ch.isascii():
            cp = ord(ch)
            if cp in _UNICODE_DASH_CODEPOINTS:
                out_chars.append("-")
                changed = True
                continue
            if cp in _UNICODE_DOT_CODEPOINTS:
                out_chars.append(".")
                changed = True
                continue
            d = unicodedata.digit(ch, None)
            if d is not None:
                out_chars.append(str(d))
                changed = True
                continue
        out_chars.append(ch)
    return "".join(out_chars) if changed else text


def _safe_token_spans(text: str) -> tuple[tuple[int, int], ...]:
    """Return spans of genuine UUIDs, 32+-char hex digests, and ISO timestamps
    that must not be mistaken for phone numbers."""
    return tuple((m.start(), m.end()) for m in _SAFE_TOKEN_RE.finditer(text))


def _is_inside_safe_token(
    safe_spans: tuple[tuple[int, int], ...],
    start: int,
    end: int,
) -> bool:
    for s, e in safe_spans:
        if s <= start and end <= e:
            return True
    return False


def _canonicalize_phone_digits(raw_phone: str) -> str | None:
    """Normalize a phone string (after scheme stripping) to canonical form, or None."""
    text = raw_phone.strip()
    if text.lower().startswith("%2b"):
        text = "+" + text[3:]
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

    # handle / person_ref — case-sensitive (exact match with PostgreSQL `^[!-~]{1,64}$`)
    if " " in body:
        raise InvalidIdentityError("handle identity must not contain spaces")
    handle = body[1:] if body.startswith("@") else body
    if not handle or "@" in handle:
        raise InvalidIdentityError("malformed handle identity")
    return f"handle:{handle}"


def _try_canonical_identity(raw: Any, *, kind: str | None = None) -> str | None:
    if not isinstance(raw, str):
        return None
    try:
        return canonical_identity(raw, kind=kind)
    except InvalidIdentityError:
        return None


def _is_anonymous_canonical_ref(ref: str) -> bool:
    return ref.startswith("handle:") and ref[len("handle:"):].casefold() == "anonymous"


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
        """True iff `candidate` canonically matches one of the requester's own identities."""
        c = _try_canonical_identity(candidate, kind=kind)
        if c is not None and c in self.canonical_refs:
            return True
        # A numeric `member_ref` (e.g. a 10-digit campus ID) is stored under
        # `handle:<id>` when loaded from `spine.memberships`/`member_sign_ins`,
        # whereas `kind=None` infers `phone:` for 10-digit strings. Check the
        # handle namespace too whenever `kind` is unspecified and `candidate`
        # is not an email or dialling URI.
        if kind is None and isinstance(candidate, str) and "@" not in candidate:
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
def _canonicalize_obfuscated_email(span: str) -> str | None:
    text = html.unescape(urllib.parse.unquote(urllib.parse.unquote(span)))
    text = re.sub(_OBF_AT, "@", text, flags=re.IGNORECASE)
    text = re.sub(_OBF_DOT, ".", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", "", text)
    return _try_canonical_identity(text.strip(), kind="email")


def _canonicalize_pct_email(span: str) -> str | None:
    decoded = html.unescape(urllib.parse.unquote(urllib.parse.unquote(span)))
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


def _whole_token_span(text: str, start: int, end: int) -> tuple[int, int]:
    """Expand `(start, end)` to the whole surrounding non-whitespace token,
    trimming ONLY outer punctuation/quote wrappers (preserving internal
    punctuation like `!extra`, `/secret`, `;ext=99`, and preserving a trailing
    `:` when the match itself is a bare dialling URI scheme like `mailto:`)."""
    tok_start = start
    while tok_start > 0 and not text[tok_start - 1].isspace():
        tok_start -= 1
    tok_end = end
    while tok_end < len(text) and not text[tok_end].isspace():
        tok_end += 1
    while tok_start < tok_end and text[tok_start] in _LEFT_WRAPPERS:
        tok_start += 1
    preserve_colon = text[start:end].endswith(":")
    while tok_end > tok_start and text[tok_end - 1] in _RIGHT_WRAPPERS:
        if preserve_colon and tok_end == end and text[tok_end - 1] == ":":
            break
        tok_end -= 1
    return tok_start, tok_end


def _whole_phone_span(folded: str, start: int, end: int) -> tuple[int, int]:
    """Expand a phone regex match across any immediately attached phone/extension
    characters or adjacent digit groups so a third-party number can never have a
    requester's digits carved out and exempted."""
    s, e = start, end
    # First expand across contiguous non-whitespace phone-like/extension chars
    while s > 0 and not folded[s - 1].isspace() and folded[s - 1] not in _LEFT_WRAPPERS:
        s -= 1
    while e < len(folded) and not folded[e].isspace() and folded[e] not in _RIGHT_WRAPPERS:
        e += 1
    # Also consume trailing ";ext=..." parameters attached directly
    ext_m = re.match(r";[A-Za-z0-9._=-]+", folded[e:])
    if ext_m:
        e += ext_m.end()
    # Expand left across a single space if preceded by '+CC', '00', or a digit group
    while True:
        prev_m = re.search(r"(?:^|[\s(\"'\[{<])((?:\+\d{1,3}|00|011|\(\d{1,4}\)|\d{1,15})\s+)$", folded[:s])
        if not prev_m:
            break
        s -= len(prev_m.group(1))
    # Expand right across a single space if followed by a digit group (e.g., extra trailing digits)
    while True:
        next_m = re.match(r"^(\s+\d{1,15})(?=$|[\s.,;:!?)\]\}>\"'])", folded[e:])
        if not next_m:
            break
        e += len(next_m.group(1))
    return s, e


def _own_obfuscated_email_spans(text: str, requester: RequesterIdentity) -> tuple[tuple[int, int], ...]:
    """Return spans in `text` that are exact obfuscated spellings of `requester`'s own email."""
    out: list[tuple[int, int]] = []
    for m in _OBFUSCATED_EMAIL_RE.finditer(text):
        s, e = _whole_token_span(text, m.start(), m.end())
        c = _canonicalize_obfuscated_email(text[s:e])
        if c is not None and c in requester.canonical_refs:
            out.append((s, e))
    return tuple(out)


def _known_ref_regex(ref: str) -> re.Pattern[str]:
    """Compile a token-bounded regex for a known third-party ref so e.g. `usr.1`
    never corrupts `usr.10`."""
    if ref.isalnum() or all(c.isalnum() or c in "_-" for c in ref):
        return re.compile(
            rf"(?<![A-Za-z0-9_-]){re.escape(ref)}(?![A-Za-z0-9_-])",
            re.IGNORECASE,
        )
    if all(c.isalnum() or c in "._:/-" for c in ref):
        return re.compile(
            rf"(?<![A-Za-z0-9._:/-]){re.escape(ref)}(?![A-Za-z0-9._:/-])",
            re.IGNORECASE,
        )
    return re.compile(re.escape(ref), re.IGNORECASE)


def _apply_whole_token_redaction(
    text: str,
    pattern: re.Pattern[str],
    *,
    requester: RequesterIdentity,
    match_kind: str | None,
    count_key: str,
    counts: dict[str, int],
    canonicalizer=None,
    is_phone: bool = False,
    skip_own_obf_emails: bool = False,
) -> str:
    """Apply `pattern` outside `REDACTION_MARKER` with whole-token boundary checks.

    Only preserves a match if the ENTIRE expanded surrounding token canonically
    matches `requester`; otherwise redacts the ENTIRE expanded span.
    """
    parts = text.split(REDACTION_MARKER) if REDACTION_MARKER in text else [text]
    new_parts: list[str] = []
    for part in parts:
        scan_text = _fold_unicode_digits(part) if is_phone else part
        safe_spans = _safe_token_spans(scan_text) if is_phone else ()
        own_obf_spans = _own_obfuscated_email_spans(part, requester) if skip_own_obf_emails else ()
        spans: list[tuple[int, int]] = []
        for m in pattern.finditer(scan_text):
            if is_phone and _is_inside_safe_token(safe_spans, m.start(), m.end()):
                continue
            if skip_own_obf_emails and _is_inside_safe_token(own_obf_spans, m.start(), m.end()):
                continue
            if is_phone:
                s, e = _whole_phone_span(scan_text, m.start(), m.end())
            else:
                s, e = _whole_token_span(part, m.start(), m.end())
            if s >= e:
                continue
            if spans and s <= spans[-1][1]:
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
            is_own = False
            if canonicalizer is not None:
                c = canonicalizer(raw_token)
                is_own = c is not None and c in requester.canonical_refs
            else:
                is_own = requester.matches(raw_token, kind=match_kind) or (
                    match_kind == "phone" and requester.matches(raw_token, kind="handle")
                )
            if is_own:
                out_chunks.append(raw_token)
            else:
                counts[count_key] += 1
                out_chunks.append(REDACTION_MARKER)
            cursor = e
        out_chunks.append(part[cursor:])
        new_parts.append("".join(out_chunks))
    return REDACTION_MARKER.join(new_parts)


def _sub_preserving_marker(
    text: str,
    pattern: re.Pattern[str],
    repl,
) -> str:
    """Apply `pattern.sub(repl, ...)` only to segments outside `REDACTION_MARKER`."""
    if REDACTION_MARKER not in text:
        return pattern.sub(repl, text)
    parts = text.split(REDACTION_MARKER)
    return REDACTION_MARKER.join(pattern.sub(repl, part) for part in parts)


def _redact_text(
    text: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
    counts: dict[str, int],
) -> str:
    """Deterministically redact all third-party PII spans from free text."""
    # Apply NFKC and strip invisible/format spoofing characters before matching.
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

    # 1. Dialling URIs (mailto:, tel:, sms:, callto: — including space after ':' and ';ext=')
    out = _apply_whole_token_redaction(
        out,
        _DIALLING_URI_RE,
        requester=requester,
        match_kind=None,
        count_key="dialling_uris_redacted",
        counts=counts,
    )

    # 2a. Percent-encoded emails (`%40`, `%2E`)
    out = _apply_whole_token_redaction(
        out,
        _PCT_EMAIL_RE,
        requester=requester,
        match_kind="email",
        count_key="emails_redacted",
        counts=counts,
        canonicalizer=_canonicalize_pct_email,
    )

    # 2b. Obfuscated emails (`[at]`, `(at)`, `{at}`, `<at>`, local-part `[dot]`, etc.)
    #     Run BEFORE `_EMAIL_RE` so `bob [dot] jones@example.edu` is redacted whole.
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
    out = _apply_whole_token_redaction(
        out,
        _EMAIL_RE,
        requester=requester,
        match_kind="email",
        count_key="emails_redacted",
        counts=counts,
    )

    # 4. Phone numbers (longest-first, Unicode-digit & dash-aware, UUID/token-bounded)
    for pat in _PHONE_PATTERNS:
        out = _apply_whole_token_redaction(
            out,
            pat,
            requester=requester,
            match_kind="phone",
            count_key="phones_redacted",
            counts=counts,
            is_phone=True,
        )

    # 5. @handles (with whole-token boundary expansion)
    out = _apply_whole_token_redaction(
        out,
        _HANDLE_RE,
        requester=requester,
        match_kind="handle",
        count_key="handles_redacted",
        counts=counts,
    )

    # 6. Known third-party refs (longest-first, token-bounded, preserving requester's exact case)
    for ref in known_refs:
        pat = _known_ref_regex(ref)

        def _sub_known(m: re.Match[str]) -> str:
            if requester.matches(m.group(0)):
                return m.group(0)
            counts["known_third_party_refs_redacted"] += 1
            return REDACTION_MARKER

        out = _sub_preserving_marker(out, pat, _sub_known)

    # 7. Any stray '@' token that is NOT the requester's exact whole email/handle
    out = _apply_whole_token_redaction(
        out,
        _STRAY_AT_TOKEN_RE,
        requester=requester,
        match_kind=None,
        count_key="stray_at_redacted",
        counts=counts,
        skip_own_obf_emails=True,
    )
    return out


def _safe_error_segment(key: Any, idx: int) -> str:
    """Return an allowlisted schema key name or an opaque `<key[idx]>` placeholder."""
    if isinstance(key, str) and key in _ALLOWED_ERROR_PATH_KEYS:
        return f".{key}"
    return f".<key[{idx}]>"


def _redact_value(
    value: Any,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
    counts: dict[str, int],
    key_name: str | None = None,
    depth: int = 0,
    path: str = "$",
) -> Any:
    if depth > MAX_NESTING_DEPTH:
        raise RedactionVerificationError(kinds=("nesting_depth_exceeded",), path=path)

    if value is None or isinstance(value, (bool, int, float)):
        return value

    if isinstance(value, str):
        if key_name in _PERSON_FIELD_KEYS:
            if requester.matches(value):
                return value
            counts["third_party_fields_redacted"] += 1
            return REDACTION_MARKER
        return _redact_text(
            value,
            requester=requester,
            known_refs=known_refs,
            counts=counts,
        )

    if isinstance(value, (list, tuple)):
        if key_name in _PERSON_FIELD_KEYS:
            out_list = []
            for item in value:
                if item is None:
                    out_list.append(None)
                elif isinstance(item, str) and requester.matches(item):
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
            if k in _STRIP_LIST_KEYS:
                if isinstance(v, (list, tuple)):
                    counts["third_party_recipients_stripped"] += sum(
                        1 for item in v if not requester.matches(item)
                    )
                else:
                    counts["third_party_fields_redacted"] += 1
                continue
            safe_k = _redact_text(k, requester=requester, known_refs=known_refs, counts=counts)
            seg = _safe_error_segment(k, idx)
            out_dict[safe_k] = _redact_value(
                v,
                requester=requester,
                known_refs=known_refs,
                counts=counts,
                key_name=k,
                depth=depth + 1,
                path=f"{path}{seg}",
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
    if not isinstance(report, dict) or not requester.matches(report.get("reporter_ref")):
        return False
    tier = report.get("verification_tier")
    if require_explicit_tier:
        return tier in VERIFIED_REPORT_TIERS
    return tier is None or tier in VERIFIED_REPORT_TIERS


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


def _bind_own_reporter_handles(
    reports: Iterable[Any],
    requester: RequesterIdentity,
    *,
    withheld_cards: set[str] | frozenset[str] = frozenset(),
    require_explicit_tier: bool = False,
) -> RequesterIdentity:
    """Bind `reporter-of:<own_report_id>` for the requester's verified non-withheld reports."""
    derived: list[str] = []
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
            derived.append(f"reporter-of:{rid}")
    return requester.with_extra_handles(derived)


def _harvest_third_party_refs(
    raw_bundle: dict,
    requester: RequesterIdentity,
    *,
    own_appeal_ids: set[str] | frozenset[str] = frozenset(),
    own_delivery_ids: set[str] | frozenset[str] = frozenset(),
) -> set[str]:
    """Collect third-party identifiers present in the raw bundle before filtering."""
    discovered: set[str] = set()

    def _maybe_add(val: Any) -> None:
        if isinstance(val, str) and has_visible_character(val) and not requester.matches(val):
            trimmed = val.strip()
            if trimmed.casefold() != "anonymous":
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
                if isinstance(rid, str) and rid:
                    _maybe_add(f"reporter-of:{rid}")
    for section in ("notices", "deliveries"):
        for item in raw_bundle.get(section, ()):
            if isinstance(item, dict):
                _maybe_add(item.get("recipient_ref"))
                _maybe_add(item.get("endpoint"))
                if not requester.matches(item.get("recipient_ref")):
                    did = item.get("delivery_id")
                    if isinstance(did, str) and did and did not in own_delivery_ids:
                        _maybe_add(did)
                _harvest_mapping(item)
    for app_row in raw_bundle.get("appeals", ()):
        if isinstance(app_row, dict):
            _maybe_add(app_row.get("opened_by"))
            if not requester.matches(app_row.get("opened_by")):
                aid = app_row.get("appeal_id")
                if isinstance(aid, str) and aid and aid not in own_appeal_ids:
                    _maybe_add(aid)
    for event in raw_bundle.get("timeline", ()):
        if not isinstance(event, dict):
            continue
        literal = event.get("literal")
        payload = event.get("payload")
        if _is_member_authored_event(event):
            _maybe_add(event.get("actor_ref"))
            if literal == "appeal.opened" and not requester.matches(event.get("actor_ref")):
                if isinstance(payload, dict):
                    aid = payload.get("appeal_id")
                    if isinstance(aid, str) and aid and aid not in own_appeal_ids:
                        _maybe_add(aid)
        if isinstance(literal, str) and literal.startswith("restore_reach."):
            if isinstance(payload, dict) and not requester.matches(payload.get("member_ref")):
                _maybe_add(payload.get("member_ref"))
                _maybe_add(payload.get("task_id"))
        _harvest_mapping(payload)
    return discovered


def _mask_requester_own_spans(text: str, requester: RequesterIdentity) -> str:
    """Replace ONLY exact whole-token canonical occurrences of the requester's own
    identities with a neutral token so post-redaction checks run fail-closed on
    every residual character."""
    out = _strip_invisible_spoof(text)

    def _mask_pattern(
        src: str,
        pattern: re.Pattern[str],
        *,
        match_kind: str | None,
        placeholder: str,
        canonicalizer=None,
        is_phone: bool = False,
    ) -> str:
        scan_src = _fold_unicode_digits(src) if is_phone else src
        safe_spans = _safe_token_spans(scan_src) if is_phone else ()
        spans: list[tuple[int, int]] = []
        for m in pattern.finditer(scan_src):
            if is_phone and _is_inside_safe_token(safe_spans, m.start(), m.end()):
                continue
            if is_phone:
                s, e = _whole_phone_span(scan_src, m.start(), m.end())
            else:
                s, e = _whole_token_span(src, m.start(), m.end())
            if s >= e:
                continue
            if spans and s <= spans[-1][1]:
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
                is_own = c is not None and c in requester.canonical_refs
            else:
                is_own = requester.matches(raw_token, kind=match_kind) or (
                    match_kind == "phone" and requester.matches(raw_token, kind="handle")
                )
            if is_own:
                chunks.append(placeholder)
            else:
                chunks.append(raw_token)
            cursor = e
        chunks.append(src[cursor:])
        return "".join(chunks)

    out = _mask_pattern(out, _DIALLING_URI_RE, match_kind=None, placeholder=" OWN_URI ")
    out = _mask_pattern(
        out,
        _PCT_EMAIL_RE,
        match_kind="email",
        placeholder=" OWN_EMAIL ",
        canonicalizer=_canonicalize_pct_email,
    )
    out = _mask_pattern(
        out,
        _OBFUSCATED_EMAIL_RE,
        match_kind="email",
        placeholder=" OWN_EMAIL ",
        canonicalizer=_canonicalize_obfuscated_email,
    )
    out = _mask_pattern(out, _EMAIL_RE, match_kind="email", placeholder=" OWN_EMAIL ")
    for pat in _PHONE_PATTERNS:
        out = _mask_pattern(out, pat, match_kind="phone", placeholder=" OWN_PHONE ", is_phone=True)
    out = _mask_pattern(out, _HANDLE_RE, match_kind="handle", placeholder=" OWN_HANDLE ")
    return out


def _detect_surviving_third_party_kinds(
    text: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
) -> list[str]:
    """Return sorted value-free class names of any third-party PII surviving in `text`."""
    kinds: set[str] = set()
    cleaned = _strip_invisible_spoof(text)
    if _UUID_RE.fullmatch(cleaned):
        # Canonical UUIDs can still be checked against known third-party refs
        if not requester.matches(cleaned):
            for ref in known_refs:
                if ref.casefold() == cleaned.casefold():
                    return ["known_third_party_ref"]
        return []
    residual = _mask_requester_own_spans(cleaned, requester)
    folded_residual = _fold_unicode_digits(residual)

    # 1. Core shared person-addressing detector (`packages.spine.pii.addresses_a_person`),
    #    with genuine structured UUIDs / 32+-char hex digests / ISO-8601 timestamps
    #    neutralized so subsecond timestamps never false-positive as 10-digit phones.
    safe_neutral_residual = _SAFE_TOKEN_RE.sub(" SAFE_TOKEN ", residual)
    safe_neutral_folded = _SAFE_TOKEN_RE.sub(" SAFE_TOKEN ", folded_residual)
    if pii.addresses_a_person(safe_neutral_residual) or pii.addresses_a_person(safe_neutral_folded):
        kinds.add("person_addressing_pii")

    # 2. Extended percent-encoded, obfuscated, international, Unicode-dash/digit detectors
    for m in _PCT_EMAIL_RE.finditer(residual):
        c = _canonicalize_pct_email(m.group(0))
        if c is None or c not in requester.canonical_refs:
            kinds.add("percent_encoded_email")
            break
    if _OBFUSCATED_EMAIL_RE.search(residual):
        for m in _OBFUSCATED_EMAIL_RE.finditer(residual):
            c = _canonicalize_obfuscated_email(m.group(0))
            if c is None or c not in requester.canonical_refs:
                kinds.add("obfuscated_email")
                break
    safe_spans = _safe_token_spans(folded_residual)
    for pat in _PHONE_PATTERNS:
        for m in pat.finditer(folded_residual):
            if _is_inside_safe_token(safe_spans, m.start(), m.end()):
                continue
            s, e = _whole_phone_span(folded_residual, m.start(), m.end())
            raw_span = residual[s:e]
            if not (
                requester.matches(raw_span, kind="phone")
                or requester.matches(raw_span, kind="handle")
            ):
                kinds.add("phone")
                break
    if _HANDLE_RE.search(residual):
        kinds.add("handle")
    if _STRAY_AT_TOKEN_RE.search(residual):
        for m in _STRAY_AT_TOKEN_RE.finditer(residual):
            s, e = _whole_token_span(residual, m.start(), m.end())
            if not requester.matches(residual[s:e]):
                kinds.add("stray_at")
                break

    # 3. Known third-party refs (outside REDACTION_MARKER spans, token-bounded, exact case)
    stripped_markers = cleaned.replace(REDACTION_MARKER, " ")
    for ref in known_refs:
        pat = _known_ref_regex(ref)
        if any(not requester.matches(m.group(0)) for m in pat.finditer(stripped_markers)):
            kinds.add("known_third_party_ref")
            break

    return sorted(kinds)


def _is_third_party_timeline_event(
    event: dict,
    requester: RequesterIdentity,
    *,
    own_appeal_ids: set[str] | frozenset[str] = frozenset(),
    own_delivery_ids: set[str] | frozenset[str] = frozenset(),
) -> bool:
    """True if a shared-card timeline event belongs to a third party (member act,
    unverified report, third-party appeal lifecycle, third-party delivery event,
    or third-party restore_reach event) and must have its payload/metadata stripped."""
    literal = event.get("literal")
    actor_ref = event.get("actor_ref")
    payload = event.get("payload")

    if _is_member_authored_event(event):
        if not requester.matches(actor_ref):
            return True
        # An unverified report.received event is NOT owned even if self-asserted actor_ref matches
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
        if isinstance(did, str) and did in own_delivery_ids:
            return False
        for key in ("recipient_ref", "member_ref", "person_ref", "endpoint"):
            val = payload.get(key)
            if isinstance(val, str) and requester.matches(val):
                return False
        return True
    return False


def verify_bundle_clean(
    bundle: dict,
    *,
    requester: RequesterIdentity,
    known_third_party_refs: Iterable[str] = (),
) -> None:
    """Fail-closed post-redaction verifier over the entire handover bundle.

    Raises `RedactionVerificationError` (with allowlisted path segments and
    value-free kind labels ONLY — never echoing PII or dynamic dict keys) if
    ANY third-party identifier, forbidden recipient/scope key, third-party person
    field, non-JSON container, or excessive nesting survives.
    """
    if not isinstance(bundle, dict):
        raise RedactionVerificationError(kinds=("invalid_bundle_type",), path="$")

    # Structural ownership checks (reports first so own verified `reporter-of:` binds cleanly)
    for idx, report in enumerate(bundle.get("reports", ())):
        if not isinstance(report, dict) or not requester.matches(report.get("reporter_ref")):
            raise RedactionVerificationError(
                kinds=("third_party_report",), path=f"$.reports[{idx}]"
            )
        tier = report.get("verification_tier")
        if tier is not None and tier not in VERIFIED_REPORT_TIERS:
            raise RedactionVerificationError(
                kinds=("unverified_report",), path=f"$.reports[{idx}]"
            )

    effective_requester = _bind_own_reporter_handles(
        bundle.get("reports", ()), requester
    )
    known_refs = _extract_known_ref_patterns(known_third_party_refs, effective_requester)

    own_delivery_ids: set[str] = set()
    for section in ("notices", "deliveries"):
        for idx, item in enumerate(bundle.get(section, ())):
            if not isinstance(item, dict) or not effective_requester.matches(item.get("recipient_ref")):
                raise RedactionVerificationError(
                    kinds=("third_party_recipient",), path=f"$.{section}[{idx}]"
                )
            did = item.get("delivery_id")
            if isinstance(did, str) and did:
                own_delivery_ids.add(did)

    own_appeal_ids: set[str] = set()
    for idx, appeal_row in enumerate(bundle.get("appeals", ())):
        if not isinstance(appeal_row, dict) or not effective_requester.matches(appeal_row.get("opened_by")):
            raise RedactionVerificationError(
                kinds=("third_party_appeal",), path=f"$.appeals[{idx}]"
            )
        aid = appeal_row.get("appeal_id")
        if isinstance(aid, str) and aid:
            own_appeal_ids.add(aid)

    # Also harvest own appeal_ids from own unredacted appeal.opened timeline entries
    for event in bundle.get("timeline", ()):
        if (
            isinstance(event, dict)
            and event.get("literal") == "appeal.opened"
            and event.get("third_party_event_redacted") is not True
            and effective_requester.matches(event.get("actor_ref"))
        ):
            payload = event.get("payload")
            if isinstance(payload, dict) and isinstance(payload.get("appeal_id"), str):
                own_appeal_ids.add(payload["appeal_id"])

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
            if actor_ref == REDACTION_MARKER:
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
        if is_redacted_tp:
            if event.get("payload") != {} or "recorded_at" in event:
                raise RedactionVerificationError(
                    kinds=("third_party_timeline_payload",),
                    path=f"$.timeline[{idx}].payload",
                )
        elif literal in _APPEAL_LIFECYCLE_LITERALS:
            if _is_third_party_timeline_event(
                event,
                effective_requester,
                own_appeal_ids=own_appeal_ids,
                own_delivery_ids=own_delivery_ids,
            ):
                raise RedactionVerificationError(
                    kinds=("third_party_appeal_event",),
                    path=f"$.timeline[{idx}].payload",
                )
        elif isinstance(literal, str) and literal.startswith("restore_reach."):
            if _is_third_party_timeline_event(
                event,
                effective_requester,
                own_appeal_ids=own_appeal_ids,
                own_delivery_ids=own_delivery_ids,
            ):
                raise RedactionVerificationError(
                    kinds=("third_party_restore_reach_event",),
                    path=f"$.timeline[{idx}].payload",
                )
        elif isinstance(literal, str) and literal.startswith("delivery."):
            if _is_third_party_timeline_event(
                event,
                effective_requester,
                own_appeal_ids=own_appeal_ids,
                own_delivery_ids=own_delivery_ids,
            ):
                raise RedactionVerificationError(
                    kinds=("third_party_delivery_event",),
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
    def _walk(node: Any, path: str, depth: int) -> None:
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
                _walk(item, f"{path}[{idx}]", depth + 1)
            return
        if isinstance(node, dict):
            for idx, (k, v) in enumerate(node.items()):
                if not isinstance(k, str):
                    raise RedactionVerificationError(
                        kinds=("unsupported_key_type",), path=f"{path}.<key[{idx}]>"
                    )
                seg = _safe_error_segment(k, idx)
                if k in _STRIP_LIST_KEYS:
                    raise RedactionVerificationError(
                        kinds=("forbidden_recipient_or_scope_key",),
                        path=f"{path}{seg}",
                    )
                if k in _PERSON_FIELD_KEYS:
                    if v is None:
                        continue
                    if isinstance(v, str):
                        if v != REDACTION_MARKER and not effective_requester.matches(v):
                            raise RedactionVerificationError(
                                kinds=("third_party_person_field",),
                                path=f"{path}{seg}",
                            )
                    elif isinstance(v, list):
                        for item_idx, item in enumerate(v):
                            if item is None or item == REDACTION_MARKER:
                                continue
                            if not (isinstance(item, str) and effective_requester.matches(item)):
                                raise RedactionVerificationError(
                                    kinds=("third_party_person_field",),
                                    path=f"{path}{seg}[{item_idx}]",
                                )
                    else:
                        raise RedactionVerificationError(
                            kinds=("third_party_person_field",),
                            path=f"{path}{seg}",
                        )
                key_hits = _detect_surviving_third_party_kinds(
                    k, requester=effective_requester, known_refs=known_refs
                )
                if key_hits:
                    raise RedactionVerificationError(
                        kinds=key_hits, path=f"{path}.<key[{idx}]>"
                    )
                _walk(v, f"{path}{seg}", depth + 1)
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
    appeals (including `reporter-of:<own_report_id>` anchored appeals), and
    proof chain references; withholds W6-3 elevated cards implicating the
    requester; strips all third-party reports/recipients/appeals and third-party
    shared-card timeline payloads (`appeal.routed`/`appeal.answered`, delivery,
    and member acts); redacts embedded third-party PII; runs
    `verify_bundle_clean` fail-closed before returning.
    """
    if not isinstance(raw_bundle, dict):
        raise ValueError("raw_bundle must be a dict")
    tenant_id = canonical_tenant_id(raw_bundle["tenant_id"])

    # W6-3 (0038): withhold elevated cards implicating requester completely
    withheld_cards = _withheld_elevated_card_ids(raw_bundle, requester)
    effective_requester = _bind_own_reporter_handles(
        raw_bundle.get("reports", ()),
        requester,
        withheld_cards=withheld_cards,
    )

    # Identify requester's own non-withheld delivery_ids and appeal_ids up front
    own_delivery_ids: set[str] = set()
    for section in ("notices", "deliveries"):
        for item in raw_bundle.get(section, ()):
            if not isinstance(item, dict):
                continue
            if item.get("card_id") in withheld_cards:
                continue
            if effective_requester.matches(item.get("recipient_ref")):
                did = item.get("delivery_id")
                if isinstance(did, str) and did:
                    own_delivery_ids.add(did)

    own_appeal_ids: set[str] = set()
    for app_row in raw_bundle.get("appeals", ()):
        if not isinstance(app_row, dict):
            continue
        if app_row.get("card_id") in withheld_cards:
            continue
        if effective_requester.matches(app_row.get("opened_by")):
            aid = app_row.get("appeal_id")
            if isinstance(aid, str) and aid:
                own_appeal_ids.add(aid)
    for event in raw_bundle.get("timeline", ()):
        if not isinstance(event, dict) or event.get("card_id") in withheld_cards:
            continue
        if event.get("literal") == "appeal.opened" and effective_requester.matches(event.get("actor_ref")):
            payload = event.get("payload")
            if isinstance(payload, dict) and isinstance(payload.get("appeal_id"), str):
                own_appeal_ids.add(payload["appeal_id"])

    discovered = _harvest_third_party_refs(
        raw_bundle,
        effective_requester,
        own_appeal_ids=own_appeal_ids,
        own_delivery_ids=own_delivery_ids,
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
        if not effective_requester.matches(notice.get("recipient_ref")):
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
            if not effective_requester.matches(delivery.get("recipient_ref")):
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
                )
            )

    # 3. Appeals: preserve ONLY requester's own appeals on non-withheld cards
    own_appeals: list[dict] = []
    for idx, appeal_row in enumerate(raw_bundle.get("appeals", ())):
        if not isinstance(appeal_row, dict):
            counts["third_party_appeals_stripped"] += 1
            continue
        if appeal_row.get("card_id") in withheld_cards:
            continue
        if not effective_requester.matches(appeal_row.get("opened_by")):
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
            )
        )

    # 4. Timeline: drop withheld elevated cards; isolate third-party member, appeal, & delivery events
    safe_timeline: list[dict] = []
    for idx, event in enumerate(raw_bundle.get("timeline", ())):
        if not isinstance(event, dict):
            continue
        if event.get("card_id") in withheld_cards:
            continue
        if _is_third_party_timeline_event(
            event,
            effective_requester,
            own_appeal_ids=own_appeal_ids,
            own_delivery_ids=own_delivery_ids,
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
                redacted_ev[k] = _redact_value(
                    v,
                    requester=effective_requester,
                    known_refs=known_refs,
                    counts=counts,
                    key_name=k if isinstance(k, str) else None,
                    depth=2,
                    path=f"$.timeline[{idx}]{seg}",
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
    verify_bundle_clean(out, requester=effective_requester, known_third_party_refs=all_third_party)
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
    institution_refused: bool = False,
    active_shield_seat_count: int = 1,
    institution_suspended_or_refused: bool = False,
    deadline_minutes: int = DEFAULT_STATUTORY_DEADLINE_MINUTES,
) -> DirectRoadEligibility:
    """Decide fail-closed whether Libration may fulfill a subject-access request directly.

    All timestamps MUST be explicit timezone-aware datetimes; wall clock is never
    read here. Causal ordering (`now >= requested_at`), strict `bool` flags,
    closed `institutional_final_class` vocabulary, and `answered_after_proof`
    precedence are strictly enforced.
    """
    req_at = _require_aware_datetime(requested_at, label="requested_at")
    now_at = _require_aware_datetime(now, label="now")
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


# ── Live PostgreSQL Seams (assert_session_tenant + FORCE RLS) ────────────────
def _stage_direct_member_view(
    cur,
    *,
    tenant_id: str,
    request_id: str,
    fulfilled_by: str,
    requester_commit: bytes,
    bundle: dict,
    viewed_at: datetime,
    is_replay: bool,
) -> None:
    """Atomically stage an `access.member_view` proof-chain event via `access.stage`.

    Carries refs and commitments ONLY (zero PII, never raw `request_id` or
    `member_ref`), `card_id=None`, `scope='subject_access.direct'`, and valid
    `_actor` (`{"type": "system_job", "ref": fulfilled_by}`).
    """
    _ = request_id  # Deliberately never placed into the card-less seal; use commitment only
    found = access.subjects_of(bundle)
    commit_ref = f"hmac-sha256-v1:{requester_commit.hex()}"
    found["record_request"] = sorted(set(found.get("record_request", ())) | {commit_ref})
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
            "subjects": found,
            "count": sum(len(ids) for ids in found.values()),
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
    member's case-exact `member_ref` and `member_contacts` endpoints as of `now`.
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

        cur.execute(
            "SELECT channel, endpoint FROM spine.member_contacts "
            "WHERE tenant_id = %s AND member_ref = %s "
            "AND mirrored_at <= %s "
            "AND (superseded_at IS NULL OR superseded_at > %s) "
            "ORDER BY contact_id",
            (tenant_id, member_ref, now_at, now_at),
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
    immutable append-only rows and sealed `spine.events` (`recorded_at <= as_of`)
    rather than mutable live columns of `spine.cards`, `spine.delivery_projections`,
    or `spine.appeals`, so post-fulfillment updates NEVER break idempotent replay.
    Enforces verified `verification_tier` on `spine.reports`, binds
    `reporter-of:<own_report_id>` for verified own reports, withholds W6-3
    elevated cards implicating `requester`, and harvests third-party refs across
    active+superseded `member_contacts`, `memberships`, and `declared_dependencies`.
    """
    tenant_id = canonical_tenant_id(tenant_id)
    as_of_at = _require_aware_datetime(as_of, label="as_of") if as_of is not None else None
    third_party_refs: set[str] = set()

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)

        if as_of_at is not None:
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
                "d.channel, d.endpoint, d.created_at "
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
        else:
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
                "d.channel, d.endpoint, d.created_at "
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

        # Bind `reporter-of:<own_report_id>` ONLY for verified own reports
        own_reporter_handles: list[str] = []
        elevated_cards: set[str] = set()
        candidate_card_ids: set[str] = set()
        for rep_id, cid, rep_ref, _ch, tier, shield_level, _txt, _occ, _rec, _prov in all_reports:
            cid_s = str(cid)
            if shield_level == "elevated":
                elevated_cards.add(cid_s)
            if tier in VERIFIED_REPORT_TIERS and requester.matches(rep_ref):
                candidate_card_ids.add(cid_s)
                own_reporter_handles.append(f"reporter-of:{rep_id}")

        effective_requester = requester.with_extra_handles(own_reporter_handles)

        for _del_id, _nid, cid, rec_ref, _ch, _ep, _cr_at in all_deliveries:
            if effective_requester.matches(rec_ref):
                candidate_card_ids.add(str(cid))
        for _app_id, cid, opened_by, _conc, _cr_at in all_appeals:
            if effective_requester.matches(opened_by) and cid is not None:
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

        # Harvest third-party refs from ALL member_contacts (active + superseded),
        # spine.memberships, and spine.declared_dependencies (using immutable timestamps).
        if as_of_at is not None:
            cur.execute(
                "SELECT member_ref, endpoint FROM spine.member_contacts "
                "WHERE tenant_id = %s AND mirrored_at <= %s",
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
        else:
            cur.execute(
                "SELECT member_ref, endpoint FROM spine.member_contacts "
                "WHERE tenant_id = %s",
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

        for m_ref, ep in contact_rows:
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
        for del_id, nid, _cid, rec_ref, ch, _ep, _cr_at in all_deliveries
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
        is_own = tier in VERIFIED_REPORT_TIERS and effective_requester.matches(rep_ref)
        if cid_s in own_card_ids or is_own:
            if not is_own:
                if isinstance(rep_ref, str) and not effective_requester.matches(rep_ref):
                    third_party_refs.add(rep_ref)
                third_party_refs.add(f"reporter-of:{rep_id}")
            reports_out.append({
                "report_id": str(rep_id),
                "card_id": cid_s,
                "reporter_ref": rep_ref,
                "source_channel": ch,
                "verification_tier": tier,
                "content_text": text,
                "occurred_at": occ_at.isoformat() if occ_at is not None else None,
                "received_at": rec_at.isoformat(),
                "card_status": card_event_summary.get(cid_s),
                "provenance": prov,
            })

    notices_out = []
    for del_id, nid, cid, rec_ref, ch, endpoint, cr_at in all_deliveries:
        cid_s = str(cid)
        if cid_s in withheld_cards:
            continue
        del_s = str(del_id)
        is_own = effective_requester.matches(rec_ref)
        if cid_s in own_card_ids or is_own:
            if not is_own:
                if isinstance(rec_ref, str):
                    third_party_refs.add(rec_ref)
                if isinstance(endpoint, str) and not effective_requester.matches(endpoint):
                    third_party_refs.add(endpoint)
                third_party_refs.add(del_s)
            notices_out.append({
                "delivery_id": del_s,
                "notice_id": str(nid),
                "card_id": cid_s,
                "recipient_ref": rec_ref,
                "channel": ch,
                "state": delivery_state_by_id.get(del_s, "recorded"),
                "receipt_ref": delivery_receipt_by_id.get(del_s),
                "endpoint": endpoint,
                "created_at": cr_at.isoformat(),
                "status_at": delivery_status_at_by_id.get(del_s, cr_at.isoformat()),
            })

    appeals_out = []
    for app_id, cid, opened_by, concerns, cr_at in all_appeals:
        cid_s = str(cid) if cid is not None else None
        if cid_s is not None and cid_s in withheld_cards:
            continue
        app_s = str(app_id)
        is_own = effective_requester.matches(opened_by)
        if (cid_s is not None and cid_s in own_card_ids) or is_own:
            if not is_own:
                if isinstance(opened_by, str):
                    third_party_refs.add(opened_by)
                third_party_refs.add(app_s)
            appeals_out.append({
                "appeal_id": app_s,
                "card_id": cid_s,
                "opened_by": opened_by,
                "concerns": concerns,
                "state": appeal_state_by_id.get(app_s, "opened"),
                "answer_class": appeal_answer_by_id.get(app_s),
                "created_at": cr_at.isoformat(),
            })

    timeline_out = [
        {
            "seq": int(seq),
            "event_id": str(ev_id),
            "card_id": str(cid) if cid is not None else None,
            "literal": literal,
            "actor_type": actor_type,
            "actor_ref": actor_ref,
            "payload": payload,
            "row_hash": row_hash_hex,
            "prev_hash": prev_hash_hex,
            "recorded_at": rec_at.isoformat(),
        }
        for (
            seq, ev_id, cid, literal, actor_type, actor_ref,
            payload, row_hash_hex, prev_hash_hex, rec_at,
        )
        in timeline_rows
    ]

    raw_bundle = {
        "tenant_id": tenant_id,
        "reports": reports_out,
        "notices": notices_out,
        "appeals": appeals_out,
        "timeline": timeline_out,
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
) -> DirectFulfillmentResult:
    """Verify requester ownership, `as_of=record.fulfilled_at` digest parity,
    and atomically stage an `access.member_view` seal for the replay view."""
    if not hmac.compare_digest(record.requester_commitment, commit):
        raise OwnershipVerificationError(
            "direct fulfillment already belongs to a different requester"
        )
    # Reconstruct requester's contacts as of `record.fulfilled_at` using exact
    # case-sensitive `member_ref` equality so later contact updates never break parity.
    replay_requester = verified_requester
    if verified_requester.stable_member_ref is not None and verified_requester.stable_member_ref.startswith("handle:"):
        member_handle = verified_requester.stable_member_ref[len("handle:"):]
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT channel, endpoint FROM spine.member_contacts "
                "WHERE tenant_id = %s AND member_ref = %s "
                "AND mirrored_at <= %s "
                "AND (superseded_at IS NULL OR superseded_at > %s) "
                "ORDER BY contact_id",
                (tenant_id, member_handle, record.fulfilled_at, record.fulfilled_at),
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
            requester_commit=commit,
            bundle=replay_bundle,
            viewed_at=viewed_at,
            is_replay=True,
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
    2. Enforces synthetic-campus enclosure (`spine.tenants.synthetic = true`)
       and bounds `now <= clock_timestamp() + 1s`.
    3. Derives refusal, suspension/freeze, and policy deadline strictly from
       authoritative database state (`spine.record_requests`, `spine.send_policy`,
       `spine.tenant_send_freeze`, `spine.roles`) — never trusting caller booleans
       or arbitrary caller deadline overrides.
    4. Replays existing durable fulfillments with `as_of = existing.fulfilled_at`
       and strict SHA-256 parity over immutable records/events.
    5. Atomically stages an `access.member_view` proof-chain event (refs and
       commitments only, zero PII) on EVERY initial and replay view.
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

    # 2. Enforce enclosure, clock bound, membership/session ownership, and row lock
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT synthetic, clock_timestamp() FROM spine.tenants WHERE tenant_id = %s",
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
                "SELECT created_at, interim_class, final_class, token_hash "
                "FROM spine.record_requests "
                "WHERE tenant_id = %s AND request_id = %s FOR UPDATE",
                (tenant_id, canon_req),
            )
            req_row = cur.fetchone()
            if req_row is None or not hmac.compare_digest(bytes(req_row[3]), token_digest):
                raise OwnershipVerificationError(
                    "record request token does not match request on this campus"
                )
            requested_at, interim_class, institutional_final_class, _tok_hash = req_row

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
                    requester_commit=commit,
                    bundle=prepared.bundle,
                    viewed_at=now_at,
                    is_replay=False,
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
            )

        return DirectFulfillmentResult(
            record=_row_to_record(inserted_row),
            bundle=prepared.bundle,
            idempotent_replay=False,
        )
