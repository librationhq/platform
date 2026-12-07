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
import json
import re
import unicodedata
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Iterable

from packages.spine import pii, record_requests, roles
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

#: Member-authored event literals (mirrors console/ledger.py's act classification).
MEMBER_ACT_LITERALS = frozenset({
    "report.received",
    "appeal.opened",
    "verification.confirmed",
    "verification.negative",
})

#: Actor pattern required for Libration-direct fulfillment acts (matches 0153 CHECK).
_DIRECT_ACTOR_RE = re.compile(r"\Alibration-direct:[A-Za-z0-9._-]{1,64}\Z")
#: Commitment HMAC domain separator (NUL-separated).
_COMMITMENT_DOMAIN = b"libration:subject-access-direct"

#: Dictionary keys that carry third-party recipient/reporter lists stripped wholesale.
_STRIP_LIST_KEYS = frozenset({
    "other_recipients",
    "recipients",
    "audience_members",
    "inclusion_traces",
    "other_reporters",
    "third_party_refs",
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

#: Maximum length of a canonical identity string.
_MAX_IDENTITY_LENGTH = 254

#: Outer wrappers allowed around a requester's own identity token in prose.
_LEFT_WRAPPERS = "([{<\"'"
_RIGHT_WRAPPERS = ".,;:!?)]}>\"'"

# ── Compiled PII detection patterns (str-based, applied after NFKC + spoof strip) ─
_DIALLING_URI_RE = re.compile(
    r"\b(?:mailto|tel|sms|callto):\s*"
    r"[^\s,;\"'<>()\[\]{}]+"
    r"(?:\s*(?:\(\d{2,4}\)|\d{2,5}|[-._:/]\d{2,5}))*"
    r"(?:;[A-Za-z0-9._=-]+)*",
    re.IGNORECASE,
)
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

_OBF_AT = r"(?:\[\s*at\s*\]|\(\s*at\s*\)|\{\s*at\s*\}|<\s*at\s*>|\s+at\s+|\s+@\s*|\s*@\s+)"
_OBF_DOT = r"(?:\[\s*dot\s*\]|\(\s*dot\s*\)|\{\s*dot\s*\}|<\s*dot\s*>|\s+dot\s+|\s*\.\s*)"
_OBFUSCATED_EMAIL_RE = re.compile(
    r"\b[A-Za-z0-9._%+-]+\s*" + _OBF_AT + r"\s*"
    r"[A-Za-z0-9-]+(?:\s*" + _OBF_DOT + r"\s*[A-Za-z0-9-]+)*"
    r"\s*" + _OBF_DOT + r"\s*[A-Za-z]{2,}\b",
    re.IGNORECASE,
)

# Phone patterns ordered longest / most-specific FIRST so compound international
# or area-coded numbers are matched whole before shorter sub-patterns can carve
# out a requester's local digits from inside a third party's number.
_PCT_E164_RE = re.compile(r"%2[Bb]\d(?:[ ._:/-]?\d){6,14}(?!\d)")
_INTL_TRUNK_OR_GROUPED_RE = re.compile(
    r"\+\s*\d{1,3}(?:[ ._:/-]*\(0\))?(?:[ ._:/-]+\d{1,5}){2,6}(?!\d)"
)
_INTL_SINGLE_BLOCK_RE = re.compile(r"\+\s*\d{1,3}[ ._:/-]\d{6,14}(?!\d)")
_INTL_00_RE = re.compile(
    r"(?<![0-9A-Fa-f])00[ ._:/-][1-9]\d{0,2}(?:[ ._:/-]\d{1,5}){2,5}(?![0-9A-Fa-f])"
    r"|(?<![0-9A-Fa-f])00[1-9]\d{7,14}(?![0-9A-Fa-f])"
)
_UUID_RE = re.compile(
    r"\A[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z",
    re.IGNORECASE,
)
_SEP_NANP_RE = re.compile(
    r"(?<![0-9A-Fa-f])(?:\+?1[ ._:/-]?)?"
    r"(?:\(\d{3}\)[ ._:/-]?|\d{3}[ ._:/-])\d{3}[ ._:/-]\d{4}(?![0-9A-Fa-f])"
)
_CORE_PHONE_RE = re.compile(pii.PHONE.pattern.decode("ascii"))
_NANP_ELEVEN_RE = re.compile(r"(?<![0-9A-Fa-f])1[2-9]\d{9}(?![0-9A-Fa-f])")
_SEP_LOCAL_FICTIONAL_RE = re.compile(
    r"(?<![0-9A-Fa-f])555[ ._:/-]?01\d\d(?![0-9A-Fa-f])"
)
_SPACED_PHONE_RE = re.compile(
    r"(?<![0-9A-Fa-f])(?:\d\s+){2}\d\s*[-.\u00b7/:_]\s*(?:\d\s+){3}\d(?![0-9A-Fa-f])"
)
_HANDLE_RE = re.compile(r"(?<![A-Za-z0-9._%+-])@[A-Za-z0-9_][A-Za-z0-9._-]{1,63}")
_STRAY_AT_TOKEN_RE = re.compile(r"[^\s,;\"'<>()\[\]{}]*@[^\s,;\"'<>()\[\]{}]*")

_PHONE_PATTERNS = (
    _PCT_E164_RE,
    _INTL_TRUNK_OR_GROUPED_RE,
    _INTL_SINGLE_BLOCK_RE,
    _INTL_00_RE,
    _SEP_NANP_RE,
    _CORE_PHONE_RE,
    _NANP_ELEVEN_RE,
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
    """Fold non-ASCII Unicode decimal digits 1-to-1 into ASCII '0'..'9' and
    normalize any whitespace character (tab, newline, Unicode space) 1-to-1
    into ASCII ' ' so phone scans catch whitespace-split obfuscations without
    shifting character indices."""
    out_chars: list[str] = []
    changed = False
    for ch in text:
        if ch != " " and ch.isspace():
            out_chars.append(" ")
            changed = True
            continue
        if not ch.isascii():
            d = unicodedata.digit(ch, None)
            if d is not None:
                out_chars.append(str(d))
                changed = True
                continue
        out_chars.append(ch)
    return "".join(out_chars) if changed else text


def _canonicalize_phone_digits(raw_phone: str) -> str | None:
    """Normalize a phone string (after scheme stripping) to canonical form, or None."""
    text = raw_phone.strip()
    if text.lower().startswith("%2b"):
        text = "+" + text[3:]
    has_plus = text.startswith("+")
    body = text[1:] if has_plus else text
    # Only ASCII digits and standard phone punctuation allowed in phone canonicalization
    if any(not (c.isascii() and (c.isdigit() or c in " -().\u00b7/_:")) for c in body):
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

    Applies NFKC normalization, ASCII space strip, and casefold after rejecting
    invisible, control, bidi override, Mongolian FVS, Braille blank, Hangul
    filler, Default_Ignorable `Mn` (`U+034F`, `U+17B4`, `U+17B5`, `U+1D159`),
    and non-ASCII whitespace characters both before and after NFKC.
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

    # handle / person_ref
    if " " in body:
        raise InvalidIdentityError("handle identity must not contain spaces")
    handle = body[1:] if body.startswith("@") else body
    if not handle or "@" in handle:
        raise InvalidIdentityError("malformed handle identity")
    return f"handle:{handle.casefold()}"


def _try_canonical_identity(raw: Any, *, kind: str | None = None) -> str | None:
    if not isinstance(raw, str):
        return None
    try:
        return canonical_identity(raw, kind=kind)
    except InvalidIdentityError:
        return None


@dataclass(frozen=True)
class RequesterIdentity:
    """Verified canonical identities belonging to the single requesting person."""

    canonical_refs: frozenset[str]
    stable_member_ref: str | None = None

    def __post_init__(self) -> None:
        if not self.canonical_refs:
            raise InvalidIdentityError("requester identity must contain at least one identifier")
        for ref in self.canonical_refs:
            if ref == "handle:anonymous":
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
            if c == "handle:anonymous":
                raise InvalidIdentityError("anonymous is not a valid requester identity")
            canon.add(c)
            canon_handles.append(c)
        for e in emails:
            canon.add(canonical_identity(e, kind="email"))
        for p in phones:
            canon.add(canonical_identity(p, kind="phone"))
        for r in refs:
            c = canonical_identity(r)
            if c == "handle:anonymous":
                raise InvalidIdentityError("anonymous is not a valid requester identity")
            canon.add(c)
            if c.startswith("handle:"):
                canon_handles.append(c)
        stable = sorted(set(canon_handles))[0] if canon_handles else None
        return cls(canonical_refs=frozenset(canon), stable_member_ref=stable)

    def matches(self, candidate: Any, *, kind: str | None = None) -> bool:
        """True iff `candidate` canonically matches one of the requester's own identities."""
        c = _try_canonical_identity(candidate, kind=kind)
        return c is not None and c in self.canonical_refs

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
    text = re.sub(_OBF_AT, "@", span, flags=re.IGNORECASE)
    text = re.sub(_OBF_DOT, ".", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", "", text)
    return _try_canonical_identity(text.strip(), kind="email")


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
    punctuation like `!extra`, `/secret`, `;ext=99`)."""
    tok_start = start
    while tok_start > 0 and not text[tok_start - 1].isspace():
        tok_start -= 1
    tok_end = end
    while tok_end < len(text) and not text[tok_end].isspace():
        tok_end += 1
    while tok_start < tok_end and text[tok_start] in _LEFT_WRAPPERS:
        tok_start += 1
    while tok_end > tok_start and text[tok_end - 1] in _RIGHT_WRAPPERS:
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
        prev_m = re.search(r"(?:^|[\s(\"'\[{<])((?:\+\d{1,3}|00|\(\d{1,4}\)|\d{1,15})\s+)$", folded[:s])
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
) -> str:
    """Apply `pattern` outside `REDACTION_MARKER` with whole-token boundary checks.

    Only preserves a match if the ENTIRE expanded surrounding token canonically
    matches `requester`; otherwise redacts the ENTIRE expanded span.
    """
    parts = text.split(REDACTION_MARKER) if REDACTION_MARKER in text else [text]
    new_parts: list[str] = []
    for part in parts:
        scan_text = _fold_unicode_digits(part) if is_phone else part
        spans: list[tuple[int, int]] = []
        for m in pattern.finditer(scan_text):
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

    # 2. Standard emails (with whole-token boundary expansion)
    out = _apply_whole_token_redaction(
        out,
        _EMAIL_RE,
        requester=requester,
        match_kind="email",
        count_key="emails_redacted",
        counts=counts,
    )

    # 3. Obfuscated emails (`[at]`, `(at)`, `{at}`, `<at>`, ` @ `, ` at `, etc.)
    out = _apply_whole_token_redaction(
        out,
        _OBFUSCATED_EMAIL_RE,
        requester=requester,
        match_kind="email",
        count_key="emails_redacted",
        counts=counts,
        canonicalizer=_canonicalize_obfuscated_email,
    )

    # 4. Phone numbers (longest-first, Unicode-digit-aware, whole-phone-span checked)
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

    # 6. Known third-party refs (longest-first, case-insensitive, outside marker)
    for ref in known_refs:
        if ref.isalnum() or all(c.isalnum() or c in "_-" for c in ref):
            pat = re.compile(
                rf"(?<![A-Za-z0-9_-]){re.escape(ref)}(?![A-Za-z0-9_-])",
                re.IGNORECASE,
            )
        else:
            pat = re.compile(re.escape(ref), re.IGNORECASE)

        def _sub_known(m: re.Match[str]) -> str:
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
                if isinstance(item, str) and requester.matches(item):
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


def _harvest_third_party_refs(raw_bundle: dict, requester: RequesterIdentity) -> set[str]:
    """Collect third-party identifiers present in the raw bundle before filtering."""
    discovered: set[str] = set()

    def _maybe_add(val: Any) -> None:
        if isinstance(val, str) and has_visible_character(val) and not requester.matches(val):
            trimmed = val.strip()
            if trimmed.casefold() != "anonymous":
                discovered.add(trimmed)

    for report in raw_bundle.get("reports", ()):
        if isinstance(report, dict):
            _maybe_add(report.get("reporter_ref"))
    for notice in raw_bundle.get("notices", ()):
        if isinstance(notice, dict):
            _maybe_add(notice.get("recipient_ref"))
            for key in _STRIP_LIST_KEYS:
                items = notice.get(key)
                if isinstance(items, (list, tuple)):
                    for item in items:
                        _maybe_add(item)
    for delivery in raw_bundle.get("deliveries", ()):
        if isinstance(delivery, dict):
            _maybe_add(delivery.get("recipient_ref"))
    for app_row in raw_bundle.get("appeals", ()):
        if isinstance(app_row, dict):
            _maybe_add(app_row.get("opened_by"))
    for event in raw_bundle.get("timeline", ()):
        if isinstance(event, dict) and event.get("literal") in MEMBER_ACT_LITERALS:
            _maybe_add(event.get("actor_ref"))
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
        is_phone: bool = False,
    ) -> str:
        scan_src = _fold_unicode_digits(src) if is_phone else src
        spans: list[tuple[int, int]] = []
        for m in pattern.finditer(scan_src):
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
            if requester.matches(raw_token, kind=match_kind):
                chunks.append(placeholder)
            else:
                chunks.append(raw_token)
            cursor = e
        chunks.append(src[cursor:])
        return "".join(chunks)

    out = _mask_pattern(out, _DIALLING_URI_RE, match_kind=None, placeholder=" OWN_URI ")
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
        for ref in known_refs:
            if ref.casefold() == cleaned.casefold():
                return ["known_third_party_ref"]
        return []
    residual = _mask_requester_own_spans(cleaned, requester)
    folded_residual = _fold_unicode_digits(residual)

    # 1. Core shared person-addressing detector (`packages.spine.pii.addresses_a_person`)
    if pii.addresses_a_person(residual) or pii.addresses_a_person(folded_residual):
        kinds.add("person_addressing_pii")

    # 2. Extended obfuscated/international/Unicode-digit detectors
    if _OBFUSCATED_EMAIL_RE.search(residual):
        for m in _OBFUSCATED_EMAIL_RE.finditer(residual):
            c = _canonicalize_obfuscated_email(m.group(0))
            if c is None or c not in requester.canonical_refs:
                kinds.add("obfuscated_email")
                break
    for pat in _PHONE_PATTERNS:
        for m in pat.finditer(folded_residual):
            s, e = _whole_phone_span(folded_residual, m.start(), m.end())
            raw_span = residual[s:e]
            if not requester.matches(raw_span, kind="phone"):
                kinds.add("phone")
                break
    if _HANDLE_RE.search(residual):
        kinds.add("handle")

    # 3. Known third-party refs (outside REDACTION_MARKER spans)
    stripped_markers = cleaned.replace(REDACTION_MARKER, " ")
    for ref in known_refs:
        if ref.isalnum() or all(c.isalnum() or c in "_-" for c in ref):
            pat = re.compile(
                rf"(?<![A-Za-z0-9_-]){re.escape(ref)}(?![A-Za-z0-9_-])",
                re.IGNORECASE,
            )
            if pat.search(stripped_markers):
                kinds.add("known_third_party_ref")
                break
        elif ref.casefold() in stripped_markers.casefold():
            kinds.add("known_third_party_ref")
            break

    return sorted(kinds)


def _is_third_party_timeline_event(event: dict, requester: RequesterIdentity) -> bool:
    """True if a shared-card timeline event belongs to a third party (member act
    or per-recipient delivery event) and must have its payload/metadata stripped."""
    literal = event.get("literal")
    actor_ref = event.get("actor_ref")
    if literal in MEMBER_ACT_LITERALS and not requester.matches(actor_ref):
        return True
    if isinstance(literal, str) and literal.startswith("delivery."):
        payload = event.get("payload")
        if not isinstance(payload, dict):
            return True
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
    ANY third-party identifier, non-JSON container, or excessive nesting survives.
    """
    if not isinstance(bundle, dict):
        raise RedactionVerificationError(kinds=("invalid_bundle_type",), path="$")

    known_refs = _extract_known_ref_patterns(known_third_party_refs, requester)

    # Structural ownership checks
    for idx, report in enumerate(bundle.get("reports", ())):
        if not isinstance(report, dict) or not requester.matches(report.get("reporter_ref")):
            raise RedactionVerificationError(
                kinds=("third_party_report",), path=f"$.reports[{idx}]"
            )
    for section in ("notices", "deliveries"):
        for idx, item in enumerate(bundle.get(section, ())):
            if not isinstance(item, dict) or not requester.matches(item.get("recipient_ref")):
                raise RedactionVerificationError(
                    kinds=("third_party_recipient",), path=f"$.{section}[{idx}]"
                )
    for idx, appeal_row in enumerate(bundle.get("appeals", ())):
        if not isinstance(appeal_row, dict) or not requester.matches(appeal_row.get("opened_by")):
            raise RedactionVerificationError(
                kinds=("third_party_appeal",), path=f"$.appeals[{idx}]"
            )
    for idx, event in enumerate(bundle.get("timeline", ())):
        if not isinstance(event, dict):
            raise RedactionVerificationError(
                kinds=("invalid_timeline_entry",), path=f"$.timeline[{idx}]"
            )
        literal = event.get("literal")
        actor_ref = event.get("actor_ref")
        is_redacted_tp = event.get("third_party_event_redacted") is True
        if literal in MEMBER_ACT_LITERALS:
            if actor_ref != REDACTION_MARKER and not requester.matches(actor_ref):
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
        if is_redacted_tp:
            if event.get("payload") != {} or "recorded_at" in event:
                raise RedactionVerificationError(
                    kinds=("third_party_timeline_payload",),
                    path=f"$.timeline[{idx}].payload",
                )
        elif isinstance(literal, str) and literal.startswith("delivery."):
            if _is_third_party_timeline_event(event, requester):
                raise RedactionVerificationError(
                    kinds=("third_party_delivery_event",),
                    path=f"$.timeline[{idx}].payload",
                )

    # Redaction summary must carry integer counts only (never leaked values)
    summary = bundle.get("redaction_summary")
    if summary is not None:
        if not isinstance(summary, dict) or any(
            not isinstance(k, str) or type(v) is not int or v < 0
            for k, v in summary.items()
        ):
            raise RedactionVerificationError(
                kinds=("invalid_redaction_summary",), path="$.redaction_summary"
            )

    # Recursive walk with bounded depth & strict JSON-primitive enforcement
    def _walk(node: Any, path: str, depth: int) -> None:
        if depth > MAX_NESTING_DEPTH:
            raise RedactionVerificationError(kinds=("nesting_depth_exceeded",), path=path)
        if node is None or isinstance(node, (bool, int, float)):
            return
        if isinstance(node, str):
            found = _detect_surviving_third_party_kinds(
                node, requester=requester, known_refs=known_refs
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
                key_hits = _detect_surviving_third_party_kinds(
                    k, requester=requester, known_refs=known_refs
                )
                if key_hits:
                    raise RedactionVerificationError(
                        kinds=key_hits, path=f"{path}.<key[{idx}]>"
                    )
                seg = _safe_error_segment(k, idx)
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

    Preserves the requester's own reports, receipts, card statuses, appeals,
    and proof chain references; strips all third-party reports/recipients/
    appeals and third-party shared-card timeline payloads; redacts embedded
    third-party PII; runs `verify_bundle_clean` fail-closed before returning.
    """
    if not isinstance(raw_bundle, dict):
        raise ValueError("raw_bundle must be a dict")
    tenant_id = canonical_tenant_id(raw_bundle["tenant_id"])

    discovered = _harvest_third_party_refs(raw_bundle, requester)
    all_third_party = set(discovered)
    for ref in known_third_party_refs:
        if isinstance(ref, str) and has_visible_character(ref):
            all_third_party.add(ref.strip())
    known_refs = _extract_known_ref_patterns(all_third_party, requester)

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

    # 1. Reports: preserve ONLY requester's own reports; strip third-party/anonymous
    own_reports: list[dict] = []
    for idx, report in enumerate(raw_bundle.get("reports", ())):
        if not isinstance(report, dict) or not requester.matches(report.get("reporter_ref")):
            counts["third_party_reports_stripped"] += 1
            continue
        own_reports.append(
            _redact_value(
                report,
                requester=requester,
                known_refs=known_refs,
                counts=counts,
                depth=1,
                path=f"$.reports[{idx}]",
            )
        )

    # 2. Notices / deliveries: preserve ONLY those directed to requester
    own_notices: list[dict] = []
    for idx, notice in enumerate(raw_bundle.get("notices", ())):
        if not isinstance(notice, dict) or not requester.matches(notice.get("recipient_ref")):
            counts["third_party_recipients_stripped"] += 1
            continue
        own_notices.append(
            _redact_value(
                notice,
                requester=requester,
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
            if not isinstance(delivery, dict) or not requester.matches(delivery.get("recipient_ref")):
                counts["third_party_recipients_stripped"] += 1
                continue
            own_deliveries.append(
                _redact_value(
                    delivery,
                    requester=requester,
                    known_refs=known_refs,
                    counts=counts,
                    depth=1,
                    path=f"$.deliveries[{idx}]",
                )
            )

    # 3. Appeals: preserve ONLY requester's own appeals
    own_appeals: list[dict] = []
    for idx, appeal_row in enumerate(raw_bundle.get("appeals", ())):
        if not isinstance(appeal_row, dict) or not requester.matches(appeal_row.get("opened_by")):
            counts["third_party_appeals_stripped"] += 1
            continue
        own_appeals.append(
            _redact_value(
                appeal_row,
                requester=requester,
                known_refs=known_refs,
                counts=counts,
                depth=1,
                path=f"$.appeals[{idx}]",
            )
        )

    # 4. Timeline: isolate third-party member & delivery events to proof-chain metadata ONLY
    safe_timeline: list[dict] = []
    for idx, event in enumerate(raw_bundle.get("timeline", ())):
        if not isinstance(event, dict):
            continue
        if _is_third_party_timeline_event(event, requester):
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
        if isinstance(actor_ref, str) and not requester.matches(actor_ref):
            ev_copy["actor_ref"] = _redact_text(
                actor_ref, requester=requester, known_refs=known_refs, counts=counts
            )
        redacted_ev: dict[str, Any] = {}
        for k_idx, (k, v) in enumerate(ev_copy.items()):
            if k == "actor_ref":
                redacted_ev[k] = v
            else:
                seg = _safe_error_segment(k, k_idx)
                redacted_ev[k] = _redact_value(
                    v,
                    requester=requester,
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
    verify_bundle_clean(out, requester=requester, known_third_party_refs=all_third_party)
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
def verify_member_session_ownership(
    conn,
    *,
    tenant_id: str,
    session_token: str,
    now: datetime,
) -> RequesterIdentity:
    """Verify an active, unended, unexpired member session at explicit clock `now`.

    Returns the authenticated `RequesterIdentity` bound strictly to that single
    member's `member_ref` and live `member_contacts` endpoints on `tenant_id`.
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

        cur.execute(
            "SELECT channel, endpoint FROM spine.member_contacts "
            "WHERE tenant_id = %s AND member_ref = %s AND superseded_at IS NULL "
            "ORDER BY contact_id",
            (tenant_id, member_ref),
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

    When `as_of` is provided, filters reports (`received_at <= as_of`),
    deliveries (`updated_at <= as_of`), appeals (`created_at <= as_of`), and
    timeline events (`recorded_at <= as_of`) so replays reproduce the exact
    historical bundle bound by `bundle_sha256`.
    """
    tenant_id = canonical_tenant_id(tenant_id)
    as_of_at = _require_aware_datetime(as_of, label="as_of") if as_of is not None else None
    third_party_refs: set[str] = set()

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)

        if as_of_at is not None:
            cur.execute(
                "SELECT report_id, card_id, reporter_ref, source_channel, "
                "verification_tier, content_text, occurred_at, received_at, provenance "
                "FROM spine.reports WHERE tenant_id = %s AND received_at <= %s "
                "ORDER BY received_at, report_id",
                (tenant_id, as_of_at),
            )
            all_reports = cur.fetchall()

            cur.execute(
                "SELECT d.delivery_id, d.notice_id, n.card_id, d.recipient_ref, "
                "d.channel, d.state, d.receipt_ref, d.endpoint, d.updated_at "
                "FROM spine.delivery_projections d "
                "JOIN spine.notices n ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
                "WHERE d.tenant_id = %s AND d.updated_at <= %s "
                "ORDER BY d.updated_at, d.delivery_id",
                (tenant_id, as_of_at),
            )
            all_deliveries = cur.fetchall()

            cur.execute(
                "SELECT appeal_id, card_id, opened_by, concerns, state, answer_class, created_at "
                "FROM spine.appeals WHERE tenant_id = %s AND created_at <= %s "
                "ORDER BY created_at, appeal_id",
                (tenant_id, as_of_at),
            )
            all_appeals = cur.fetchall()
        else:
            cur.execute(
                "SELECT report_id, card_id, reporter_ref, source_channel, "
                "verification_tier, content_text, occurred_at, received_at, provenance "
                "FROM spine.reports WHERE tenant_id = %s "
                "ORDER BY received_at, report_id",
                (tenant_id,),
            )
            all_reports = cur.fetchall()

            cur.execute(
                "SELECT d.delivery_id, d.notice_id, n.card_id, d.recipient_ref, "
                "d.channel, d.state, d.receipt_ref, d.endpoint, d.updated_at "
                "FROM spine.delivery_projections d "
                "JOIN spine.notices n ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
                "WHERE d.tenant_id = %s "
                "ORDER BY d.updated_at, d.delivery_id",
                (tenant_id,),
            )
            all_deliveries = cur.fetchall()

            cur.execute(
                "SELECT appeal_id, card_id, opened_by, concerns, state, answer_class, created_at "
                "FROM spine.appeals WHERE tenant_id = %s "
                "ORDER BY created_at, appeal_id",
                (tenant_id,),
            )
            all_appeals = cur.fetchall()

        own_card_ids: set[str] = set()
        for row in all_reports:
            if requester.matches(row[2]):
                own_card_ids.add(str(row[1]))
        for row in all_deliveries:
            if requester.matches(row[3]):
                own_card_ids.add(str(row[2]))
        for row in all_appeals:
            if requester.matches(row[2]) and row[1] is not None:
                own_card_ids.add(str(row[1]))

        card_list = sorted(own_card_ids)
        card_statuses: dict[str, dict[str, str]] = {}
        timeline_rows = []
        if card_list:
            cur.execute(
                "SELECT card_id, base, resolve, protect, overlay "
                "FROM spine.cards WHERE tenant_id = %s AND card_id = ANY(%s::uuid[])",
                (tenant_id, card_list),
            )
            for cid, base, resolve, protect, overlay in cur.fetchall():
                card_statuses[str(cid)] = {
                    "base": base,
                    "resolve": resolve,
                    "protect": protect,
                    "overlay": overlay,
                }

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

        # Also collect other members' contacts on this tenant as known third-party refs
        if as_of_at is not None:
            cur.execute(
                "SELECT member_ref, endpoint FROM spine.member_contacts "
                "WHERE tenant_id = %s AND mirrored_at <= %s "
                "AND (superseded_at IS NULL OR superseded_at > %s)",
                (tenant_id, as_of_at, as_of_at),
            )
        else:
            cur.execute(
                "SELECT member_ref, endpoint FROM spine.member_contacts "
                "WHERE tenant_id = %s AND superseded_at IS NULL",
                (tenant_id,),
            )
        for m_ref, ep in cur.fetchall():
            if isinstance(m_ref, str) and not requester.matches(m_ref):
                third_party_refs.add(m_ref)
            if isinstance(ep, str) and not requester.matches(ep):
                third_party_refs.add(ep)

    reports_out = []
    for rep_id, cid, rep_ref, ch, tier, text, occ_at, rec_at, prov in all_reports:
        cid_s = str(cid)
        if cid_s in own_card_ids or requester.matches(rep_ref):
            if not requester.matches(rep_ref):
                if isinstance(rep_ref, str):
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
                "card_status": card_statuses.get(cid_s),
                "provenance": prov,
            })

    notices_out = []
    for del_id, nid, cid, rec_ref, ch, state, rcpt_ref, endpoint, upd_at in all_deliveries:
        cid_s = str(cid)
        if cid_s in own_card_ids or requester.matches(rec_ref):
            if isinstance(rec_ref, str) and not requester.matches(rec_ref):
                third_party_refs.add(rec_ref)
            if isinstance(endpoint, str) and not requester.matches(endpoint):
                third_party_refs.add(endpoint)
            notices_out.append({
                "delivery_id": str(del_id),
                "notice_id": str(nid),
                "card_id": cid_s,
                "recipient_ref": rec_ref,
                "channel": ch,
                "state": state,
                "receipt_ref": rcpt_ref,
                "endpoint": endpoint,
                "updated_at": upd_at.isoformat(),
            })

    appeals_out = []
    for app_id, cid, opened_by, concerns, state, ans_cls, cr_at in all_appeals:
        cid_s = str(cid) if cid is not None else None
        if (cid_s is not None and cid_s in own_card_ids) or requester.matches(opened_by):
            if isinstance(opened_by, str) and not requester.matches(opened_by):
                third_party_refs.add(opened_by)
            appeals_out.append({
                "appeal_id": str(app_id),
                "card_id": cid_s,
                "opened_by": opened_by,
                "concerns": concerns,
                "state": state,
                "answer_class": ans_cls,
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
) -> DirectFulfillmentResult:
    """Verify requester ownership and `as_of=record.fulfilled_at` digest parity."""
    if not hmac.compare_digest(record.requester_commitment, commit):
        raise OwnershipVerificationError(
            "direct fulfillment already belongs to a different requester"
        )
    # Reconstruct requester's contacts as of `record.fulfilled_at` so a later
    # contact update in `spine.member_contacts` never breaks replay parity.
    replay_requester = verified_requester
    if verified_requester.stable_member_ref is not None and verified_requester.stable_member_ref.startswith("handle:"):
        member_handle = verified_requester.stable_member_ref[len("handle:"):]
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT channel, endpoint FROM spine.member_contacts "
                "WHERE tenant_id = %s AND lower(member_ref) = %s "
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
    institution_refused: bool = False,
    institution_suspended_or_refused: bool = False,
    deadline_minutes: int = DEFAULT_STATUTORY_DEADLINE_MINUTES,
) -> DirectFulfillmentResult:
    """Execute the Libration-direct subject-access road end-to-end against PostgreSQL.

    1. Requires BOTH an active authenticated `session_token` (bound to a single
       `member_ref` in `spine.member_sign_ins`) AND the matching `request_token`
       capability for `(tenant_id, request_id)` — never accepting unauthenticated
       caller-supplied requester identities.
    2. Serializes inside a single transaction by locking the parent
       `spine.record_requests` row `FOR UPDATE`, verifying `token_hash` and
       re-checking `final_class` under the lock.
    3. If a durable fulfillment already exists for `(tenant_id, request_id)`,
       verifies requester commitment ownership and replays with
       `as_of = existing.fulfilled_at` and strict `bundle_sha256` digest parity.
    4. Otherwise evaluates direct-road eligibility at explicit clock `now`,
       assembles with `as_of = now`, runs Part A's fail-closed third-party
       redactor & verifier, and inserts with `ON CONFLICT DO NOTHING`
       (handling any concurrent race cleanly).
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

    # 2. Authenticate single member_ref from active session & serialize under row lock
    with conn.transaction():
        verified_requester = verify_member_session_ownership(
            conn, tenant_id=tenant_id, session_token=session_token, now=now_at
        )
        commit = requester_commitment(commitment_key, tenant_id, verified_requester)

        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT created_at, final_class, token_hash "
                "FROM spine.record_requests "
                "WHERE tenant_id = %s AND request_id = %s FOR UPDATE",
                (tenant_id, canon_req),
            )
            req_row = cur.fetchone()
            if req_row is None or not hmac.compare_digest(bytes(req_row[2]), token_digest):
                raise OwnershipVerificationError(
                    "record request token does not match request on this campus"
                )
            requested_at, institutional_final_class, _tok_hash = req_row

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
            )

        officers = roles.holders(conn, tenant_id=tenant_id, role="shield_officer")
        backups = roles.holders(conn, tenant_id=tenant_id, role="shield_backup")
        active_shield_seat_count = len(set(officers) | set(backups))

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
            institution_refused=institution_refused,
            active_shield_seat_count=active_shield_seat_count,
            institution_suspended_or_refused=institution_suspended_or_refused,
            deadline_minutes=deadline_minutes,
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
            if inserted_row is None:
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
            else:
                raced = None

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
            )

        return DirectFulfillmentResult(
            record=_row_to_record(inserted_row),
            bundle=prepared.bundle,
            idempotent_replay=False,
        )
