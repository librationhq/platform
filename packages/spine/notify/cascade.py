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


def _first_instant_at_or_after(d: date, target: time, tz: tzinfo) -> datetime:
    """Return the earliest instant in ``tz`` whose local wall clock is
    ``>= (d, target)``.

    When ``(d, target)`` exists on the campus clock, ``fold=0`` selects its
    first occurrence (including on a fall-back night). When ``(d, target)``
    falls inside a spring-forward gap, binary-search the UTC timeline to the
    exact first second where the campus clock reaches or passes ``(d, target)``.
    """
    cand0 = datetime(d.year, d.month, d.day, target.hour, target.minute,
                     target.second, target.microsecond, tzinfo=tz, fold=0)
    rt = cand0.astimezone(timezone.utc).astimezone(tz)
    if (rt.date(), rt.time()) == (d, target):
        return rt

    t_lo = cand0.replace(fold=1).astimezone(timezone.utc).replace(microsecond=0)
    t_hi = cand0.astimezone(timezone.utc)
    if t_hi.microsecond:
        t_hi = t_hi.replace(microsecond=0) + timedelta(seconds=1)
    if t_lo >= t_hi:
        t_lo = t_hi - timedelta(hours=2)

    def _at_or_after(utc_dt: datetime) -> bool:
        loc = utc_dt.astimezone(tz)
        return (loc.date(), loc.time()) >= (d, target)

    step = timedelta(hours=1)
    while _at_or_after(t_lo):
        t_lo -= step
        step *= 2
    step = timedelta(hours=1)
    while not _at_or_after(t_hi):
        t_hi += step
        step *= 2

    lo = 0
    hi = int((t_hi - t_lo).total_seconds())
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if _at_or_after(t_lo + timedelta(seconds=mid)):
            hi = mid
        else:
            lo = mid
    return (t_lo + timedelta(seconds=hi)).astimezone(tz)


def _containing_window_end(local: datetime, quiet: dict) -> datetime | None:
    """If tz-aware ``local`` lies inside an active ``[s, e)`` quiet window on
    the UTC timeline, return that window's release instant in ``local.tzinfo``.
    """
    tz = local.tzinfo
    if tz is None or local.utcoffset() is None:
        return None
    start = time.fromisoformat(quiet["start"])
    end = time.fromisoformat(quiet["end"])
    if start == end:
        return None
    today = local.date()
    now_utc = local.astimezone(timezone.utc)
    # The boundary belongs to the QUIET side at the start and to the loud
    # side at the end: [s, e) in UTC preserves that across DST transitions.
    for offset in (-1, 0, 1):
        d = today + timedelta(days=offset)
        s = _first_instant_at_or_after(d, start, tz)
        end_date = d if start < end else d + timedelta(days=1)
        e = _first_instant_at_or_after(end_date, end, tz)
        if s.astimezone(timezone.utc) <= now_utc < e.astimezone(timezone.utc):
            return e
    return None


def _in_quiet_hours(local: datetime, quiet: dict) -> bool:
    if local.tzinfo is None or local.utcoffset() is None:
        start = time.fromisoformat(quiet["start"])
        end = time.fromisoformat(quiet["end"])
        at = local.time()
        if start <= end:
            return start <= at < end
        # The window wraps midnight, which is the normal case for 21:00–08:00.
        # The boundary belongs to the QUIET side at the start and to the loud
        # side at the end: 21:00 exactly is held, 08:00 exactly is not. The
        # alternative sends at the very moment the campus asked not to be
        # disturbed.
        return at >= start or at < end
    return _containing_window_end(local, quiet) is not None


def _next_window_end(local: datetime, quiet: dict) -> datetime:
    tz = local.tzinfo
    if tz is None or local.utcoffset() is None:
        end = time.fromisoformat(quiet["end"])
        release = local.replace(hour=end.hour, minute=end.minute,
                                second=end.second, microsecond=end.microsecond)
        if release <= local:
            release += timedelta(days=1)
        return release
    active_end = _containing_window_end(local, quiet)
    if active_end is not None:
        return active_end
    end = time.fromisoformat(quiet["end"])
    today = local.date()
    now_utc = local.astimezone(timezone.utc)
    candidates = []
    for offset in (-1, 0, 1):
        candidate = _first_instant_at_or_after(
            today + timedelta(days=offset), end, tz)
        if candidate.astimezone(timezone.utc) > now_utc:
            candidates.append(candidate)
    if candidates:
        return min(candidates, key=lambda dt: dt.astimezone(timezone.utc))
    return _first_instant_at_or_after(today + timedelta(days=2), end, tz)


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
