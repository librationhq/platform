"""Phase 3 [P1] Notify Channel Serious-Event Mode (3_Engineering.md §7 line 242).

"The notify channel: signed sends, caps, a kill switch, a serious-event mode" —
ordinary notices stay strictly bounded while serious-event / urgent life-safety
notices receive elevated channel posture within a bounded, human-authorized,
tenant-isolated, append-only window, and campus automation suspends under
Canon E9.2 so humans take the loop.

Design invariants (fail-closed by construction):
  1. Explicit, authorized, bounded lifecycle:
     - Activation, renewal, and early stand-down require an active campus seat
       holding `approver` authority for the requested scope
       (`packages.spine.roles.holds`), explicitly excluding shield seats
       (`roles.SHIELD_SEATS`: `shield_officer`, `shield_backup`) per Founder
       Ruling 140.
     - Requires an explicit visible reason (rejecting control, bidi,
       variation-selector-only, Braille-blank-only, Hangul-filler, and
       invisible-only strings; stored verbatim without silent mutation) and a
       strictly bounded TTL (`MIN_TTL_MINUTES <= ttl_minutes <= MAX_TTL_MINUTES`,
       never permanent).
     - All clocks (`now`) are passed explicitly as timezone-aware datetimes;
       this module never reads any wall clock or SQL `now()`/`clock_timestamp()`.
     - Strict half-open active window: `activated_at <= now < expires_at`. At
       `now == expires_at` serious-event mode is immediately inactive.
     - Append-only durable audit history in `spine.serious_event_modes` (0154)
       with per-scope live uniqueness (`tenant_id, COALESCE(scope_zone, '')`),
       plus atomic proof-chain staging (`degrade.entered` / `degrade.exited`)
       in `spine.event_staging` inside the same PostgreSQL transaction.
  2. Strict separation between serious-event notices and ordinary notices:
     - Only notices classed `urgent` / `critical`, `safety_adjacent=True`, or
       `harm_correction=True` are eligible for the `serious_event` lane.
     - Ordinary notices (`routine`, `elevated` without safety/harm flags, or
       unclassified without safety/harm flags) ALWAYS stay in the `ordinary`
       lane: quiet-hours holds, missing-timezone refusal (Q-31), cascade stagger,
       ordinary recipient caps, per-beat in-scope ordinary volume caps, and
       member STOP opt-out suppression are NEVER loosened while serious-event
       mode is active.
     - Zoned episodes throttle ordinary traffic strictly inside their own
       `scope_zone`; unrelated zones are never throttled by a zoned episode.
     - Attempting to smuggle an ordinary notice into serious-event privileges
       (`claim_serious_event=True`) is refused loudly (`SeriousEventRefused`).
  3. Inviolable Gate-6, E9.2, Q-38 & R1 restraints:
     - Active global or tenant send freeze (`notify.freeze.send_frozen`) ALWAYS
       refuses dispatch posture, even under active serious-event mode.
     - Consent STOP law mirrors `notify/send.py::_consent_why` (Founder Rulings
       Q-38 & R1): `harm_correction=True` and ordinary notices ALWAYS honor
       member STOP (`consent_suppressed=True`, `stop_override_granted=False`),
       while `urgent`/`critical`/`safety_adjacent=True` notices (when
       `not harm_correction`) override routine opt-out so life-safety
       evacuations always reach opted-out residents. Serious-event mode NEVER
       widens STOP override to ordinary notices or harm corrections.
     - Serious-event mode NEVER unilaterally bypasses E9.2's single-human
       blast-radius cap (150) or `dispatch`'s authorization epoch fence.
     - Strictly tenant-isolated (`assert_session_tenant(cur, tenant_id)`,
       canonical UUID comparison, `WHERE tenant_id = %s`, `FORCE RLS`).
"""
from __future__ import annotations

import json
import re
import unicodedata
import uuid
from dataclasses import InitVar, dataclass
from datetime import datetime, time, timedelta, timezone
from types import MappingProxyType
from typing import Iterable, Mapping, Sequence
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones

try:
    from psycopg.errors import CheckViolation, UniqueViolation
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _PG_TX_IDLE = _PgTransactionStatus.IDLE
    _PG_TX_INTRANS = _PgTransactionStatus.INTRANS
    _PG_TX_ACTIVE = _PgTransactionStatus.ACTIVE
    _PG_TX_INERROR = _PgTransactionStatus.INERROR
    _PG_TX_UNKNOWN = _PgTransactionStatus.UNKNOWN
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    class CheckViolation(Exception):
        pass

    class UniqueViolation(Exception):
        pass

    _PgTransactionStatus = None
    _PG_TX_IDLE = None
    _PG_TX_INTRANS = None
    _PG_TX_ACTIVE = None
    _PG_TX_INERROR = None
    _PG_TX_UNKNOWN = None

from packages.spine import roles
from packages.spine.notify.cascade import (
    CASCADE_ORDER,
    OVERRIDES_QUIET,
    ChannelPlan,
    plan_channels,
)
from packages.spine.reasons import has_visible_character, require_canonical_uuid
from packages.spine.tenancy import _canonical, assert_session_tenant

#: Strictly bounded TTL window for a single serious-event mode authorization
#: (minutes). Never permanent or unbounded; extending requires an explicit
#: human renewal with a fresh visible reason and bounded TTL.
MIN_TTL_MINUTES = 5
MAX_TTL_MINUTES = 240
DEFAULT_TTL_MINUTES = 60

#: Strict renewal chain caps: a serious-event mode episode chain may be renewed
#: at most `MAX_RENEWALS_PER_CHAIN` times (4 total episodes including initial
#: activation) and may span at most `MAX_CHAIN_DURATION_MINUTES` cumulatively
#: from the root activation to the renewed episode's expiry.
MAX_RENEWALS_PER_CHAIN = 3
MAX_CHAIN_DURATION_MINUTES = 480

#: Maximum length of a recorded operational reason (matches 0083 / 0154).
MAX_REASON_LENGTH = 512

#: Default per-beat cap on in-scope ordinary notices scheduled during an active
#: serious-event mode so ordinary traffic cannot starve urgent life-safety sends.
ORDINARY_MAX_PER_BEAT = 2

#: Default blast-radius cap (matches E9.2's ratified 150) and default ceiling
#: for ordinary notices during serious-event mode.
DEFAULT_BLAST_RADIUS_CAP = 150
DEFAULT_ORDINARY_CAP = 150

#: Notice lane identifiers.
LANE_SERIOUS_EVENT = "serious_event"
LANE_ORDINARY = "ordinary"

#: Authorized campus roles permitted to activate, renew, or stand down
#: serious-event mode (checked via `packages.spine.roles.holds`).
#: Founder Ruling 140 keeps shield seats strictly outside the dispatch and
#: approval chain (`roles.SHIELD_SEATS`).
AUTHORIZED_ROLES = ("approver",)

#: Shield seats explicitly refused under Founder Ruling 140 even if a seat
#: were misconfigured with an additional role.
EXCLUDED_ROLES = ("shield_officer", "shield_backup")

#: Ratified canon U4 urgency classes (`notify.compose.URGENCY_CLASSES`).
VALID_URGENCIES = frozenset({"routine", "elevated", "urgent", "critical"})

#: Urgencies that qualify directly for the serious-event lane.
SERIOUS_EVENT_URGENCIES = frozenset({"urgent", "critical"})

#: Allowed notify delivery channel identifiers.
VALID_CHANNELS = frozenset({"sms", "email", "in_app", "push", "voice"})

#: Valid ending reasons on `spine.serious_event_modes` (0154).
VALID_ENDED_REASONS = frozenset({"stood_down", "expired", "renewed"})

#: Shared printable ASCII name law (`0138`: `[!-~]{1,64}`), rejecting control
#: characters, DEL, whitespace, and non-ASCII lookalikes.
_ZONE_NAME_RE = re.compile(r"^[!-~]{1,64}$")
_ACTOR_NAME_RE = re.compile(r"^[!-~]{1,64}$")

#: Reserved card-free `degrade.entered` / `degrade.exited` payload scopes
#: that cannot be claimed as a zoned `scope_zone` (#2710):
#:   - `"campus"`: reserved for campus-wide episodes (`scope_zone=None`)
#:   - `"intake.damper"`: reserved for Ruling-165 intake damper throttle logs
RESERVED_SCOPE_ZONES = frozenset({"campus", "intake.damper"})

#: Control / line-breaking characters refused anywhere in a reason (mirrors
#: `spine.is_visible_text` in 0107).
_CONTROL_OR_BREAK_RE = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]")

#: Bidirectional override / isolate / directional mark characters refused
#: anywhere in a reason to prevent Trojan-Source spoofing in audit logs.
_BIDI_RE = re.compile(r"[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]")

#: Lone UTF-16 surrogates refused anywhere in a reason before any PG write
#: (matching `reasons.FORBIDDEN_SINGLE_LINE_CHARS_RE`, #2688).
_SURROGATE_RE = re.compile(r"[\ud800-\udfff]")

#: Original 0154 invisible/blank-rendering code points (variation selectors,
#: Braille Pattern Blank U+2800, Hangul fillers, invisible joiners). Used when
#: hydrating already-persisted 0154-valid rows so legacy rows never brick reads,
#: stand-down, or expiry.
_NON_VISIBLE_EXTRA_0154 = frozenset(
    {
        0x034F,   # COMBINING GRAPHEME JOINER
        0x17B4,   # KHMER VOWEL INHERENT AQ
        0x17B5,   # KHMER VOWEL INHERENT AA
        0x2800,   # BRAILLE PATTERN BLANK
        0x115F,   # HANGUL CHOSEONG FILLER
        0x1160,   # HANGUL JUNGSEONG FILLER
        0x3164,   # HANGUL FILLER
        0xFFA0,   # HALFWIDTH HANGUL FILLER
    }
    | set(range(0x180B, 0x1810))    # MONGOLIAN FREE VARIATION SELECTORS
    | set(range(0xFE00, 0xFE10))    # VARIATION SELECTORS 1..16
    | set(range(0xE0100, 0xE01F0))  # VARIATION SELECTORS SUPPLEMENT
)

#: Write-side invisible / blank-rendering non-C*/Z* code points: 0154 set plus
#: Unicode blank fillers (matching `aggregate_cap._is_forbidden_approver_char`, #2688).
_NON_VISIBLE_EXTRA = _NON_VISIBLE_EXTRA_0154 | frozenset(
    {
        0x13441,  # EGYPTIAN HIEROGLYPH FULL BLANK
        0x13442,  # EGYPTIAN HIEROGLYPH HALF BLANK
        0x16FE4,  # KHITAN SMALL SCRIPT FILLER
        0x1BC9D,  # DUPLOYAN THICK LETTER SELECTOR
        0x1D159,  # MUSICAL SYMBOL NULL NOTEHEAD
    }
)

#: System actor for automatic serious-event mode expiry seals (frozen).
_SYSTEM_ACTOR: Mapping[str, str] = MappingProxyType(
    {"type": "system_job", "ref": "notify.serious_event"}
)


def _human_actor(actor_ref: str) -> dict[str, str]:
    """One named-human actor builder for serious-event proof seals."""
    return {"type": "human", "ref": actor_ref}


class SeriousEventError(ValueError):
    """Base error for invalid or disallowed serious-event mode operations."""


class SeriousEventUnauthorized(SeriousEventError):
    """Raised when the acting seat lacks active campus authority for the scope."""


class SeriousEventRefused(SeriousEventError):
    """Raised when a serious-event operation or notice posture is refused fail-closed."""


class SeriousEventNotFound(SeriousEventRefused):
    """Flat miss raised when a mode_id is absent, cross-campus, or outside the
    acting seat's zone scope (eliminates existence and scope-zone oracles).
    """


#: Flat miss sentence for renew/stand-down (mirrors console_api's flat misses).
_FLAT_MISS_SERIOUS_EVENT = (
    "no serious-event mode episode is reachable for that id from this seat — "
    "it may not exist, may belong to another campus, or may lie outside this "
    "seat's zone scope. This refusal does not say which, deliberately."
)


#: Private sentinels authenticating validated dataclass construction and
#: internal hydration of already-persisted `0154`-valid rows without allowing
#: `object.__new__` forgery or `object.__setattr__` tampering (#3623).
_PERSISTED_HYDRATION_TOKEN = object()
_EPISODE_SEAL_STRICT = object()
_EPISODE_SEAL_PERSISTED = object()
_NOTICE_ITEM_SEAL = object()
_MISSING = object()
_UTC_MAX = datetime.max.replace(tzinfo=timezone.utc)


def _validate_episode_invariants(
    ep: SeriousEventEpisode,
    *,
    persisted: bool,
    require_normalized: bool,
) -> tuple[str, str, datetime, datetime, str | None, datetime | None]:
    try:
        raw_tid = ep.tenant_id
        raw_mid = ep.mode_id
        raw_activated_by = ep.activated_by
        raw_reason = ep.reason
        raw_scope_zone = ep.scope_zone
        raw_activated_at = ep.activated_at
        raw_ttl = ep.ttl_minutes
        raw_expires_at = ep.expires_at
        raw_ended_at = ep.ended_at
        raw_ended_reason = ep.ended_reason
        raw_ended_by = ep.ended_by
        raw_end_reason_text = ep.end_reason_text
        raw_supersedes = ep.supersedes_mode_id
    except AttributeError:
        raise SeriousEventError(
            "SeriousEventEpisode is missing required attributes"
        ) from None

    tid = _validate_uuid(raw_tid, name="tenant_id")
    mid = _validate_uuid(raw_mid, name="mode_id")
    if require_normalized and (raw_tid != tid or raw_mid != mid):
        raise SeriousEventError(
            "SeriousEventEpisode tenant_id and mode_id must be canonical lowercase UUIDs"
        )
    _validate_actor_ref(raw_activated_by)
    validate_serious_event_reason(raw_reason, allow_legacy_fillers=persisted)
    validate_scope_zone(raw_scope_zone, allow_legacy_reserved=persisted)
    act_utc = require_aware_utc(raw_activated_at, name="activated_at")
    ttl = validate_ttl_minutes(raw_ttl)
    exp_utc = require_aware_utc(raw_expires_at, name="expires_at")
    expected_exp = _add_minutes_checked(act_utc, ttl)
    if exp_utc != expected_exp:
        raise SeriousEventError(
            f"expires_at ({exp_utc.isoformat()}) must equal activated_at + "
            f"ttl_minutes ({expected_exp.isoformat()})"
        )
    if require_normalized and (
        raw_activated_at.tzinfo is not timezone.utc
        or raw_expires_at.tzinfo is not timezone.utc
    ):
        raise SeriousEventError(
            "SeriousEventEpisode timestamps must be normalized UTC datetimes"
        )
    sup_id: str | None = None
    if raw_supersedes is not None:
        sup_id = _validate_uuid(raw_supersedes, name="supersedes_mode_id")
        if sup_id == mid:
            raise SeriousEventError("supersedes_mode_id must not equal mode_id")
        if require_normalized and raw_supersedes != sup_id:
            raise SeriousEventError(
                "SeriousEventEpisode supersedes_mode_id must be a canonical lowercase UUID"
            )
    if (raw_ended_at is None) != (raw_ended_reason is None):
        raise SeriousEventError(
            "ended_at and ended_reason must both be None or both be set"
        )
    end_utc: datetime | None = None
    if raw_ended_at is not None:
        end_utc = require_aware_utc(raw_ended_at, name="ended_at")
        if require_normalized and raw_ended_at.tzinfo is not timezone.utc:
            raise SeriousEventError(
                "SeriousEventEpisode ended_at must be a normalized UTC datetime"
            )
        if type(raw_ended_reason) is not str or raw_ended_reason not in VALID_ENDED_REASONS:
            raise SeriousEventError(
                f"unknown ended_reason (got {type(raw_ended_reason).__name__}); "
                f"expected one of {sorted(VALID_ENDED_REASONS)}"
            )
        if end_utc < act_utc or end_utc > exp_utc:
            raise SeriousEventError(
                f"ended_at ({end_utc.isoformat()}) must lie within "
                f"[{act_utc.isoformat()}, {exp_utc.isoformat()}]"
            )
        if raw_ended_reason == "expired":
            if end_utc != exp_utc:
                raise SeriousEventError(
                    "ended_reason='expired' requires ended_at == expires_at"
                )
            if raw_ended_by is not None or raw_end_reason_text is not None:
                raise SeriousEventError(
                    "ended_reason='expired' requires ended_by and end_reason_text to be None"
                )
        else:
            if end_utc >= exp_utc:
                raise SeriousEventError(
                    f"ended_reason={raw_ended_reason!r} requires ended_at < expires_at"
                )
            if raw_ended_by is None or raw_end_reason_text is None:
                raise SeriousEventError(
                    f"ended_reason={raw_ended_reason!r} requires ended_by and end_reason_text"
                )
            _validate_actor_ref(raw_ended_by)
            validate_serious_event_reason(
                raw_end_reason_text, allow_legacy_fillers=persisted
            )
    else:
        if raw_ended_by is not None or raw_end_reason_text is not None:
            raise SeriousEventError(
                "live episode must have ended_by=None and end_reason_text=None"
            )
    return tid, mid, act_utc, exp_utc, sup_id, end_utc


def _assert_valid_episode(ep: object, *, name: str = "mode") -> SeriousEventEpisode:
    """Verify `ep` is an exact, sealed, invariant-intact `SeriousEventEpisode`
    (defeating `object.__new__` forgery and `object.__setattr__` tampering, #3623)."""
    if type(ep) is not SeriousEventEpisode:
        raise SeriousEventError(
            f"{name} must be an exact SeriousEventEpisode, got {type(ep).__name__}"
        )
    seal = getattr(ep, "_se_seal", None)
    if seal is not _EPISODE_SEAL_STRICT and seal is not _EPISODE_SEAL_PERSISTED:
        raise SeriousEventError(
            f"{name} must be a validated SeriousEventEpisode"
        )
    _validate_episode_invariants(
        ep,
        persisted=(seal is _EPISODE_SEAL_PERSISTED),
        require_normalized=True,
    )
    return ep


