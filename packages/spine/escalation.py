"""E5.3 FLOOR 4's ENGINE — the clock over waiting (Movement 2 of THE
THIRTEENTH COUNCIL, 2026-08-27).

The floor's operative clause: *"approval delay cannot become a quiet
veto: guidance blocked beyond the policy SLA forces a visible, logged
escalation."* Until this module, that sentence had no machinery — the
reckoning's H1: *"A gas-leak card drafted at 2:14 AM with the approver
asleep sits in `draft` forever; no one is told, and no one is told that
no one was told."* `spine.escalation_tasks` had zero writers and zero
readers since 0003 created it; `spine.cards.stale_pending` had never once
been true.

**THE THREE WRITES ARE ONE TRANSACTION, and they do NOT go through
`commit_action` — deliberately.** The stale acts move the `stale_pending`
axis, and `commit_action` writes only base/resolve/protect — driving them
through it would silently no-op the one axis they exist to move (its own
docstring now names this narrowness). **(R-1, 2026-09-24: the engine now
reads the whole card and writes overlay and `prior_terminal` too, and it
REFUSES an effect that moves this axis whole — the waiting task is this
module's to write — so the bypass stands, for that reason.)**
So the sweep performs Q-18's own
three writes directly: the SEAL (the waiting class's literal into
`event_staging`), the TASK (`spine.escalation_tasks`, idempotent under
0115's one-open-per-kind index), and the AXIS (`stale_pending = true`,
which 0115's `stale_blocks_terminals` CHECK makes a real wall: a card
carrying an open escalation cannot reach any terminal until a named human
answers the clock).

**~~WHAT THIS SWEEP DOES NOT MEASURE~~ — THE ACK ARM LIFTED
2026-08-28 (R-2):** the refusal above was written when nothing created
`spine.assignment_states` rows; `assign/store.py` now SEALS both acts,
so the assignment-ack clock is swept (the third arm below, clocked by
each row's own `ack_deadline`). The original sentence, kept for the
reason it was right: a sweep over a writerless table *would run
correctly over nothing and report a calm campus, "the most
dangerous possible lie."* The action and its literal are law; its sweep
arm lands with the assignment writer. Seed #16's correction clock waits
for its lane the same way. (The `pending_approval` state is NOT such a
lane: its writer `reassess_notice` has no production caller today, but
covering it costs one word in a query over a populated table with no
calm-campus risk — so it is swept, per D-081's one-class ruling, rather
than listed here.)

**THE CLOCKS WERE BORROWED, AND THE WINDOW HOUR CAME** (0115 → 0118):
no approval-SLA number was ever ratified when this engine shipped, so
the approval clock borrowed seed #12's RATIFIED ack pair (30 min urgent
/ 4 h routine) and the waiting-card clock borrowed seed #17's ratified
4 h — each row's `ratified_by` naming the borrow and promising his
numbers at the window hour as a version-2 row. **The sitting happened
(2026-08-28, in council): he RATIFIED the borrowed numbers as his own —
the values did not move, the authority did — and 0118 is the promised
version-2 row, re-witnessed live by the apply harness. Gate B revisits
with real volume.** An UNCLASSIFIED draft (urgency NULL) gets the URGENT
clock: the direction of error on an unknown band is toward the person
waiting. `elevated` takes the routine clock — the D-136 boundary put
`elevated` below `urgent`, and a machine may not re-litigate that line
here.
"""
from __future__ import annotations

import json

from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant
from packages.spine.api import report_surface
from packages.spine.triage.holds_refusal import HoldsDomainRefused

