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
    Braille Pattern Blank (`U+2800`), Hangul filler, and `"anonymous"` spoofing.
  * Deterministic stripping of third-party reports, third-party notice
    recipients/audiences, and third-party appeals on shared/merged/linked cards,
    while preserving the requester's OWN reports, receipts, card statuses,
    redacted-safe timeline, and proof chain references.
  * Exhaustive redaction of third-party PII embedded inside free text, JSON
    payloads, and operator notes (emails, obfuscated emails, E.164/NANP/
    international/percent-encoded/spaced phones, dialling URIs, `@handles`,
    known third-party `person_ref`s) with `[REDACTED_THIRD_PARTY]` and a
    counts-only `redaction_summary` carrying ZERO redacted values.
  * Fail-closed post-redaction verifier (`verify_bundle_clean`) combining
    `packages.spine.pii.addresses_a_person`, extended obfuscated-PII detectors,
    known third-party ref scans, and structural ownership checks: if ANY
    third-party identifier survives, handover is REFUSED
    (`RedactionVerificationError`) with zero PII echoed in the error.

Part B — Libration-Direct Fulfillment Road When an Institution Refuses or Stalls:
  * Bounded, audited trigger conditions (`DIRECT_TRIGGER_KINDS`):
      - `institutional_refusal` (explicit refusal or unfulfilled closure),
      - `institutional_deadline_elapsed` (explicit timezone-aware `now` clock,
        zero wall-clock calls),
      - `institution_unavailable` (zero active shield seats or Gate-7 refusal /
        suspension).
  * Gate-2 restraint: refuses direct bypass while an active institution is
    within its statutory/policy response window or has already fulfilled.
  * Authenticated requester ownership verification + tenant isolation
    (`canonical_tenant_id`, `assert_session_tenant(cur, tenant_id)` on every
    cursor, `FORCE RLS`).
  * Institutional refusal NEVER bypasses Part A's fail-closed redaction.
  * Durable append-only audit trail (`spine.subject_access_direct_fulfillments`,
    migration 0153) recording commitments, `bundle_sha256`, `trigger_kind`,
    Libration-direct actor, causal timestamps, and counts-only
    `redaction_summary` — zero PII at rest, idempotent single-record per
    `(tenant_id, request_id)`, un-editable and un-deletable by the institution.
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
from packages.spine.tenancy import assert_session_tenant

#: Explicit machine-readable replacement marker for redacted third-party spans.
REDACTION_MARKER = "[REDACTED_THIRD_PARTY]"
#: Schema version stamped onto every subject-access bundle.
BUNDLE_VERSION = "subject-access-v1"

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

#: Explicit forbidden invisible/spoofing codepoints outside Cc/Cf/Cs/Co/Cn categories.
_FORBIDDEN_EXTRA_CODEPOINTS = frozenset({
    0x00AD,  # Soft hyphen
    0x115F,  # Hangul Choseong Filler
    0x1160,  # Hangul Jungseong Filler
    0x180B,  # Mongolian Free Variation Selector One (Mn)
    0x180C,  # Mongolian Free Variation Selector Two (Mn)
    0x180D,  # Mongolian Free Variation Selector Three (Mn)
    0x180E,  # Mongolian Vowel Separator
    0x180F,  # Mongolian Free Variation Selector Four (Mn)
    0x2800,  # Braille Pattern Blank (So)
    0x3164,  # Hangul Filler (Lo)
    0xFFA0,  # Halfwidth Hangul Filler (Lo)
})

#: Maximum length of a canonical identity string.
_MAX_IDENTITY_LENGTH = 254