@dataclass(frozen=True)
class SeriousEventEpisode:
    """Immutable snapshot of one durable serious-event mode episode."""

    tenant_id: str
    mode_id: str
    activated_by: str
    reason: str
    scope_zone: str | None
    activated_at: datetime
    ttl_minutes: int
    expires_at: datetime
    ended_at: datetime | None = None
    ended_reason: str | None = None
    ended_by: str | None = None
    end_reason_text: str | None = None
    supersedes_mode_id: str | None = None
    _persisted_token: InitVar[object] = None

    def __init_subclass__(cls, **kwargs: object) -> None:
        raise TypeError("SeriousEventEpisode cannot be subclassed")

    def __post_init__(self, _persisted_token: object = None) -> None:
        persisted = _persisted_token is _PERSISTED_HYDRATION_TOKEN
        tid, mid, act_utc, exp_utc, sup_id, end_utc = _validate_episode_invariants(
            self, persisted=persisted, require_normalized=False
        )
        object.__setattr__(self, "tenant_id", tid)
        object.__setattr__(self, "mode_id", mid)
        object.__setattr__(self, "activated_at", act_utc)
        object.__setattr__(self, "expires_at", exp_utc)
        if sup_id is not None:
            object.__setattr__(self, "supersedes_mode_id", sup_id)
        if end_utc is not None:
            object.__setattr__(self, "ended_at", end_utc)
        object.__setattr__(
            self,
            "_se_seal",
            _EPISODE_SEAL_PERSISTED if persisted else _EPISODE_SEAL_STRICT,
        )

    @classmethod
    def _from_persisted(
        cls,
        *,
        tenant_id: str,
        mode_id: str,
        activated_by: str,
        reason: str,
        scope_zone: str | None,
        activated_at: datetime,
        ttl_minutes: int,
        expires_at: datetime,
        ended_at: datetime | None = None,
        ended_reason: str | None = None,
        ended_by: str | None = None,
        end_reason_text: str | None = None,
        supersedes_mode_id: str | None = None,
    ) -> SeriousEventEpisode:
        """Hydrate an already-persisted `0154`-valid `spine.serious_event_modes`
        row, validating every structural invariant while admitting legacy
        reserved `scope_zone` values and legacy blank-filler reasons so
        immutable persisted rows never brick reads, stand-down, or expiry."""
        return cls(
            tenant_id=tenant_id,
            mode_id=mode_id,
            activated_by=activated_by,
            reason=reason,
            scope_zone=scope_zone,
            activated_at=activated_at,
            ttl_minutes=ttl_minutes,
            expires_at=expires_at,
            ended_at=ended_at,
            ended_reason=ended_reason,
            ended_by=ended_by,
            end_reason_text=end_reason_text,
            supersedes_mode_id=supersedes_mode_id,
            _persisted_token=_PERSISTED_HYDRATION_TOKEN,
        )

    def is_live_at(self, now: datetime) -> bool:
        """True iff this episode has not ended and `activated_at <= now < expires_at`."""
        now_utc = require_aware_utc(now)
        _assert_valid_episode(self, name="episode")
        if self.ended_at is not None:
            return False
        return self.activated_at <= now_utc < self.expires_at


@dataclass(frozen=True)
class NoticeScheduleItem:
    """Minimal descriptor for prioritizing pending notices under serious-event mode."""

    notice_id: str
    created_at: datetime
    urgency: str | None
    safety_adjacent: bool = False
    harm_correction: bool = False
    notice_zone: str | None = None
    recipient_count: int | None = None
    claim_serious_event: bool = False
    outbox_id: str | None = None

    def __init_subclass__(cls, **kwargs: object) -> None:
        raise TypeError("NoticeScheduleItem cannot be subclassed")

    def __post_init__(self) -> None:
        object.__setattr__(self, "_nsi_seal", _NOTICE_ITEM_SEAL)


@dataclass(frozen=True)
class ScheduledBatch:
    """Ordered dispatch batch plus ordinary items deferred by the per-beat bound."""

    scheduled: tuple[NoticeScheduleItem, ...]
    deferred_ordinary: tuple[NoticeScheduleItem, ...]
    mode_applied: bool
    serious_event_mode_id: str | None
    active_mode_ids: tuple[str, ...] = ()
    suppressed_duplicates: tuple[NoticeScheduleItem, ...] = ()


@dataclass(frozen=True)
class SeriousEventDispatchPlan:
    """Channel delivery plan + governance posture + explicit audit binding."""

    lane: str
    mode_applied: bool
    serious_event_mode_id: str | None
    priority_rank: int
    channels: tuple[ChannelPlan, ...]
    consent_suppressed: bool
    stop_override_granted: bool
    audit_metadata: dict[str, object]


# ── Pure validation helpers ─────────────────────────────────────────────────

_ONE_DAY = timedelta(days=1)


def require_aware_utc(ts: datetime, *, name: str = "now") -> datetime:
    """Require an exact timezone-aware `datetime` with a plain `timedelta`
    offset strictly within `(-24h, +24h)` and return a fresh plain UTC
    `datetime` without invoking `astimezone()` on untrusted `tzinfo` objects."""
    if type(ts) is not datetime or ts.tzinfo is None:
        raise SeriousEventError(
            f"{name} must be an exact timezone-aware datetime (wall-clock reads and "
            "naive timestamps are refused)"
        )
    try:
        offset = ts.utcoffset()
    except Exception as exc:
        raise SeriousEventError(
            f"{name} must carry a valid UTC offset strictly within (-24h, +24h)"
        ) from exc
    if type(offset) is not timedelta or not (-_ONE_DAY < offset < _ONE_DAY):
        raise SeriousEventError(
            f"{name} must carry a valid UTC offset strictly within (-24h, +24h)"
        )
    try:
        return (
            datetime(
                ts.year,
                ts.month,
                ts.day,
                ts.hour,
                ts.minute,
                ts.second,
                ts.microsecond,
                tzinfo=timezone.utc,
            )
            - offset
        )
    except OverflowError as exc:
        raise SeriousEventError(
            f"{name} exceeds UTC datetime bounds"
        ) from exc


def _add_minutes_checked(ts_utc: datetime, minutes: int) -> datetime:
    """Add `minutes` to `ts_utc`, translating datetime `OverflowError` into
    domain `SeriousEventError`.
    """
    try:
        return ts_utc + timedelta(minutes=minutes)
    except OverflowError as exc:
        raise SeriousEventError(
            f"timestamp {ts_utc.isoformat()} + {minutes} minutes exceeds datetime bounds"
        ) from exc


def _has_genuinely_visible_glyph(
    text: str,
    *,
    extra: frozenset[int] = _NON_VISIBLE_EXTRA,
) -> bool:
    for ch in text:
        if ch.isspace():
            continue
        if not ch.isprintable():
            continue
        cp = ord(ch)
        if cp in extra:
            continue
        cat = unicodedata.category(ch)
        if cat[0] in ("C", "Z"):
            continue
        return True
    return False


def validate_serious_event_reason(
    reason: str | None,
    *,
    allow_legacy_fillers: bool = False,
) -> str:
    """Validate an explicit operational reason and return it verbatim.

    Refuses None, non-strings, empty/whitespace, >512 chars, control/line-break
    characters, bidi override/isolate controls, lone UTF-16 surrogates, and
    strings composed solely of invisible characters, variation selectors,
    Braille blanks, Hangul fillers, or Unicode blank fillers. Never silently
    rewrites or strips the operator's words.
    """
    if type(allow_legacy_fillers) is not bool:
        raise SeriousEventError(
            f"allow_legacy_fillers must be a strict bool, got {type(allow_legacy_fillers).__name__}"
        )
    if type(reason) is not str:
        raise SeriousEventError("serious-event mode requires an explicit visible reason")
    if len(reason) < 1 or len(reason) > MAX_REASON_LENGTH:
        raise SeriousEventError(
            f"serious-event reason must be between 1 and {MAX_REASON_LENGTH} characters"
        )
    if _CONTROL_OR_BREAK_RE.search(reason):
        raise SeriousEventError(
            "serious-event reason must be one plain line without control or "
            "line-breaking characters"
        )
    if _BIDI_RE.search(reason):
        raise SeriousEventError(
            "serious-event reason must not contain bidirectional control characters"
        )
    if _SURROGATE_RE.search(reason):
        raise SeriousEventError(
            "serious-event reason must not contain lone UTF-16 surrogate code points"
        )
    extra = _NON_VISIBLE_EXTRA_0154 if allow_legacy_fillers else _NON_VISIBLE_EXTRA
    if not has_visible_character(reason) or not _has_genuinely_visible_glyph(
        reason, extra=extra
    ):
        raise SeriousEventError(
            "serious-event reason must contain at least one visible character "
            "(blank, invisible, variation-selector-only, and Braille-blank "
            "reasons are refused)"
        )
    return reason


def validate_ttl_minutes(ttl_minutes: object) -> int:
    """Enforce a strictly bounded integer TTL (`MIN_TTL_MINUTES`..`MAX_TTL_MINUTES`)."""
    if type(ttl_minutes) is not int:
        raise SeriousEventError(
            "ttl_minutes must be a whole integer number of minutes"
        )
    if ttl_minutes < MIN_TTL_MINUTES or ttl_minutes > MAX_TTL_MINUTES:
        raise SeriousEventError(
            f"ttl_minutes={ttl_minutes} is out of bounds: serious-event mode "
            f"must be bounded between {MIN_TTL_MINUTES} and {MAX_TTL_MINUTES} "
            "minutes and can never be permanent"
        )
    return ttl_minutes


def validate_scope_zone(
    scope_zone: object,
    *,
    allow_legacy_reserved: bool = False,
) -> str | None:
    """Validate an optional zone name using 0138's shared `[!-~]{1,64}` law,
    refusing reserved system scopes (`"campus"`, `"intake.damper"`, #2710)."""
    if type(allow_legacy_reserved) is not bool:
        raise SeriousEventError(
            f"allow_legacy_reserved must be a strict bool, got {type(allow_legacy_reserved).__name__}"
        )
    if scope_zone is None:
        return None
    if type(scope_zone) is not str or not _ZONE_NAME_RE.fullmatch(scope_zone):
        raise SeriousEventError(
            "scope_zone must be None (campus-wide) or 1..64 printable ASCII "
            "non-whitespace characters"
        )
    if (
        not allow_legacy_reserved
        and scope_zone.casefold() in RESERVED_SCOPE_ZONES
    ):
        raise SeriousEventError(
            f"scope_zone {scope_zone!r} is a reserved system scope and cannot "
            "be used as a zoned serious-event mode scope"
        )
    return scope_zone


def _validate_actor_ref(actor_ref: object) -> str:
    if type(actor_ref) is not str or not _ACTOR_NAME_RE.fullmatch(actor_ref):
        raise SeriousEventError(
            "actor_ref must be a valid named campus seat handle (1..64 "
            "printable ASCII non-whitespace characters)"
        )
    return actor_ref


def _validate_uuid(value: object, *, name: str) -> str:
    if type(value) is not str:
        raise SeriousEventError(
            f"{name} must be a UUID string, got {type(value).__name__}"
        )
    try:
        return require_canonical_uuid(value, field=name)
    except ValueError:
        raise SeriousEventError(
            f"{name} must be a valid canonical UUID string"
        ) from None


def _coerce_db_uuid(value: object, *, name: str) -> str:
    """Coerce a database-returned UUID column (`uuid.UUID` or `str`) safely,
    verifying `.int` bounds against forged `object.__new__(uuid.UUID)` (#3623)."""
    t = type(value)
    if t is uuid.UUID:
        raw_int = getattr(value, "int", None)
        if type(raw_int) is not int or not (0 <= raw_int < (1 << 128)):
            raise SeriousEventError(
                f"{name} must be a valid initialized UUID (0 <= int < 2^128)"
            )
        return str(uuid.UUID(int=raw_int))
    if t is str:
        return _validate_uuid(value, name=name)
    raise SeriousEventError(
        f"{name} must be a UUID or UUID string, got {t.__name__}"
    )


def _require_bool(value: object, *, name: str) -> bool:
    if type(value) is not bool:
        raise SeriousEventError(
            f"{name} must be a strict bool, got {type(value).__name__}"
        )
    return value


def _require_int_in_range(
    value: object,
    *,
    name: str,
    minimum: int,
    maximum: int | None = None,
) -> int:
    if type(value) is not int:
        raise SeriousEventError(
            f"{name} must be an integer, got {type(value).__name__}"
        )
    if value < minimum or (maximum is not None and value > maximum):
        bound = f"{minimum}..{maximum}" if maximum is not None else f">= {minimum}"
        raise SeriousEventError(f"{name}={value} is outside allowed bounds ({bound})")
    return value


def _is_exact_collection(value: object) -> bool:
    """True iff `value` is an exact built-in `list`, `tuple`, `set`, or
    `frozenset` (using `is` identity so metaclass `__eq__` spoofs, subclasses,
    `dict`/`Mapping`, `UserString`, `memoryview`, and generators are refused;
    #3427)."""
    t = type(value)
    return t is list or t is tuple or t is set or t is frozenset


def _validate_channels(channels: object) -> tuple[str, ...]:
    """Validate delivery channels: accept only exact built-in list/tuple/set/frozenset
    of valid channel names (#3427)."""
    if not _is_exact_collection(channels):
        raise SeriousEventError(
            "channels must be an exact list, tuple, set, or frozenset of valid "
            f"channel names, not {type(channels).__name__}"
        )
    result: list[str] = []
    seen: set[str] = set()
    for ch in channels:
        if type(ch) is not str or ch not in VALID_CHANNELS:
            raise SeriousEventError(
                f"invalid channel (got {type(ch).__name__}); expected one of "
                f"{sorted(VALID_CHANNELS)}"
            )
        if ch in seen:
            raise SeriousEventError(f"duplicate channel {ch!r} in channels")
        seen.add(ch)
        result.append(ch)
    if not result:
        raise SeriousEventError("channels must contain at least one valid channel")
    return tuple(result)


def _validate_channel_set(
    channel_set: object,
    *,
    name: str,
) -> frozenset[str]:
    """Validate an optional exact list/tuple/set/frozenset of valid notify
    channel identifiers (#3427)."""
    if channel_set is None:
        return frozenset()
    if not _is_exact_collection(channel_set):
        raise SeriousEventError(
            f"{name} must be None or an exact list, tuple, set, or frozenset "
            f"of valid channel names, not {type(channel_set).__name__}"
        )
    out: set[str] = set()
    for ch in channel_set:
        if type(ch) is not str or ch not in VALID_CHANNELS:
            raise SeriousEventError(
                f"invalid channel in {name} (got {type(ch).__name__}); expected one of "
                f"{sorted(VALID_CHANNELS)}"
            )
        out.add(ch)
    return frozenset(out)


def _validate_opted_out_channels(
    opted_out_channels: object,
) -> frozenset[str]:
    """Validate optional per-channel STOP suppression set."""
    return _validate_channel_set(opted_out_channels, name="opted_out_channels")


def _validate_member_ref(member_ref: object) -> str | None:
    """Validate an optional single-member reference, rejecting leading/trailing
    whitespace or invisible padding, control/bidi/surrogate characters, and
    invisible-only strings."""
    if member_ref is None:
        return None
    if (
        type(member_ref) is not str
        or not member_ref
        or member_ref[0].isspace()
        or member_ref[-1].isspace()
        or not _has_genuinely_visible_glyph(member_ref[0])
        or not _has_genuinely_visible_glyph(member_ref[-1])
        or _CONTROL_OR_BREAK_RE.search(member_ref) is not None
        or _BIDI_RE.search(member_ref) is not None
        or _SURROGATE_RE.search(member_ref) is not None
        or not has_visible_character(member_ref)
        or not _has_genuinely_visible_glyph(member_ref)
    ):
        raise SeriousEventError(
            "member_ref must be None or a non-empty string with visible "
            "characters and no leading or trailing whitespace"
        )
    return member_ref


def _is_blank_endpoint(endpoint: object) -> bool:
    """True iff `endpoint` is missing, non-string, empty, or contains no
    genuinely visible glyph (treated as `no_endpoint`)."""
    return (
        type(endpoint) is not str
        or not endpoint
        or not has_visible_character(endpoint)
        or not _has_genuinely_visible_glyph(endpoint)
    )


def _validate_quiet_hours(quiet_hours: object) -> dict[str, str]:
    """Validate quiet_hours exact dict with naive ISO campus-local exact str
    'start' and 'end' times, snapshotting each value once (zero TOCTOU)."""
    if type(quiet_hours) is not dict:
        raise SeriousEventError(
            "quiet_hours must be a dict with string 'start' and 'end' times"
        )
    start = quiet_hours.get("start")
    end = quiet_hours.get("end")
    if type(start) is not str or type(end) is not str:
        raise SeriousEventError(
            "quiet_hours must be a dict with string 'start' and 'end' times"
        )
    for key, raw in (("start", start), ("end", end)):
        try:
            parsed = time.fromisoformat(raw)
        except ValueError as exc:
            raise SeriousEventError(
                f"quiet_hours[{key!r}]={raw!r} is not a valid ISO wall time"
            ) from exc
        if parsed.tzinfo is not None:
            raise SeriousEventError(
                f"quiet_hours[{key!r}]={raw!r} must be a naive campus-local time "
                "without a UTC offset"
            )
    return {"start": start, "end": end}