#: The waiting classes this sweep clocks, and the literal each seals.
#: `notice_draft` rides `notice.stale_escalated` (floor 4's approval
#: clock, carried by the statespec's `notice_stale`); the card classes
#: ride `report.stale_escalated` (`stale_escalate`'s own literal — the
#: sweep's set GREW past the statespec guard's, lawfully: the three
#: writes bypass `commit_action` by this module's own header, so the
#: guard never binds the sweep, and each joiner carries its ruling).
#: 'understanding' joined 2026-08-28 (R-1 — the claim REWRITTEN after
#: the door caught a stale cause: the dirty prompt was F-11-cured into
#: `triage_review` a fortnight before this arc). What actually rests
#: here is the CRASH-STRAND — process death mid-pass, a failed
#: best-effort landing, or the seal/advance gap the worker now recovers
#: narrowly — and a healthy pass is seconds, so the ratified 240 minutes
#: can only ever catch a strand. The worker re-picks the base each beat
#: WHERE THE UNDERSTANDING SEAM IS CONFIGURED; on a campus whose seam is
#: down (organ 1 reports `unconfigured` and picks nothing) THIS CLOCK IS
#: THE ONLY COVER — which is the floor working, not a gap: silence
#: noticed, a human told.
#: 'triaged' joined 2026-08-29 (the 4AM council's R-1 ruling: "(a) the
#: waiting-clock arm", the founder's word the R-1 docket required —
#: "widening a ratified clock's scope over a pre-existing population
#: needs his word"). What rests here is R-1's OWN LIMBO: a
#: narrow-recovered card lands in unratified-`triaged` — counted by
#: organ 6, worked by nothing, ~~reachable by no human lever~~ — and,
#: per W14-4's no-re-zero law, its BIRTH age is the age; a ratified card
#: that routes onward leaves this base in seconds, so the 240-minute
#: clock can only ever catch a card nobody is moving, of either
#: flavor. The floor tells a human; the human's levers stay the
#: ratify/override paths their own laws name.
#: THE STRIKE ABOVE, DATED: ~~"reachable by no human lever"~~ — RETIRED
#: 2026-08-29 by BOOK_DELTAS_3 row 5's own ratified cure, the very widen
#: this clause was the whole premise for. `operator_ratify` is now
#: lawful FROM `triaged` (`statespec/model.py`'s `operator_ratify` guard,
#: `s.base in (Base.TRIAGE_REVIEW, Base.TRIAGED)`; `triage/ratify.py`'s
#: `_RATIFY_BASES = _lawful_bases("operator_ratify")`), so a named human
#: HAS a lever here. Struck and kept, never deleted: the clause was true
#: until the widen landed, and it is the reason the widen exists.
#: STILL NOT CURED, so do not read the strike as more than it is:
#: ratifying closes NO escalation task — only `resolve_stale_task`
#: below writes `resolved_at` — and it does not move the card off this
#: base, because organ 6's calendar seam reports `unconfigured` on every
#: campus (witnessed by `test_triage_exits.py`'s
#: `test_the_organ_says_UNCONFIGURED_rather_than_a_QUIET_ZERO`). The
#: 30-second resolve/re-open race is untouched for the CLOSING path.
#: CITED BY NAME, NOT BY LINE, 2026-08-29: a bare line number in a
#: correction block is the third stale cite this campaign has minted
#: inside a document written to prosecute stale cites. The symbol
#: survives the drift; the number does not.
_CARD_WAITING_BASES = ("received", "understanding", "triage_review",
                       "routing_exception", "triaged")

#: THE HANDOFF WAIT'S CADENCE, ratified (ruling 189 of 2026-09-30: Registry
#: row 15's "2 min per contact, 3 attempts before next rung"): a claimed
#: owner of a manual emergency episode has two minutes from the claim, and
#: from each of the first three human-recorded attempts after it, to act
#: again; the fourth does not reset it (the rung is spent).
# ponytail: constants, not a read of 0127's settings row — that row does not
# carry these values until the 0127 amendment ruling 189 names writes them;
# read them from it then.
HANDOFF_MINUTES_PER_CONTACT = 2
HANDOFF_ATTEMPTS_PER_RUNG = 3


def _clock_minutes(cur, key: str) -> dict:
    cur.execute(
        "SELECT value FROM spine.send_policy WHERE policy_key = %s "
        "ORDER BY version DESC LIMIT 1", (key,))
    row = cur.fetchone()
    if row is None:
        # LOUD, never a quiet zero: a missing clock row means the sweep
        # cannot know what "too long" is, and guessing would be the
        # machine inventing a floor's number.
        raise LookupError(
            f"send_policy carries no {key!r} row — the floor-4 clock is "
            "unconfigured and this sweep refuses to guess a number")
    return row[0]


