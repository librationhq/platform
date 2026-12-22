"""WHEN EACH CHANNEL MAY FIRE — §5.6's quiet-hours and cascade law, as a
pure function of the facts, so the decision can be witnessed without a
carrier, a clock, or a database.

Canon (ARCHITECTURE.md:631-641): *"each notice carries an urgency class; a
routine notice honors the tenant's configured quiet-hours window (held for
morning, not pushed to 400 phones at 2:14 AM), while an urgent/safety
notice overrides it — the unreached timer runs from actual dispatch, so a
held routine notice is never falsely counted unreached."*

**NOTHING HERE IS A NUMBER I CHOSE.** The cascade window and the quiet
window arrive as arguments, read by the caller from `spine.send_policy`,
where 0075 seeded them with `ratified_by` saying in words that they are
SEEDS AWAITING RATIFICATION (slates G and H). The urgency vocabulary is
canon's U4 enum, already ratified in `understand/contracts.py`. A literal
baked in here would ignore the founder's ruling on the day he makes it,
which is why the policy is passed in and witnessed by changing it.

**THE ASYMMETRY THAT DECIDES EVERY UNDECIDED CASE.** Three situations are
not settled by canon, and none is guessed silently. Holding a notice that
was actually urgent means someone is not told about a gas leak until
morning; sending one that was actually routine means a phone lights up at
2 AM. Canon settles the tie in the same breath that creates the feature —
a harm_correction overrides the window because *"the confession outranks
the comfort feature, always"*. Quiet hours ARE the comfort feature. So
every uncertain case resolves to SEND, carrying a reason that says why it
was not held:

  * `urgency IS NULL` — unclassified. No notice carried a class before
    0075 and inventing one for the old ones would be a claim nobody made.
  * `elevated` — **canon names `routine` and `urgent/safety` and never
    places `elevated`** (Q-32). Sending is the safe direction; the gap is
    on the record rather than resolved by me.
  * the tenant has no timezone (Q-31) — this one REFUSES instead, and the
    difference matters: the other two know the window and decide not to
    apply it, while this one cannot evaluate the window at all. A refusal
    names a gap a human fixes once. It can only ever block a notice that
    WOULD have been held — a routine one — because urgent never consults
    the window and so never meets what is missing.

**WHAT THIS FUNCTION DOES NOT DECIDE.** Whether to send at all (the freeze,
the cap, the audience, the epoch fence — all upstream), who the recipients
are (§5.5), or whether a channel is reachable. It answers one question for
one notice: for each channel, now, later, or not at all — and why.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone, tzinfo
from zoneinfo import ZoneInfo

#: The founder's ruled channel order (the channel pivot): SMS first, email
#: as the fallback that cascades behind it. Not an invention and not a
#: preference — a decision, recorded.
CASCADE_ORDER = ("sms", "email")

#: Classes that OVERRIDE the quiet-hours window. `critical` sits strictly
#: above `urgent` in canon's bounded enum, so it inherits the override by
#: ordering. `elevated` is here BY RULING — the founder answered Q-32 on
#: 2026-08-07: a class that exists to say "more than ordinary" does not
#: wait for morning. The WINDOW axis only: on the channel axis `elevated`
#: still cascades (see PARALLEL below), because the primary fires
#: immediately either way and the ruling said nothing about doubling
#: messages — implemented exactly as ruled, never wider.
OVERRIDES_QUIET = frozenset({"elevated", "urgent", "critical"})

#: Classes whose channels fire IN PARALLEL rather than cascading. This is
#: the CHANNEL axis, deliberately narrower than the window override:
#: urgent/safety go everywhere at once ("urgent/safety = parallel" — the
#: founder's card 2); everything else STAGGERS the second channel behind
#: the first by the policy window. **A stagger is not a fallback-cancel:**
#: nothing yet reads the sibling row's fate, so a routine recipient whose
#: SMS arrived still gets the email when the window elapses — lawful under
#: canon's duplicates-over-drops, and named here because the first version
#: of this comment claimed the cascade "avoids doubling", which the code
#: has never done (the D3 door's P1-3). Cancel-on-sibling-delivered needs
#: the carrier's answer and is docketed with D4's DLR ingestion.
PARALLEL = frozenset({"urgent", "critical"})

#: Why a notice that could have been held was not. Each is a recorded
#: fact, never a silent exemption.
_UNPLACED = {
    None: "urgency unclassified: sent rather than held — the comfort "
          "feature loses to the possibility that this was urgent",
    # 'elevated' left this map on 2026-08-07: Q-32 is RULED (it
    # overrides), so it is placed law now, not a recorded uncertainty.
}

NO_CLOCK = ("this campus has no configured timezone, so a tenant-local "
            "quiet-hours window cannot be evaluated (Q-31) — refusing "
            "rather than sending on a guessed clock")


@dataclass(frozen=True)
class ChannelPlan:
    """What one channel does for one notice. Exactly one of the three
    outcomes holds: send now (`deferred_until is None and not refused`),
    send later (`deferred_until` set), or not at all (`refused`)."""

    channel: str
    deferred_until: datetime | None = None
    reason: str | None = None
    refused: bool = False


def _shift_date(day: date, days: int) -> date | None:
    try:
        return day + timedelta(days=days)
    except OverflowError:
        return None


def _first_instant_at_or_after(day: date, wall: time, tz: tzinfo) -> datetime:
    """Return the earliest `tz`-aware instant whose local wall clock reads at
    least `(day, wall)` (#896).

    * Normal wall time: that exact instant.
    * Fall-back repeated (ambiguous) wall time: the first occurrence
      (`fold=0`), so a quiet window begins the first time the campus clock
      reaches `start` (never lapsing when the clock repeats earlier times)
      and ends the first time the campus clock reaches `end`.
    * Spring-forward skipped (nonexistent) wall time: the exact transition
      instant where the campus clock jumps past `(day, wall)` (e.g. 03:00
      PDT when 02:30 does not exist), found on the UTC timeline to exact
      microsecond precision without assuming a 1-hour offset shift.
    """
    target = datetime.combine(day, wall)
    u0 = target.replace(tzinfo=tz, fold=0).astimezone(timezone.utc)
    rt0 = u0.astimezone(tz)
    if rt0.replace(tzinfo=None) == target:
        u1 = target.replace(tzinfo=tz, fold=1).astimezone(timezone.utc)
        rt1 = u1.astimezone(tz)
        if rt1.replace(tzinfo=None) == target and u1 < u0:
            return rt1
        return rt0

    u1 = target.replace(tzinfo=tz, fold=1).astimezone(timezone.utc)
    lo = min(u0, u1)
    hi = max(u0, u1)
    while lo.astimezone(tz).replace(tzinfo=None) >= target:
        lo -= timedelta(hours=1)
    while hi.astimezone(tz).replace(tzinfo=None) < target:
        hi += timedelta(hours=1)

    lo_us = 0
    hi_us = int((hi - lo) // timedelta(microseconds=1))
    while lo_us + 1 < hi_us:
        mid_us = (lo_us + hi_us) // 2
        mid = lo + timedelta(microseconds=mid_us)
        if mid.astimezone(tz).replace(tzinfo=None) >= target:
            hi_us = mid_us
        else:
            lo_us = mid_us
    return (lo + timedelta(microseconds=hi_us)).astimezone(tz)


def _active_quiet_window(
    local: datetime, quiet: dict,
) -> tuple[datetime, datetime] | None:
    """Return `(start_local, end_local)` for the active quiet-hours interval
    containing `local` on the UTC timeline, or `None` if `local` is outside
    quiet hours (#896).

    Each calendar date `d` owns one contiguous half-open interval
    `[f(d, start), f(d_end, end))`, where `f(day, wall)` is the earliest real
    instant the campus clock reads at least `(day, wall)` and `d_end` is `d`
    (same-day window, `start < end`) or `d + 1` (overnight window, `start > end`).
    Because `f` is monotone, daily intervals never overlap, never lapse during a
    fall-back repeated hour, never reopen after ending before a fall-back, and
    release at the exact transition instant when `end` falls in a spring-forward
    gap. When a forward clock jump skips the loud gap `[end, start)` so
    consecutive intervals abut (`f(next_start) <= f(end)`), abutting windows
    are coalesced so `end_local` is always strictly outside quiet hours. When
    `start == end`, the window is empty.
    """
    start = time.fromisoformat(quiet["start"])
    end = time.fromisoformat(quiet["end"])
    if start == end:
        return None
    tz = local.tzinfo
    if tz is None:
        at = local.time()
        in_window = (start <= at < end) if start < end else (at >= start or at < end)
        if not in_window:
            return None
        if start < end:
            return datetime.combine(local.date(), start), datetime.combine(local.date(), end)
        if at < end:
            start_day = _shift_date(local.date(), -1) or local.date()
            return datetime.combine(start_day, start), datetime.combine(local.date(), end)
        end_day = _shift_date(local.date(), 1)
        if end_day is None:
            raise OverflowError("quiet-hours window end overflows datetime.max")
        return datetime.combine(local.date(), start), datetime.combine(end_day, end)

    now_utc = local.astimezone(timezone.utc)
    local_day = now_utc.astimezone(tz).date()
    overnight = start > end
    for delta in (-1, 0, 1):
        start_day = _shift_date(local_day, delta)
        if start_day is None:
            continue
        end_day = _shift_date(start_day, 1) if overnight else start_day
        if end_day is None:
            continue
        try:
            w_start = _first_instant_at_or_after(start_day, start, tz)
            w_end = _first_instant_at_or_after(end_day, end, tz)
        except OverflowError:
            continue
        w_start_utc = w_start.astimezone(timezone.utc)
        w_end_utc = w_end.astimezone(timezone.utc)
        if w_start_utc <= now_utc < w_end_utc:
            # Coalesce abutting subsequent windows across forward clock jumps
            # (e.g. spring-forward skipping [end, start) or a skipped calendar day).
            fwd_start_day = start_day
            for _ in range(4):
                fwd_start_day = _shift_date(fwd_start_day, 1)
                if fwd_start_day is None:
                    break
                fwd_end_day = _shift_date(fwd_start_day, 1) if overnight else fwd_start_day
                if fwd_end_day is None:
                    break
                try:
                    next_start = _first_instant_at_or_after(fwd_start_day, start, tz)
                    next_end = _first_instant_at_or_after(fwd_end_day, end, tz)
                except OverflowError:
                    break
                if next_start.astimezone(timezone.utc) > w_end_utc:
                    break
                next_end_utc = next_end.astimezone(timezone.utc)
                if next_end_utc > w_end_utc:
                    w_end = next_end
                    w_end_utc = next_end_utc
            # Coalesce abutting preceding windows symmetrically for `w_start`.
            bwd_start_day = start_day
            for _ in range(4):
                bwd_start_day = _shift_date(bwd_start_day, -1)
                if bwd_start_day is None:
                    break
                bwd_end_day = _shift_date(bwd_start_day, 1) if overnight else bwd_start_day
                if bwd_end_day is None:
                    break
                try:
                    prev_start = _first_instant_at_or_after(bwd_start_day, start, tz)
                    prev_end = _first_instant_at_or_after(bwd_end_day, end, tz)
                except OverflowError:
                    break
                if prev_end.astimezone(timezone.utc) < w_start_utc:
                    break
                prev_start_utc = prev_start.astimezone(timezone.utc)
                if prev_start_utc < w_start_utc:
                    w_start = prev_start
                    w_start_utc = prev_start_utc
            return w_start, w_end
    return None


def _in_quiet_hours(local: datetime, quiet: dict) -> bool:
    return _active_quiet_window(local, quiet) is not None


def _next_window_end(local: datetime, quiet: dict) -> datetime:
    active = _active_quiet_window(local, quiet)
    if active is not None:
        return active[1]
    end = time.fromisoformat(quiet["end"])
    tz = local.tzinfo
    if tz is None:
        release = local.replace(
            hour=end.hour, minute=end.minute,
            second=end.second, microsecond=end.microsecond,
        )
        if release <= local:
            next_day = _shift_date(release.date(), 1)
            if next_day is None:
                raise OverflowError("quiet-hours window end overflows datetime.max")
            release = datetime.combine(next_day, end)
        return release
    now_utc = local.astimezone(timezone.utc)
    local_day = now_utc.astimezone(tz).date()
    for delta in (-1, 0, 1, 2):
        day = _shift_date(local_day, delta)
        if day is None:
            continue
        try:
            cand = _first_instant_at_or_after(day, end, tz)
        except OverflowError:
            continue
        if cand.astimezone(timezone.utc) > now_utc:
            active_at_cand = _active_quiet_window(cand, quiet)
            if active_at_cand is not None:
                return active_at_cand[1]
            return cand
    next_day = _shift_date(local.date(), 1)
    if next_day is None:
        raise OverflowError("quiet-hours window end overflows datetime.max")
    return _first_instant_at_or_after(next_day, end, tz)


def _validate_exact_clock(now: object, *, label: str = "now") -> tuple[datetime, timezone | ZoneInfo]:
    """Require an exact timezone-aware `datetime` (never a `datetime` subclass
    whose `.astimezone()` can bypass quiet hours). Reads `now.utcoffset()` ONCE,
    verifies an exact `timedelta` within (-24h, +24h), and computes UTC directly
    without calling `now.astimezone(...)` so a custom `tzinfo` subclass cannot
    flip offsets or fall back to host-OS local time across reads (#3253)."""
    if type(now) is not datetime:
        raise ValueError(f"{label} must be an exact timezone-aware datetime")
    if now.tzinfo is None:
        raise ValueError(f"{label} must carry a UTC offset")
    try:
        offset = now.utcoffset()
    except (OverflowError, TypeError, ValueError) as exc:
        raise ValueError(f"{label} must carry a valid UTC offset") from exc
    if (offset is None
            or type(offset) is not timedelta
            or not (-timedelta(days=1) < offset < timedelta(days=1))):
        raise ValueError(f"{label} must carry a valid UTC offset")
    try:
        utc_naive = datetime(
            now.year, now.month, now.day,
            now.hour, now.minute, now.second,
            now.microsecond,
        ) - offset
    except OverflowError as exc:
        raise ValueError(f"{label} overflows UTC datetime range") from exc
    now_utc = utc_naive.replace(tzinfo=timezone.utc)
    out_tz = now.tzinfo if type(now.tzinfo) in (timezone, ZoneInfo) else timezone.utc
    return now_utc, out_tz


def plan_channels(*, urgency: str | None, safety_adjacent: bool,
                  channels, tenant_timezone: str | None, quiet_hours: dict,
                  cascade_window_minutes: int,
                  now: datetime,
                  harm_correction: bool = False) -> list[ChannelPlan]:
    """Return one `ChannelPlan` per channel, in cascade order.

    `quiet_hours` and `cascade_window_minutes` come from
    `spine.send_policy` — the caller reads them; this function never
    defaults them, so a policy change moves the behaviour.

    **`harm_correction` OUTRANKS EVERY COMFORT FEATURE (§5.6, the
    confession machinery; ARCHITECTURE.md:635-640, 677-680).** When our
    guidance harmed a person, telling them is NEVER quiet-hours-held and
    NEVER queued — "the confession outranks the comfort feature, always;
    'we tell that person first' cannot wait" — regardless of the
    original notice's own urgency class. So a harm_correction overrides
    the window (never held) AND fires in parallel (never staggered), and
    it is never refused for a missing clock: a held class needs a clock
    to know WHEN to release, but a confession is never held, so the
    clock is irrelevant to it. This is piece A — the enforcement; the
    `correction.issued` event that SETS this flag is piece B.
    """
    if type(safety_adjacent) is not bool:
        raise ValueError("safety_adjacent must be a bool")
    if type(harm_correction) is not bool:
        raise ValueError("harm_correction must be a bool")
    if urgency is not None and type(urgency) is not str:
        raise ValueError("urgency must be a plain string or None")
    if tenant_timezone is not None and type(tenant_timezone) is not str:
        raise ValueError("tenant_timezone must be an exact string or None")
    if type(cascade_window_minutes) is not int or cascade_window_minutes < 0:
        raise ValueError("cascade_window_minutes must be a non-negative exact int")
    if type(quiet_hours) is not dict:
        raise ValueError("quiet_hours must be an exact dict")
    raw_start = quiet_hours.get("start")
    raw_end = quiet_hours.get("end")
    if type(raw_start) is not str or type(raw_end) is not str:
        raise ValueError("quiet_hours 'start' and 'end' must be exact strings")
    # Snapshot plain strings ONCE so a dict/str cannot mutate across reads.
    clean_quiet = {"start": raw_start, "end": raw_end}
    # Validate naive HH:MM wall-clock ISO time shape upfront once.
    start_t = time.fromisoformat(raw_start)
    end_t = time.fromisoformat(raw_end)
    if start_t.tzinfo is not None or end_t.tzinfo is not None:
        raise ValueError(
            "quiet_hours 'start' and 'end' must be naive wall-clock times without timezone offsets"
        )
    chan_list = list(channels)
    if any(type(c) is not str for c in chan_list):
        raise ValueError("channels must contain exact strings")
    now_utc, out_tz = _validate_exact_clock(now, label="now")

    ordered = [c for c in CASCADE_ORDER if c in chan_list]
    ordered += [c for c in chan_list if c not in CASCADE_ORDER]

    overrides = harm_correction or safety_adjacent \
        or urgency in OVERRIDES_QUIET
    unplaced_reason = None if overrides else _UNPLACED.get(
        urgency, "") or None
    # `_UNPLACED` covers None alone since Q-32's ruling; anything else
    # that is not an override is a placed, held class (today: 'routine').
    held_class = not overrides and unplaced_reason is None

    if held_class and tenant_timezone is None:
        # The window is unevaluable, so nothing here may claim a moment.
        return [ChannelPlan(c, reason=NO_CLOCK, refused=True)
                for c in ordered]

    # Quiet hours follow the campus clock. The cascade delay is elapsed time,
    # so add it and compare deadlines on the UTC timeline across clock changes.
    base_utc = now_utc
    reason = unplaced_reason
    if held_class:
        local = now_utc.astimezone(ZoneInfo(tenant_timezone))
        if _in_quiet_hours(local, clean_quiet):
            release_local = _next_window_end(local, clean_quiet)
            base_utc = release_local.astimezone(timezone.utc)
            reason = (f"held for quiet hours "
                      f"({clean_quiet['start']}–{clean_quiet['end']} "
                      f"{tenant_timezone}) — released "
                      f"{release_local.isoformat()}")

    plans = []
    for i, channel in enumerate(ordered):
        # **PARALLEL vs CASCADE IS THE OTHER HALF OF "CLASS-DEPENDENT",
        # AND IT IS NOT THE SAME AXIS AS THE HOLD.** A parallel notice
        # fires every channel AT ONCE — that is what "urgent/safety =
        # parallel" means, and the first version of this function cascaded
        # them anyway, leaving an urgent notice's email fifteen minutes
        # behind its SMS. Everything else cascades — including `elevated`,
        # whose Q-32 ruling covered the WINDOW and not this axis: the
        # primary fires immediately under either choice, so the stagger
        # delays nothing that matters. (It STAGGERS — it does not cancel
        # on the sibling's success; see PARALLEL's note.)
        parallel = harm_correction or safety_adjacent \
            or urgency in PARALLEL
        offset = 0 if parallel else cascade_window_minutes * i
        at = base_utc + timedelta(minutes=offset)
        deferred = at.astimezone(out_tz) if at > now_utc else None
        # **THE PLAN'S REASON IS THE DECISION'S** — why this leg fires
        # when it does (an exemption, a hold, a stagger) — and the seal
        # records it per channel. The ROW's detail is the WAIT's alone;
        # the mint writes it only when a clock exists (the re-door's
        # P2-1: an immediate row must not carry "why it waits" to its
        # grave, and the daytime stagger leg must not carry NOTHING).
        if deferred is not None and reason is None:
            row_reason = (f"staggered {cascade_window_minutes * i} min "
                          "behind the primary channel (the ratified "
                          "cascade window, slate G)")
        else:
            row_reason = reason
        plans.append(ChannelPlan(channel, deferred_until=deferred,
                                 reason=row_reason))
    return plans