# ── Compiled PII detection patterns (str-based, applied after NFKC) ──────────
_DIALLING_URI_RE = re.compile(
    r"\b(?:mailto|tel|sms|callto):[^\s,;\"'<>()\[\]{}]+",
    re.IGNORECASE,
)
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_OBFUSCATED_EMAIL_RE = re.compile(
    r"\b[A-Za-z0-9._%+-]+\s*(?:\[\s*at\s*\]|\(\s*at\s*\)|\s+at\s+)\s*"
    r"[A-Za-z0-9-]+(?:\s*(?:\[\s*dot\s*\]|\(\s*dot\s*\)|\s+dot\s+|\.)\s*[A-Za-z0-9-]+)*"
    r"\s*(?:\[\s*dot\s*\]|\(\s*dot\s*\)|\s+dot\s+|\.)\s*[A-Za-z]{2,}\b",
    re.IGNORECASE,
)
_PCT_E164_RE = re.compile(r"%2[Bb]\d{7,15}(?!\d)")
_INTL_TRUNK_OR_GROUPED_RE = re.compile(
    r"\+\s*\d{1,3}(?:[ .-]*\(0\))?(?:[ .-]+\d{1,5}){2,5}(?!\d)"
)
_INTL_00_RE = re.compile(
    r"(?<![0-9A-Fa-f])00[ .-]\d{1,3}(?:[ .-]\d{2,5}){2,4}(?![0-9A-Fa-f])"
)
_SLASH_PHONE_RE = re.compile(
    r"(?<![0-9A-Fa-f])(?:\+?1[ /.-]?)?\d{3}/\d{3}/\d{4}(?![0-9A-Fa-f])"
)
_NANP_ELEVEN_RE = re.compile(r"(?<![0-9A-Fa-f])1[2-9]\d{9}(?![0-9A-Fa-f])")
_SPACED_PHONE_RE = re.compile(
    r"(?<![0-9A-Fa-f])(?:\d\s+){2}\d\s*[-.\u00b7/]\s*(?:\d\s+){3}\d(?![0-9A-Fa-f])"
)
_CORE_PHONE_RE = re.compile(pii.PHONE.pattern.decode("ascii"))
_LOCAL_FICTIONAL_PHONE_RE = re.compile(pii.FICTIONAL_LOCAL_PHONE.pattern.decode("ascii"))
_HANDLE_RE = re.compile(r"(?<![A-Za-z0-9._%+-])@[A-Za-z0-9_][A-Za-z0-9._-]{1,63}")
_STRAY_AT_TOKEN_RE = re.compile(r"[^\s,;\"'<>()\[\]{}]*@[^\s,;\"'<>()\[\]{}]*")

_PHONE_PATTERNS = (
    _PCT_E164_RE,
    _INTL_TRUNK_OR_GROUPED_RE,
    _INTL_00_RE,
    _SLASH_PHONE_RE,
    _CORE_PHONE_RE,
    _NANP_ELEVEN_RE,
    _LOCAL_FICTIONAL_PHONE_RE,
    _SPACED_PHONE_RE,
)


# ── Exceptions (always value-free: NEVER echo PII) ───────────────────────────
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


class CausalTimestampError(SubjectAccessError, ValueError):
    """Fulfillment timestamp violates causal ordering against request creation."""


# ── Helpers: tenant, clocks, canonical identity ──────────────────────────────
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


def _has_forbidden_identity_char(text: str) -> bool:
    for ch in text:
        cp = ord(ch)
        if cp in _FORBIDDEN_EXTRA_CODEPOINTS:
            return True
        if 0xFE00 <= cp <= 0xFE0F or 0xE0100 <= cp <= 0xE01EF:
            return True
        if 0x2060 <= cp <= 0x206F or 0xE0000 <= cp <= 0xE007F:
            return True
        cat = unicodedata.category(ch)
        if cat in ("Cc", "Cf", "Cs", "Co", "Cn"):
            return True
        if ch.isspace() and ch != " ":
            return True
    return False