def sweep_stale(conn, *, tenant_id: str, now=None) -> dict:
    """One pass of the clock. Returns counts, never rows with people in
    them: `{"notice_tasks": n, "card_tasks": m}` — tasks OPENED this
    pass (an already-open task is idempotently skipped by the store).

    `now` is accepted for signature symmetry with the beat's organs and
    deliberately unused: the ages below are measured by the DATABASE's
    clock against its own `created_at` stamps — one clock, the same one
    the rest of the durable machinery reads (`DbProviderHealth`'s lesson).
    """
    del now  # the database's clock is the clock — see docstring
    opened_notices = 0
    opened_cards = 0
    with conn.cursor() as cur:
        # THE ONE GUARD, before any tenant-scoped read — the oracle's own
        # tenancy tooth caught this module shipping without it (the M2
        # gate went RED on exactly this line's absence). On the bypassing
        # role a mis-set tenant does not read EMPTY, it reads ANOTHER
        # CAMPUS, full and valid — and this sweep would then open
        # escalations, seal literals and flip stale_pending on cards that
        # belong to someone else. The guard proves the SESSION may see
        # this tenant before a single row moves.
        assert_session_tenant(cur, tenant_id)
        approval = _clock_minutes(cur, "approval_escalation")
        waiting = _clock_minutes(cur, "waiting_card_escalation")

    # ── the APPROVAL clock: drafts older than the policy SLA ──────────
    with conn.cursor() as cur:
        cur.execute(
            "SELECT n.card_id, min(n.notice_id::text), min(n.created_at), "
            "  bool_or(n.urgency IN ('urgent','critical') OR n.urgency IS NULL) "
            "FROM spine.notices n JOIN spine.cards c "
            "  ON c.tenant_id = n.tenant_id AND c.card_id = n.card_id "
            # BOTH draft-side states, deliberately: D-081 (2026-08-14)
            # ruled `draft` and `pending_approval` one class ("byte-
            # identical… both are DRAFT-side"), and ARCHITECTURE §5.6's
            # clause is "an APPROVAL SITTING past the campus SLA" — which
            # is `pending_approval` literally. A door caught the first
            # cut sweeping 'draft' alone: an undisclosed narrowing of the
            # floor's own operative clause.
            "WHERE n.tenant_id = %s AND n.state IN "
            "  ('draft','pending_approval') "
            "  AND c.base = 'active' "
            "  AND now() - n.created_at > make_interval(mins => CASE WHEN "
            "    n.urgency IN ('urgent','critical') OR n.urgency IS NULL "
            "    THEN %s ELSE %s END) "
            "GROUP BY n.card_id",
            (tenant_id, approval["urgent_minutes"],
             approval["routine_minutes"]))
        breached = cur.fetchall()
    for card_id, notice_id, oldest, tight_clock in breached:
        clock = (approval["urgent_minutes"] if tight_clock
                 else approval["routine_minutes"])
        opened_notices += _open(
            conn, tenant_id=tenant_id, card_id=str(card_id),
            kind="notice_draft", literal="notice.stale_escalated",
            payload={"notice_id": notice_id,
                     "clock_minutes": clock,
                     "oldest_draft_at": oldest.isoformat()})

    # ── the WAITING-CARD clock: pre-track cards nobody is moving ──────
    # NOT the card an un-anchored appeal births (ruling 252, 2026-10-11;
    # maker 4976): it carries no report, no organ moves it off `received`
    # and no named human can; measured, this clock took it for a card
    # nobody moved and would re-open its task after every answer, forever.
    # Excluded by its appeal, not by the missing report: this module's
    # witnesses build their waiting cards bare. The appeal's own aging is
    # `appeal.py`'s owed clock.
    with conn.cursor() as cur:
        cur.execute(
            "SELECT c.card_id, c.base, c.created_at FROM spine.cards c "
            "WHERE c.tenant_id = %s AND c.base = ANY(%s) "
            "  AND now() - c.created_at > make_interval(mins => %s) "
            "  AND NOT EXISTS (SELECT 1 FROM spine.appeals a "
            "    WHERE a.tenant_id = c.tenant_id AND a.card_id = c.card_id "
            "    AND a.concerns ? 'uncovered_claim')",
            (tenant_id, list(_CARD_WAITING_BASES), waiting["minutes"]))
        stuck = cur.fetchall()
    for card_id, base, since in stuck:
        opened_cards += _open(
            conn, tenant_id=tenant_id, card_id=str(card_id),
            kind=f"card_waiting_{base}", literal="report.stale_escalated",
            # `card_created_at`, not "waiting_since": the age measured is
            # the card's BIRTH age (W14-4's no-re-zero law — a card
            # re-entering a pre-track base late in life escalates
            # immediately, loud and toward the person), and the label
            # must not claim a finer clock than the one that ran.
            payload={"base": base, "clock_minutes": waiting["minutes"],
                     "card_created_at": since.isoformat()})
    # ── the ASSIGNMENT-ACK clock: §5.4's promise, measurable at last ──
    # (R-2, 2026-08-28: the table has a WRITE PATH now — assign/store.py
    # seals both acts — so the calm-campus refusal this module carried
    # lifts for THIS arm. ~~The writers have NO PRODUCTION CALLER yet —
    # the console dispatcher lane is unbuilt~~ — THE DISPATCHER LANE
    # LANDED 2026-08-29 (his REC-1 lock, both organs): the console's
    # gated `/dispatch` acts are the production callers, so a deployed
    # campus's `ack_tasks` now measures real assignments the moment a
    # seat makes one.) The clock is the ROW'S OWN
    # `ack_deadline` — the value a named human set at assignment; no
    # policy row, no borrowed number. The sweep performs Q-18 ②'s ruled
    # `assign_stale` action in the same three-writes shape: the task,
    # the ratified literal `assign.stale_escalated`, the axis.
    opened_acks = 0
    with conn.cursor() as cur:
        cur.execute(
            "SELECT a.card_id, a.assignment_id, a.assignee_ref, "
            "       a.ack_deadline "
            "FROM spine.assignment_states a "
            "JOIN spine.cards c ON c.tenant_id = a.tenant_id "
            "  AND c.card_id = a.card_id "
            "WHERE a.tenant_id = %s AND a.state = 'assigned' "
            "  AND a.ack_deadline < now() "
            "  AND c.base NOT IN ('resolved','closed_unverified',"
            "'closed_not_campus','merged')",
            (tenant_id,))
        unacked = cur.fetchall()
    for card_id, assignment_id, assignee, deadline in unacked:
        opened_acks += _open(
            conn, tenant_id=tenant_id, card_id=str(card_id),
            kind="assignment_ack", literal="assign.stale_escalated",
            payload={"assignment_id": str(assignment_id),
                     "assignee": assignee,
                     "ack_deadline": deadline.isoformat()})
    # ── the ROUTED-UNASSIGNED clock: a card at (active, owner_assigned)
    # that no dispatcher assigns — Journey 2's G2, FOUNDER RULING 74 of
    # 2026-09-24 (`exchange/RULINGS_2026-09-24.md`; design
    # `exchange/journey2-wiring-2026-09-24/DESIGN-INVESTIGATION.md` §3.2).
    # THE CLOCK IS THE SEALED `ack_deadline` — the value `route_card` seals
    # into `route.resolved` at routing, per urgency from the graph's policy
    # node (§5.2: "acknowledgment clocks start at assignment") — and this
    # arm is that sealed value's FIRST READER. An OVERRIDE-routed card
    # carries no sealed deadline (`route/apply.py::override` seals
    # `owner_ref`, `override_reason`, `overrides` and `_actor` — never an
    # `ack_deadline`) and falls to the ratified `waiting_card_escalation`
    # row (0115, 240 min) by the card's BIRTH age (W14-4's no-re-zero
    # law); the payload names WHICH clock ran. No ratified number is
    # widened and no policy key is added.
    # NOT a sixth entry in `_CARD_WAITING_BASES`: that arm clocks a BASE by
    # birth age and would time every `active` card, including ones being
    # worked; this predicate is the TUPLE. `resolve = 'owner_assigned'`
    # already excludes an acknowledged card (`assign/store.py::acknowledge`
    # fires `resolve_ack`); the NOT EXISTS keeps an assigned-but-unacked
    # card on the ack arm above and nowhere else. The seal is read from
    # `event_staging`, newest `route.resolved` first: the fold marks a
    # staged row `folded` and never removes it. Literal
    # `report.stale_escalated` (0002): the statespec's `stale_escalate`
    # guard admits `Base.ACTIVE`, and this sweep bypasses `commit_action`
    # by this module's own header; `assign.stale_escalated` is §5.4's word
    # for "`assigned` without ack", and no assignment exists here.
    opened_routed = 0
    with conn.cursor() as cur:
        cur.execute(
            "SELECT c.card_id, r.ack_deadline, c.created_at, "
            "       c.created_at + make_interval(mins => %s) "
            "FROM spine.cards c "
            "LEFT JOIN LATERAL ("
            "  SELECT (s.payload->>'ack_deadline')::timestamptz AS ack_deadline "
            "  FROM spine.event_staging s "
            "  WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id "
            "    AND s.literal = 'route.resolved' "
            "  ORDER BY s.created_at DESC, s.staging_seq DESC LIMIT 1) r "
            "  ON true "
            "WHERE c.tenant_id = %s AND c.base = 'active' "
            "  AND c.resolve = 'owner_assigned' "
            "  AND NOT EXISTS (SELECT 1 FROM spine.assignment_states a "
            "    WHERE a.tenant_id = c.tenant_id AND a.card_id = c.card_id "
            "      AND a.state IN ('assigned', 'assignee_acknowledged')) "
            "  AND CASE WHEN r.ack_deadline IS NOT NULL "
            "           THEN r.ack_deadline < now() "
            "           ELSE now() - c.created_at > make_interval(mins => %s) "
            "      END",
            (waiting["minutes"], tenant_id, waiting["minutes"]))
        unassigned = cur.fetchall()
    for card_id, sealed, born, by_row in unassigned:
        if sealed is not None:
            clock = {"clock": "ack_deadline", "deadline": sealed.isoformat()}
        else:
            clock = {"clock": "waiting_card_escalation",
                     "clock_minutes": waiting["minutes"],
                     "card_created_at": born.isoformat(),
                     "deadline": by_row.isoformat()}
        opened_routed += _open(
            conn, tenant_id=tenant_id, card_id=str(card_id),
            kind="card_waiting_owner_assigned",
            literal="report.stale_escalated",
            payload={"resolve": "owner_assigned", "card_id": str(card_id),
                     **clock})
    # ── the HANDOFF-UNCONFIRMED clock: a claimed emergency nobody ends ──
    # (J6, 2026-10-11; the founder's ruling 246, and §5.8: "the handoff wait
    # is a named member of the W3-2 floor-4 waiting-task clock class", with
    # `handoff_unconfirmed past seed` on §8.1's page list by name — the page
    # lane's arm 1 pages every open task after hours.) A manual episode a
    # named human has CLAIMED, on a card whose hold is still live, whose
    # owner has let the cadence run out: two minutes since the claim or the
    # latest of the first three human-recorded attempts after it. The claim
    # is the episode's newest `owner_claimed` fact (a re-claim restarts the
    # rung). An unclaimed manual episode is pass 5's page, not this clock.
    # (J6 round 2, door 4993's A5: a task this clock opened — open, or
    # answered by a named human — after the claim and after every recorded
    # attempt since stands; the clock opens another only once a new attempt
    # or a re-claim follows it, so at most one task per attempt count and an
    # answer is not undone by the next sweep.)
    opened_handoffs = 0
    with conn.cursor() as cur:
        cur.execute(
            "SELECT h.card_id, h.episode_id, greatest(k.at, a.at) "
            "FROM spine.emergency_handoffs h "
            "JOIN spine.cards c ON c.tenant_id = h.tenant_id "
            "  AND c.card_id = h.card_id "
            "CROSS JOIN LATERAL (SELECT max(s.created_at) AS at "
            "  FROM spine.event_staging s WHERE s.tenant_id = h.tenant_id "
            "  AND s.card_id = h.card_id "
            "  AND s.literal = 'redirect.handoff_progress' "
            "  AND s.payload->>'episode_id' = h.episode_id::text "
            "  AND s.payload->>'operation' = 'owner_claimed') k "
            "CROSS JOIN LATERAL (SELECT max(f.created_at) AS at FROM ("
            "  SELECT s.created_at FROM spine.event_staging s "
            "  WHERE s.tenant_id = h.tenant_id AND s.card_id = h.card_id "
            "  AND s.literal = 'redirect.contact_attempted' "
            "  AND s.payload->>'variant' = 'human_recorded' "
            "  AND s.created_at >= k.at "
            "  ORDER BY s.created_at LIMIT %s) f) a "
            "WHERE h.tenant_id = %s AND h.phase = 'manual_required' "
            "  AND h.owner_operator_id IS NOT NULL "
            "  AND c.overlay IN ('engaged', 'contact_attempted') "
            "  AND now() - greatest(k.at, a.at) "
            "      > make_interval(mins => %s) "
            "  AND NOT EXISTS (SELECT 1 FROM spine.escalation_tasks t "
            "    WHERE t.tenant_id = h.tenant_id AND t.card_id = h.card_id "
            "    AND t.kind = 'handoff_unconfirmed' "
            "    AND t.opened_at >= greatest(k.at, (SELECT max(s.created_at) "
            "      FROM spine.event_staging s WHERE s.tenant_id = h.tenant_id "
            "      AND s.card_id = h.card_id "
            "      AND s.literal = 'redirect.contact_attempted' "
            "      AND s.payload->>'variant' = 'human_recorded' "
            "      AND s.created_at >= k.at)))",
            (HANDOFF_ATTEMPTS_PER_RUNG, tenant_id,
             HANDOFF_MINUTES_PER_CONTACT))
        unconfirmed = cur.fetchall()
    for card_id, episode_id, since in unconfirmed:
        opened_handoffs += _open(
            conn, tenant_id=tenant_id, card_id=str(card_id),
            kind="handoff_unconfirmed", literal="report.stale_escalated",
            payload={"episode_id": str(episode_id),
                     # J6 round 3, door 5042's A1: the moment the cadence
                     # ran from — the claim, or the latest of the first
                     # three recorded attempts after it, by any named human;
                     # never "the owner's last act" (the waiting-card arm's
                     # own rule: no label finer than the clock that ran).
                     "cadence_from": since.isoformat(),
                     "minutes_per_contact": HANDOFF_MINUTES_PER_CONTACT,
                     "attempts_per_rung": HANDOFF_ATTEMPTS_PER_RUNG})
    return {"notice_tasks": opened_notices, "card_tasks": opened_cards,
            "ack_tasks": opened_acks, "routed_tasks": opened_routed,
            "handoff_tasks": opened_handoffs}


