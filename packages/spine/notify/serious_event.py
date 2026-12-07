"""Phase 3 [P1] Notify Channel Serious-Event Mode (3_Engineering.md §7 line 242).

"The notify channel: signed sends, caps, a kill switch, a serious-event mode" —
ordinary notices stay strictly bounded while serious-event / urgent life-safety
notices receive elevated channel posture within a bounded, human-authorized,
tenant-isolated, append-only window.

Design invariants (fail-closed by construction):
  1. Explicit, authorized, bounded lifecycle:
     - Activation, renewal, and early stand-down require an active campus seat
       holding `approver` or `shield_officer` authority for the requested scope
       (`packages.spine.roles.holds`), an explicit visible reason (rejecting
       control, bidi, variation-selector-only, Braille-blank-only, Hangul-filler,
       and invisible-only strings; stored verbatim without silent mutation), and
       a strictly bounded TTL (`MIN_TTL_MINUTES <= ttl_minutes <= MAX_TTL_MINUTES`,
       never permanent).
     - All clocks (`now`) are passed explicitly as timezone-aware datetimes;
       this module never reads any wall clock or SQL `now()`/`clock_timestamp()`.
     - Strict half-open active window: `activated_at <= now < expires_at`. At
       `now == expires_at` serious-event mode is immediately inactive.
     - Append-only durable audit history in `spine.serious_event_modes` (0153):
       activation fields are never rewritten; episodes are never deleted or
       truncated; ending an episode is a one-time causal transition
       (`ended_at >= activated_at`).
  2. Strict separation between serious-event notices and ordinary notices:
     - Only notices classed `urgent` / `critical`, `safety_adjacent=True`, or
       `harm_correction=True` are eligible for the `serious_event` lane.
     - Ordinary notices (`routine`, `elevated` without safety/harm flags, or
       unclassified without safety/harm flags) ALWAYS stay in the `ordinary`
       lane: quiet-hours holds, missing-timezone refusal (Q-31), cascade stagger,
       ordinary recipient caps, per-beat ordinary volume caps, and member STOP
       opt-out suppression are NEVER loosened while serious-event mode is active.
     - Attempting to smuggle an ordinary notice into serious-event privileges
       (`claim_serious_event=True`) is refused loudly (`SeriousEventRefused`).
  3. Inviolable Gate-6 & E9.2 restraints:
     - Active global or tenant send freeze (`notify.freeze.send_frozen`) ALWAYS
       refuses dispatch posture, even under active serious-event mode.
     - Serious-event mode NEVER overrides member STOP / opt-out suppression and
       NEVER unilaterally bypasses E9.2's single-human blast-radius cap (150).
     - Strictly tenant-isolated (`assert_session_tenant(cur, tenant_id)`,
       canonical UUID comparison, `WHERE tenant_id = %s`, `FORCE RLS`).
"""
from __future__ import annotations

import re
import unicodedata
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable, Sequence

from psycopg.errors import UniqueViolation

from packages.spine import roles
from packages.spine.notify.cascade import ChannelPlan, plan_channels
from packages.spine.notify.freeze import send_frozen
from packages.spine.reasons import has_visible_character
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

#: Maximum length of a recorded operational reason (matches 0083 / 0153).
MAX_REASON_LENGTH = 512

#: Default per-beat cap on ordinary notices scheduled during an active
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
AUTHORIZED_ROLES = ("approver", "shield_officer")

#: Ratified canon U4 urgency classes (`notify.compose.URGENCY_CLASSES`).
VALID_URGENCIES = frozenset({"routine", "elevated", "urgent", "critical"})

#: Urgencies that qualify directly for the serious-event lane.
SERIOUS_EVENT_URGENCIES = frozenset({"urgent", "critical"})

#: Shared printable ASCII name law (`0138`: `[!-~]{1,64}`), rejecting control
#: characters, DEL, whitespace, and non-ASCII lookalikes.
_ZONE_NAME_RE = re.compile(r"^[!-~]{1,64}$")
_ACTOR_NAME_RE = re.compile(r"^[!-~]{1,64}$")

#: Control / line-breaking characters refused anywhere in a reason (mirrors
#: `spine.is_visible_text` in 0107).
_CONTROL_OR_BREAK_RE = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]")

#: Bidirectional override / isolate / directional mark characters refused
#: anywhere in a reason to prevent Trojan-Source spoofing in audit logs.
_BIDI_RE = re.compile(r"[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]")

