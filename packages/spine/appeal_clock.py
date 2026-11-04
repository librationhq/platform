"""THE APPEAL'S TWO CLOCKS — an unanswered appeal is never left unbounded.

An appeal ("this is wrong", `appeal.py`) is routed to a named seat when it
opens. This organ, one step of the worker beat, runs two clocks over every
unanswered `spine.appeals` row, whatever door opened it (anchored, un-anchored,
a second person's same-words appeal joined to another's card, one drained from
`intake_overflow`): both key on the table, never on the door. The decision
record is the campaign's STREAMS/QUESTIONS/Q-005-SUBSTITUTE-1.md (D1-D11), a
path outside this repository.

**THE ORIGIN** of both clocks is the appeal's receipt, read in one SQL term:
the earlier of `created_at` (immutable, 0112) and the `provenance.time` its
own sealed `appeal.opened` carries. For an appeal opened at the door the two
are the same moment; for one drained from the queue, `provenance.time` is when
it was received and `created_at` is the drain, so the clock runs from receipt.
A collapse writes no row and moves no origin.
ponytail: the two stamps come from two clocks (the API host's and the
database's), so a door-opened appeal's origin can lead `created_at` by the
hosts' skew; one clock for both if that skew ever matters.

**THE PICKUP CLOCK** asks whether a named human has acted on the appeal. Its
one page is the appeal's `appeal_pickup` page (subject: the appeal id, so one
per appeal ever, `page_one_per_subject`), written to the on-call contact:
  * DANGER (the tripwire verdict sealed on `appeal.opened`, never a second
    judgment): one page, from one lane, at any hour. On a fictional campus
    the governed handoff (`triage/handoff.py`) owns two shapes, and they get
    no `appeal_pickup` page from here. One is an un-anchored first appeal on
    the bare card it is born with (pass 1d). The other is an anchored appeal
    whose own engagement put its report's card in discovery: no report on the
    card and no earlier appeal on it sealed a hit, and the handoff can still
    page the card or has. It can while the card is `contact_attempted` (pass
    1), or `engaged` with a web report (pass 1c) or wholly texted (pass 1b);
    it has when an episode on the card has its `page_id`.
    This lane pages every other danger appeal at once, once: one on a terminal
    card, which its hit could not engage; one on a card whose hold ran or is
    live from an earlier hit; a joined one; one on a campus that is not
    fictional; one engaging a card no pass nominates (the other report
    channels; no door reaches this today, since no such report has a receipt);
    and one whose hold a named seat ended before the handoff paged, since that
    act names the card and not the appeal, so it is not pickup. All of this is
    read from records at each sweep, in the one read, with no write.
    The wait this costs a deferred danger page, measured through both doors,
    a beat being `worker.BEAT_SECONDS` (30 seconds, a knob): with no artifact
    or no governed seam, her render, then pass 1 and pass 5, is two beats, so
    up to about a minute after it. With a governed seam, whether the
    attempt is accepted or refused, the handoff still pages once, on the
    first beat past the episode's first deadline (her render + 60 seconds),
    so up to about 90 seconds after it; a named seat's act before then ends
    the hold and this lane pages instead. A never-rendered card older than
    `UNRENDERED_MINUTES` (`triage/release.py`, 2 minutes, provisional) is
    paged on the next beat, and a younger one waits for that age, which is
    the age of the card her report was born with, not of her appeal. The
    answer clock below does not wait.
    ponytail: the deferral rests on the handoff organ. In a beat it raises, a
    deferred appeal gets no page from either lane and the beat's `errors` say
    so, as an un-anchored first appeal always has; the handoff takes it up on
    its next good beat. A read of that organ's health here, if that ever
    matters.
    ponytail: the read restates the report mixes passes 1b and 1c nominate;
    `test_o10*` go red if a pass moves. A shared predicate if
    `triage/handoff.py` is ever opened to this unit. It leaves out pass 1c's
    render-seal term: the render route refuses a card at overlay `none`, and
    it moves an engaged card to `contact_attempted` in the seal's transaction,
    so this shape never sits `engaged` with a seal. It also leaves out pass
    1c's age: a young card is the handoff's wait, not this lane's.
  * AFTER HOURS (`window_at` says so, or the campus has no window): on the
    next sweep under the row `appeal_after_hours_pickup` = `at_once`; under
    `next_opening`, not until the window opens, then the business-hours clock
    from the opening.
  * BUSINESS HOURS: once the appeal is `inbound_text_pickup_minutes` old.
  An answer stops it. A console read does not. Acknowledging the page stops
  that page's own ladder (the page lane's stale arm), as for every page.
  ponytail: D5's third pickup act, a claim ("I hold this"), is not built: no
  route exists for it, so pickup is the page's acknowledgement or the answer,
  which errs toward more pages, never fewer.

**THE ANSWER CLOCK** asks whether a named human has sealed the answer
(`appeal.answered`, the only act that stops it). At `appeal_answer_hours`
from receipt it RE-ROUTES the appeal, as one transaction that holds its row
lock: `routed_to` becomes the roster's current backup seat (the highest
revision with a primary, its `backup` row, counted only when that seat is an
active seat of this campus), the step is sealed as
`appeal.routed{appeal_id, to, from, step: 2, clock, deadline}` and the new
holder is paged. With no such backup the holder stays, the seal says
`"backup": "none_configured"`, and the on-call contact is paged. At two
answer periods the appeal is OVERDUE: counted in this organ's return and paged
once per further period to the on-call contact and, when configured, the
backup. No machine ever answers or closes an appeal.
ponytail: an answer page's subject id is `uuid5(ANSWER_PAGES, "<appeal
id>:<period>:<slot>")`, so the page unique is the idempotence (a re-run, a
crash or a second worker never doubles a page); the price is that such a
page row's `subject_id` is not the appeal id, which its payload carries.
ponytail: until the backup's delivery lands (PG-2), page delivery delivers
every page row to the roster's primary whatever its contact, so a step-2 page
addressed to the backup reaches the primary's wire, and the delivery seal
says `slot: primary`; the record names the backup as holder and never claims
the backup was reached.

**WHAT IT NEVER DOES:** it opens no `spine.escalation_tasks` row and never
touches `cards.stale_pending`, so no terminal card is walled by a contest; it
pages no seat of another campus (the tenant guard first, every read scoped);
its pages and seals carry only the appeal id, the clock, the step or period
and the class, never her words, `opened_by` or a reporter ref; it changes no
word she reads. It returns counts, never refs.

**CEILINGS, NAMED.**
  * ponytail: no coalescing. Until the coalescing unit lands, each appeal's
    ordinary page is its own and nothing bounds the page count (as ruling
    128's disclosure did for its class); it is a precondition for activation.
  * The campus health field that would show the overdue count and a missing
    backup is the console's, not built here; the beat's return carries the
    counts every beat.
  * `GET /api/console/appeals` lists an overdue appeal first after live holds
    with no code here, because it orders by `created_at` and one answer
    period serves the campus; an appeal drained after a later one but received
    before it can sort behind it inside the drain delay.
  * The three rows are platform-wide (`send_policy`), PROVISIONAL under ruling
    72 as amended by ruling 209; per-campus values are a later schema act. A
    missing row raises into the beat's errors, never a guessed number.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone

from packages.spine.paging import _ack_minutes, _page
from packages.spine.tenancy import assert_session_tenant

_ACTOR = {"type": "system_job", "ref": "appeal_clock.sweep"}
#: The fixed namespace of the answer pages' subject ids (never change it: a
#: new namespace would page every open period again).
ANSWER_PAGES = uuid.UUID("5d1e7c0a-3b2f-4a6e-9c41-0a77e5c1a134")
#: ponytail: the window's last opening is found by walking `window_at` back a
#: minute at a time, at most this far (11,520 calls); a window that exposes
#: its opening if the scan ever costs a beat.
OPENING_SCAN = timedelta(days=8)


def answer_subject(appeal_id: str, period: int, slot: str) -> str:
    """The `appeal_answer` page's subject id for one seat in one period."""
    return str(uuid.uuid5(ANSWER_PAGES, f"{appeal_id}:{period}:{slot}"))