def open_task(cur, *, tenant_id: str, card_id: str, kind: str) -> str | None:
    """The TASK and the AXIS — the one writer of both. Opens a task of
    `kind` on the card (idempotent under 0115's one-open-per-kind index) and
    sets `stale_pending`; returns the new task's id, or `None` when one of
    that kind is already open (and then writes nothing).

    Extracted 2026-09-30 from `_open` below (the ride-back ask, U-RP; plan
    v3 §1.7; maker 4718), so a reporter's second No opens its escalation
    (`kind='ride_back_negatives'`) inside the No's own transaction through
    the SAME writer the sweep uses. It seals nothing: the sweep's `_open`
    stages its clock's word beside it, and the second No carries the task
    id inside its own `verification.negative` — no escalation word is true
    of "a second No" (`report.stale_escalated` names a clock that ran out).
    The caller owns the transaction."""
    if kind == "handoff_unconfirmed":
        report_surface.require_fictional(cur, tenant_id)
    cur.execute("SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE",
                (tenant_id, card_id))
    if cur.fetchone() is None:
        raise LookupError(card_id)
    cur.execute(
        "INSERT INTO spine.escalation_tasks (tenant_id, card_id, "
        "kind) VALUES (%s, %s, %s) "
        "ON CONFLICT (tenant_id, card_id, kind) "
        "  WHERE resolved_at IS NULL DO NOTHING "
        "RETURNING task_id",
        (tenant_id, card_id, kind))
    row = cur.fetchone()
    if row is None:
        return None
    cur.execute(
        "UPDATE spine.cards SET stale_pending = true "
        "WHERE tenant_id = %s AND card_id = %s",
        (tenant_id, card_id))
    return str(row[0])