def _validate_schedule_item_id(value: object, *, name: str) -> str:
    """Validate `NoticeScheduleItem.notice_id` / `outbox_id`: exact non-blank
    `str`, no leading/trailing whitespace, no control/bidi/invisible/surrogate
    characters anywhere in the string (#3428)."""
    if (
        type(value) is not str
        or not value
        or value[0].isspace()
        or value[-1].isspace()
        or _CONTROL_OR_BREAK_RE.search(value) is not None
        or _BIDI_RE.search(value) is not None
        or _SURROGATE_RE.search(value) is not None
        or not has_visible_character(value)
        or not _has_genuinely_visible_glyph(value)
    ):
        raise SeriousEventError(
            f"{name} must be a non-empty exact str with visible characters "
            "and no leading/trailing whitespace or control/bidi/invisible/surrogate characters"
        )
    for ch in value:
        if (
            not ch.isprintable()
            or ord(ch) in _NON_VISIBLE_EXTRA
            or unicodedata.category(ch)[0] == "C"
        ):
            raise SeriousEventError(
                f"{name} must not contain control, bidi, surrogate, or invisible characters"
            )
    return value


def _validate_tenant_timezone(tenant_timezone: object) -> str | None:
    """Validate an optional IANA timezone name without leaking ZoneInfoNotFoundError.

    Refuses pseudo/placeholder zones (`"Factory"`, `"posixrules"`) and requires
    membership in `zoneinfo.available_timezones()` (Q-31; #3428)."""
    if tenant_timezone is None:
        return None
    if type(tenant_timezone) is not str or not has_visible_character(tenant_timezone):
        raise SeriousEventError(
            "tenant_timezone must be None or a valid IANA timezone name"
        )
    if (
        tenant_timezone.casefold() in ("factory", "posixrules")
        or tenant_timezone not in available_timezones()
    ):
        raise SeriousEventError(
            f"unknown or invalid tenant_timezone {tenant_timezone!r}"
        )
    try:
        ZoneInfo(tenant_timezone)
    except (ZoneInfoNotFoundError, KeyError, ValueError) as exc:
        raise SeriousEventError(
            f"unknown or invalid tenant_timezone {tenant_timezone!r}"
        ) from exc
    return tenant_timezone


def _normalize_notice_zones(
    notice_zones: dict[str, str | None] | None,
) -> dict[str, str | None]:
    """Normalize notice_zones UUID keys case-insensitively to canonical lowercase."""
    if notice_zones is None:
        return {}
    if type(notice_zones) is not dict:
        raise SeriousEventError("notice_zones must be a dict or None")
    normalized: dict[str, str | None] = {}
    for raw_key, raw_zone in notice_zones.items():
        canon_key = _validate_uuid(raw_key, name="notice_zones key")
        zone = validate_scope_zone(raw_zone)
        if canon_key in normalized and normalized[canon_key] != zone:
            raise SeriousEventError(
                f"conflicting zone entries in notice_zones for notice {canon_key!r}"
            )
        normalized[canon_key] = zone
    return normalized


def validate_renewal_chain(
    *,
    prior_episode_count: int,
    root_activated_at: datetime,
    existing_activated_at: datetime,
    now: datetime,
    ttl_minutes: int,
) -> None:
    """Enforce strictly positive elapsed time, renewal count cap, and
    cumulative chain duration cap on serious-event mode renewals.
    """
    prior_count = _require_int_in_range(
        prior_episode_count, name="prior_episode_count", minimum=1
    )
    now_utc = require_aware_utc(now, name="now")
    existing_utc = require_aware_utc(existing_activated_at, name="existing_activated_at")
    root_utc = require_aware_utc(root_activated_at, name="root_activated_at")
    ttl = validate_ttl_minutes(ttl_minutes)

    if prior_count == 1:
        if root_utc != existing_utc:
            raise SeriousEventError(
                f"root_activated_at ({root_utc.isoformat()}) must equal "
                f"existing_activated_at ({existing_utc.isoformat()}) when "
                "prior_episode_count == 1"
            )
    else:
        if root_utc >= existing_utc:
            raise SeriousEventError(
                f"root_activated_at ({root_utc.isoformat()}) must be strictly "
                f"earlier than existing_activated_at ({existing_utc.isoformat()}) "
                f"when prior_episode_count={prior_count} > 1"
            )
    if now_utc <= existing_utc:
        raise SeriousEventError(
            f"renewal clock {now_utc.isoformat()} must be strictly later than "
            f"episode activated_at {existing_utc.isoformat()} (zero-elapsed "
            "and backwards renewals are refused)"
        )
    renewals_so_far = prior_count - 1
    if renewals_so_far >= MAX_RENEWALS_PER_CHAIN:
        raise SeriousEventRefused(
            f"serious-event mode renewal chain reached its cap of "
            f"{MAX_RENEWALS_PER_CHAIN} renewals ({prior_count} episodes): "
            "stand down and perform a fresh review before activating anew"
        )
    proposed_expiry = _add_minutes_checked(now_utc, ttl)
    cumulative = proposed_expiry - root_utc
    if cumulative > timedelta(minutes=MAX_CHAIN_DURATION_MINUTES):
        raise SeriousEventRefused(
            f"renewed serious-event mode chain would span {cumulative} from "
            f"root activation {root_utc.isoformat()}, exceeding the bounded "
            f"{MAX_CHAIN_DURATION_MINUTES}-minute cumulative ceiling"
        )


# ── Pure classification, scope, channel posture, and scheduling ─────────────

def classify_notice_lane(
    *,
    urgency: str | None,
    safety_adjacent: bool,
    harm_correction: bool = False,
    claim_serious_event: bool = False,
) -> str:
    """Classify a notice as `serious_event` or `ordinary` with anti-smuggling.

    Only `urgent`/`critical`, `safety_adjacent=True`, or `harm_correction=True`
    notices qualify for the serious-event lane. An ordinary notice (`routine`,
    `elevated` without safety/harm flags, or unclassified without safety/harm
    flags) stays `ordinary` — and explicitly claiming serious-event privilege on
    an ordinary notice is refused loudly.
    """
    if urgency is not None:
        if type(urgency) is not str:
            raise SeriousEventError(
                f"urgency must be a string or None, got {type(urgency).__name__}"
            )
        if urgency not in VALID_URGENCIES:
            raise SeriousEventError(
                f"unknown urgency {urgency!r}; expected one of "
                f"{sorted(VALID_URGENCIES)} or None"
            )
    is_safety = _require_bool(safety_adjacent, name="safety_adjacent")
    is_harm = _require_bool(harm_correction, name="harm_correction")
    claims = _require_bool(claim_serious_event, name="claim_serious_event")

    is_serious = is_harm or is_safety or urgency in SERIOUS_EVENT_URGENCIES
    if is_serious:
        return LANE_SERIOUS_EVENT
    if claims:
        raise SeriousEventRefused(
            f"ordinary notice (urgency={urgency!r}, safety_adjacent={is_safety}, "
            f"harm_correction={is_harm}) cannot claim serious-event mode "
            "privileges — ordinary notices stay strictly bounded"
        )
    return LANE_ORDINARY


def is_mode_active_for_notice(
    mode: SeriousEventEpisode | None,
    *,
    tenant_id: str,
    now: datetime,
    notice_zone: str | None = None,
) -> bool:
    """True iff `mode` is live for `tenant_id` at `now` and covers `notice_zone`."""
    tid = _validate_uuid(tenant_id, name="tenant_id")
    now_utc = require_aware_utc(now)
    zone = validate_scope_zone(notice_zone)
    if mode is None:
        return False
    ep = _assert_valid_episode(mode, name="mode")
    if _canonical(ep.tenant_id) != _canonical(tid):
        return False
    if not ep.is_live_at(now_utc):
        return False
    if ep.scope_zone is not None:
        if ep.scope_zone.casefold() in RESERVED_SCOPE_ZONES:
            return False
        if zone != ep.scope_zone:
            return False
    return True


def _live_modes_ordered(
    mode: SeriousEventEpisode | Sequence[SeriousEventEpisode] | None,
    *,
    tenant_id: str,
    now_utc: datetime,
) -> tuple[SeriousEventEpisode, ...]:
    """Normalize one or many episodes into live, tenant-matching episodes with
    campus-wide (`scope_zone is None`) taking strict precedence.
    """
    if mode is None:
        return ()
    if type(mode) is SeriousEventEpisode:
        candidates: Sequence[SeriousEventEpisode] = (mode,)
    elif not _is_exact_collection(mode):
        raise SeriousEventError(
            "mode must be None, an exact SeriousEventEpisode, or an exact "
            "list/tuple/set/frozenset of exact SeriousEventEpisode"
        )
    else:
        candidates = tuple(mode)
    live_raw: list[SeriousEventEpisode] = []
    for raw_ep in candidates:
        ep = _assert_valid_episode(raw_ep, name="mode entry")
        if (
            ep.scope_zone is not None
            and ep.scope_zone.casefold() in RESERVED_SCOPE_ZONES
        ):
            continue
        if _canonical(ep.tenant_id) == _canonical(tenant_id) and ep.is_live_at(now_utc):
            live_raw.append(ep)
    live_raw.sort(
        key=lambda ep: (
            ep.scope_zone is not None,
            "" if ep.scope_zone is None else ep.scope_zone,
            _UTC_MAX - ep.activated_at,
            _canonical(ep.mode_id),
        )
    )
    deduped: list[SeriousEventEpisode] = []
    seen_mode_ids: set[str] = set()
    for ep in live_raw:
        canon_mid = _canonical(ep.mode_id)
        if canon_mid in seen_mode_ids:
            continue
        seen_mode_ids.add(canon_mid)
        deduped.append(ep)
    return tuple(deduped)


def _matching_mode_for_zone(
    live_modes: tuple[SeriousEventEpisode, ...],
    *,
    tenant_id: str,
    now_utc: datetime,
    notice_zone: str | None,
) -> SeriousEventEpisode | None:
    """Return the highest-precedence live mode covering `notice_zone`
    (campus-wide takes strict precedence over zoned).
    """
    for ep in live_modes:
        if is_mode_active_for_notice(
            ep, tenant_id=tenant_id, now=now_utc, notice_zone=notice_zone
        ):
            return ep
    return None


