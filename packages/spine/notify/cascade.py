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
from datetime import date, datetime, time, timedelta, timezone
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


def _first_local_instant(day: date, wall: time, tz) -> datetime:
    """First UTC instant at which the campus clock in `tz` reads `(day, wall)`
    or later.

    * Ordinary wall time: `fold=0` and `fold=1` map to the same UTC instant.
    * Repeated wall time (fall-back): `fold=0` precedes `fold=1`, so we take
      `fold=0` — the first pass through the repeated hour.
    * Nonexistent wall time (spring-forward gap): `fold=0` uses the pre-jump
      offset and lands after the gap while `fold=1` uses the post-jump offset
      and lands before it (`dt0_utc > dt1_utc`). Binary search on UTC
      microseconds finds the exact transition instant, which is the first
      instant the local clock reads `>= (day, wall)`.
    """
    naive = datetime.combine(day, wall)
    dt0_utc = naive.replace(tzinfo=tz, fold=0).astimezone(timezone.utc)
    dt1_utc = naive.replace(tzinfo=tz, fold=1).astimezone(timezone.utc)
    if dt0_utc <= dt1_utc:
        return dt0_utc
    span = int((dt0_utc - dt1_utc) // timedelta(microseconds=1))
    left, right = 0, span
    while left < right:
        mid = (left + right) // 2
        probe = dt1_utc + timedelta(microseconds=mid)
        if probe.astimezone(tz).replace(tzinfo=None) >= naive:
            right = mid
        else:
            left = mid + 1
    return dt1_utc + timedelta(microseconds=left)


def _active_window(local: datetime, quiet: dict) -> tuple[datetime, datetime] | None:
    """Return `(start_utc, end_utc)` of the quiet-hours occurrence containing
    `local`, or `None` when `local` is outside quiet hours.

    Each calendar date defines one contiguous `[start_utc, end_utc)` interval
    on the UTC timeline (same-day when `start < end`, wrapping to the next
    calendar date when `start > end`, empty when `start == end`). Evaluating
    containment on the UTC timeline guarantees two invariants across every
    clock change (#896):
    * Spring forward: a skipped window boundary resolves to the jump instant,
      the first moment the campus clock reads that boundary or later.
    * Fall back: once quiet hours begin at the first (`fold=0`) pass of
      `start`, they remain active continuously through `fold=1` until `end`,
      and an overnight window that ended at `fold=0` never re-enters during
      `fold=1`.
    """
    start = time.fromisoformat(quiet["start"])
    end = time.fromisoformat(quiet["end"])
    if start == end:
        return None
    tz = local.tzinfo
    now_utc = local.astimezone(timezone.utc)
    today = local.date()
    for delta in (-2, -1, 0, 1):
        start_day = today + timedelta(days=delta)
        end_day = start_day if start < end else start_day + timedelta(days=1)
        start_utc = _first_local_instant(start_day, start, tz)
        end_utc = _first_local_instant(end_day, end, tz)
        if start_utc <= now_utc < end_utc:
            return start_utc, end_utc
    return None


def _in_quiet_hours(local: datetime, quiet: dict) -> bool:
    return _active_window(local, quiet) is not None


def _next_window_end(local: datetime, quiet: dict) -> datetime:
    active = _active_window(local, quiet)
    tz = local.tzinfo
    if active is not None:
        return active[1].astimezone(tz)
    end = time.fromisoformat(quiet["end"])
    now_utc = local.astimezone(timezone.utc)
    today = local.date()
    for delta in (-1, 0, 1, 2):
        end_utc = _first_local_instant(today + timedelta(days=delta), end, tz)
        if end_utc > now_utc:
            return end_utc.astimezone(tz)
    return _first_local_instant(today + timedelta(days=2), end, tz).astimezone(tz)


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
    ordered = [c for c in CASCADE_ORDER if c in channels]
    ordered += [c for c in channels if c not in CASCADE_ORDER]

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
    now_utc = now.astimezone(timezone.utc)
    base_utc = now_utc
    reason = unplaced_reason
    if held_class:
        local = now.astimezone(ZoneInfo(tenant_timezone))
        active = _active_window(local, quiet_hours)
        if active is not None:
            _, base_utc = active
            release_local = base_utc.astimezone(local.tzinfo)
            reason = (f"held for quiet hours "
                      f"({quiet_hours['start']}–{quiet_hours['end']} "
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
        deferred = at.astimezone(now.tzinfo) if at > now_utc else None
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