#: Invisible / blank-rendering non-C*/Z* code points that Python's
#: `str.isprintable()` admits as printable (`So`, `Mn`, `Lo`) yet render blank
#: to an operator reading the audit trail: variation selectors (BMP + supp.),
#: Braille Pattern Blank (U+2800), Hangul fillers, and invisible joiners.
_NON_VISIBLE_EXTRA = frozenset(
    {
        0x034F,  # COMBINING GRAPHEME JOINER
        0x17B4,  # KHMER VOWEL INHERENT AQ
        0x17B5,  # KHMER VOWEL INHERENT AA
        0x2800,  # BRAILLE PATTERN BLANK
        0x115F,  # HANGUL CHOSEONG FILLER
        0x1160,  # HANGUL JUNGSEONG FILLER
        0x3164,  # HANGUL FILLER
        0xFFA0,  # HALFWIDTH HANGUL FILLER
    }
    | set(range(0x180B, 0x1810))    # MONGOLIAN FREE VARIATION SELECTORS
    | set(range(0xFE00, 0xFE10))    # VARIATION SELECTORS 1..16
    | set(range(0xE0100, 0xE01F0))  # VARIATION SELECTORS SUPPLEMENT
)


class SeriousEventError(ValueError):
    """Base error for invalid or disallowed serious-event mode operations."""


class SeriousEventUnauthorized(SeriousEventError):
    """Raised when the acting seat lacks active campus authority for the scope."""


class SeriousEventRefused(SeriousEventError):
    """Raised when a serious-event operation or notice posture is refused fail-closed."""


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

    def is_live_at(self, now: datetime) -> bool:
        """True iff this episode has not ended and `activated_at <= now < expires_at`."""
        now_utc = require_aware_utc(now)
        if self.ended_at is not None:
            return False
        act_utc = require_aware_utc(self.activated_at, name="activated_at")
        exp_utc = require_aware_utc(self.expires_at, name="expires_at")
        return act_utc <= now_utc < exp_utc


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


@dataclass(frozen=True)
class ScheduledBatch:
    """Ordered dispatch batch plus ordinary items deferred by the per-beat bound."""

    scheduled: tuple[NoticeScheduleItem, ...]
    deferred_ordinary: tuple[NoticeScheduleItem, ...]
    mode_applied: bool
    serious_event_mode_id: str | None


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

def require_aware_utc(ts: datetime, *, name: str = "now") -> datetime:
    """Require a timezone-aware `datetime` and normalize to UTC."""
    if not isinstance(ts, datetime) or ts.tzinfo is None or ts.utcoffset() is None:
        raise SeriousEventError(
            f"{name} must be a timezone-aware datetime (wall-clock reads and "
            "naive timestamps are refused)"
        )
    return ts.astimezone(timezone.utc)


def _has_genuinely_visible_glyph(text: str) -> bool:
    for ch in text:
        if ch.isspace():
            continue
        if not ch.isprintable():
            continue
        cp = ord(ch)
        if cp in _NON_VISIBLE_EXTRA:
            continue
        cat = unicodedata.category(ch)
        if cat[0] in ("C", "Z"):
            continue
        return True
    return False


def validate_serious_event_reason(reason: str | None) -> str:
    """Validate an explicit operational reason and return it verbatim.

    Refuses None, non-strings, empty/whitespace, >512 chars, control/line-break
    characters, bidi override/isolate controls, and strings composed solely of
    invisible characters, variation selectors, Braille blanks, or Hangul fillers.
    Never silently rewrites or strips the operator's words.
    """
    if not isinstance(reason, str):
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
    if not has_visible_character(reason) or not _has_genuinely_visible_glyph(reason):
        raise SeriousEventError(
            "serious-event reason must contain at least one visible character "
            "(blank, invisible, variation-selector-only, and Braille-blank "
            "reasons are refused)"
        )
    return reason


def validate_ttl_minutes(ttl_minutes: object) -> int:
    """Enforce a strictly bounded integer TTL (`MIN_TTL_MINUTES`..`MAX_TTL_MINUTES`)."""
    if isinstance(ttl_minutes, bool) or not isinstance(ttl_minutes, int):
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


def validate_scope_zone(scope_zone: object) -> str | None:
    """Validate an optional zone name using 0138's shared `[!-~]{1,64}` law."""
    if scope_zone is None:
        return None
    if not isinstance(scope_zone, str) or not _ZONE_NAME_RE.fullmatch(scope_zone):
        raise SeriousEventError(
            "scope_zone must be None (campus-wide) or 1..64 printable ASCII "
            "non-whitespace characters"
        )
    return scope_zone


def _validate_actor_ref(actor_ref: object) -> str:
    if not isinstance(actor_ref, str) or not _ACTOR_NAME_RE.fullmatch(actor_ref):
        raise SeriousEventError(
            "actor_ref must be a valid named campus seat handle (1..64 "
            "printable ASCII non-whitespace characters)"
        )
    return actor_ref