def plan_channels_under_mode(
    *,
    urgency: str | None,
    safety_adjacent: bool,
    harm_correction: bool = False,
    channels: Sequence[str],
    tenant_timezone: str | None,
    quiet_hours: dict,
    cascade_window_minutes: int,
    now: datetime,
    mode: SeriousEventEpisode | Sequence[SeriousEventEpisode] | None = None,
    tenant_id: str,
    notice_zone: str | None = None,
    claim_serious_event: bool = False,
    global_frozen: bool = False,
    tenant_frozen: bool = False,
    recipient_count: int | None = None,
    blast_radius_cap: int = DEFAULT_BLAST_RADIUS_CAP,
    ordinary_cap: int = DEFAULT_ORDINARY_CAP,
    recipient_opted_out: bool = False,
    opted_out_channels: Iterable[str] | None = None,
    no_endpoint_channels: Iterable[str] | None = None,
    two_human_approval: bool = False,
    declaration_revoked: bool = False,
) -> SeriousEventDispatchPlan:
    """Compute notify-channel posture and channel plans under serious-event mode.

    Inviolable fences checked FIRST (fail-closed):
      1. Strict input types: booleans (`safety_adjacent`, `harm_correction`,
         `claim_serious_event`, `global_frozen`, `tenant_frozen`,
         `recipient_opted_out`), aware `now`, non-string valid `channels`,
         valid IANA `tenant_timezone`, naive ISO `quiet_hours`, non-negative
         `blast_radius_cap` (`>= 0`, honoring ratified `spine.send_policy`
         adjustments including stop-order `{"cap": 0}`), non-negative
         `ordinary_cap` / `cascade_window_minutes`, and valid `notice_zone`.
      2. Gate-6 send freeze (global OR tenant) -> always refused.
      3. Lane classification + anti-smuggling -> ordinary notice claiming
         serious-event privileges is refused.
      4. Recipient caps:
         - Ordinary notices stay strictly bounded (`<= min(blast_radius_cap, ordinary_cap)`).
         - Serious-event notices still obey E9.2's single-human `blast_radius_cap`.
      5. Member STOP / opt-out consent law (Founder Rulings Q-38 & R1,
         mirroring `notify/send.py::_consent_why`):
         - `harm_correction=True`: ALWAYS honors member STOP (`consent_suppressed=True`,
           `stop_override_granted=False`, all channels `refused=True`,
           `mode_applied=False`). R1: a harm correction never overrides STOP.
         - Ordinary notices (`routine`, `elevated` without `safety_adjacent`,
           or `None` without `safety_adjacent`): ALWAYS honor member STOP even
           under active serious-event mode. Serious-event mode NEVER widens
           STOP override to ordinary notices.
         - Life-safety notices (`not harm_correction` and
           (`safety_adjacent` or `urgency in ("urgent", "critical")`)) override
           routine opt-out (`consent_suppressed=False`,
           `stop_override_granted=True`) per Q-38 so evacuations always reach
           opted-out residents.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    now_utc = require_aware_utc(now)
    checked_channels = _validate_channels(channels)
    checked_stopped_set = _validate_opted_out_channels(opted_out_channels)
    checked_no_endpoint_set = _validate_channel_set(
        no_endpoint_channels, name="no_endpoint_channels"
    )
    if tenant_timezone is not None and type(tenant_timezone) is not str:
        raise SeriousEventError(
            "tenant_timezone must be None or a timezone string"
        )
    checked_qh = _validate_quiet_hours(quiet_hours)
    is_global_frozen = _require_bool(global_frozen, name="global_frozen")
    is_tenant_frozen = _require_bool(tenant_frozen, name="tenant_frozen")
    is_opted_out = _require_bool(recipient_opted_out, name="recipient_opted_out")
    is_safety = _require_bool(safety_adjacent, name="safety_adjacent")
    is_harm = _require_bool(harm_correction, name="harm_correction")
    claims = _require_bool(claim_serious_event, name="claim_serious_event")
    is_two_human = _require_bool(two_human_approval, name="two_human_approval")
    is_declaration_revoked = _require_bool(
        declaration_revoked, name="declaration_revoked"
    )
    zone = validate_scope_zone(notice_zone)
    checked_cap = _require_int_in_range(
        blast_radius_cap,
        name="blast_radius_cap",
        minimum=0,
    )
    checked_ord_cap = _require_int_in_range(
        ordinary_cap,
        name="ordinary_cap",
        minimum=0,
    )
    checked_cascade = _require_int_in_range(
        cascade_window_minutes,
        name="cascade_window_minutes",
        minimum=0,
    )

    if is_global_frozen or is_tenant_frozen:
        which = "GLOBAL" if is_global_frozen else "tenant"
        raise SeriousEventRefused(
            f"the {which} send freeze is active (Gate 6): serious-event mode "
            "never overrides an active send freeze"
        )

    lane = classify_notice_lane(
        urgency=urgency,
        safety_adjacent=is_safety,
        harm_correction=is_harm,
        claim_serious_event=claims,
    )

    # #2685: Mirror `cascade.plan_channels`: only validate `ZoneInfo(tenant_timezone)`
    # when quiet-hours local time is actually consulted (ordinary placed notices
    # that do not override quiet hours). Life-safety (`urgent`/`critical`/
    # `safety_adjacent`) and `harm_correction` notices never consult quiet hours,
    # so PostgreSQL 0075-valid non-IANA abbreviations ('EDT', 'PST', '-05', etc.)
    # must never crash or brick evacuations when serious-event mode is active.
    consults_quiet_hours = (
        not is_harm
        and not is_safety
        and urgency not in OVERRIDES_QUIET
        and urgency is not None
    )
    checked_tz = (
        _validate_tenant_timezone(tenant_timezone)
        if consults_quiet_hours
        else tenant_timezone
    )

    live_modes = _live_modes_ordered(mode, tenant_id=tid, now_utc=now_utc)
    in_scope_mode = _matching_mode_for_zone(
        live_modes, tenant_id=tid, now_utc=now_utc, notice_zone=zone
    )

    if recipient_count is not None:
        checked_recipient_count = _require_int_in_range(
            recipient_count, name="recipient_count", minimum=0
        )
        if lane == LANE_ORDINARY and in_scope_mode is not None:
            effective_ordinary_cap = (
                checked_ord_cap
                if is_two_human
                else min(checked_cap, checked_ord_cap)
            )
            if checked_recipient_count > effective_ordinary_cap:
                raise SeriousEventRefused(
                    f"ordinary notice recipient_count={checked_recipient_count} exceeds "
                    f"bounded ordinary cap {effective_ordinary_cap} — serious-event "
                    "mode never loosens ordinary notice bounds"
                )
        elif not is_two_human and checked_recipient_count > checked_cap:
            prefix = "ordinary notice " if lane == LANE_ORDINARY else ""
            raise SeriousEventRefused(
                f"{prefix}recipient_count={checked_recipient_count} exceeds E9.2 "
                f"blast_radius_cap {checked_cap}: serious-event mode never "
                "unilaterally bypasses the two-approver cap"
            )

    ordered_all = [c for c in CASCADE_ORDER if c in checked_channels]
    ordered_all += [c for c in checked_channels if c not in CASCADE_ORDER]

    # #2687: Mirror `notify/send.py::_consent_why` E10.6 / 0054 law BEFORE
    # `emergency_stop_override`: a member who irreversibly revoked their own
    # declaration (`declaration_revoked`) is unconditionally withheld even on
    # `urgent`/`critical`/`safety_adjacent` life-safety notices.
    if is_declaration_revoked:
        revoked_reason = (
            "suppressed by E10.6 declaration revocation (declaration_revoked — "
            "unconditionally withheld, never overridden by emergency STOP override)"
        )
        revoked_plans = tuple(
            ChannelPlan(ch, reason=revoked_reason, refused=True)
            for ch in ordered_all
        )
        return SeriousEventDispatchPlan(
            lane=lane,
            mode_applied=False,
            serious_event_mode_id=None,
            priority_rank=0 if lane == LANE_SERIOUS_EVENT else 1,
            channels=revoked_plans,
            consent_suppressed=True,
            stop_override_granted=False,
            audit_metadata={},
        )

    # Mirror `notify/send.py::_consent_why` (Founder Rulings Q-38 & R1),
    # applied PER CHANNEL so a single-channel STOP (e.g. SMS opted out while
    # email remains active) is never bypassed on ordinary or harm_correction notices:
    # - harm_correction ALWAYS honors STOP per channel (R1 veto)
    # - ordinary notices ALWAYS honor STOP per channel even under active serious-event mode
    # - urgent / critical / safety_adjacent (not harm_correction) override STOP (Q-38)
    unreachable_channels = checked_no_endpoint_set & frozenset(checked_channels)
    stopped_channels = (
        frozenset(checked_channels)
        if is_opted_out
        else (checked_stopped_set & frozenset(checked_channels))
    ) - unreachable_channels
    emergency_stop_override = (
        not is_harm and (is_safety or urgency in SERIOUS_EVENT_URGENCIES)
    )
    stop_override_granted = False
    suppressed_by_stop: frozenset[str] = frozenset()
    if stopped_channels:
        if emergency_stop_override:
            stop_override_granted = True
        else:
            suppressed_by_stop = stopped_channels

    stop_reason_msg = (
        "suppressed by member STOP / opt-out (R1: harm_correction never "
        "overrides STOP — hand to named human via restore-reach)"
        if is_harm
        else "suppressed by member STOP / opt-out (serious-event mode "
        "never overrides STOP for ordinary notices)"
    )

    no_endpoint_reason_msg = (
        "unreachable: no_endpoint (no active contact endpoint on this channel)"
    )
    deliverable_channels = [
        c
        for c in ordered_all
        if c not in suppressed_by_stop and c not in unreachable_channels
    ]

    if not deliverable_channels:
        refused_plans = tuple(
            ChannelPlan(
                ch,
                reason=(
                    stop_reason_msg
                    if ch in suppressed_by_stop
                    else no_endpoint_reason_msg
                ),
                refused=True,
            )
            for ch in ordered_all
        )
        return SeriousEventDispatchPlan(
            lane=lane,
            mode_applied=False,
            serious_event_mode_id=None,
            priority_rank=0 if lane == LANE_SERIOUS_EVENT else 1,
            channels=refused_plans,
            consent_suppressed=bool(suppressed_by_stop),
            stop_override_granted=False,
            audit_metadata={},
        )

    matched_mode = in_scope_mode if lane == LANE_SERIOUS_EVENT else None

    # Reuse the ONE ratified quiet-hours and cascade planner (`cascade.plan_channels`)
    # over ONLY the channels that are reachable and not suppressed by member STOP
    # (#905: first deliverable channel fires without waiting for a suppressed or
    # unreachable primary channel).
    try:
        planned_deliverable = {
            pl.channel: pl
            for pl in plan_channels(
                urgency=urgency,
                safety_adjacent=is_safety,
                harm_correction=is_harm,
                channels=deliverable_channels,
                tenant_timezone=checked_tz,
                quiet_hours=checked_qh,
                cascade_window_minutes=checked_cascade,
                now=now_utc,
            )
        }
    except OverflowError as exc:
        raise SeriousEventError(
            "channel schedule overflows datetime bounds "
            f"(cascade_window_minutes={checked_cascade})"
        ) from exc
    planned = tuple(
        ChannelPlan(ch, reason=stop_reason_msg, refused=True)
        if ch in suppressed_by_stop
        else (
            ChannelPlan(ch, reason=no_endpoint_reason_msg, refused=True)
            if ch in unreachable_channels
            else planned_deliverable[ch]
        )
        for ch in ordered_all
    )
    partial_stop = bool(suppressed_by_stop)

    if matched_mode is not None:
        audit: dict[str, object] = {
            "lane": LANE_SERIOUS_EVENT,
            "serious_event_mode_id": matched_mode.mode_id,
            "activated_by": matched_mode.activated_by,
            "scope_zone": matched_mode.scope_zone,
            "expires_at": matched_mode.expires_at.isoformat(),
            **({"stop_override_granted": True} if stop_override_granted else {}),
            **({"suppressed_channels": sorted(suppressed_by_stop)} if partial_stop else {}),
            **({"no_endpoint_channels": sorted(unreachable_channels)} if unreachable_channels else {}),
        }
        return SeriousEventDispatchPlan(
            lane=LANE_SERIOUS_EVENT,
            mode_applied=True,
            serious_event_mode_id=matched_mode.mode_id,
            priority_rank=0,
            channels=planned,
            consent_suppressed=partial_stop,
            stop_override_granted=stop_override_granted,
            audit_metadata=audit,
        )

    extra_audit: dict[str, object] = {}
    if stop_override_granted:
        extra_audit["stop_override_granted"] = True
    if partial_stop:
        extra_audit["suppressed_channels"] = sorted(suppressed_by_stop)
    if unreachable_channels:
        extra_audit["no_endpoint_channels"] = sorted(unreachable_channels)

    return SeriousEventDispatchPlan(
        lane=lane,
        mode_applied=False,
        serious_event_mode_id=None,
        priority_rank=0 if lane == LANE_SERIOUS_EVENT else 1,
        channels=planned,
        consent_suppressed=partial_stop,
        stop_override_granted=stop_override_granted,
        audit_metadata=extra_audit,
    )


def schedule_pending_notices(
    notices: Iterable[NoticeScheduleItem],
    *,
    mode: SeriousEventEpisode | Sequence[SeriousEventEpisode] | None = None,
    tenant_id: str,
    now: datetime,
    ordinary_max_per_beat: int = ORDINARY_MAX_PER_BEAT,
) -> ScheduledBatch:
    """Order pending notices with serious-event priority and scope-bounded
    ordinary throttling.

    When one or more serious-event modes are live for `(tenant_id, now)`:
      - In-scope serious-event notices are scheduled FIRST (ordered by
        `(created_at, notice_id)`).
      - In-scope ordinary notices (covered by a live campus-wide episode OR a
        live zoned episode matching `item.notice_zone`) are strictly capped to
        `ordinary_max_per_beat` per beat; excess in-scope ordinary notices are
        returned in `deferred_ordinary`.
      - Out-of-scope notices (ordinary OR serious-event in an UNRELATED zone
        when only zoned episode(s) are active) are NEVER throttled or deferred
        by an unrelated zone's emergency.
      - Campus-wide mode takes strict precedence over zoned episodes when both
        are live.
    When no serious-event mode is active:
      - Normal FIFO ordering by `(created_at, notice_id)` with `mode_applied=False`.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    now_utc = require_aware_utc(now)
    checked_ord_max = _require_int_in_range(
        ordinary_max_per_beat, name="ordinary_max_per_beat", minimum=0
    )

    if not _is_exact_collection(notices):
        raise SeriousEventError(
            "notices must be an exact list, tuple, set, or frozenset of "
            f"NoticeScheduleItem, got {type(notices).__name__}"
        )
    items = list(notices)
    classified: list[tuple[NoticeScheduleItem, str, datetime]] = []
    seen_notice_ids: set[str] = set()
    seen_outbox_ids: set[str] = set()
    for item in items:
        if type(item) is not NoticeScheduleItem:
            raise SeriousEventError(
                f"schedule item must be an exact NoticeScheduleItem, got {type(item).__name__}"
            )
        if getattr(item, "_nsi_seal", None) is not _NOTICE_ITEM_SEAL:
            raise SeriousEventError(
                "schedule item must be an initialized NoticeScheduleItem"
            )
        try:
            raw_notice_id = item.notice_id
            raw_outbox_id = item.outbox_id
            raw_recipient_count = item.recipient_count
            raw_created_at = item.created_at
            raw_notice_zone = item.notice_zone
            raw_urgency = item.urgency
            raw_safety_adjacent = item.safety_adjacent
            raw_harm_correction = item.harm_correction
            raw_claim_serious_event = item.claim_serious_event
        except AttributeError:
            raise SeriousEventError(
                "schedule item is missing required NoticeScheduleItem attributes"
            ) from None
        checked_nid = _validate_schedule_item_id(
            raw_notice_id, name="item.notice_id"
        )
        try:
            dedup_key = require_canonical_uuid(checked_nid, field="item.notice_id")
        except ValueError:
            dedup_key = checked_nid
        if dedup_key in seen_notice_ids:
            raise SeriousEventError(
                f"duplicate item.notice_id {checked_nid!r} in schedule batch"
            )
        seen_notice_ids.add(dedup_key)
        if raw_outbox_id is not None:
            checked_oid = _validate_schedule_item_id(
                raw_outbox_id, name="item.outbox_id"
            )
            try:
                oid_dedup_key = require_canonical_uuid(
                    checked_oid, field="item.outbox_id"
                )
            except ValueError:
                oid_dedup_key = checked_oid
            if oid_dedup_key in seen_outbox_ids:
                raise SeriousEventError(
                    f"duplicate item.outbox_id {checked_oid!r} in schedule batch"
                )
            seen_outbox_ids.add(oid_dedup_key)
        if raw_recipient_count is not None:
            if type(raw_recipient_count) is not int or raw_recipient_count < 0:
                raise SeriousEventError(
                    "item.recipient_count must be a non-negative exact int or None, "
                    f"got {type(raw_recipient_count).__name__}"
                )
        created_utc = require_aware_utc(raw_created_at, name="item.created_at")
        validate_scope_zone(raw_notice_zone)
        lane = classify_notice_lane(
            urgency=raw_urgency,
            safety_adjacent=raw_safety_adjacent,
            harm_correction=raw_harm_correction,
            claim_serious_event=raw_claim_serious_event,
        )
        classified.append((item, lane, created_utc))

    live_modes = _live_modes_ordered(mode, tenant_id=tid, now_utc=now_utc)
    if not live_modes:
        ordered = tuple(
            item
            for item, _lane, _created_utc in sorted(
                classified, key=lambda entry: (entry[2], entry[0].notice_id)
            )
        )
        return ScheduledBatch(
            scheduled=ordered,
            deferred_ordinary=(),
            mode_applied=False,
            serious_event_mode_id=None,
            active_mode_ids=(),
        )

    prioritized_serious: list[tuple[NoticeScheduleItem, datetime]] = []
    other_items: list[tuple[NoticeScheduleItem, str, SeriousEventEpisode | None, datetime]] = []
    matched_mode_ids: set[str] = set()
    for item, lane, created_utc in classified:
        matched_ep = _matching_mode_for_zone(
            live_modes,
            tenant_id=tid,
            now_utc=now_utc,
            notice_zone=item.notice_zone,
        )
        if matched_ep is not None:
            matched_mode_ids.add(matched_ep.mode_id)
        if lane == LANE_SERIOUS_EVENT and matched_ep is not None:
            prioritized_serious.append((item, created_utc))
        else:
            other_items.append((item, lane, matched_ep, created_utc))

    if not matched_mode_ids:
        # R2-5: Active zoned episode(s) matched zero pending items (or batch is
        # empty) — do not falsely report `mode_applied=True`.
        ordered = tuple(
            item
            for item, _lane, _created_utc in sorted(
                classified, key=lambda entry: (entry[2], entry[0].notice_id)
            )
        )
        return ScheduledBatch(
            scheduled=ordered,
            deferred_ordinary=(),
            mode_applied=False,
            serious_event_mode_id=None,
            active_mode_ids=tuple(ep.mode_id for ep in live_modes),
        )

    prioritized_serious.sort(key=lambda pair: (pair[1], pair[0].notice_id))
    other_items.sort(key=lambda entry: (entry[3], entry[0].notice_id))

    scheduled_tail: list[NoticeScheduleItem] = []
    deferred_ordinary: list[NoticeScheduleItem] = []
    # D3: Each matched episode maintains its own independent ordinary quota so
    # ordinary traffic in one zoned episode never starves another zone's quota.
    per_mode_ordinary_count: dict[str, int] = {}
    for item, lane, matched_ep, _created_utc in other_items:
        if lane == LANE_ORDINARY and matched_ep is not None:
            count = per_mode_ordinary_count.get(matched_ep.mode_id, 0)
            if count < checked_ord_max:
                scheduled_tail.append(item)
                per_mode_ordinary_count[matched_ep.mode_id] = count + 1
            else:
                deferred_ordinary.append(item)
        else:
            # Out-of-scope ordinary notices (unrelated zone) and out-of-scope
            # serious-event notices stay in chronological order without being
            # throttled or consuming any in-scope ordinary quota.
            scheduled_tail.append(item)

    # D3: Attribute `serious_event_mode_id` strictly to the highest-precedence
    # episode that ACTUALLY matched at least one item in this batch.
    matched_ordered = [ep for ep in live_modes if ep.mode_id in matched_mode_ids]
    primary = matched_ordered[0]
    return ScheduledBatch(
        scheduled=tuple([it for it, _ts in prioritized_serious] + scheduled_tail),
        deferred_ordinary=tuple(deferred_ordinary),
        mode_applied=True,
        serious_event_mode_id=primary.mode_id,
        active_mode_ids=tuple(ep.mode_id for ep in live_modes),
    )


# ── Role authority check (Founder Ruling 140) ───────────────────────────────