def _open(conn, *, tenant_id, card_id, kind, literal, payload) -> int:
    """Q-18's three writes, one transaction: the task, the seal, the
    axis. Returns 1 if a task was OPENED, 0 if one was already open (the
    seal and the axis then stay untouched — an open task means the campus
    was already told, and telling it again every beat would bury the
    telling that mattered). The task and the axis are `open_task`'s."""
    with conn.transaction():
        with conn.cursor() as cur:
            try:
                task_id = open_task(cur, tenant_id=tenant_id, card_id=card_id, kind=kind)
            except report_surface.ScopeUnavailable:
                # Only the new J6 arm is off; old clocks/debt remain.
                return 0
            if task_id is None:
                return 0
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, literal, json.dumps({
                    **payload, "kind": kind, "task_id": task_id,
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}})))
    return 1


def resolve_stale_task(conn, *, tenant_id: str, task_id: str,
                       actor_ref: str, reason: str, scope_context=None, task_receipt=None) -> None:
    """`stale_resolved` — a NAMED HUMAN answers the clock.

    The statespec rules this act INTERNAL ("no table literal"), so the
    record of the answer is the TASK ROW itself: `resolved_by` and
    `resolution_note`, all-or-none with the timestamp (0115's CHECK). The
    card's `stale_pending` clears ONLY when its last open task closes —
    two open clocks are two debts, and paying one does not pay the other.
    """
    if not has_visible_character(actor_ref):
        raise HoldsDomainRefused(
            "answering an escalation needs a named human — an unnamed "
            "resolution is the anonymous gravity the console refuses")
    if not has_visible_character(reason):
        raise HoldsDomainRefused(
            "answering an escalation needs a recorded reason: the clock "
            "noticed silence, and 'handled' with no sentence behind it is "
            "how silence wins twice")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            # Locator is not authority. Lock parent first, then lock/revalidate child.
            cur.execute("SELECT card_id FROM spine.escalation_tasks WHERE tenant_id=%s AND task_id=%s", (tenant_id, task_id))
            located = cur.fetchone()
            if located and located[0] is not None:
                cur.execute("SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE", (tenant_id, located[0]))
                if cur.fetchone() is None: raise LookupError(task_id)
            cur.execute("SELECT kind,card_id FROM spine.escalation_tasks WHERE tenant_id=%s AND task_id=%s FOR UPDATE",
                        (tenant_id, task_id))
            task = cur.fetchone()
            if task and (not located or task[1] != located[0]):
                raise RuntimeError("stale task association changed")
            if task is not None and task[0] == "handoff_unconfirmed":
                report_surface.require_fictional(cur, tenant_id)
            if scope_context is not None and (scope_context.proof is not None
                    or (task is not None and task[0] == "handoff_unconfirmed")):
                identity = report_surface.require_scope(cur, tenant_id, scope_context)
                if identity["handle"] != actor_ref:
                    raise report_surface.ScopeUnavailable()
            cur.execute(
                "UPDATE spine.escalation_tasks SET resolved_at = now(), "
                "resolved_by = %s, resolution_note = %s "
                "WHERE tenant_id = %s AND task_id = %s "
                "  AND resolved_at IS NULL "
                "RETURNING card_id,resolved_at",
                (actor_ref, reason, tenant_id, task_id))
            row = cur.fetchone()
            if row is None:
                raise HoldsDomainRefused(
                    f"no OPEN escalation task {task_id!r} in this campus — "
                    "it may be already answered, or not exist. Nothing was "
                    "written")
            card_id = row[0]
            if card_id is not None:
                cur.execute(
                    "UPDATE spine.cards c SET stale_pending = false "
                    "WHERE c.tenant_id = %s AND c.card_id = %s "
                    "  AND NOT EXISTS (SELECT 1 FROM spine.escalation_tasks "
                    "    t WHERE t.tenant_id = c.tenant_id "
                    "    AND t.card_id = c.card_id "
                    "    AND t.resolved_at IS NULL)",
                    (tenant_id, card_id))

            if task_receipt is not None:
                task_receipt.append({"task_id": str(task_id), "card_id": str(card_id), "resolved_at": row[1]})

def read_stale_tasks(conn, *, tenant_id: str) -> list[dict]:
    """The open clocks, oldest first — ids and kinds and ages, never a
    person (C3-4's law: ids and counts in a surface, never the people)."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT task_id, card_id, kind, opened_at, "
            "  round(extract(epoch FROM now() - opened_at) / 60) "
            "FROM spine.escalation_tasks "
            "WHERE tenant_id = %s AND resolved_at IS NULL "
            "ORDER BY opened_at", (tenant_id,))
        return [{"task_id": str(t), "card_id": str(c) if c else None,
                 "kind": k, "opened_at": o.isoformat(),
                 "age_minutes": int(m)}
                for t, c, k, o, m in cur.fetchall()]