def _canonicalize_phone_digits(raw_phone: str) -> str | None:
    """Normalize a phone string (after scheme stripping) to canonical form, or None."""
    text = raw_phone.strip()
    if text.lower().startswith("%2b"):
        text = "+" + text[3:]
    has_plus = text.startswith("+")
    if has_plus:
        body = text[1:]
    else:
        body = text
    # Only ASCII digits and standard phone punctuation allowed in phone canonicalization
    if any(not (c.isascii() and (c.isdigit() or c in " -().·/")) for c in body):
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
    filler, and non-ASCII whitespace characters both before and after NFKC.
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

    def __post_init__(self) -> None:
        if not self.canonical_refs:
            raise InvalidIdentityError("requester identity must contain at least one identifier")
        for ref in self.canonical_refs:
            if ref == "handle:anonymous":
                raise InvalidIdentityError("anonymous is not a valid requester identity")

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
        for h in handles:
            c = canonical_identity(h, kind="handle")
            if c == "handle:anonymous":
                raise InvalidIdentityError("anonymous is not a valid requester identity")
            canon.add(c)
        for e in emails:
            canon.add(canonical_identity(e, kind="email"))
        for p in phones:
            canon.add(canonical_identity(p, kind="phone"))
        for r in refs:
            c = canonical_identity(r)
            if c == "handle:anonymous":
                raise InvalidIdentityError("anonymous is not a valid requester identity")
            canon.add(c)
        return cls(canonical_refs=frozenset(canon))

    def matches(self, candidate: Any, *, kind: str | None = None) -> bool:
        """True iff `candidate` canonically matches one of the requester's own identities."""
        c = _try_canonical_identity(candidate, kind=kind)
        return c is not None and c in self.canonical_refs

    def primary_ref(self) -> str:
        """Deterministic primary canonical reference for commitments."""
        return sorted(self.canonical_refs)[0]

    def with_additional(self, *, emails: Iterable[str] = (), phones: Iterable[str] = ()) -> "RequesterIdentity":
        extra = set(self.canonical_refs)
        for e in emails:
            c = _try_canonical_identity(e, kind="email")
            if c is not None:
                extra.add(c)
        for p in phones:
            c = _try_canonical_identity(p, kind="phone")
            if c is not None:
                extra.add(c)
        return RequesterIdentity(canonical_refs=frozenset(extra))


# ── Part A: Deterministic Third-Party Redaction & Fail-Closed Verifier ───────
def _canonicalize_obfuscated_email(span: str) -> str | None:
    text = re.sub(r"\s*(?:\[\s*at\s*\]|\(\s*at\s*\)|\s+at\s+)\s*", "@", span, flags=re.IGNORECASE)
    text = re.sub(r"\s*(?:\[\s*dot\s*\]|\(\s*dot\s*\)|\s+dot\s+)\s*", ".", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*\.\s*", ".", text)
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
        cleaned = unicodedata.normalize("NFKC", raw).strip()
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
    # Work on NFKC-normalized text so fullwidth/compatibility obfuscations are caught.
    out = unicodedata.normalize("NFKC", text)

    # 1. Dialling URIs (mailto:, tel:, sms:, callto:), preserving trailing sentence punctuation
    def _sub_uri(m: re.Match[str]) -> str:
        raw_span = m.group(0)
        core = raw_span.rstrip(".,;:!?")
        tail = raw_span[len(core):]
        if requester.matches(core):
            return raw_span
        counts["dialling_uris_redacted"] += 1
        return REDACTION_MARKER + tail

    out = _sub_preserving_marker(out, _DIALLING_URI_RE, _sub_uri)

    # 2. Standard emails
    def _sub_email(m: re.Match[str]) -> str:
        span = m.group(0)
        if requester.matches(span, kind="email"):
            return span
        counts["emails_redacted"] += 1
        return REDACTION_MARKER

    out = _sub_preserving_marker(out, _EMAIL_RE, _sub_email)

    # 3. Obfuscated emails (`bob [at] example [dot] edu`, etc.)
    def _sub_obf_email(m: re.Match[str]) -> str:
        span = m.group(0)
        canon = _canonicalize_obfuscated_email(span)
        if canon is not None and canon in requester.canonical_refs:
            return span
        counts["emails_redacted"] += 1
        return REDACTION_MARKER

    out = _sub_preserving_marker(out, _OBFUSCATED_EMAIL_RE, _sub_obf_email)

    # 4. Phone numbers (E.164, NANP, international, percent-encoded, local, spaced)
    def _sub_phone(m: re.Match[str]) -> str:
        span = m.group(0)
        if requester.matches(span, kind="phone"):
            return span
        counts["phones_redacted"] += 1
        return REDACTION_MARKER

    for pat in _PHONE_PATTERNS:
        out = _sub_preserving_marker(out, pat, _sub_phone)

    # 5. @handles (not part of an already-preserved requester email)
    def _sub_handle(m: re.Match[str]) -> str:
        span = m.group(0)
        if requester.matches(span, kind="handle"):
            return span
        counts["handles_redacted"] += 1
        return REDACTION_MARKER

    out = _sub_preserving_marker(out, _HANDLE_RE, _sub_handle)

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

    # 7. Any stray '@' token that is NOT the requester's own email/handle
    def _sub_stray_at(m: re.Match[str]) -> str:
        token = m.group(0)
        cleaned = token.rstrip(".,;:!?")
        tail = token[len(cleaned):]
        if requester.matches(cleaned):
            return token
        counts["stray_at_redacted"] += 1
        return REDACTION_MARKER + tail

    out = _sub_preserving_marker(out, _STRAY_AT_TOKEN_RE, _sub_stray_at)
    return out


def _redact_value(
    value: Any,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
    counts: dict[str, int],
    key_name: str | None = None,
) -> Any:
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
    if isinstance(value, list):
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
            _redact_value(item, requester=requester, known_refs=known_refs, counts=counts)
            for item in value
        ]
    if isinstance(value, dict):
        out_dict: dict[str, Any] = {}
        for k, v in value.items():
            if k in _STRIP_LIST_KEYS:
                if isinstance(v, list):
                    counts["third_party_recipients_stripped"] += sum(
                        1 for item in v if not requester.matches(item)
                    )
                else:
                    counts["third_party_fields_redacted"] += 1
                continue
            safe_k = (
                _redact_text(k, requester=requester, known_refs=known_refs, counts=counts)
                if isinstance(k, str)
                else k
            )
            out_dict[safe_k] = _redact_value(
                v,
                requester=requester,
                known_refs=known_refs,
                counts=counts,
                key_name=k if isinstance(k, str) else None,
            )
        return out_dict
    return copy.deepcopy(value)