def _require_active_non_shield_on_cursor(
    cur,
    *,
    tenant_id: str,
    actor_ref: str,
) -> str:
    """Enforce Ruling-140 concurrency & isolation hardening via
    `roles.require_active_non_shield_operator()` (#2683, #3424):
      - `_validate_uuid(tenant_id)` + `assert_session_tenant(cur, tid)` BEFORE
        `_validate_actor_ref(actor_ref)`
      - `SHOW transaction_isolation == 'read committed'`
      - `SELECT o.active FROM spine.operators ... FOR SHARE`
      - `LOCK TABLE spine.operator_roles IN SHARE MODE`
      - shield-seat exclusion (`roles.SHIELD_SEATS`, Ruling 140)
      - active operator check (`o.active`)

    Translates shield/unknown/inactive actor refusals into
    `SeriousEventUnauthorized` while preserving `ValueError` for isolation-level
    and session-tenancy violations.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    assert_session_tenant(cur, tid)
    handle = _validate_actor_ref(actor_ref)
    try:
        roles.require_active_non_shield_operator(cur, tid, handle)
    except roles.ShieldSeatRefused as exc:
        raise SeriousEventUnauthorized(
            f"seat {handle!r} holds a shield role ({', '.join(EXCLUDED_ROLES)}) "
            "and is excluded from serious-event mode authority by Ruling 140"
        ) from exc
    except ValueError as exc:
        msg = str(exc)
        if "not a witnessed seat" in msg or "no longer active" in msg:
            raise SeriousEventUnauthorized(msg) from exc
        raise
    return handle


def _translate_check_violation(exc: CheckViolation) -> SeriousEventError:
    """Translate 0154 trigger `CheckViolation` into a clean domain error (#2683)."""
    msg = str(exc)
    lower = msg.lower()
    if "ruling 140" in lower or "shield" in lower or "approver authority" in lower:
        return SeriousEventUnauthorized(msg)
    return SeriousEventRefused(msg)


def _is_exact_tx_idle(status: object) -> bool:
    if _PgTransactionStatus is not None:
        return type(status) is _PgTransactionStatus and status is _PG_TX_IDLE
    return type(status) is int and status == 0


def _is_exact_tx_intrans(status: object) -> bool:
    if _PgTransactionStatus is not None:
        return type(status) is _PgTransactionStatus and status is _PG_TX_INTRANS
    return type(status) is int and status == 2


def _safe_tx_status_label(status: object) -> str:
    """Safe diagnostic label without calling `repr()`, `str()`, or
    `Enum.__repr__` (immune to `HostileRepr` and forged `int.__new__(TransactionStatus, 0)`)."""
    if _PgTransactionStatus is not None:
        if status is _PG_TX_IDLE:
            return "IDLE"
        if status is _PG_TX_INTRANS:
            return "INTRANS"
        if status is _PG_TX_ACTIVE:
            return "ACTIVE"
        if status is _PG_TX_INERROR:
            return "INERROR"
        if status is _PG_TX_UNKNOWN:
            return "UNKNOWN"
    if status is _MISSING:
        return "<missing>"
    if status is None:
        return "None"
    return f"<{type(status).__name__}>"


def _check_connection_health(
    conn,
    *,
    caller: str,
    require_idle_autocommit: bool = False,
    require_transaction: bool = False,
) -> tuple[str, object, object]:
    """Single-read fail-closed connection-health preflight shared across
    readers, authority checks, write mutators, and snapshot entries (#3624).

    Reads `closed`, `broken`, `autocommit`, `info`, and `transaction_status`
    at most ONCE (eliminating double-read TOCTOU) and returns
    `(state, autocommit, status)`:
      - `state == "idle"`: healthy open connection at exact `TransactionStatus.IDLE`
      - `state == "intrans"`: healthy open connection at exact `TransactionStatus.INTRANS`
      - `state == "minimal_stub"`: minimal offline test double lacking both
        `.info` and `.autocommit` (never admitted when `require_idle_autocommit`)
    """
    if conn is None:
        raise SeriousEventError(f"{caller} requires an open database connection")
    closed = getattr(conn, "closed", _MISSING)
    if closed is not _MISSING and closed is not False:
        raise SeriousEventError(f"{caller} requires an open connection")
    broken = getattr(conn, "broken", _MISSING)
    if broken is not _MISSING and broken is not False:
        raise SeriousEventError(f"{caller} refused: database connection is broken")
    autocommit = getattr(conn, "autocommit", _MISSING)
    if autocommit is not _MISSING and type(autocommit) is not bool:
        raise SeriousEventError(
            f"{caller} requires a boolean autocommit flag, got {type(autocommit).__name__}"
        )
    info = getattr(conn, "info", _MISSING)
    if info is None:
        raise SeriousEventError(
            f"{caller} refused: database connection info is unavailable"
        )
    if info is _MISSING:
        if autocommit is _MISSING:
            state = "minimal_stub"
            status: object = _MISSING
        else:
            raise SeriousEventError(
                f"{caller} refused: database connection info is unavailable"
            )
    else:
        if type(autocommit) is not bool:
            ac_label = (
                "missing"
                if autocommit is _MISSING
                else type(autocommit).__name__
            )
            raise SeriousEventError(
                f"{caller} requires a boolean autocommit flag when connection "
                f"info is present (got {ac_label})"
            )
        status = getattr(info, "transaction_status", _MISSING)
        if _is_exact_tx_idle(status):
            state = "idle"
        elif _is_exact_tx_intrans(status):
            state = "intrans"
        else:
            raise SeriousEventError(
                f"{caller} refused: unhealthy connection transaction_status="
                f"{_safe_tx_status_label(status)} (expected IDLE or INTRANS)"
            )

    if require_idle_autocommit:
        if autocommit is not True:
            ac_label = "missing" if autocommit is _MISSING else type(autocommit).__name__
            raise SeriousEventError(
                f"{caller} requires an IDLE autocommit connection before setting "
                f"REPEATABLE READ, READ ONLY (got autocommit of type {ac_label})"
            )
        if state != "idle":
            raise SeriousEventError(
                f"{caller} requires an IDLE autocommit connection before setting "
                f"REPEATABLE READ, READ ONLY (got transaction_status="
                f"{_safe_tx_status_label(status)})"
            )

    if not callable(getattr(conn, "cursor", None)):
        raise SeriousEventError(
            f"{caller} requires a connection with a callable cursor() method"
        )
    if (require_transaction or require_idle_autocommit) and not callable(
        getattr(conn, "transaction", None)
    ):
        raise SeriousEventError(
            f"{caller} requires a connection with a callable transaction() method"
        )
    return state, autocommit, status


def _require_idle_autocommit_connection(conn, *, caller: str) -> None:
    """Enforce an open, healthy, idle autocommit connection before issuing
    `SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY` (#2683, #3624).
    """
    _check_connection_health(
        conn,
        caller=caller,
        require_idle_autocommit=True,
        require_transaction=True,
    )


def _is_idle_connection(conn) -> bool:
    """True iff `conn` is a healthy open connection whose transaction status
    is exact IDLE (regardless of `autocommit`, #3133, #3624)."""
    if conn is None:
        return False
    if getattr(conn, "closed", False) is not False:
        return False
    if getattr(conn, "broken", False) is not False:
        return False
    info = getattr(conn, "info", None)
    if info is None:
        return False
    return _is_exact_tx_idle(getattr(info, "transaction_status", _MISSING))


def _is_non_autocommit_idle(conn) -> bool:
    """True iff `conn` is a healthy open IDLE connection with `autocommit=False`,
    so bare read helpers wrap in a read-only `conn.transaction()` and never
    leak dirty `INTRANS` (#3230, #3624)."""
    return getattr(conn, "autocommit", None) is False and _is_idle_connection(conn)


def _require_serious_event_authority(
    conn,
    *,
    tenant_id: str,
    actor_ref: str,
    scope_zone: str | None = None,
    allow_legacy_reserved: bool = False,
) -> str:
    tid = _validate_uuid(tenant_id, name="tenant_id")
    state, _autocommit, _status = _check_connection_health(
        conn, caller="require_serious_event_authority"
    )

    def _check() -> str:
        with conn.cursor() as cur:
            handle = _require_active_non_shield_on_cursor(
                cur, tenant_id=tid, actor_ref=actor_ref
            )
        zone = validate_scope_zone(
            scope_zone, allow_legacy_reserved=allow_legacy_reserved
        )
        for role in AUTHORIZED_ROLES:
            if roles.holds(conn, tenant_id=tid, handle=handle, role=role, zone=zone):
                return role
        scope_desc = f"zone {zone!r}" if zone is not None else "campus-wide scope"
        raise SeriousEventUnauthorized(
            f"seat {handle!r} does not hold active authority ({', '.join(AUTHORIZED_ROLES)}) "
            f"for {scope_desc}"
        )

    if state == "idle":
        if not callable(getattr(conn, "transaction", None)):
            raise SeriousEventError(
                "require_serious_event_authority requires a connection with a callable transaction() method"
            )
        with conn.transaction():
            return _check()
    return _check()


def require_serious_event_authority(
    conn,
    *,
    tenant_id: str,
    actor_ref: str,
    scope_zone: str | None = None,
) -> str:
    """Verify `actor_ref` is an active campus seat with `approver` authority
    for `scope_zone` via `roles.require_active_non_shield_operator()` (enforcing
    `READ COMMITTED`, `operators FOR SHARE`, `LOCK TABLE spine.operator_roles IN
    SHARE MODE`, and Ruling-140 shield-seat exclusion) followed by
    `packages.spine.roles.holds`.

    Opens a short transaction automatically whenever the connection is `IDLE`
    (regardless of `autocommit`) so `LOCK TABLE` never raises `25P01` and
    `autocommit=False, IDLE` never leaks `INTRANS` or table locks on success or
    refusal. Returns the matched role name (`"approver"`), or raises
    `SeriousEventUnauthorized` (or `ValueError` on isolation/tenancy violation).
    """
    return _require_serious_event_authority(
        conn,
        tenant_id=tenant_id,
        actor_ref=actor_ref,
        scope_zone=scope_zone,
        allow_legacy_reserved=False,
    )


def _require_any_serious_event_role(
    conn,
    *,
    tenant_id: str,
    actor_ref: str,
) -> str:
    """Verify `actor_ref` holds active `approver` authority (campus-wide or
    zoned) on `tenant_id` and is NOT a shield seat via
    `roles.require_active_non_shield_operator()` (Ruling 140 + READ COMMITTED +
    row/table locks) BEFORE looking up a `mode_id`, eliminating any unauthorized
    existence or scope-zone oracle.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    with conn.cursor() as cur:
        handle = _require_active_non_shield_on_cursor(
            cur, tenant_id=tid, actor_ref=actor_ref
        )
        cur.execute(
            "SELECT EXISTS ("
            "  SELECT 1 FROM spine.operator_roles r "
            "  JOIN spine.operators o "
            "    ON o.tenant_id = r.tenant_id AND o.handle = r.handle "
            "  WHERE r.tenant_id = %(t)s AND o.tenant_id = %(t)s "
            "    AND r.handle = %(h)s AND o.active "
            "    AND r.role = ANY(%(roles)s) "
            f"    AND r.handle NOT IN ({roles.SHIELD_SEATS})"
            ")",
            {"t": tid, "h": handle, "roles": list(AUTHORIZED_ROLES)},
        )
        if not cur.fetchone()[0]:
            raise SeriousEventUnauthorized(
                f"seat {handle!r} does not hold active serious-event authority "
                f"({', '.join(AUTHORIZED_ROLES)}; shield seats excluded by "
                "Ruling 140)"
            )
    return handle


# ── Proof-chain staging helper ──────────────────────────────────────────────

def _stage_serious_event_proof(
    cur,
    *,
    tenant_id: str,
    literal: str,
    actor: Mapping[str, str],
    payload: dict[str, object],
) -> None:
    """Stage a system-scoped (`card_id=NULL`) `degrade.*` proof-chain event in
    `spine.event_staging` inside the caller's PostgreSQL transaction (§5.7
    atomicity law; ARCHITECTURE.md:1444, 1455).
    """
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
        "VALUES (%s, NULL, %s, %s)",
        (tenant_id, literal, json.dumps({**payload, "_actor": dict(actor)})),
    )


# ── Durable PostgreSQL lifecycle & queries ──────────────────────────────────

_EPISODE_COLS = (
    "tenant_id, mode_id, activated_by, reason, scope_zone, activated_at, "
    "ttl_minutes, expires_at, ended_at, ended_reason, ended_by, "
    "end_reason_text, supersedes_mode_id"
)


def _row_to_episode(row) -> SeriousEventEpisode:
    return SeriousEventEpisode._from_persisted(
        tenant_id=_coerce_db_uuid(row[0], name="tenant_id"),
        mode_id=_coerce_db_uuid(row[1], name="mode_id"),
        activated_by=row[2],
        reason=row[3],
        scope_zone=row[4],
        activated_at=row[5],
        ttl_minutes=row[6],
        expires_at=row[7],
        ended_at=row[8],
        ended_reason=row[9],
        ended_by=row[10],
        end_reason_text=row[11],
        supersedes_mode_id=(
            _coerce_db_uuid(row[12], name="supersedes_mode_id")
            if row[12] is not None
            else None
        ),
    )


def activate_serious_event_mode(
    conn,
    *,
    tenant_id: str,
    actor_ref: str,
    reason: str,
    now: datetime,
    ttl_minutes: int = DEFAULT_TTL_MINUTES,
    scope_zone: str | None = None,
) -> SeriousEventEpisode:
    """Activate a bounded, auditable serious-event mode episode for
    `(tenant_id, scope_zone)`.

    Requires an active campus `approver` seat for `scope_zone` (shield seats
    refused under Ruling 140), an explicit visible reason, an aware causal
    `now` clock, and a strictly bounded TTL (`MIN_TTL_MINUTES..MAX_TTL_MINUTES`).

    Distinct zones and campus-wide scope can be live concurrently. If a
    previous episode for the SAME scope has already elapsed
    (`expires_at <= now`), it is closed once as `'expired'` (and sealed
    `degrade.exited`) in the same transaction before inserting and sealing
    (`degrade.entered`) the new episode. If a previous episode for the SAME
    scope is still live (`now < expires_at`), this refuses loudly.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    _check_connection_health(
        conn, caller="activate_serious_event_mode", require_transaction=True
    )
    zone: str | None = None

    try:
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tid)
            actor = _validate_actor_ref(actor_ref)
            require_serious_event_authority(
                conn, tenant_id=tid, actor_ref=actor, scope_zone=scope_zone
            )
            zone = validate_scope_zone(scope_zone)
            checked_reason = validate_serious_event_reason(reason)
            now_utc = require_aware_utc(now)
            ttl = validate_ttl_minutes(ttl_minutes)
            expires_at = _add_minutes_checked(now_utc, ttl)
            cur.execute(
                f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
                "WHERE tenant_id = %s AND ended_at IS NULL "
                "  AND scope_zone IS NOT DISTINCT FROM %s FOR UPDATE",
                (tid, zone),
            )
            live_row = cur.fetchone()
            if live_row is not None:
                existing = _row_to_episode(live_row)
                if now_utc < existing.expires_at.astimezone(timezone.utc):
                    raise SeriousEventRefused(
                        f"serious-event mode {existing.mode_id!r} is already live "
                        f"for scope {zone or 'campus'!r} until "
                        f"{existing.expires_at.isoformat()} — stand it down "
                        "or renew it explicitly instead of overwriting"
                    )
                cur.execute(
                    "UPDATE spine.serious_event_modes "
                    "SET ended_at = expires_at, ended_reason = 'expired', "
                    "    ended_by = NULL, end_reason_text = NULL "
                    "WHERE tenant_id = %s AND mode_id = %s AND ended_at IS NULL",
                    (tid, existing.mode_id),
                )
                _stage_serious_event_proof(
                    cur,
                    tenant_id=tid,
                    literal="degrade.exited",
                    actor=_SYSTEM_ACTOR,
                    payload={
                        "mode": "serious_event",
                        "action": "expired",
                        "mode_id": existing.mode_id,
                        "scope": existing.scope_zone or "campus",
                        "scope_zone": existing.scope_zone,
                        "ended_reason": "expired",
                        "window": {
                            "activated_at": existing.activated_at.astimezone(timezone.utc).isoformat(),
                            "expires_at": existing.expires_at.astimezone(timezone.utc).isoformat(),
                            "ended_at": existing.expires_at.astimezone(timezone.utc).isoformat(),
                            "ttl_minutes": existing.ttl_minutes,
                        },
                    },
                )
            cur.execute(
                "INSERT INTO spine.serious_event_modes "
                "(tenant_id, activated_by, reason, scope_zone, activated_at, "
                " ttl_minutes, expires_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s) "
                f"RETURNING {_EPISODE_COLS}",
                (tid, actor, checked_reason, zone, now_utc, ttl, expires_at),
            )
            episode = _row_to_episode(cur.fetchone())
            _stage_serious_event_proof(
                cur,
                tenant_id=tid,
                literal="degrade.entered",
                actor=_human_actor(actor),
                payload={
                    "mode": "serious_event",
                    "action": "activated",
                    "mode_id": episode.mode_id,
                    "scope": episode.scope_zone or "campus",
                    "scope_zone": episode.scope_zone,
                    "reason": episode.reason,
                    "window": {
                        "activated_at": now_utc.isoformat(),
                        "expires_at": expires_at.isoformat(),
                        "ttl_minutes": ttl,
                    },
                },
            )
            return episode
    except UniqueViolation as exc:
        raise SeriousEventRefused(
            f"another live serious-event mode episode was concurrently activated "
            f"for scope {zone or 'campus'!r}"
        ) from exc
    except CheckViolation as exc:
        raise _translate_check_violation(exc) from exc