def _policy(cur, key: str) -> dict:
    cur.execute("SELECT value FROM spine.send_policy WHERE policy_key = %s "
                "ORDER BY version DESC LIMIT 1", (key,))
    row = cur.fetchone()
    if row is None:
        # LOUD, never a guessed number (`paging._ack_minutes`' law)
        raise LookupError(f"send_policy carries no {key!r} row — the appeal "
                          "clock is unconfigured and this sweep refuses to "
                          "guess")
    return row[0]


def _last_opening(window_at, moment):
    """The minute the open window began, walking `window_at` alone."""
    t = moment.replace(second=0, microsecond=0)
    for _ in range(int(OPENING_SCAN / timedelta(minutes=1))):
        if window_at(t - timedelta(minutes=1)) != "business_hours":
            return t
        t -= timedelta(minutes=1)
    return t


def _backup(cur, tenant_id: str) -> str | None:
    """The roster's current backup seat, only if an active seat here."""
    cur.execute(
        "SELECT b.seat_ref FROM spine.oncall_roster b "
        "JOIN spine.operators o ON o.tenant_id = b.tenant_id "
        "  AND o.handle = b.seat_ref AND o.active "
        "WHERE b.tenant_id = %s AND b.slot = 'backup' AND b.revision = ("
        "  SELECT max(p.revision) FROM spine.oncall_roster p "
        "  WHERE p.tenant_id = %s AND p.slot = 'primary')",
        (tenant_id, tenant_id))
    row = cur.fetchone()
    return row[0] if row else None