def _validate_uuid(value: object, *, name: str) -> str:
    if not isinstance(value, str):
        raise SeriousEventError(f"{name} must be a UUID string")
    try:
        return str(uuid.UUID(value))
    except ValueError as exc:
        raise SeriousEventError(f"{name} is not a valid UUID: {value!r}") from exc


def _require_bool(value: object, *, name: str) -> bool:
    if not isinstance(value, bool):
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
    if isinstance(value, bool) or not isinstance(value, int):
        raise SeriousEventError(
            f"{name} must be an integer, got {type(value).__name__}"
        )
    if value < minimum or (maximum is not None and value > maximum):
        bound = f"{minimum}..{maximum}" if maximum is not None else f">= {minimum}"
        raise SeriousEventError(f"{name}={value} is outside allowed bounds ({bound})")
    return value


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
    proposed_expiry = now_utc + timedelta(minutes=ttl)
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
        if not isinstance(urgency, str):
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
    now_utc = require_aware_utc(now)
    zone = validate_scope_zone(notice_zone)
    if mode is None:
        return False
    if _canonical(mode.tenant_id) != _canonical(tenant_id):
        return False
    if not mode.is_live_at(now_utc):
        return False
    if mode.scope_zone is not None and zone != mode.scope_zone:
        return False
    return True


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
    mode: SeriousEventEpisode | None = None,
    tenant_id: str,
    notice_zone: str | None = None,
    claim_serious_event: bool = False,
    global_frozen: bool = False,
    tenant_frozen: bool = False,
    recipient_count: int | None = None,
    blast_radius_cap: int = DEFAULT_BLAST_RADIUS_CAP,
    ordinary_cap: int = DEFAULT_ORDINARY_CAP,
    recipient_opted_out: bool = False,
) -> SeriousEventDispatchPlan:
    """Compute notify-channel posture and channel plans under serious-event mode.

    Inviolable fences checked FIRST (fail-closed):
      1. Strict input types: booleans (`safety_adjacent`, `harm_correction`,
         `claim_serious_event`, `global_frozen`, `tenant_frozen`,
         `recipient_opted_out`), aware `now`, bounded `blast_radius_cap`
         (`1..150`), non-negative `ordinary_cap` / `cascade_window_minutes`,
         valid `quiet_hours` dict, and valid `notice_zone`.
      2. Gate-6 send freeze (global OR tenant) -> always refused.
      3. Lane classification + anti-smuggling -> ordinary notice claiming
         serious-event privileges is refused.
      4. Recipient caps:
         - Ordinary notices stay strictly bounded (`<= min(blast_radius_cap, ordinary_cap)`).
         - Serious-event notices still obey E9.2's single-human `blast_radius_cap`.
      5. Member STOP / opt-out consent suppression (Ruling R1 + 0153):
         - Whenever `recipient_opted_out` is True, unconditionally suppress ALL
           notices here (`consent_suppressed=True`, all channels `refused=True`,
           `mode_applied=False`, `stop_override_granted=False`), including
           `harm_correction=True` and serious-event notices. Serious-event mode
           never overrides member STOP opt-out.
    """
    now_utc = require_aware_utc(now)
    is_global_frozen = _require_bool(global_frozen, name="global_frozen")
    is_tenant_frozen = _require_bool(tenant_frozen, name="tenant_frozen")
    is_opted_out = _require_bool(recipient_opted_out, name="recipient_opted_out")
    is_safety = _require_bool(safety_adjacent, name="safety_adjacent")
    is_harm = _require_bool(harm_correction, name="harm_correction")
    claims = _require_bool(claim_serious_event, name="claim_serious_event")
    zone = validate_scope_zone(notice_zone)
    checked_cap = _require_int_in_range(
        blast_radius_cap,
        name="blast_radius_cap",
        minimum=1,
        maximum=DEFAULT_BLAST_RADIUS_CAP,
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
    if (
        not isinstance(quiet_hours, dict)
        or not isinstance(quiet_hours.get("start"), str)
        or not isinstance(quiet_hours.get("end"), str)
    ):
        raise SeriousEventError(
            "quiet_hours must be a dict with string 'start' and 'end' times"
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

    if recipient_count is not None:
        _require_int_in_range(recipient_count, name="recipient_count", minimum=0)
        if lane == LANE_ORDINARY:
            effective_ordinary_cap = min(checked_cap, checked_ord_cap)
            if recipient_count > effective_ordinary_cap:
                raise SeriousEventRefused(
                    f"ordinary notice recipient_count={recipient_count} exceeds "
                    f"bounded ordinary cap {effective_ordinary_cap} — serious-event "
                    "mode never loosens ordinary notice bounds"
                )
        elif recipient_count > checked_cap:
            raise SeriousEventRefused(
                f"recipient_count={recipient_count} exceeds E9.2 blast_radius_cap "
                f"{checked_cap}: serious-event mode never unilaterally "
                "bypasses the two-approver cap"
            )

    if is_opted_out:
        suppressed_plans = tuple(
            ChannelPlan(
                ch,
                reason="suppressed by member STOP / opt-out (serious-event mode never overrides STOP)",
                refused=True,
            )
            for ch in channels
        )
        return SeriousEventDispatchPlan(
            lane=lane,
            mode_applied=False,
            serious_event_mode_id=None,
            priority_rank=0 if lane == LANE_SERIOUS_EVENT else 1,
            channels=suppressed_plans,
            consent_suppressed=True,
            stop_override_granted=False,
            audit_metadata={},
        )

    mode_active_for_notice = (
        lane == LANE_SERIOUS_EVENT
        and is_mode_active_for_notice(
            mode,
            tenant_id=tenant_id,
            now=now_utc,
            notice_zone=zone,
        )
    )

    # Reuse the ONE ratified quiet-hours and cascade planner (`cascade.plan_channels`).
    # For an ordinary notice, its exact urgency/flags are passed unchanged so
    # quiet-hours holds, missing-timezone refusals, and cascade stagger remain
    # 100% intact even while serious-event mode is active.
    planned = tuple(
        plan_channels(
            urgency=urgency,
            safety_adjacent=is_safety,
            harm_correction=is_harm,
            channels=list(channels),
            tenant_timezone=tenant_timezone,
            quiet_hours=quiet_hours,
            cascade_window_minutes=checked_cascade,
            now=now,
        )
    )

    if mode_active_for_notice and mode is not None:
        audit: dict[str, object] = {
            "lane": LANE_SERIOUS_EVENT,
            "serious_event_mode_id": mode.mode_id,
            "activated_by": mode.activated_by,
            "scope_zone": mode.scope_zone,
            "expires_at": mode.expires_at.isoformat(),
        }
        return SeriousEventDispatchPlan(
            lane=LANE_SERIOUS_EVENT,
            mode_applied=True,
            serious_event_mode_id=mode.mode_id,
            priority_rank=0,
            channels=planned,
            consent_suppressed=False,
            stop_override_granted=False,
            audit_metadata=audit,
        )

    return SeriousEventDispatchPlan(
        lane=lane,
        mode_applied=False,
        serious_event_mode_id=None,
        priority_rank=0 if lane == LANE_SERIOUS_EVENT else 1,
        channels=planned,
        consent_suppressed=False,
        stop_override_granted=False,
        audit_metadata={},
    )


def schedule_pending_notices(
    notices: Iterable[NoticeScheduleItem],
    *,
    mode: SeriousEventEpisode | None = None,
    tenant_id: str,
    now: datetime,
    ordinary_max_per_beat: int = ORDINARY_MAX_PER_BEAT,
) -> ScheduledBatch:
    """Order pending notices with serious-event priority and bounded ordinary volume.

    When serious-event mode is active for `(tenant_id, now)`:
      - In-scope serious-event notices are scheduled FIRST (ordered by
        `(created_at, notice_id)`).
      - Remaining notices (ordinary notices and any out-of-scope notices) follow,
        with ordinary notices strictly capped to `ordinary_max_per_beat` per beat
        and excess ordinary notices returned in `deferred_ordinary`.
    When serious-event mode is inactive (None, expired, stood down, or other
    tenant):
      - Normal FIFO ordering by `(created_at, notice_id)` with `mode_applied=False`.
    """
    now_utc = require_aware_utc(now)
    if isinstance(ordinary_max_per_beat, bool) or not isinstance(ordinary_max_per_beat, int) or ordinary_max_per_beat < 0:
        raise SeriousEventError("ordinary_max_per_beat must be a non-negative integer")

    items = list(notices)
    classified: list[tuple[NoticeScheduleItem, str]] = []
    for item in items:
        if not isinstance(item, NoticeScheduleItem):
            raise SeriousEventError(
                f"schedule item must be a NoticeScheduleItem, got {type(item).__name__}"
            )
        require_aware_utc(item.created_at, name="item.created_at")
        validate_scope_zone(item.notice_zone)
        lane = classify_notice_lane(
            urgency=item.urgency,
            safety_adjacent=item.safety_adjacent,
            harm_correction=item.harm_correction,
            claim_serious_event=item.claim_serious_event,
        )
        classified.append((item, lane))

    mode_live_for_tenant = (
        mode is not None
        and _canonical(mode.tenant_id) == _canonical(tenant_id)
        and mode.is_live_at(now_utc)
    )

    if not mode_live_for_tenant or mode is None:
        ordered = tuple(
            item
            for item, _lane in sorted(
                classified, key=lambda pair: (pair[0].created_at, pair[0].notice_id)
            )
        )
        return ScheduledBatch(
            scheduled=ordered,
            deferred_ordinary=(),
            mode_applied=False,
            serious_event_mode_id=None,
        )

    prioritized_serious: list[NoticeScheduleItem] = []
    other_items: list[tuple[NoticeScheduleItem, str]] = []
    for item, lane in classified:
        if lane == LANE_SERIOUS_EVENT and is_mode_active_for_notice(
            mode, tenant_id=tenant_id, now=now_utc, notice_zone=item.notice_zone
        ):
            prioritized_serious.append(item)
        else:
            other_items.append((item, lane))

    prioritized_serious.sort(key=lambda it: (it.created_at, it.notice_id))
    other_items.sort(key=lambda pair: (pair[0].created_at, pair[0].notice_id))

    scheduled_tail: list[NoticeScheduleItem] = []
    deferred_ordinary: list[NoticeScheduleItem] = []
    ordinary_count = 0
    for item, lane in other_items:
        if lane == LANE_ORDINARY:
            if ordinary_count < ordinary_max_per_beat:
                scheduled_tail.append(item)
                ordinary_count += 1
            else:
                deferred_ordinary.append(item)
        else:
            # Out-of-scope serious-event notice stays in chronological order
            # behind in-scope serious-event notices without inflating ordinary quota.
            scheduled_tail.append(item)

    return ScheduledBatch(
        scheduled=tuple(prioritized_serious + scheduled_tail),
        deferred_ordinary=tuple(deferred_ordinary),
        mode_applied=True,
        serious_event_mode_id=mode.mode_id,
    )


# ── Role authority check ────────────────────────────────────────────────────

def require_serious_event_authority(
    conn,
    *,
    tenant_id: str,
    actor_ref: str,
    scope_zone: str | None = None,
) -> str:
    """Verify `actor_ref` is an active campus seat with `approver` or
    `shield_officer` authority for `scope_zone` via `packages.spine.roles.holds`.

    Returns the matched role name, or raises `SeriousEventUnauthorized`.
    """
    handle = _validate_actor_ref(actor_ref)
    zone = validate_scope_zone(scope_zone)
    for role in AUTHORIZED_ROLES:
        if roles.holds(conn, tenant_id=tenant_id, handle=handle, role=role, zone=zone):
            return role
    scope_desc = f"zone {zone!r}" if zone is not None else "campus-wide scope"
    raise SeriousEventUnauthorized(
        f"seat {handle!r} does not hold active authority ({', '.join(AUTHORIZED_ROLES)}) "
        f"for {scope_desc} on tenant {tenant_id!r}"
    )


def _require_any_serious_event_role(
    conn,
    *,
    tenant_id: str,
    actor_ref: str,
) -> None:
    """Verify `actor_ref` holds at least one active serious-event authority
    role (`approver` or `shield_officer`, campus-wide or zoned) on `tenant_id`
    BEFORE looking up a `mode_id`, eliminating any unauthorized existence or
    scope-zone oracle.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    handle = _validate_actor_ref(actor_ref)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT EXISTS ("
            "  SELECT 1 FROM spine.operator_roles r "
            "  JOIN spine.operators o "
            "    ON o.tenant_id = r.tenant_id AND o.handle = r.handle "
            "  WHERE r.tenant_id = %s AND o.tenant_id = %s "
            "    AND r.handle = %s AND o.active "
            "    AND r.role IN ('approver', 'shield_officer')"
            ")",
            (tid, tid, handle),
        )
        if not cur.fetchone()[0]:
            raise SeriousEventUnauthorized(
                f"seat {handle!r} does not hold active serious-event authority "
                f"({', '.join(AUTHORIZED_ROLES)}) on tenant {tid!r}"
            )


# ── Durable PostgreSQL lifecycle & queries ──────────────────────────────────

_EPISODE_COLS = (
    "tenant_id, mode_id, activated_by, reason, scope_zone, activated_at, "
    "ttl_minutes, expires_at, ended_at, ended_reason, ended_by, "
    "end_reason_text, supersedes_mode_id"
)


def _row_to_episode(row) -> SeriousEventEpisode:
    return SeriousEventEpisode(
        tenant_id=str(row[0]),
        mode_id=str(row[1]),
        activated_by=row[2],
        reason=row[3],
        scope_zone=row[4],
        activated_at=row[5],
        ttl_minutes=int(row[6]),
        expires_at=row[7],
        ended_at=row[8],
        ended_reason=row[9],
        ended_by=row[10],
        end_reason_text=row[11],
        supersedes_mode_id=str(row[12]) if row[12] is not None else None,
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
    """Activate a bounded, auditable serious-event mode episode for `tenant_id`.

    Requires an active campus seat with `approver` or `shield_officer` authority
    for `scope_zone`, an explicit visible reason, an aware causal `now` clock,
    and a strictly bounded TTL (`MIN_TTL_MINUTES..MAX_TTL_MINUTES`).

    If a previous episode has already elapsed (`expires_at <= now`), it is
    closed once as `'expired'` in the same transaction before inserting the new
    episode. If a previous episode is still live (`now < expires_at`), this
    refuses loudly — use `renew_serious_event_mode` or `stand_down_serious_event_mode`.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    actor = _validate_actor_ref(actor_ref)
    checked_reason = validate_serious_event_reason(reason)
    now_utc = require_aware_utc(now)
    ttl = validate_ttl_minutes(ttl_minutes)
    zone = validate_scope_zone(scope_zone)
    expires_at = now_utc + timedelta(minutes=ttl)

    try:
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            require_serious_event_authority(
                conn, tenant_id=tid, actor_ref=actor, scope_zone=zone
            )
            cur.execute(
                f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
                "WHERE tenant_id = %s AND ended_at IS NULL FOR UPDATE",
                (tid,),
            )
            live_row = cur.fetchone()
            if live_row is not None:
                existing = _row_to_episode(live_row)
                if now_utc < existing.expires_at.astimezone(timezone.utc):
                    raise SeriousEventRefused(
                        f"serious-event mode {existing.mode_id!r} is already live "
                        f"until {existing.expires_at.isoformat()} — stand it down "
                        "or renew it explicitly instead of overwriting"
                    )
                cur.execute(
                    "UPDATE spine.serious_event_modes "
                    "SET ended_at = expires_at, ended_reason = 'expired', "
                    "    ended_by = NULL, end_reason_text = NULL "
                    "WHERE tenant_id = %s AND mode_id = %s AND ended_at IS NULL",
                    (tid, existing.mode_id),
                )
            cur.execute(
                "INSERT INTO spine.serious_event_modes "
                "(tenant_id, activated_by, reason, scope_zone, activated_at, "
                " ttl_minutes, expires_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s) "
                f"RETURNING {_EPISODE_COLS}",
                (tid, actor, checked_reason, zone, now_utc, ttl, expires_at),
            )
            return _row_to_episode(cur.fetchone())
    except UniqueViolation as exc:
        raise SeriousEventRefused(
            f"another live serious-event mode episode was concurrently activated "
            f"for tenant {tid!r}"
        ) from exc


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

    Ends the live episode once (`ended_reason='renewed'`) and appends a new
    bounded episode linked via `supersedes_mode_id` in one atomic transaction.
    Enforces strictly positive elapsed time (`now > activated_at`), at most
    `MAX_RENEWALS_PER_CHAIN` renewals, and at most `MAX_CHAIN_DURATION_MINUTES`
    cumulative duration from the root activation.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    mid = _validate_uuid(mode_id, name="mode_id")
    actor = _validate_actor_ref(actor_ref)
    checked_reason = validate_serious_event_reason(reason)
    now_utc = require_aware_utc(now)
    ttl = validate_ttl_minutes(ttl_minutes)
    expires_at = now_utc + timedelta(minutes=ttl)

    try:
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            _require_any_serious_event_role(
                conn, tenant_id=tid, actor_ref=actor
            )
            cur.execute(
                f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
                "WHERE tenant_id = %s AND mode_id = %s FOR UPDATE",
                (tid, mid),
            )
            row = cur.fetchone()
            if row is None:
                raise SeriousEventRefused(
                    f"no serious-event mode episode {mid!r} found for tenant {tid!r}"
                )
            existing = _row_to_episode(row)
            require_serious_event_authority(
                conn, tenant_id=tid, actor_ref=actor, scope_zone=existing.scope_zone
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
            return _row_to_episode(cur.fetchone())
    except UniqueViolation as exc:
        raise SeriousEventRefused(
            f"serious-event mode {mid!r} was concurrently renewed or superseded"
        ) from exc


def stand_down_serious_event_mode(
    conn,
    *,
    tenant_id: str,
    mode_id: str,
    actor_ref: str,
    reason: str,
    now: datetime,
) -> SeriousEventEpisode:
    """Explicitly stand down a currently-live serious-event mode early."""
    tid = _validate_uuid(tenant_id, name="tenant_id")
    mid = _validate_uuid(mode_id, name="mode_id")
    actor = _validate_actor_ref(actor_ref)
    checked_reason = validate_serious_event_reason(reason)
    now_utc = require_aware_utc(now)

    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        _require_any_serious_event_role(
            conn, tenant_id=tid, actor_ref=actor
        )
        cur.execute(
            f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
            "WHERE tenant_id = %s AND mode_id = %s FOR UPDATE",
            (tid, mid),
        )
        row = cur.fetchone()
        if row is None:
            raise SeriousEventRefused(
                f"no serious-event mode episode {mid!r} found for tenant {tid!r}"
            )
        existing = _row_to_episode(row)
        require_serious_event_authority(
            conn, tenant_id=tid, actor_ref=actor, scope_zone=existing.scope_zone
        )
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
        return _row_to_episode(updated)


def expire_serious_event_modes(
    conn,
    *,
    tenant_id: str,
    now: datetime,
) -> list[SeriousEventEpisode]:
    """Record auto-expiry (`ended_reason='expired'`) for elapsed open episodes."""
    tid = _validate_uuid(tenant_id, name="tenant_id")
    now_utc = require_aware_utc(now)

    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "UPDATE spine.serious_event_modes "
            "SET ended_at = expires_at, ended_reason = 'expired', "
            "    ended_by = NULL, end_reason_text = NULL "
            "WHERE tenant_id = %s AND ended_at IS NULL AND expires_at <= %s "
            f"RETURNING {_EPISODE_COLS}",
            (tid, now_utc),
        )
        return [_row_to_episode(row) for row in cur.fetchall()]


def active_serious_event_mode(
    conn,
    *,
    tenant_id: str,
    now: datetime,
) -> SeriousEventEpisode | None:
    """Return the currently active serious-event mode episode for `tenant_id`
    at `now`, or `None` if inactive, stood down, or expired (`now >= expires_at`).
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    now_utc = require_aware_utc(now)

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
            "WHERE tenant_id = %s AND ended_at IS NULL "
            "  AND activated_at <= %s AND expires_at > %s "
            "ORDER BY activated_at DESC, mode_id DESC LIMIT 1",
            (tid, now_utc, now_utc),
        )
        row = cur.fetchone()
        return _row_to_episode(row) if row is not None else None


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
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1 or limit > 500:
        raise SeriousEventError("limit must be an integer between 1 and 500")

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            f"SELECT {_EPISODE_COLS} FROM spine.serious_event_modes "
            "WHERE tenant_id = %s "
            "ORDER BY activated_at DESC, mode_id DESC LIMIT %s",
            (tid, limit),
        )
        return [_row_to_episode(row) for row in cur.fetchall()]


# ── DB-backed notify posture & outbox prioritization ────────────────────────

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
) -> SeriousEventDispatchPlan:
    """Evaluate a stored notice's dispatch posture against live freeze switches,
    send policy, blast-radius cap, tenant timezone, and live serious-event mode.

    Fails closed if the notice has no approval or signed impact snapshot
    `recipient_count`, or if any required `spine.send_policy` row is missing or
    malformed.
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    nid = _validate_uuid(notice_id, name="notice_id")
    now_utc = require_aware_utc(now)
    zone = validate_scope_zone(notice_zone)
    claims = _require_bool(claim_serious_event, name="claim_serious_event")
    checked_ord_cap = _require_int_in_range(
        ordinary_cap, name="ordinary_cap", minimum=0
    )

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        global_frozen, tenant_frozen = send_frozen(cur, tid)
        cur.execute(
            "SELECT n.approval_id, n.urgency, n.safety_adjacent, "
            "       n.harm_correction, s.recipient_count "
            "FROM spine.notices n "
            "LEFT JOIN spine.approvals a "
            "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
            "LEFT JOIN spine.impact_snapshots s "
            "  ON s.tenant_id = n.tenant_id "
            " AND s.snapshot_id::text = a.artifact->>'snapshot_id' "
            "WHERE n.tenant_id = %s AND n.notice_id = %s",
            (tid, nid),
        )
        nrow = cur.fetchone()
        if nrow is None:
            raise SeriousEventRefused(
                f"no notice {nid!r} found for tenant {tid!r}"
            )
        approval_id, urgency, safety_adjacent, harm_correction, recipient_count = nrow
        if approval_id is None:
            raise SeriousEventRefused(
                f"notice {nid!r} has no approval_id — failing closed rather "
                "than evaluating dispatch posture without a signed audience"
            )
        if recipient_count is None:
            raise SeriousEventRefused(
                f"notice {nid!r} has no signed impact snapshot recipient_count "
                "— failing closed on E9.2 blast-radius cap"
            )

        cur.execute(
            "SELECT policy_key, value FROM spine.send_policy "
            "WHERE policy_key IN ('quiet_hours', 'fallback_cascade_window', "
            "'blast_radius_cap')"
        )
        policy = dict(cur.fetchall())
        if (
            "quiet_hours" not in policy
            or "fallback_cascade_window" not in policy
            or "blast_radius_cap" not in policy
        ):
            raise SeriousEventRefused(
                "required spine.send_policy rows are missing — failing closed"
            )
        cap_obj = policy["blast_radius_cap"]
        cap_val = cap_obj.get("cap") if isinstance(cap_obj, dict) else None
        if (
            isinstance(cap_val, bool)
            or not isinstance(cap_val, int)
            or cap_val < 1
            or cap_val > DEFAULT_BLAST_RADIUS_CAP
        ):
            raise SeriousEventRefused("blast_radius_cap policy row is malformed")

        fcw_obj = policy["fallback_cascade_window"]
        fcw_minutes = fcw_obj.get("minutes") if isinstance(fcw_obj, dict) else None
        if isinstance(fcw_minutes, bool) or not isinstance(fcw_minutes, int) or fcw_minutes < 0:
            raise SeriousEventRefused(
                "fallback_cascade_window policy row is malformed"
            )

        qh_obj = policy["quiet_hours"]
        if (
            not isinstance(qh_obj, dict)
            or not isinstance(qh_obj.get("start"), str)
            or not isinstance(qh_obj.get("end"), str)
        ):
            raise SeriousEventRefused("quiet_hours policy row is malformed")

        cur.execute(
            "SELECT timezone FROM spine.tenants WHERE tenant_id = %s",
            (tid,),
        )
        trow = cur.fetchone()
        tenant_tz = trow[0] if trow is not None else None

    mode = active_serious_event_mode(conn, tenant_id=tid, now=now_utc)
    return plan_channels_under_mode(
        urgency=urgency,
        safety_adjacent=bool(safety_adjacent),
        harm_correction=bool(harm_correction),
        channels=channels,
        tenant_timezone=tenant_tz,
        quiet_hours=qh_obj,
        cascade_window_minutes=fcw_minutes,
        now=now,
        mode=mode,
        tenant_id=tid,
        notice_zone=zone,
        claim_serious_event=claims,
        global_frozen=bool(global_frozen),
        tenant_frozen=bool(tenant_frozen),
        recipient_count=int(recipient_count),
        blast_radius_cap=cap_val,
        ordinary_cap=checked_ord_cap,
    )


def order_pending_outbox_items(
    conn,
    *,
    tenant_id: str,
    now: datetime,
    ordinary_max_per_beat: int = ORDINARY_MAX_PER_BEAT,
    notice_zones: dict[str, str | None] | None = None,
) -> ScheduledBatch:
    """Read pending `notice.dispatch` outbox items for `tenant_id` and order
    them under the tenant's live serious-event mode (if any).
    """
    tid = _validate_uuid(tenant_id, name="tenant_id")
    now_utc = require_aware_utc(now)
    if notice_zones is None:
        zones: dict[str, str | None] = {}
    else:
        if not isinstance(notice_zones, dict):
            raise SeriousEventError("notice_zones must be a dict or None")
        zones = {str(k): validate_scope_zone(v) for k, v in notice_zones.items()}

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT o.outbox_id, o.created_at, n.notice_id, n.urgency, "
            "       n.safety_adjacent, n.harm_correction "
            "FROM spine.outbox o "
            "JOIN spine.notices n "
            "  ON n.tenant_id = o.tenant_id "
            " AND n.notice_id::text = o.payload_ref->>'notice_id' "
            "WHERE o.tenant_id = %s "
            "  AND o.state = 'pending' "
            "  AND o.side_effect_type = 'notice.dispatch' "
            "ORDER BY o.created_at, o.outbox_id",
            (tid,),
        )
        rows = cur.fetchall()

    items = [
        NoticeScheduleItem(
            notice_id=str(notice_id),
            outbox_id=str(outbox_id),
            created_at=created_at,
            urgency=urgency,
            safety_adjacent=bool(safety_adjacent),
            harm_correction=bool(harm_correction),
            notice_zone=zones.get(str(notice_id)),
        )
        for outbox_id, created_at, notice_id, urgency, safety_adjacent, harm_correction in rows
    ]
    mode = active_serious_event_mode(conn, tenant_id=tid, now=now_utc)
    return schedule_pending_notices(
        items,
        mode=mode,
        tenant_id=tid,
        now=now_utc,
        ordinary_max_per_beat=ordinary_max_per_beat,
    )