def renew_serious_event_mode(
    conn,
    *,
    tenant_id: str,
    mode_id: str,
    actor_ref: str,
    reason: str,
    now: datetime,
    ttl_minutes: int = DEFAULT_TTL_MINUTES,
) -> SeriousEventEpisode:
    """Explicitly renew a currently-live serious-event mode episode.

    Ends the live episode once (`ended_reason='renewed'`), appends a new
    bounded episode linked via `supersedes_mode_id`, and stages `degrade.exited`
    + `degrade.entered` proof events in one atomic transaction.
    Enforces strictly positive elapsed time (`now > activated_at`), at most
    `MAX_RENEWALS_PER_CHAIN` renewals, and at most `MAX_CHAIN_DURATION_MINUTES`
    cumulative duration from the root activation.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    _check_connection_health(
        conn, caller="renew_serious_event_mode", require_transaction=True
    )
    mid = ""

    try:
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tid)
            actor = _validate_actor_ref(actor_ref)
            _require_any_serious_event_role(
                conn, tenant_id=tid, actor_ref=actor
            )
            mid = _validate_uuid(mode_id, name="mode_id")
            checked_reason = validate_serious_event_reason(reason)
            now_utc = require_aware_utc(now)
            ttl = validate_ttl_minutes(ttl_minutes)
            expires_at = _add_minutes_checked(now_utc, ttl)
            cur.execute(
                f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
                "WHERE tenant_id = %s AND mode_id = %s FOR UPDATE",
                (tid, mid),
            )
            row = cur.fetchone()
            if row is None:
                raise SeriousEventNotFound(_FLAT_MISS_SERIOUS_EVENT)
            existing = _row_to_episode(row)
            try:
                if (
                    existing.scope_zone is not None
                    and existing.scope_zone.casefold() in RESERVED_SCOPE_ZONES
                ):
                    _require_serious_event_authority(
                        conn,
                        tenant_id=tid,
                        actor_ref=actor,
                        scope_zone=existing.scope_zone,
                        allow_legacy_reserved=True,
                    )
                else:
                    require_serious_event_authority(
                        conn,
                        tenant_id=tid,
                        actor_ref=actor,
                        scope_zone=existing.scope_zone,
                    )
            except SeriousEventUnauthorized:
                raise SeriousEventNotFound(_FLAT_MISS_SERIOUS_EVENT) from None
            if (
                existing.scope_zone is not None
                and existing.scope_zone.casefold() in RESERVED_SCOPE_ZONES
            ):
                raise SeriousEventRefused(
                    f"serious-event mode {mid!r} carries legacy reserved scope_zone "
                    f"{existing.scope_zone!r} and cannot be renewed — stand it down "
                    "and activate a fresh episode with scope_zone=None (campus-wide) "
                    "or a valid non-reserved zone"
                )
            if existing.ended_at is not None:
                raise SeriousEventRefused(
                    f"serious-event mode {mid!r} already ended ({existing.ended_reason}) "
                    "and cannot be renewed"
                )
            if now_utc >= existing.expires_at.astimezone(timezone.utc):
                raise SeriousEventRefused(
                    f"serious-event mode {mid!r} already expired at "
                    f"{existing.expires_at.isoformat()} — activate a new episode instead"
                )
            if existing.supersedes_mode_id is None:
                chain_count = 1
                root_activated_at = existing.activated_at
            else:
                cur.execute(
                    "WITH RECURSIVE chain AS ("
                    "  SELECT tenant_id, mode_id, supersedes_mode_id, activated_at, 1 AS depth "
                    "  FROM spine.serious_event_modes "
                    "  WHERE tenant_id = %s AND mode_id = %s "
                    "  UNION ALL "
                    "  SELECT m.tenant_id, m.mode_id, m.supersedes_mode_id, m.activated_at, "
                    "         c.depth + 1 "
                    "  FROM spine.serious_event_modes m "
                    "  JOIN chain c "
                    "    ON m.tenant_id = c.tenant_id "
                    "   AND m.mode_id = c.supersedes_mode_id "
                    "  WHERE m.tenant_id = %s AND c.depth < %s"
                    ") "
                    "SELECT count(*), min(activated_at) FROM chain",
                    (tid, mid, tid, MAX_RENEWALS_PER_CHAIN + 2),
                )
                chain_count, root_activated_at = cur.fetchone()
            validate_renewal_chain(
                prior_episode_count=int(chain_count),
                root_activated_at=root_activated_at,
                existing_activated_at=existing.activated_at,
                now=now_utc,
                ttl_minutes=ttl,
            )
            cur.execute(
                "UPDATE spine.serious_event_modes "
                "SET ended_at = %s, ended_reason = 'renewed', "
                "    ended_by = %s, end_reason_text = %s "
                "WHERE tenant_id = %s AND mode_id = %s AND ended_at IS NULL",
                (now_utc, actor, checked_reason, tid, mid),
            )
            if cur.rowcount != 1:
                raise SeriousEventRefused(
                    f"serious-event mode {mid!r} could not be renewed (no longer live)"
                )
            cur.execute(
                "INSERT INTO spine.serious_event_modes "
                "(tenant_id, activated_by, reason, scope_zone, activated_at, "
                " ttl_minutes, expires_at, supersedes_mode_id) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "
                f"RETURNING {_EPISODE_COLS}",
                (
                    tid,
                    actor,
                    checked_reason,
                    existing.scope_zone,
                    now_utc,
                    ttl,
                    expires_at,
                    mid,
                ),
            )
            renewed = _row_to_episode(cur.fetchone())
            human = _human_actor(actor)
            _stage_serious_event_proof(
                cur,
                tenant_id=tid,
                literal="degrade.exited",
                actor=human,
                payload={
                    "mode": "serious_event",
                    "action": "renewed",
                    "mode_id": existing.mode_id,
                    "superseded_by_mode_id": renewed.mode_id,
                    "scope": existing.scope_zone or "campus",
                    "scope_zone": existing.scope_zone,
                    "ended_reason": "renewed",
                    "reason": checked_reason,
                    "window": {
                        "activated_at": existing.activated_at.astimezone(timezone.utc).isoformat(),
                        "expires_at": existing.expires_at.astimezone(timezone.utc).isoformat(),
                        "ended_at": now_utc.isoformat(),
                        "ttl_minutes": existing.ttl_minutes,
                    },
                },
            )
            _stage_serious_event_proof(
                cur,
                tenant_id=tid,
                literal="degrade.entered",
                actor=human,
                payload={
                    "mode": "serious_event",
                    "action": "renewed",
                    "mode_id": renewed.mode_id,
                    "supersedes_mode_id": mid,
                    "scope": renewed.scope_zone or "campus",
                    "scope_zone": renewed.scope_zone,
                    "reason": checked_reason,
                    "window": {
                        "activated_at": now_utc.isoformat(),
                        "expires_at": expires_at.isoformat(),
                        "ttl_minutes": ttl,
                    },
                },
            )
            return renewed
    except UniqueViolation as exc:
        raise SeriousEventRefused(
            f"serious-event mode {mid!r} was concurrently renewed or superseded"
        ) from exc
    except CheckViolation as exc:
        raise _translate_check_violation(exc) from exc


def stand_down_serious_event_mode(
    conn,
    *,
    tenant_id: str,
    mode_id: str,
    actor_ref: str,
    reason: str,
    now: datetime,
) -> SeriousEventEpisode:
    """Explicitly stand down a currently-live serious-event mode early and
    stage its `degrade.exited` proof event atomically.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    _check_connection_health(
        conn, caller="stand_down_serious_event_mode", require_transaction=True
    )

    try:
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tid)
            actor = _validate_actor_ref(actor_ref)
            _require_any_serious_event_role(
                conn, tenant_id=tid, actor_ref=actor
            )
            mid = _validate_uuid(mode_id, name="mode_id")
            checked_reason = validate_serious_event_reason(reason)
            now_utc = require_aware_utc(now)
            cur.execute(
                f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
                "WHERE tenant_id = %s AND mode_id = %s FOR UPDATE",
                (tid, mid),
            )
            row = cur.fetchone()
            if row is None:
                raise SeriousEventNotFound(_FLAT_MISS_SERIOUS_EVENT)
            existing = _row_to_episode(row)
            try:
                if (
                    existing.scope_zone is not None
                    and existing.scope_zone.casefold() in RESERVED_SCOPE_ZONES
                ):
                    _require_serious_event_authority(
                        conn,
                        tenant_id=tid,
                        actor_ref=actor,
                        scope_zone=existing.scope_zone,
                        allow_legacy_reserved=True,
                    )
                else:
                    require_serious_event_authority(
                        conn,
                        tenant_id=tid,
                        actor_ref=actor,
                        scope_zone=existing.scope_zone,
                    )
            except SeriousEventUnauthorized:
                raise SeriousEventNotFound(_FLAT_MISS_SERIOUS_EVENT) from None
            if existing.ended_at is not None:
                raise SeriousEventRefused(
                    f"serious-event mode {mid!r} already ended ({existing.ended_reason})"
                )
            if now_utc < existing.activated_at.astimezone(timezone.utc):
                raise SeriousEventError(
                    f"stand-down clock {now_utc.isoformat()} precedes episode "
                    f"activated_at {existing.activated_at.isoformat()}"
                )
            if now_utc >= existing.expires_at.astimezone(timezone.utc):
                raise SeriousEventRefused(
                    f"serious-event mode {mid!r} already expired at "
                    f"{existing.expires_at.isoformat()}"
                )
            cur.execute(
                "UPDATE spine.serious_event_modes "
                "SET ended_at = %s, ended_reason = 'stood_down', "
                "    ended_by = %s, end_reason_text = %s "
                "WHERE tenant_id = %s AND mode_id = %s AND ended_at IS NULL "
                f"RETURNING {_EPISODE_COLS}",
                (now_utc, actor, checked_reason, tid, mid),
            )
            updated = cur.fetchone()
            if updated is None:
                raise SeriousEventRefused(
                    f"serious-event mode {mid!r} could not be stood down (no longer live)"
                )
            ended = _row_to_episode(updated)
            _stage_serious_event_proof(
                cur,
                tenant_id=tid,
                literal="degrade.exited",
                actor=_human_actor(actor),
                payload={
                    "mode": "serious_event",
                    "action": "stood_down",
                    "mode_id": ended.mode_id,
                    "scope": ended.scope_zone or "campus",
                    "scope_zone": ended.scope_zone,
                    "ended_reason": "stood_down",
                    "reason": checked_reason,
                    "window": {
                        "activated_at": ended.activated_at.astimezone(timezone.utc).isoformat(),
                        "expires_at": ended.expires_at.astimezone(timezone.utc).isoformat(),
                        "ended_at": now_utc.isoformat(),
                        "ttl_minutes": ended.ttl_minutes,
                    },
                },
            )
            return ended
    except CheckViolation as exc:
        raise _translate_check_violation(exc) from exc


def expire_serious_event_modes(
    conn,
    *,
    tenant_id: str,
    now: datetime,
) -> list[SeriousEventEpisode]:
    """Record auto-expiry (`ended_reason='expired'`) for elapsed open episodes
    and stage `degrade.exited` proof events in the same transaction.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    _check_connection_health(
        conn, caller="expire_serious_event_modes", require_transaction=True
    )

    try:
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tid)
            cur.execute("SHOW transaction_isolation")
            fetch_one = getattr(cur, "fetchone", None)
            if not callable(fetch_one):
                raise ValueError(
                    "expire_serious_event_modes requires READ COMMITTED "
                    "isolation (cursor cannot verify transaction_isolation)"
                )
            iso_row = fetch_one()
            isolation = (
                iso_row[0]
                if (type(iso_row) is tuple or type(iso_row) is list) and len(iso_row) >= 1
                else None
            )
            if type(isolation) is not str or isolation != "read committed":
                raise ValueError(
                    "expire_serious_event_modes requires READ COMMITTED "
                    f"isolation (got {type(isolation).__name__}) so concurrent "
                    "renewals or stand-downs cannot hide behind a stale snapshot"
                )
            now_utc = require_aware_utc(now)
            cur.execute(
                "UPDATE spine.serious_event_modes "
                "SET ended_at = expires_at, ended_reason = 'expired', "
                "    ended_by = NULL, end_reason_text = NULL "
                "WHERE tenant_id = %s AND ended_at IS NULL AND expires_at <= %s "
                f"RETURNING {_EPISODE_COLS}",
                (tid, now_utc),
            )
            expired = [_row_to_episode(row) for row in cur.fetchall()]
            expired.sort(
                key=lambda ep: (
                    ep.expires_at.astimezone(timezone.utc),
                    ep.activated_at.astimezone(timezone.utc),
                    ep.mode_id,
                )
            )
            for ep in expired:
                _stage_serious_event_proof(
                    cur,
                    tenant_id=tid,
                    literal="degrade.exited",
                    actor=_SYSTEM_ACTOR,
                    payload={
                        "mode": "serious_event",
                        "action": "expired",
                        "mode_id": ep.mode_id,
                        "scope": ep.scope_zone or "campus",
                        "scope_zone": ep.scope_zone,
                        "ended_reason": "expired",
                        "window": {
                            "activated_at": ep.activated_at.astimezone(timezone.utc).isoformat(),
                            "expires_at": ep.expires_at.astimezone(timezone.utc).isoformat(),
                            "ended_at": ep.expires_at.astimezone(timezone.utc).isoformat(),
                            "ttl_minutes": ep.ttl_minutes,
                        },
                    },
                )
            return expired
    except CheckViolation as exc:
        raise _translate_check_violation(exc) from exc


def _active_modes_on_cursor(
    cur,
    *,
    tenant_id: str,
    now_utc: datetime,
) -> list[SeriousEventEpisode]:
    tid = _validate_uuid(tenant_id, name="tenant_id")
    assert_session_tenant(cur, tid)
    now_checked = require_aware_utc(now_utc, name="now_utc")
    cur.execute(
        f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
        "WHERE tenant_id = %s AND ended_at IS NULL "
        "  AND activated_at <= %s AND expires_at > %s "
        "ORDER BY (scope_zone IS NOT NULL) ASC, scope_zone ASC NULLS FIRST, "
        "         activated_at DESC, mode_id DESC",
        (tid, now_checked, now_checked),
    )
    return [_row_to_episode(row) for row in cur.fetchall()]


def _active_mode_on_cursor(
    cur,
    *,
    tenant_id: str,
    now_utc: datetime,
    scope_zone: str | None = None,
) -> SeriousEventEpisode | None:
    tid = _validate_uuid(tenant_id, name="tenant_id")
    assert_session_tenant(cur, tid)
    now_checked = require_aware_utc(now_utc, name="now_utc")
    zone = validate_scope_zone(scope_zone)
    if zone is None:
        cur.execute(
            f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
            "WHERE tenant_id = %s AND ended_at IS NULL "
            "  AND scope_zone IS NULL "
            "  AND activated_at <= %s AND expires_at > %s "
            "ORDER BY activated_at DESC, mode_id DESC LIMIT 1",
            (tid, now_checked, now_checked),
        )
    else:
        cur.execute(
            f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
            "WHERE tenant_id = %s AND ended_at IS NULL "
            "  AND (scope_zone IS NULL OR scope_zone = %s) "
            "  AND activated_at <= %s AND expires_at > %s "
            "ORDER BY (scope_zone IS NOT NULL) ASC, activated_at DESC, mode_id DESC "
            "LIMIT 1",
            (tid, zone, now_checked, now_checked),
        )
    row = cur.fetchone()
    return _row_to_episode(row) if row is not None else None


#: Strict PostgreSQL UUID literal regex covering hyphenated, 32-hex, and
#: balanced braced forms (case-insensitive via `~*`) so short-circuit
#: `CASE WHEN ... THEN CAST(... AS uuid)` never raises on malformed JSONB.
_PG_UUID_RE = (
    r"^([0-9a-f]{32}"
    r"|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
    r"|\{[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\}"
    r"|\{[0-9a-f]{32}\})$"
)


def _active_mode_for_notice_on_cursor(
    cur,
    *,
    tenant_id: str,
    notice_id: str,
    now_utc: datetime,
    notice_zone: str | None = None,
    graph_release: str | None = None,
) -> SeriousEventEpisode | None:
    """Resolve the highest-precedence live serious-event mode covering
    `notice_id` (or explicit `notice_zone`) in ONE single query (one
    `fetchone()` after tenant assertion).

    Campus-wide (`scope_zone IS NULL`) takes strict precedence; otherwise the
    explicit `notice_zone` (when provided) or the notice's signed
    `impact_snapshots.seeds` are walked up spatial containment edges
    (`contains` reverse, `part_of`, `located_in`, cycle-safe, bounded depth 8)
    through the quarantined `graph.edges` view to match the nearest live zoned
    episode.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    assert_session_tenant(cur, tid)
    nid = _validate_uuid(notice_id, name="notice_id")
    now_checked = require_aware_utc(now_utc, name="now_utc")
    if notice_zone is not None:
        checked_zone = validate_scope_zone(notice_zone)
        cur.execute(
            "WITH RECURSIVE seed_snap AS ("
            "  SELECT s.graph_release_ref AS release_id "
            "  FROM spine.notices n "
            "  JOIN spine.approvals a "
            "    ON a.tenant_id = n.tenant_id "
            "   AND a.approval_id = n.approval_id "
            "   AND a.card_id = n.card_id "
            "   AND NOT (COALESCE(a.artifact, '{}'::jsonb) ? 'ride_back') "
            "  JOIN spine.impact_snapshots s "
            "    ON s.tenant_id = n.tenant_id "
            "   AND s.card_id = n.card_id "
            "   AND s.harm_correction = n.harm_correction "
            "   AND CASE "
            f"        WHEN btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n') ~* '{_PG_UUID_RE}' "
            "         THEN s.snapshot_id = CAST(btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n') AS uuid) "
            "         ELSE false "
            "       END "
            "  WHERE n.tenant_id = %(t)s AND n.notice_id = %(nid)s "
            "  LIMIT 1"
            "), "
            "anc AS ("
            "  SELECT COALESCE("
            "           (SELECT ss.release_id FROM seed_snap ss LIMIT 1), "
            "           %(release_id)s::text"
            "         ) AS release_id, "
            "         %(zone)s::text AS node_id, "
            "         0 AS depth, "
            "         ARRAY[%(zone)s::text] AS path "
            "  UNION ALL "
            "  SELECT anc.release_id, "
            "         CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END, "
            "         anc.depth + 1, "
            "         anc.path || CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END "
            "  FROM anc "
            "  JOIN graph.edges e "
            "    ON e.tenant_id = %(t)s "
            "   AND e.release_id = anc.release_id "
            "   AND ("
            "         (e.edge_type = 'contains' AND e.dst_node = anc.node_id) "
            "      OR (e.edge_type IN ('part_of', 'located_in') AND e.src_node = anc.node_id)"
            "   ) "
            "  WHERE anc.depth < 8 "
            "    AND NOT ("
            "      (CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END) = ANY(anc.path)"
            "    )"
            "), "
            "matched_zones AS ("
            "  SELECT node_id, min(depth) AS depth FROM anc GROUP BY node_id"
            ") "
            f"SELECT m.tenant_id, m.mode_id, m.activated_by, m.reason, m.scope_zone, "
            "       m.activated_at, m.ttl_minutes, m.expires_at, m.ended_at, "
            "       m.ended_reason, m.ended_by, m.end_reason_text, m.supersedes_mode_id "
            "FROM spine.serious_event_modes m "
            "LEFT JOIN matched_zones mz ON mz.node_id = m.scope_zone "
            "WHERE m.tenant_id = %(t)s "
            "  AND m.ended_at IS NULL "
            "  AND m.activated_at <= %(now)s "
            "  AND m.expires_at > %(now)s "
            "  AND ("
            "    m.scope_zone IS NULL "
            "    OR ("
            "      mz.node_id IS NOT NULL "
            "      AND lower(btrim(m.scope_zone)) <> ALL(%(reserved)s::text[])"
            "    )"
            "  ) "
            "ORDER BY (m.scope_zone IS NOT NULL) ASC, "
            "         COALESCE(mz.depth, 0) ASC, "
            "         m.scope_zone ASC NULLS FIRST, "
            "         m.activated_at DESC, "
            "         m.mode_id DESC "
            "LIMIT 1",
            {
                "t": tid,
                "nid": nid,
                "zone": checked_zone,
                "release_id": graph_release,
                "now": now_checked,
                "reserved": sorted(RESERVED_SCOPE_ZONES),
            },
        )
    else:
        cur.execute(
            "WITH RECURSIVE seed_snap AS ("
            "  SELECT s.graph_release_ref AS release_id, s.seeds "
            "  FROM spine.notices n "
            "  JOIN spine.approvals a "
            "    ON a.tenant_id = n.tenant_id "
            "   AND a.approval_id = n.approval_id "
            "   AND a.card_id = n.card_id "
            "   AND NOT (COALESCE(a.artifact, '{}'::jsonb) ? 'ride_back') "
            "  JOIN spine.impact_snapshots s "
            "    ON s.tenant_id = n.tenant_id "
            "   AND s.card_id = n.card_id "
            "   AND s.harm_correction = n.harm_correction "
            "   AND CASE "
            f"        WHEN btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n') ~* '{_PG_UUID_RE}' "
            "         THEN s.snapshot_id = CAST(btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n') AS uuid) "
            "         ELSE false "
            "       END "
            "  WHERE n.tenant_id = %(t)s AND n.notice_id = %(nid)s"
            "), "
            "anc AS ("
            "  SELECT ss.release_id, seed_node AS node_id, 0 AS depth, "
            "         ARRAY[seed_node] AS path "
            "  FROM seed_snap ss "
            "  CROSS JOIN LATERAL unnest(COALESCE(ss.seeds, ARRAY[]::text[])) AS seed_node "
            "  UNION ALL "
            "  SELECT anc.release_id, "
            "         CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END, "
            "         anc.depth + 1, "
            "         anc.path || CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END "
            "  FROM anc "
            "  JOIN graph.edges e "
            "    ON e.tenant_id = %(t)s "
            "   AND e.release_id = anc.release_id "
            "   AND ("
            "         (e.edge_type = 'contains' AND e.dst_node = anc.node_id) "
            "      OR (e.edge_type IN ('part_of', 'located_in') AND e.src_node = anc.node_id)"
            "   ) "
            "  WHERE anc.depth < 8 "
            "    AND NOT ("
            "      (CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END) = ANY(anc.path)"
            "    )"
            "), "
            "matched_zones AS ("
            "  SELECT node_id, min(depth) AS depth FROM anc GROUP BY node_id"
            ") "
            f"SELECT m.tenant_id, m.mode_id, m.activated_by, m.reason, m.scope_zone, "
            "       m.activated_at, m.ttl_minutes, m.expires_at, m.ended_at, "
            "       m.ended_reason, m.ended_by, m.end_reason_text, m.supersedes_mode_id "
            "FROM spine.serious_event_modes m "
            "LEFT JOIN matched_zones mz ON mz.node_id = m.scope_zone "
            "WHERE m.tenant_id = %(t)s "
            "  AND m.ended_at IS NULL "
            "  AND m.activated_at <= %(now)s "
            "  AND m.expires_at > %(now)s "
            "  AND ("
            "    m.scope_zone IS NULL "
            "    OR ("
            "      mz.node_id IS NOT NULL "
            "      AND lower(btrim(m.scope_zone)) <> ALL(%(reserved)s::text[])"
            "    )"
            "  ) "
            "ORDER BY (m.scope_zone IS NOT NULL) ASC, "
            "         COALESCE(mz.depth, 0) ASC, "
            "         m.scope_zone ASC NULLS FIRST, "
            "         m.activated_at DESC, "
            "         m.mode_id DESC "
            "LIMIT 1",
            {
                "t": tid,
                "nid": nid,
                "now": now_checked,
                "reserved": sorted(RESERVED_SCOPE_ZONES),
            },
        )
    row = cur.fetchone()
    return _row_to_episode(row) if row is not None else None