def sweep(conn, *, tenant_id: str, window_at=None, now=None, at=None) -> dict:
    """One pass of both clocks. Returns counts only.

    `window_at` is the campus window (None: after hours, the protective
    direction); `now` is the beat's aware moment, which picks the regime.
    ponytail: `at` is a witness-only instant for the ages, defaulting to the
    database's `now()`; the beat never passes it."""
    out = {"pickup_pages": 0, "danger_pages": 0, "rerouted": 0,
           "no_backup": 0, "answer_pages": 0, "overdue": 0}
    with conn.cursor() as cur:
        # THE ONE GUARD, before any tenant-scoped read (paging's law)
        assert_session_tenant(cur, tenant_id)
        ack_minutes = _ack_minutes(cur)
        pickup = _policy(cur, "inbound_text_pickup_minutes")["minutes"] * 60
        rule = _policy(cur, "appeal_after_hours_pickup")["rule"]
        hours = _policy(cur, "appeal_answer_hours")["hours"]
        cur.execute("SELECT contact_ref, channel FROM spine.oncall_contacts "
                    "WHERE tenant_id = %s", (tenant_id,))
        contact = cur.fetchone()
        if contact is None:
            out["unconfigured"] = "oncall_contact"
            return out
        cur.execute("SELECT COALESCE(%s::timestamptz, now())", (at,))
        clock = cur.fetchone()[0]
        cur.execute(
            "SELECT a.appeal_id::text, a.card_id, "
            "  LEAST(a.created_at, "
            "        (o.payload->'provenance'->>'time')::timestamptz), "
            "  COALESCE((o.payload->'tripwire'->>'hit')::boolean, false), "
            # the handoff's own danger shapes: see THE PICKUP CLOCK above.
            # The first arm needs no report term: an un-anchored appeal's card
            # never holds a report. The second needs no anchor term: an
            # un-anchored first appeal is the first arm's, and a joined one
            # has the first's sealed hit.
            "  t.synthetic AND (("
            "  a.concerns ? 'uncovered_claim' "
            "  AND NOT EXISTS (SELECT 1 FROM spine.appeals b "
            "    WHERE b.tenant_id = a.tenant_id AND b.card_id = a.card_id "
            "    AND b.created_at < a.created_at) "
            "  ) OR ("
            "  NOT EXISTS (SELECT 1 FROM spine.event_staging s "
            "    WHERE s.tenant_id = a.tenant_id AND s.card_id = a.card_id "
            "    AND s.literal = 'report.received' "
            "    AND (s.payload->'tripwire'->>'hit')::boolean) "
            "  AND NOT EXISTS (SELECT 1 FROM spine.appeals b "
            "    JOIN spine.event_staging s ON s.tenant_id = b.tenant_id "
            "      AND s.card_id = b.card_id AND s.literal = 'appeal.opened' "
            "      AND s.payload->>'appeal_id' = b.appeal_id::text "
            "    WHERE b.tenant_id = a.tenant_id AND b.card_id = a.card_id "
            "    AND b.created_at < a.created_at "
            "    AND (s.payload->'tripwire'->>'hit')::boolean) "
            "  AND (c.overlay = 'contact_attempted' "
            "    OR (c.overlay = 'engaged' AND ("
            "      EXISTS (SELECT 1 FROM spine.reports r "
            "        WHERE r.tenant_id = a.tenant_id "
            "        AND r.card_id = a.card_id "
            "        AND r.source_channel = 'member_web') "
            "      OR NOT EXISTS (SELECT 1 FROM spine.reports r "
            "        WHERE r.tenant_id = a.tenant_id "
            "        AND r.card_id = a.card_id "
            "        AND r.source_channel <> 'member_sms'))) "
            "    OR EXISTS (SELECT 1 FROM spine.emergency_handoffs h "
            "      WHERE h.tenant_id = a.tenant_id AND h.card_id = a.card_id "
            "      AND h.page_id IS NOT NULL)))), "
            "  EXISTS (SELECT 1 FROM spine.pages p "
            "    WHERE p.tenant_id = a.tenant_id "
            "    AND p.subject_kind = 'appeal_pickup' "
            "    AND p.subject_id = a.appeal_id) "
            "FROM spine.appeals a "
            "JOIN spine.tenants t ON t.tenant_id = a.tenant_id "
            "LEFT JOIN spine.cards c ON c.tenant_id = a.tenant_id "
            "  AND c.card_id = a.card_id "
            "LEFT JOIN spine.event_staging o ON o.tenant_id = a.tenant_id "
            "  AND o.card_id = a.card_id AND o.literal = 'appeal.opened' "
            "  AND o.payload->>'appeal_id' = a.appeal_id::text "
            "WHERE a.tenant_id = %s AND a.state <> 'answered' "
            "ORDER BY a.created_at, a.appeal_id", (tenant_id,))
        appeals = cur.fetchall()
    moment = now if now is not None else datetime.now(timezone.utc)
    regime = (window_at(moment) if window_at is not None
              else None) or "after_hours"
    opening = (_last_opening(window_at, moment)
               if regime == "business_hours" and rule == "next_opening"
               else None)
    for appeal_id, card_id, origin, hit, handoff_pages, picked in appeals:
        age = (clock - origin).total_seconds()
        klass = "danger" if hit else "ordinary"
        # ── the pickup clock ──
        if not picked and not (hit and handoff_pages):
            if hit:
                due = True
            elif regime == "after_hours":
                due = rule == "at_once"
            else:
                since = age
                if opening is not None and opening > origin:
                    since -= (opening - origin).total_seconds()
                due = since >= pickup
            if due:
                n = _page(conn, tenant_id=tenant_id,
                          subject_kind="appeal_pickup", subject_id=appeal_id,
                          card_id=card_id, contact_ref=contact[0],
                          channel=contact[1], ack_minutes=ack_minutes,
                          extra={"appeal_id": appeal_id,
                                 "clock": "appeal_pickup", "step": 1,
                                 "class": klass})
                out["danger_pages" if hit else "pickup_pages"] += n
        # ── the answer clock ──
        period = int(age // (hours * 3600))
        if period >= 1:
            _step_two(conn, tenant_id, appeal_id, card_id,
                      origin + timedelta(hours=hours), contact, ack_minutes,
                      klass, out)
        if period >= 2:
            out["overdue"] += 1
            with conn.cursor() as cur:
                backup = _backup(cur, tenant_id)
            seats = [("primary", contact[0])]
            if backup is not None:
                seats.append(("backup", backup))
            for slot, seat in seats:
                out["answer_pages"] += _page(
                    conn, tenant_id=tenant_id, subject_kind="appeal_answer",
                    subject_id=answer_subject(appeal_id, period, slot),
                    card_id=card_id, contact_ref=seat, channel=contact[1],
                    ack_minutes=ack_minutes,
                    extra={"appeal_id": appeal_id, "clock": "appeal_answer",
                           "period": period, "class": klass})
    return out


def _step_two(conn, tenant_id, appeal_id, card_id, deadline, contact,
              ack_minutes, klass, out) -> None:
    """Step 2, once: re-route to the backup (or keep the holder and say
    `none_configured`), seal it, page the new holder — one transaction."""
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SELECT state, routed_to FROM spine.appeals "
                    "WHERE tenant_id = %s AND appeal_id = %s FOR UPDATE",
                    (tenant_id, appeal_id))
        row = cur.fetchone()
        if row is None or row[0] == "answered":
            return  # an answer committed first: no step
        holder = row[1]
        backup = _backup(cur, tenant_id)  # afresh, never cached
        if not _page(conn, tenant_id=tenant_id, subject_kind="appeal_answer",
                     subject_id=answer_subject(appeal_id, 1, "holder"),
                     card_id=card_id,
                     contact_ref=backup if backup else contact[0],
                     channel=contact[1], ack_minutes=ack_minutes,
                     extra={"appeal_id": appeal_id, "clock": "appeal_answer",
                            "step": 2, "class": klass}):
            return  # stepped already (a re-run or a second worker)
        seal = {"appeal_id": appeal_id, "to": backup or holder,
                "from": holder, "step": 2, "clock": "appeal_answer",
                "deadline": deadline.isoformat()}
        if backup:
            cur.execute("UPDATE spine.appeals SET routed_to = %s, "
                        "state = 'routed' WHERE tenant_id = %s "
                        "AND appeal_id = %s", (backup, tenant_id, appeal_id))
            out["rerouted"] += 1
        else:
            seal["backup"] = "none_configured"
            out["no_backup"] += 1
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s, %s, %s, %s)",
            (tenant_id, card_id, "appeal.routed",
             json.dumps({**seal, "_actor": _ACTOR})))
        out["answer_pages"] += 1