def _harvest_third_party_refs(raw_bundle: dict, requester: RequesterIdentity) -> set[str]:
    """Collect third-party identifiers present in the raw bundle before filtering."""
    discovered: set[str] = set()

    def _maybe_add(val: Any) -> None:
        if isinstance(val, str) and val.strip() and not requester.matches(val):
            if val.strip().casefold() != "anonymous":
                discovered.add(val.strip())

    for report in raw_bundle.get("reports", ()):
        if isinstance(report, dict):
            _maybe_add(report.get("reporter_ref"))
    for notice in raw_bundle.get("notices", ()):
        if isinstance(notice, dict):
            _maybe_add(notice.get("recipient_ref"))
            for key in _STRIP_LIST_KEYS:
                items = notice.get(key)
                if isinstance(items, list):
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
    """Replace ONLY exact canonical occurrences of the requester's own identities
    with a neutral token so post-redaction checks can run fail-closed on the residual.
    """
    out = unicodedata.normalize("NFKC", text)

    def _mask_if_own_uri(m: re.Match[str]) -> str:
        raw_span = m.group(0)
        core = raw_span.rstrip(".,;:!?")
        tail = raw_span[len(core):]
        return (" OWN_URI " + tail) if requester.matches(core) else raw_span

    def _mask_if_own_email(m: re.Match[str]) -> str:
        return " OWN_EMAIL " if requester.matches(m.group(0), kind="email") else m.group(0)

    def _mask_if_own_phone(m: re.Match[str]) -> str:
        return " OWN_PHONE " if requester.matches(m.group(0), kind="phone") else m.group(0)

    def _mask_if_own_handle(m: re.Match[str]) -> str:
        return " OWN_HANDLE " if requester.matches(m.group(0), kind="handle") else m.group(0)

    out = _DIALLING_URI_RE.sub(_mask_if_own_uri, out)
    out = _EMAIL_RE.sub(_mask_if_own_email, out)
    for pat in _PHONE_PATTERNS:
        out = pat.sub(_mask_if_own_phone, out)
    out = _HANDLE_RE.sub(_mask_if_own_handle, out)
    return out


def _detect_surviving_third_party_kinds(
    text: str,
    *,
    requester: RequesterIdentity,
    known_refs: tuple[str, ...],
) -> list[str]:
    """Return sorted value-free class names of any third-party PII surviving in `text`."""
    kinds: set[str] = set()
    normalized = unicodedata.normalize("NFKC", text)
    residual = _mask_requester_own_spans(normalized, requester)

    # 1. Core shared person-addressing detector (`packages.spine.pii.addresses_a_person`)
    if pii.addresses_a_person(residual):
        kinds.add("person_addressing_pii")

    # 2. Extended obfuscated/international/Unicode-digit detectors
    if _OBFUSCATED_EMAIL_RE.search(residual):
        for m in _OBFUSCATED_EMAIL_RE.finditer(residual):
            c = _canonicalize_obfuscated_email(m.group(0))
            if c is None or c not in requester.canonical_refs:
                kinds.add("obfuscated_email")
                break
    for pat in _PHONE_PATTERNS:
        for m in pat.finditer(residual):
            if not requester.matches(m.group(0), kind="phone"):
                kinds.add("phone")
                break
    if _HANDLE_RE.search(residual):
        kinds.add("handle")

    # 3. Known third-party refs (outside REDACTION_MARKER spans)
    stripped_markers = normalized.replace(REDACTION_MARKER, " ")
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