def _resolve_notice_zones_on_cursor(
    cur,
    *,
    tenant_id: str,
    notice_ids: Sequence[str],
    active_zones: Sequence[str],
) -> dict[str, str]:
    """Resolve each pending notice's nearest matching active `scope_zone` from
    its approval's signed `impact_snapshots.seeds` and spatial graph containment
    (`contains` reverse, `part_of`, `located_in`, cycle-safe, bounded depth 8).
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    assert_session_tenant(cur, tid)
    if not notice_ids or not active_zones:
        return {}
    checked_nids = [_validate_uuid(n, name="notice_id") for n in notice_ids]
    cur.execute(
        "WITH RECURSIVE seed_snap AS ("
        "  SELECT n.notice_id, s.graph_release_ref AS release_id, s.seeds "
        "  FROM spine.notices n "
        "  JOIN spine.approvals a "
        "    ON a.tenant_id = n.tenant_id "
        "   AND a.approval_id = n.approval_id "
        "   AND a.card_id = n.card_id "
        "   AND NOT (COALESCE(a.artifact, '{}'::jsonb) ? 'ride_back') "
        "  JOIN spine.impact_snapshots s "
        "    ON s.tenant_id = n.tenant_id "
        "   AND s.card_id = n.card_id "
        "   AND s.harm_correction = n.harm_correction "
        "   AND CASE "
        f"        WHEN btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n') ~* '{_PG_UUID_RE}' "
        "         THEN s.snapshot_id = CAST(btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n') AS uuid) "
        "         ELSE false "
        "       END "
        "  WHERE n.tenant_id = %(t)s "
        "    AND n.notice_id = ANY(%(nids)s::uuid[])"
        "), "
        "anc AS ("
        "  SELECT ss.notice_id, ss.release_id, seed_node AS node_id, 0 AS depth, "
        "         ARRAY[seed_node] AS path "
        "  FROM seed_snap ss "
        "  CROSS JOIN LATERAL unnest(COALESCE(ss.seeds, ARRAY[]::text[])) AS seed_node "
        "  UNION ALL "
        "  SELECT anc.notice_id, anc.release_id, "
        "         CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END, "
        "         anc.depth + 1, "
        "         anc.path || CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END "
        "  FROM anc "
        "  JOIN graph.edges e "
        "    ON e.tenant_id = %(t)s "
        "   AND e.release_id = anc.release_id "
        "   AND ("
        "         (e.edge_type = 'contains' AND e.dst_node = anc.node_id) "
        "      OR (e.edge_type IN ('part_of', 'located_in') AND e.src_node = anc.node_id)"
        "   ) "
        "  WHERE anc.depth < 8 "
        "    AND NOT ("
        "      (CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END) = ANY(anc.path)"
        "    )"
        ") "
        "SELECT DISTINCT ON (anc.notice_id) anc.notice_id, anc.node_id "
        "FROM anc "
        "WHERE anc.node_id = ANY(%(zones)s::text[]) "
        "ORDER BY anc.notice_id, anc.depth ASC, anc.node_id ASC",
        {"t": tid, "nids": checked_nids, "zones": list(active_zones)},
    )
    return {str(nid).lower(): zone for nid, zone in cur.fetchall()}


def _resolve_explicit_notice_zones_on_cursor(
    cur,
    *,
    tenant_id: str,
    explicit_zones: Mapping[str, str],
    active_zones: Sequence[str],
) -> dict[str, str]:
    """Walk quarantined `graph.edges` spatial containment (`contains` reverse,
    `part_of`, `located_in`, cycle-safe, bounded depth 8) from caller-supplied
    non-None `explicit_zones` (`notice_id -> zone`) using each notice's signed
    `impact_snapshots.graph_release_ref` so child zones (e.g. `bldg-aspen`)
    map to their nearest active ancestor `scope_zone` (e.g. `zone-north`, #3228).
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    assert_session_tenant(cur, tid)
    if not explicit_zones or not active_zones:
        return {}
    pairs = sorted(explicit_zones.items())
    nids = [_validate_uuid(nid, name="notice_id") for nid, _z in pairs]
    start_zones = [validate_scope_zone(z) for _nid, z in pairs]
    cur.execute(
        "WITH RECURSIVE explicit_inputs(notice_id, start_zone) AS ("
        "  SELECT unnest(%(nids)s::uuid[]), unnest(%(start_zones)s::text[])"
        "), "
        "seed_snap AS ("
        "  SELECT ei.notice_id, ei.start_zone, s.graph_release_ref AS release_id "
        "  FROM explicit_inputs ei "
        "  JOIN spine.notices n "
        "    ON n.tenant_id = %(t)s "
        "   AND n.notice_id = ei.notice_id "
        "  JOIN spine.approvals a "
        "    ON a.tenant_id = n.tenant_id "
        "   AND a.approval_id = n.approval_id "
        "   AND a.card_id = n.card_id "
        "   AND NOT (COALESCE(a.artifact, '{}'::jsonb) ? 'ride_back') "
        "  JOIN spine.impact_snapshots s "
        "    ON s.tenant_id = n.tenant_id "
        "   AND s.card_id = n.card_id "
        "   AND s.harm_correction = n.harm_correction "
        "   AND CASE "
        f"        WHEN btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n') ~* '{_PG_UUID_RE}' "
        "         THEN s.snapshot_id = CAST(btrim(a.artifact->>'snapshot_id', E' \\t\\r\\n') AS uuid) "
        "         ELSE false "
        "       END"
        "), "
        "anc AS ("
        "  SELECT ss.notice_id, ss.release_id, ss.start_zone AS node_id, 0 AS depth, "
        "         ARRAY[ss.start_zone] AS path "
        "  FROM seed_snap ss "
        "  UNION ALL "
        "  SELECT anc.notice_id, anc.release_id, "
        "         CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END, "
        "         anc.depth + 1, "
        "         anc.path || CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END "
        "  FROM anc "
        "  JOIN graph.edges e "
        "    ON e.tenant_id = %(t)s "
        "   AND e.release_id = anc.release_id "
        "   AND ("
        "         (e.edge_type = 'contains' AND e.dst_node = anc.node_id) "
        "      OR (e.edge_type IN ('part_of', 'located_in') AND e.src_node = anc.node_id)"
        "   ) "
        "  WHERE anc.depth < 8 "
        "    AND NOT ("
        "      (CASE WHEN e.edge_type = 'contains' THEN e.src_node ELSE e.dst_node END) = ANY(anc.path)"
        "    )"
        ") "
        "SELECT DISTINCT ON (anc.notice_id) anc.notice_id, anc.node_id "
        "FROM anc "
        "WHERE anc.node_id = ANY(%(zones)s::text[]) "
        "ORDER BY anc.notice_id, anc.depth ASC, anc.node_id ASC",
        {
            "t": tid,
            "nids": nids,
            "start_zones": start_zones,
            "zones": list(active_zones),
        },
    )
    return {str(nid).lower(): zone for nid, zone in cur.fetchall()}


def active_serious_event_modes(
    conn,
    *,
    tenant_id: str,
    now: datetime,
) -> list[SeriousEventEpisode]:
    """Return ALL currently live serious-event mode episodes for `tenant_id`
    at `now`, ordered with campus-wide (`scope_zone is None`) first.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    state, autocommit, _status = _check_connection_health(
        conn, caller="active_serious_event_modes"
    )

    def _read(cur) -> list[SeriousEventEpisode]:
        assert_session_tenant(cur, tid)
        now_utc = require_aware_utc(now)
        cur.execute(
            f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
            "WHERE tenant_id = %s AND ended_at IS NULL "
            "  AND activated_at <= %s AND expires_at > %s "
            "ORDER BY (scope_zone IS NOT NULL) ASC, scope_zone ASC NULLS FIRST, "
            "         activated_at DESC, mode_id DESC",
            (tid, now_utc, now_utc),
        )
        return [_row_to_episode(row) for row in cur.fetchall()]

    if state == "idle" and autocommit is False:
        if not callable(getattr(conn, "transaction", None)):
            raise SeriousEventError(
                "active_serious_event_modes requires a connection with a callable transaction() method"
            )
        with conn.transaction(), conn.cursor() as cur:
            cur.execute("SET TRANSACTION READ ONLY")
            return _read(cur)
    with conn.cursor() as cur:
        return _read(cur)


def active_serious_event_mode(
    conn,
    *,
    tenant_id: str,
    now: datetime,
    scope_zone: str | None = None,
) -> SeriousEventEpisode | None:
    """Return the highest-precedence live serious-event mode episode for
    `(tenant_id, scope_zone)` at `now`, or `None` if inactive, stood down, or
    expired (`now >= expires_at`).

    When `scope_zone` is supplied, a live campus-wide episode (`scope_zone IS
    NULL`) takes strict precedence over a live zoned episode. When `scope_zone`
    is `None`, only a live campus-wide episode matches.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    state, autocommit, _status = _check_connection_health(
        conn, caller="active_serious_event_mode"
    )

    def _read(cur) -> SeriousEventEpisode | None:
        assert_session_tenant(cur, tid)
        now_utc = require_aware_utc(now)
        zone = validate_scope_zone(scope_zone)
        if zone is None:
            cur.execute(
                f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
                "WHERE tenant_id = %s AND ended_at IS NULL "
                "  AND scope_zone IS NULL "
                "  AND activated_at <= %s AND expires_at > %s "
                "ORDER BY activated_at DESC, mode_id DESC LIMIT 1",
                (tid, now_utc, now_utc),
            )
        else:
            cur.execute(
                f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
                "WHERE tenant_id = %s AND ended_at IS NULL "
                "  AND (scope_zone IS NULL OR scope_zone = %s) "
                "  AND activated_at <= %s AND expires_at > %s "
                "ORDER BY (scope_zone IS NOT NULL) ASC, activated_at DESC, mode_id DESC "
                "LIMIT 1",
                (tid, zone, now_utc, now_utc),
            )
        row = cur.fetchone()
        return _row_to_episode(row) if row is not None else None

    if state == "idle" and autocommit is False:
        if not callable(getattr(conn, "transaction", None)):
            raise SeriousEventError(
                "active_serious_event_mode requires a connection with a callable transaction() method"
            )
        with conn.transaction(), conn.cursor() as cur:
            cur.execute("SET TRANSACTION READ ONLY")
            return _read(cur)
    with conn.cursor() as cur:
        return _read(cur)


def list_serious_event_episodes(
    conn,
    *,
    tenant_id: str,
    limit: int = 50,
) -> list[SeriousEventEpisode]:
    """Return the append-only audit trail of serious-event mode episodes for
    `tenant_id`, newest first.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    state, autocommit, _status = _check_connection_health(
        conn, caller="list_serious_event_episodes"
    )

    def _read(cur) -> list[SeriousEventEpisode]:
        assert_session_tenant(cur, tid)
        checked_limit = _require_int_in_range(
            limit, name="limit", minimum=1, maximum=500
        )
        cur.execute(
            f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
            "WHERE tenant_id = %s "
            "ORDER BY activated_at DESC, mode_id DESC LIMIT %s",
            (tid, checked_limit),
        )
        return [_row_to_episode(row) for row in cur.fetchall()]

    if state == "idle" and autocommit is False:
        if not callable(getattr(conn, "transaction", None)):
            raise SeriousEventError(
                "list_serious_event_episodes requires a connection with a callable transaction() method"
            )
        with conn.transaction(), conn.cursor() as cur:
            cur.execute("SET TRANSACTION READ ONLY")
            return _read(cur)
    with conn.cursor() as cur:
        return _read(cur)


# ── DB-backed notify posture & outbox prioritization ────────────────────────

def _extract_trace_reason_ref_groups(traces: object) -> list[tuple[str, ...]]:
    """Safely extract per-trace canonical UUID `reason_refs` tuples from impact
    snapshot JSONB, preserving trace boundaries so every individual `reason_ref`
    in every trace entry is verified against the database (#3227, #3423)."""
    if type(traces) is not list:
        raise SeriousEventRefused(
            "malformed impact snapshot inclusion_traces (expected non-empty list)"
        )
    if not traces:
        raise SeriousEventRefused(
            "sealed inclusion_traces is empty — refusing to evaluate consent "
            "posture on an empty or untraceable audience"
        )
    groups: list[tuple[str, ...]] = []
    for trace in traces:
        if type(trace) is not dict:
            raise SeriousEventRefused(
                "malformed inclusion_trace entry in impact snapshot (expected dict)"
            )
        raw_refs = trace.get("reason_refs")
        if (type(raw_refs) is not list and type(raw_refs) is not tuple) or not raw_refs:
            raise SeriousEventRefused(
                "each sealed inclusion_trace entry must carry at least one "
                "valid UUID reason_ref"
            )
        entry_refs: list[str] = []
        seen_in_entry: set[str] = set()
        for ref in raw_refs:
            if type(ref) is not str:
                raise SeriousEventRefused(
                    "malformed reason_ref entry in inclusion_traces (expected UUID string)"
                )
            try:
                canon = require_canonical_uuid(ref, field="reason_ref")
            except ValueError:
                raise SeriousEventRefused(
                    "malformed UUID in inclusion_traces reason_refs"
                ) from None
            if canon not in seen_in_entry:
                seen_in_entry.add(canon)
                entry_refs.append(canon)
        groups.append(tuple(entry_refs))
    return groups


def _extract_trace_reason_refs(traces: object) -> list[str]:
    """Safely extract deduplicated canonical UUID `reason_refs` from impact
    snapshot JSONB.

    Fails closed (`SeriousEventRefused`) on None, empty lists, malformed JSONB,
    or any trace entry carrying zero valid UUID `reason_refs` instead of
    silently dropping untraceable recipients (#3227, #3423).
    """
    groups = _extract_trace_reason_ref_groups(traces)
    return sorted({ref for group in groups for ref in group})


def _read_consent_and_reachability_on_cursor(
    cur,
    *,
    tenant_id: str,
    traces: object,
    channels: tuple[str, ...],
    member_ref: str | None = None,
    _strict_trace_cardinality: bool = True,
) -> tuple[frozenset[str], bool, frozenset[str]]:
    """Read live per-channel member consent and reachability
    (`spine.member_contacts` + `spine.channel_suppressions` + E10.6
    `spine.declared_dependencies` revocations, matching
    `notify/send.py::_signed_audience` & `_consent_why`) on the current
    snapshot cursor (#2687, #3134, #3423, #3424).

    Returns `(suppressed_channels, declaration_revoked, no_endpoint_channels)`:
      - When `declaration_revoked` is `True` (single-member `member_ref`
        withdrew their declaration, or 100% of signed `reason_refs` are
        revoked declarations), `suppressed_channels == frozenset(channels)`
        and MUST NEVER be overridden by emergency STOP override.
      - Otherwise `suppressed_channels` is the exact set of requested channels
        for which EVERY reachable evaluated member has an explicit opt-out
        (`opted_out=True`) or active endpoint suppression, and
        `no_endpoint_channels` is the set of requested channels with ZERO
        reachable non-blank endpoints when contact rows exist.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    assert_session_tenant(cur, tid)
    checked_member = _validate_member_ref(member_ref)
    trace_ref_groups = _extract_trace_reason_ref_groups(traces)
    reason_refs = sorted({ref for group in trace_ref_groups for ref in group})
    flat_trace_idx: list[int] = []
    flat_refs: list[str] = []
    for idx, group in enumerate(trace_ref_groups):
        for ref in group:
            flat_trace_idx.append(idx)
            flat_refs.append(ref)
    trace_check_failure_pred = (
        "NOT tc.all_refs_resolved OR tc.distinct_members <> 1"
        if _strict_trace_cardinality
        else "NOT tc.all_refs_resolved"
    )
    cur.execute(
        "SELECT member_ref, bool_or(is_live) AS is_live FROM ("
        "  WITH resolved AS ("
        "    SELECT membership_id AS ref_id, member_ref, true AS is_live "
        "    FROM spine.memberships "
        "    WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
        "    UNION ALL "
        "    SELECT dep_id AS ref_id, member_ref, (revoked_at IS NULL) AS is_live "
        "    FROM spine.declared_dependencies "
        "    WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[])"
        "  ), "
        "  trace_refs(trace_idx, ref_id) AS ("
        "    SELECT unnest(%s::int[]), unnest(%s::uuid[])"
        "  ), "
        "  trace_checks AS ("
        "    SELECT tr.trace_idx, "
        "           bool_and(r.ref_id IS NOT NULL) AS all_refs_resolved, "
        "           count(DISTINCT r.member_ref) AS distinct_members "
        "    FROM trace_refs tr "
        "    LEFT JOIN resolved r ON r.ref_id = tr.ref_id "
        "    GROUP BY tr.trace_idx"
        "  ) "
        "  SELECT r.member_ref, r.is_live "
        "  FROM resolved r "
        "  WHERE NOT EXISTS ("
        f"    SELECT 1 FROM trace_checks tc WHERE {trace_check_failure_pred}"
        "  )"
        ") audience "
        "GROUP BY member_ref "
        "ORDER BY member_ref",
        (tid, reason_refs, tid, reason_refs, flat_trace_idx, flat_refs),
    )
    raw_audience_rows = cur.fetchall()
    if not raw_audience_rows:
        raise SeriousEventRefused(
            "sealed inclusion_traces reason_refs resolved 0 audience members "
            f"for {len(trace_ref_groups)} signed trace entries (or carried an "
            "unresolved/inconsistent reason_ref) — refusing to evaluate consent "
            "posture on an unresolved audience"
        )

    member_live: dict[str, bool] = {}
    for row in raw_audience_rows:
        m = row[0]
        is_live = bool(row[1]) if len(row) > 1 else True
        member_live[m] = member_live.get(m, False) or is_live
    signed_people = sorted(member_live.keys())
    # Exact cardinality parity with notify/send.py:1046 (`len(signed_people) != len(traces)`).
    if _strict_trace_cardinality:
        if not signed_people or len(signed_people) != len(trace_ref_groups):
            raise SeriousEventRefused(
                f"sealed inclusion_traces sealed {len(trace_ref_groups)} trace "
                f"entries and the shield join resolved {len(signed_people)} "
                "distinct audience members — refusing to evaluate consent posture "
                "on an audience that does not match what the approver signed"
            )
    elif not signed_people or len(signed_people) < len(trace_ref_groups):
        raise SeriousEventRefused(
            f"sealed inclusion_traces sealed {len(trace_ref_groups)} trace "
            f"entries and the shield join resolved fewer audience members "
            f"({len(signed_people)}) — refusing to evaluate consent posture"
        )

    live_members = [m for m in signed_people if member_live[m]]
    withdrawn = {m for m in signed_people if not member_live[m]}

    if checked_member is not None:
        if checked_member not in signed_people:
            raise SeriousEventRefused(
                f"member_ref {checked_member!r} is not in this notice's signed audience"
            )
        if checked_member in withdrawn:
            return frozenset(channels), True, frozenset()
        members = [checked_member]
    else:
        if not live_members:
            return frozenset(channels), True, frozenset()
        members = live_members

    channel_list = list(channels)
    cur.execute(
        "SELECT member_ref, channel, endpoint, opted_out "
        "FROM spine.member_contacts "
        "WHERE tenant_id = %s AND channel = ANY(%s) "
        "  AND superseded_at IS NULL AND member_ref = ANY(%s)",
        (tid, channel_list, members),
    )
    contacts = {(m, c): (e, bool(o)) for m, c, e, o in cur.fetchall()}
    if not contacts:
        return frozenset(), False, frozenset(channels)

    endpoints = sorted({e for e, _ in contacts.values() if e is not None})
    suppressed_endpoints: set[tuple[str, str]] = set()
    if endpoints:
        cur.execute(
            "SELECT channel, endpoint FROM spine.channel_suppressions "
            "WHERE tenant_id = %s AND superseded_at IS NULL "
            "  AND suppressed AND channel = ANY(%s) AND endpoint = ANY(%s)",
            (tid, channel_list, endpoints),
        )
        suppressed_endpoints = {(c, e) for c, e in cur.fetchall()}

    suppressed_channels: set[str] = set()
    no_endpoint_channels: set[str] = set()
    for ch in channels:
        # Exclude `no_endpoint` members (missing row, None, empty, or blank
        # endpoint) from channel `ch`'s reachable set so a member with no
        # address on `ch` never masks another member's explicit STOP on `ch`,
        # and mark channels with zero reachable endpoints as non-deliverable.
        reachable_stopped = True
        any_reachable_on_ch = False
        for m in members:
            entry = contacts.get((m, ch))
            if entry is None:
                continue
            endpoint, opted_out = entry
            if _is_blank_endpoint(endpoint):
                continue
            any_reachable_on_ch = True
            if not (opted_out or (ch, endpoint) in suppressed_endpoints):
                reachable_stopped = False
                break
        if not any_reachable_on_ch:
            no_endpoint_channels.add(ch)
        elif reachable_stopped:
            suppressed_channels.add(ch)
    return frozenset(suppressed_channels), False, frozenset(no_endpoint_channels)


def _read_consent_posture_on_cursor(
    cur,
    *,
    tenant_id: str,
    traces: object,
    channels: tuple[str, ...],
    member_ref: str | None = None,
) -> tuple[frozenset[str], bool]:
    """Read live per-channel `(suppressed_channels, declaration_revoked)` on
    the current snapshot cursor (#2687, #3134)."""
    suppressed, declaration_revoked, _no_endpoint = (
        _read_consent_and_reachability_on_cursor(
            cur,
            tenant_id=tenant_id,
            traces=traces,
            channels=channels,
            member_ref=member_ref,
        )
    )
    return suppressed, declaration_revoked


def _read_suppressed_channels_on_cursor(
    cur,
    *,
    tenant_id: str,
    traces: object,
    channels: tuple[str, ...],
    member_ref: str | None = None,
) -> frozenset[str]:
    """Read live per-channel suppressed channels (including E10.6
    `declaration_revoked` unconditional withholding, #2687).

    Legacy test-only wrapper (production callers go through
    `evaluate_notice_dispatch_posture()` ->
    `_read_consent_and_reachability_on_cursor()` with strict per-trace
    1-member cardinality). Still enforces `_validate_uuid`,
    `assert_session_tenant`, and zero dangling/unresolved `reason_refs`."""
    suppressed, _declaration_revoked, _no_endpoint = (
        _read_consent_and_reachability_on_cursor(
            cur,
            tenant_id=tenant_id,
            traces=traces,
            channels=channels,
            member_ref=member_ref,
            _strict_trace_cardinality=False,
        )
    )
    return suppressed


def evaluate_notice_dispatch_posture(
    conn,
    *,
    tenant_id: str,
    notice_id: str,
    now: datetime,
    channels: Sequence[str] = ("sms", "email"),
    notice_zone: str | None = None,
    claim_serious_event: bool = False,
    ordinary_cap: int = DEFAULT_ORDINARY_CAP,
    member_ref: str | None = None,
) -> SeriousEventDispatchPlan:
    """Evaluate a stored notice's dispatch posture inside ONE consistent
    `REPEATABLE READ, READ ONLY` snapshot transaction against `dispatch`'s
    full authorization epoch fence (`n.state`, `n.expiry`, live
    `approval_tokens`, signed & newest audience snapshots, Gate-6 freezes,
    send policy, E9.2 blast-radius cap), real per-channel member consent,
    tenant timezone, and live serious-event mode (with campus-wide precedence).
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    _require_idle_autocommit_connection(
        conn, caller="evaluate_notice_dispatch_posture"
    )
    with conn.cursor() as cur:
        assert_session_tenant(cur, tid)
    nid = _validate_uuid(notice_id, name="notice_id")
    now_utc = require_aware_utc(now)
    checked_channels = _validate_channels(channels)
    zone = validate_scope_zone(notice_zone)
    claims = _require_bool(claim_serious_event, name="claim_serious_event")
    checked_ord_cap = _require_int_in_range(
        ordinary_cap, name="ordinary_cap", minimum=0
    )
    checked_member = _validate_member_ref(member_ref)

    from packages.spine.notify.dispatch import EpochStale, verify_epoch_on_cursor

    try:
        with conn.transaction(), conn.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            epoch = verify_epoch_on_cursor(
                cur, tenant_id=tid, notice_id=nid, now_utc=now_utc
            )
            cur.execute(
                "SELECT timezone FROM spine.tenants WHERE tenant_id = %s",
                (tid,),
            )
            trow = cur.fetchone()
            tenant_tz = trow[0] if trow is not None else None
            suppressed_channels, declaration_revoked, no_endpoint_channels = (
                _read_consent_and_reachability_on_cursor(
                    cur,
                    tenant_id=tid,
                    traces=epoch["inclusion_traces"],
                    channels=checked_channels,
                    member_ref=checked_member,
                )
            )
            mode = _active_mode_for_notice_on_cursor(
                cur,
                tenant_id=tid,
                notice_id=nid,
                now_utc=now_utc,
                notice_zone=zone,
                graph_release=epoch.get("graph_release"),
            )
            effective_zone = mode.scope_zone if mode is not None else zone
    except EpochStale as exc:
        raise SeriousEventRefused(str(exc)) from exc

    return plan_channels_under_mode(
        urgency=epoch["urgency"],
        safety_adjacent=epoch["safety_adjacent"],
        harm_correction=epoch["harm_correction"],
        channels=checked_channels,
        tenant_timezone=tenant_tz,
        quiet_hours=epoch["quiet_hours"],
        cascade_window_minutes=epoch["fallback_cascade_window"],
        now=now_utc,
        mode=mode,
        tenant_id=tid,
        notice_zone=effective_zone,
        claim_serious_event=claims,
        global_frozen=epoch["global_frozen"],
        tenant_frozen=epoch["tenant_frozen"],
        recipient_count=epoch["effective_recipient_count"],
        blast_radius_cap=epoch["blast_radius_cap"],
        ordinary_cap=checked_ord_cap,
        opted_out_channels=suppressed_channels,
        no_endpoint_channels=no_endpoint_channels,
        two_human_approval=epoch["two_human_approval"],
        declaration_revoked=declaration_revoked,
    )


def order_pending_outbox_items(
    conn,
    *,
    tenant_id: str,
    now: datetime,
    ordinary_max_per_beat: int = ORDINARY_MAX_PER_BEAT,
    notice_zones: dict[str, str | None] | None = None,
) -> ScheduledBatch:
    """Read pending `notice.dispatch` outbox items and ALL live serious-event
    modes for `tenant_id` in ONE `REPEATABLE READ, READ ONLY` snapshot
    transaction, using case-insensitive canonical UUID matching so uppercase
    UUID outbox payloads are never dropped.
    """
    from packages.spine.notify.aggregate_cap import (
        _SNAPSHOT_UUID,
        _outbox_cap_held_sql,
        _outbox_notice_uuid,
        is_two_human_approval,
    )
    from packages.spine.notify.dispatch import OUTBOX_TURN

    tid = _validate_uuid(tenant_id, name="tenant_id")
    _require_idle_autocommit_connection(
        conn, caller="order_pending_outbox_items"
    )
    with conn.cursor() as cur:
        assert_session_tenant(cur, tid)
    now_utc = require_aware_utc(now)
    checked_ord_max = _require_int_in_range(
        ordinary_max_per_beat, name="ordinary_max_per_beat", minimum=0
    )
    zones = _normalize_notice_zones(notice_zones)

    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        assert_session_tenant(cur, tid)
        cur.execute(
            "SELECT o.outbox_id, o.created_at, n.notice_id, n.urgency, "
            "       n.safety_adjacent, n.harm_correction, "
            f"       {_outbox_cap_held_sql('o')} AS cap_held, "
            "       a.approver_ref, a.artifact, "
            "       COALESCE(n.harm_correction AND s.harm_correction, FALSE) "
            "           AS verified_harm_correction, "
            "       EXISTS ("
            "           SELECT 1 FROM spine.outbox o_sib "
            "           WHERE o_sib.tenant_id = o.tenant_id "
            "             AND o_sib.side_effect_type = 'notice.dispatch' "
            "             AND o_sib.state <> 'dead_letter' "
            f"             AND {_outbox_notice_uuid('o_sib')} = n.notice_id "
            f"             AND {_outbox_cap_held_sql('o_sib')}"
            "       ) AS sibling_cap_held, "
            f"       {OUTBOX_TURN} AS turn "
            "FROM spine.outbox o "
            "JOIN spine.notices n "
            "  ON n.tenant_id = o.tenant_id "
            " AND CASE "
            f"      WHEN btrim(o.payload_ref->>'notice_id') ~* '{_PG_UUID_RE}' "
            "       THEN n.notice_id = CAST(btrim(o.payload_ref->>'notice_id') AS uuid) "
            "       ELSE false "
            "     END "
            "LEFT JOIN spine.approvals a "
            "  ON a.tenant_id = n.tenant_id "
            " AND a.approval_id = n.approval_id "
            " AND a.card_id = n.card_id "
            " AND NOT (COALESCE(a.artifact, '{}'::jsonb) ? 'ride_back') "
            "LEFT JOIN spine.impact_snapshots s "
            "  ON s.tenant_id = n.tenant_id "
            " AND s.card_id = n.card_id "
            f" AND s.snapshot_id = {_SNAPSHOT_UUID} "
            "WHERE o.tenant_id = %s "
            "  AND o.state = 'pending' "
            "  AND o.side_effect_type = 'notice.dispatch' "
            "  AND n.state = 'approved' "
            "  AND (n.expiry IS NULL OR n.expiry > %s) "
            "ORDER BY o.created_at, o.outbox_id",
            (tid, now_utc),
        )
        raw_rows = cur.fetchall()
        # Preserve sticky aggregate_cap_hold across duplicate case-variant rows
        # (0097 unique index is on raw text payload_ref->>'notice_id'): if ANY
        # pending or non-dead_letter sibling row for a canonical notice_id
        # carries an active single-signature hold (without 2-human approval or
        # verified harm_correction), exclude that notice completely; otherwise
        # keep the earliest (created_at, outbox_id) row as the canonical
        # representative and collect duplicate outbox rows so they are
        # propagated onto `deferred_ordinary` (without consuming
        # `ordinary_max_per_beat`) and never dispatched by worker.py (#3228).
        held_notice_ids: set[str] = set()
        for row in raw_rows:
            canon_nid = str(row[2]).lower()
            is_held_row = bool(row[6]) or (len(row) >= 11 and bool(row[10]))
            if (
                is_held_row
                and not is_two_human_approval(row[7], row[8])
                and not (len(row) >= 10 and row[9] is True)
            ):
                held_notice_ids.add(canon_nid)

        rows = []
        duplicate_rows = []
        seen_notice_ids: set[str] = set()
        for row in raw_rows:
            canon_nid = str(row[2]).lower()
            if canon_nid in held_notice_ids:
                continue
            if canon_nid in seen_notice_ids:
                duplicate_rows.append(row)
                continue
            seen_notice_ids.add(canon_nid)
            rows.append(row)
        modes = _active_modes_on_cursor(cur, tenant_id=tid, now_utc=now_utc)
        active_zones = [
            m.scope_zone
            for m in modes
            if m.scope_zone is not None
            and m.scope_zone.casefold() not in RESERVED_SCOPE_ZONES
        ]
        if rows and active_zones:
            active_zones_set = set(active_zones)
            unresolved_nids = [
                str(r[2])
                for r in rows
                if zones.get(str(r[2]).lower()) is None
            ]
            if unresolved_nids:
                resolved = _resolve_notice_zones_on_cursor(
                    cur,
                    tenant_id=tid,
                    notice_ids=unresolved_nids,
                    active_zones=active_zones,
                )
                for nid_lower, z in resolved.items():
                    zones[nid_lower] = z
            explicit_non_active = {
                str(r[2]).lower(): zones[str(r[2]).lower()]
                for r in rows
                if (
                    zones.get(str(r[2]).lower()) is not None
                    and zones[str(r[2]).lower()] not in active_zones_set
                )
            }
            if explicit_non_active:
                resolved_explicit = _resolve_explicit_notice_zones_on_cursor(
                    cur,
                    tenant_id=tid,
                    explicit_zones=explicit_non_active,
                    active_zones=active_zones,
                )
                for nid_lower, z in resolved_explicit.items():
                    zones[nid_lower] = z

    # THE TURN (`OUTBOX_TURN`) IS TAKEN AMONG EQUALS ONLY. The schedule below goes
    # by age across the ranks, so the places stay where age puts them, and each
    # one goes to the notice of that zone and rank whose turn it is.
    def equals(row):
        return zones.get(str(row[2]).lower()), row[3], row[4], row[5]

    places = sorted(rows, key=lambda row: (row[1], str(row[2])))
    by_turn: dict[tuple, list] = {}
    for row in sorted(places,
                      key=lambda row: row[11] if len(row) >= 12 else row[1]):
        by_turn.setdefault(equals(row), []).append(row)
    rows = [by_turn[equals(row)].pop(0) for row in places]
    items = [
        NoticeScheduleItem(
            notice_id=str(row[2]),
            outbox_id=str(row[0]),
            created_at=now_utc + timedelta(microseconds=place),
            urgency=row[3],
            safety_adjacent=bool(row[4]),
            harm_correction=bool(row[5]),
            notice_zone=zones.get(str(row[2]).lower()),
        )
        for place, row in enumerate(rows)
    ]
    batch = schedule_pending_notices(
        items,
        mode=modes,
        tenant_id=tid,
        now=now_utc,
        ordinary_max_per_beat=checked_ord_max,
    )
    if not duplicate_rows:
        return batch
    dup_items = tuple(
        NoticeScheduleItem(
            notice_id=str(row[2]),
            outbox_id=str(row[0]),
            created_at=row[1],
            urgency=row[3],
            safety_adjacent=bool(row[4]),
            harm_correction=bool(row[5]),
            notice_zone=zones.get(str(row[2]).lower()),
        )
        for row in duplicate_rows
    )
    # Only propagate suppressed duplicate outbox rows for notices whose
    # canonical representative is ALREADY in `batch.deferred_ordinary` when
    # `batch.mode_applied` is True, so worker.py:1040-1043 cannot bypass
    # `ordinary_max_per_beat` via a duplicate row while never placing urgent/
    # critical or mode_applied=False duplicates into `deferred_ordinary`
    # (#3228, P2-1). Every suppressed duplicate is recorded on
    # `suppressed_duplicates`.
    deferred_ordinary_nids = (
        {it.notice_id.lower() for it in batch.deferred_ordinary}
        if batch.mode_applied
        else set()
    )
    extra_deferred_ordinary = tuple(
        it for it in dup_items if it.notice_id.lower() in deferred_ordinary_nids
    )
    return ScheduledBatch(
        scheduled=batch.scheduled,
        deferred_ordinary=batch.deferred_ordinary + extra_deferred_ordinary,
        mode_applied=batch.mode_applied,
        serious_event_mode_id=batch.serious_event_mode_id,
        active_mode_ids=batch.active_mode_ids,
        suppressed_duplicates=dup_items,
    )