def verify_bundle_clean(
    bundle: dict,
    *,
    requester: RequesterIdentity,
    known_third_party_refs: Iterable[str] = (),
) -> None:
    """Fail-closed post-redaction verifier over the entire handover bundle.

    Raises `RedactionVerificationError` (with value-free kind labels & path) if
    ANY third-party identifier survives anywhere in keys, values, or structural
    ownership fields.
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
        if isinstance(event, dict) and event.get("literal") in MEMBER_ACT_LITERALS:
            actor_ref = event.get("actor_ref")
            if actor_ref != REDACTION_MARKER and not requester.matches(actor_ref):
                raise RedactionVerificationError(
                    kinds=("third_party_timeline_actor",),
                    path=f"$.timeline[{idx}].actor_ref",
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

    # Recursive walk across every key and string value
    def _walk(node: Any, path: str) -> None:
        if isinstance(node, str):
            found = _detect_surviving_third_party_kinds(
                node, requester=requester, known_refs=known_refs
            )
            if found:
                raise RedactionVerificationError(kinds=found, path=path)
        elif isinstance(node, list):
            for idx, item in enumerate(node):
                _walk(item, f"{path}[{idx}]")
        elif isinstance(node, dict):
            for k, v in node.items():
                if isinstance(k, str):
                    key_hits = _detect_surviving_third_party_kinds(
                        k, requester=requester, known_refs=known_refs
                    )
                    if key_hits:
                        raise RedactionVerificationError(
                            kinds=key_hits, path=f"{path}.<key>"
                        )
                _walk(v, f"{path}.{k}")

    _walk(bundle, "$")


def redact_subject_access_bundle(
    raw_bundle: dict,
    *,
    requester: RequesterIdentity,
    known_third_party_refs: Iterable[str] = (),
) -> dict:
    """Assemble a deterministically third-party-redacted handover bundle.

    Preserves the requester's own reports, receipts, card statuses, appeals,
    and proof chain references; strips all third-party reports/recipients/
    appeals and redacts embedded third-party PII; runs `verify_bundle_clean`
    fail-closed before returning.
    """
    if not isinstance(raw_bundle, dict):
        raise ValueError("raw_bundle must be a dict")
    tenant_id = canonical_tenant_id(raw_bundle["tenant_id"])

    discovered = _harvest_third_party_refs(raw_bundle, requester)
    all_third_party = set(discovered)
    for ref in known_third_party_refs:
        if isinstance(ref, str) and ref.strip():
            all_third_party.add(ref.strip())
    known_refs = _extract_known_ref_patterns(all_third_party, requester)

    counts: dict[str, int] = {
        "third_party_reports_stripped": 0,
        "third_party_recipients_stripped": 0,
        "third_party_appeals_stripped": 0,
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
    for report in raw_bundle.get("reports", ()):
        if not isinstance(report, dict) or not requester.matches(report.get("reporter_ref")):
            counts["third_party_reports_stripped"] += 1
            continue
        own_reports.append(
            _redact_value(report, requester=requester, known_refs=known_refs, counts=counts)
        )

    # 2. Notices / deliveries: preserve ONLY those directed to requester
    own_notices: list[dict] = []
    for notice in raw_bundle.get("notices", ()):
        if not isinstance(notice, dict) or not requester.matches(notice.get("recipient_ref")):
            counts["third_party_recipients_stripped"] += 1
            continue
        own_notices.append(
            _redact_value(notice, requester=requester, known_refs=known_refs, counts=counts)
        )

    own_deliveries: list[dict] | None = None
    if "deliveries" in raw_bundle:
        own_deliveries = []
        for delivery in raw_bundle.get("deliveries", ()):
            if not isinstance(delivery, dict) or not requester.matches(delivery.get("recipient_ref")):
                counts["third_party_recipients_stripped"] += 1
                continue
            own_deliveries.append(
                _redact_value(delivery, requester=requester, known_refs=known_refs, counts=counts)
            )

    # 3. Appeals: preserve ONLY requester's own appeals
    own_appeals: list[dict] = []
    for appeal_row in raw_bundle.get("appeals", ()):
        if not isinstance(appeal_row, dict) or not requester.matches(appeal_row.get("opened_by")):
            counts["third_party_appeals_stripped"] += 1
            continue
        own_appeals.append(
            _redact_value(appeal_row, requester=requester, known_refs=known_refs, counts=counts)
        )

    # 4. Timeline: preserve proof chain refs; redact third-party actors & payloads
    safe_timeline: list[dict] = []
    for event in raw_bundle.get("timeline", ()):
        if not isinstance(event, dict):
            continue
        ev_copy = copy.deepcopy(event)
        actor_ref = ev_copy.get("actor_ref")
        is_member_act = ev_copy.get("literal") in MEMBER_ACT_LITERALS
        if isinstance(actor_ref, str):
            if is_member_act and not requester.matches(actor_ref):
                ev_copy["actor_ref"] = REDACTION_MARKER
                counts["third_party_fields_redacted"] += 1
            elif not requester.matches(actor_ref):
                # Redact if actor_ref matches a known third-party ref or person-contact shape
                redacted_actor = _redact_text(
                    actor_ref, requester=requester, known_refs=known_refs, counts=counts
                )
                ev_copy["actor_ref"] = redacted_actor
        redacted_ev: dict[str, Any] = {}
        for k, v in ev_copy.items():
            if k == "actor_ref":
                redacted_ev[k] = v
            else:
                redacted_ev[k] = _redact_value(
                    v,
                    requester=requester,
                    known_refs=known_refs,
                    counts=counts,
                    key_name=k if isinstance(k, str) else None,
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
    """32-byte keyed HMAC commitment to the requester's canonical identity on `tenant_id`.

    Stored in `spine.subject_access_direct_fulfillments` instead of raw identity
    so the audit table holds ZERO PII at rest.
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
    read here. Causal ordering (`now >= requested_at`) is strictly enforced.
    """
    req_at = _require_aware_datetime(requested_at, label="requested_at")
    now_at = _require_aware_datetime(now, label="now")
    if now_at < req_at:
        raise CausalTimestampError("now cannot predate requested_at")
    if type(deadline_minutes) is not int or not (
        MIN_DEADLINE_MINUTES <= deadline_minutes <= MAX_DEADLINE_MINUTES
    ):
        raise ValueError(
            f"deadline_minutes must be an integer between {MIN_DEADLINE_MINUTES} "
            f"and {MAX_DEADLINE_MINUTES}"
        )
    if type(active_shield_seat_count) is not int or active_shield_seat_count < 0:
        raise ValueError("active_shield_seat_count must be a non-negative integer")

    # 1. Explicit institutional refusal or unfulfilled closure
    if institution_refused or institutional_final_class in UNFULFILLED_CLOSURE_CLASSES:
        return DirectRoadEligibility(
            eligible=True,
            trigger_kind="institutional_refusal",
            reason_code="institutional_refusal",
            deadline_minutes=None,
        )

    # 2. Institution already fulfilled the request
    if institutional_final_class == FULFILLED_FINAL_CLASS:
        return DirectRoadEligibility(
            eligible=False,
            trigger_kind=None,
            reason_code="already_fulfilled_by_institution",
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

    Returns the authenticated `RequesterIdentity` bound to that member's
    `member_ref` and live `member_contacts` endpoints on `tenant_id`.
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
) -> tuple[dict, tuple[str, ...]]:
    """Read raw tenant-scoped records touching `requester` plus known third-party refs.

    The returned bundle MUST be passed through `redact_subject_access_bundle`
    before handover; this function never returns unredacted data directly to a
    caller as a handover.
    """
    tenant_id = canonical_tenant_id(tenant_id)
    third_party_refs: set[str] = set()

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)

        # Locate cards connected to this requester via reports, deliveries, or appeals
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

            cur.execute(
                "SELECT seq, event_id, card_id, literal, actor_type, actor_ref, "
                "payload, encode(row_hash, 'hex'), recorded_at "
                "FROM spine.events WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                "ORDER BY seq ASC",
                (tenant_id, card_list),
            )
            timeline_rows = cur.fetchall()

        # Also collect other members' contacts on this tenant as known third-party refs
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
            "recorded_at": rec_at.isoformat(),
        }
        for (seq, ev_id, cid, literal, actor_type, actor_ref, payload, row_hash_hex, rec_at)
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
    requester: RequesterIdentity | None = None,
    institution_refused: bool = False,
    institution_suspended_or_refused: bool = False,
    deadline_minutes: int = DEFAULT_STATUTORY_DEADLINE_MINUTES,
) -> DirectFulfillmentResult:
    """Execute the Libration-direct subject-access road end-to-end against PostgreSQL.

    1. Verifies authenticated requester ownership (active member session token
       and/or request capability token) under `assert_session_tenant`.
    2. Loads the underlying `spine.record_requests` row and active shield seats.
    3. Evaluates direct-road eligibility at explicit clock `now` (fail-closed).
    4. Assembles the requester's record and runs Part A's fail-closed
       third-party redactor & verifier (never bypassed on refusal!).
    5. Atomically records (or idempotently replays for the SAME requester)
       the append-only audit row in `spine.subject_access_direct_fulfillments`.
    """
    tenant_id = canonical_tenant_id(tenant_id)
    canon_req = _canonical_uuid(request_id, label="request_id")
    now_at = _require_aware_datetime(now, label="now")
    _validate_direct_actor(fulfilled_by)
    _validate_commitment_key(commitment_key)

    # 1. Authenticate requester ownership (fail-closed: at least one proof required)
    if session_token is None and request_token is None:
        raise OwnershipVerificationError(
            "authenticated session_token or request_token proof is required"
        )

    verified_requester: RequesterIdentity
    if session_token is not None:
        session_identity = verify_member_session_ownership(
            conn, tenant_id=tenant_id, session_token=session_token, now=now_at
        )
        if requester is not None and not requester.canonical_refs.issubset(
            session_identity.canonical_refs
        ):
            raise OwnershipVerificationError(
                "claimed requester identity does not match authenticated member session"
            )
        verified_requester = session_identity
    else:
        if requester is None:
            raise OwnershipVerificationError(
                "requester identity is required alongside request_token"
            )
        verified_requester = requester

    if request_token is not None:
        verify_request_token_ownership(
            conn,
            tenant_id=tenant_id,
            request_id=canon_req,
            request_token=request_token,
        )

    # 2. Load request state & active shield seats under tenant guard
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT created_at, final_class FROM spine.record_requests "
            "WHERE tenant_id = %s AND request_id = %s",
            (tenant_id, canon_req),
        )
        req_row = cur.fetchone()
    if req_row is None:
        raise OwnershipVerificationError("no matching record request on this campus")
    requested_at, institutional_final_class = req_row

    officers = roles.holders(conn, tenant_id=tenant_id, role="shield_officer")
    backups = roles.holders(conn, tenant_id=tenant_id, role="shield_backup")
    active_shield_seat_count = len(set(officers) | set(backups))

    # 3 & 4. Assemble raw record & run eligibility + Part A fail-closed redaction
    raw_bundle, known_third_party_refs = assemble_member_record_from_db(
        conn, tenant_id=tenant_id, requester=verified_requester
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

    # 5. Durable, idempotent, append-only audit write under tenant guard
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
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
            record = _row_to_record(existing)
            if not hmac.compare_digest(
                record.requester_commitment, prepared.requester_commitment
            ):
                raise OwnershipVerificationError(
                    "direct fulfillment already belongs to a different requester"
                )
            return DirectFulfillmentResult(
                record=record,
                bundle=prepared.bundle,
                idempotent_replay=True,
            )

        cur.execute(
            "INSERT INTO spine.subject_access_direct_fulfillments ("
            "tenant_id, request_id, requester_commitment, trigger_kind, "
            "fulfilled_by, requested_at, fulfilled_at, deadline_minutes, "
            "bundle_sha256, redaction_count, redaction_summary) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb) "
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
        inserted = _row_to_record(cur.fetchone())

    return DirectFulfillmentResult(
        record=inserted,
        bundle=prepared.bundle,
        idempotent_replay=False,
    )
