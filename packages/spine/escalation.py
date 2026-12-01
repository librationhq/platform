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
from datetime import datetime, timezone

import psycopg

from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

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

#: THE HANDOFF WAIT'S CADENCE, ratified (ruling 189 of 2026-09-30,
#: `exchange/RULINGS_2026-09-30.md:428`; Registry row 15): a claimed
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


#: THE FIVE ARMS, in the order the sweep runs them (issue 1205): the name an
#: arm carries in the sweep's partial report when it could not run, and the
#: count of tasks it opened.
STALE_ARMS = ("approval", "waiting_card", "assignment_ack",
              "routed_unassigned", "handoff_unconfirmed")
_ARM_COUNTS = ("notice_tasks", "card_tasks", "ack_tasks", "routed_tasks",
               "handoff_tasks")

#: The store's refusal that means the card CLOSED after its arm read it
#: (0115's CHECK, which declares the terminal bases): that card is skipped,
#: never counted as a failure. Named by the constraint, so the list of bases
#: stays the migration's and is never retyped here.
_CLOSED_SINCE_THE_READ = "stale_blocks_terminals"


class StaleSweepPartial(Exception):
    """Some of the sweep moved and some could not (issue 1205): `report` is
    the five counts of tasks opened, the failures counted by exception type
    (never its text, which can carry a row), the arms that could not run (by
    their `STALE_ARMS` name) and, under `failed_cards`, the ids of the cards
    that could not be escalated (a card id is a reference, never a person).
    The worker's organ records the sentence as the beat's `stale` error."""

    def __init__(self, report: dict, sentence: str):
        super().__init__(sentence)
        self.report = report


# ── THE ARMS' STATEMENTS ─────────────────────────────────────────────────
# ONE TEXT PER ARM serves the scan and the re-check under the card's lock
# (issue 1205): the scan passes NULL for the card and reads every due row;
# `_open`'s re-check passes the card, after its task's write, and is a plain
# read that takes no lock of its own.

# the APPROVAL clock: drafts older than the policy SLA
_APPROVAL_DUE = (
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
    "  AND (%s::uuid IS NULL OR n.card_id = %s::uuid) "
    "GROUP BY n.card_id")

# the WAITING-CARD clock: pre-track cards nobody is moving
_WAITING_DUE = (
    "SELECT c.card_id, c.base, c.created_at FROM spine.cards c "
    "WHERE c.tenant_id = %s AND c.base = ANY(%s) "
    "  AND now() - c.created_at > make_interval(mins => %s) "
    "  AND NOT EXISTS (SELECT 1 FROM spine.appeals a "
    "    WHERE a.tenant_id = c.tenant_id AND a.card_id = c.card_id "
    "    AND a.concerns ? 'uncovered_claim') "
    "  AND (%s::uuid IS NULL OR c.card_id = %s::uuid)")

# the ASSIGNMENT-ACK clock: §5.4's promise
_ACK_DUE = (
    "SELECT a.card_id, a.assignment_id, a.assignee_ref, "
    "       a.ack_deadline "
    "FROM spine.assignment_states a "
    "JOIN spine.cards c ON c.tenant_id = a.tenant_id "
    "  AND c.card_id = a.card_id "
    "WHERE a.tenant_id = %s AND a.state = 'assigned' "
    "  AND a.ack_deadline < now() "
    "  AND c.base NOT IN ('resolved','closed_unverified',"
    "'closed_not_campus','merged') "
    "  AND (%s::uuid IS NULL OR a.card_id = %s::uuid)")

# the ROUTED-UNASSIGNED clock
_ROUTED_DUE = (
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
    "  AND (%s::uuid IS NULL OR c.card_id = %s::uuid) "
    "  AND NOT EXISTS (SELECT 1 FROM spine.assignment_states a "
    "    WHERE a.tenant_id = c.tenant_id AND a.card_id = c.card_id "
    "      AND a.state IN ('assigned', 'assignee_acknowledged')) "
    "  AND CASE WHEN r.ack_deadline IS NOT NULL "
    "           THEN r.ack_deadline < now() "
    "           ELSE now() - c.created_at > make_interval(mins => %s) "
    "      END")

# the HANDOFF-UNCONFIRMED clock. The last parameter is the task the
# re-check's own transaction just opened (NULL for the scan): its `opened_at`
# is this transaction's `now()`, so without it the re-check would always find
# the card already told and the arm would never open a task again. That one
# task, by its id, and nothing else.
_HANDOFF_DUE = (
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
    "  AND (%s::uuid IS NULL OR h.card_id = %s::uuid) "
    "  AND now() - greatest(k.at, a.at) "
    "      > make_interval(mins => %s) "
    "  AND NOT EXISTS (SELECT 1 FROM spine.escalation_tasks t "
    "    WHERE t.tenant_id = h.tenant_id AND t.card_id = h.card_id "
    "    AND t.kind = 'handoff_unconfirmed' "
    "    AND t.task_id IS DISTINCT FROM %s::uuid "
    "    AND t.opened_at >= greatest(k.at, (SELECT max(s.created_at) "
    "      FROM spine.event_staging s WHERE s.tenant_id = h.tenant_id "
    "      AND s.card_id = h.card_id "
    "      AND s.literal = 'redirect.contact_attempted' "
    "      AND s.payload->>'variant' = 'human_recorded' "
    "      AND s.created_at >= k.at)))")


def _approval_arm(cur, tenant_id):
    """The approval clock's due drafts, one row per card: a reader over its
    clock row, read here (decision 4: only this arm stops without it)."""
    approval = _clock_minutes(cur, "approval_escalation")

    def due(cur, card=None, task=None):
        cur.execute(_APPROVAL_DUE,
                    (tenant_id, approval["urgent_minutes"],
                     approval["routine_minutes"], card, card))
        return [(str(card_id), "notice_draft", "notice.stale_escalated",
                 {"notice_id": notice_id,
                  "clock_minutes": (approval["urgent_minutes"] if tight_clock
                                    else approval["routine_minutes"]),
                  "oldest_draft_at": oldest.isoformat()})
                for card_id, notice_id, oldest, tight_clock in cur.fetchall()]
    return due


def _waiting_arm(cur, tenant_id):
    # NOT the card an un-anchored appeal births (ruling 252, 2026-10-11;
    # maker 4976): it carries no report, no organ moves it off `received`
    # and no named human can; measured, this clock took it for a card
    # nobody moved and would re-open its task after every answer, forever.
    # Excluded by its appeal, not by the missing report: this module's
    # witnesses build their waiting cards bare. The appeal's own aging is
    # `appeal.py`'s owed clock.
    # (2026-11-04, bare-appeal-end, the hand's decision:
    # ~~"and no named human can"~~ — false of a calm appeal's card when it was
    # written, since a seat's not-campus closes one, and false of a danger
    # appeal's card now, after a named human's attempt and confirmation. The
    # exclusion stands: no organ moves either off `received`, so this clock
    # would still re-open its task after every answer.)
    # (2026-11-22, issue #634: ~~"The appeal's own aging is `appeal.py`'s
    # owed clock"~~: it is built, as its own organ, `sweep_appeal_clocks`
    # below; the exclusion here is unchanged.)
    waiting = _clock_minutes(cur, "waiting_card_escalation")

    def due(cur, card=None, task=None):
        cur.execute(_WAITING_DUE,
                    (tenant_id, list(_CARD_WAITING_BASES), waiting["minutes"],
                     card, card))
        # The kind names the base, so a card that moved to another waiting
        # base since the scan re-checks under its NEW kind and is skipped
        # this beat (`_open` matches the kind); the next beat opens it there.
        return [(str(card_id), f"card_waiting_{base}",
                 "report.stale_escalated",
                 # `card_created_at`, not "waiting_since": the age measured
                 # is the card's BIRTH age (W14-4's no-re-zero law — a card
                 # re-entering a pre-track base late in life escalates
                 # immediately, loud and toward the person), and the label
                 # must not claim a finer clock than the one that ran.
                 {"base": base, "clock_minutes": waiting["minutes"],
                  "card_created_at": since.isoformat()})
                for card_id, base, since in cur.fetchall()]
    return due


def _ack_arm(cur, tenant_id):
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
    def due(cur, card=None, task=None):
        cur.execute(_ACK_DUE, (tenant_id, card, card))
        return [(str(card_id), "assignment_ack", "assign.stale_escalated",
                 {"assignment_id": str(assignment_id),
                  "assignee": assignee,
                  "ack_deadline": deadline.isoformat()})
                for card_id, assignment_id, assignee, deadline
                in cur.fetchall()]
    return due


def _routed_arm(cur, tenant_id):
    # a card at (active, owner_assigned)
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
    waiting = _clock_minutes(cur, "waiting_card_escalation")

    def due(cur, card=None, task=None):
        cur.execute(_ROUTED_DUE, (waiting["minutes"], tenant_id, card, card,
                                  waiting["minutes"]))
        rows = []
        for card_id, sealed, born, by_row in cur.fetchall():
            if sealed is not None:
                clock = {"clock": "ack_deadline",
                         "deadline": sealed.isoformat()}
            else:
                clock = {"clock": "waiting_card_escalation",
                         "clock_minutes": waiting["minutes"],
                         "card_created_at": born.isoformat(),
                         "deadline": by_row.isoformat()}
            rows.append((str(card_id), "card_waiting_owner_assigned",
                         "report.stale_escalated",
                         {"resolve": "owner_assigned", "card_id": str(card_id),
                          **clock}))
        return rows
    return due


def _handoff_arm(cur, tenant_id):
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
    def due(cur, card=None, task=None):
        cur.execute(_HANDOFF_DUE,
                    (HANDOFF_ATTEMPTS_PER_RUNG, tenant_id, card, card,
                     HANDOFF_MINUTES_PER_CONTACT, task))
        return [(str(card_id), "handoff_unconfirmed", "report.stale_escalated",
                 {"episode_id": str(episode_id),
                  # J6 round 3, door 5042's A1: the moment the cadence
                  # ran from — the claim, or the latest of the first
                  # three recorded attempts after it, by any named human;
                  # never "the owner's last act" (the waiting-card arm's
                  # own rule: no label finer than the clock that ran).
                  "cadence_from": since.isoformat(),
                  "minutes_per_contact": HANDOFF_MINUTES_PER_CONTACT,
                  "attempts_per_rung": HANDOFF_ATTEMPTS_PER_RUNG})
                for card_id, episode_id, since in cur.fetchall()]
    return due


_ARMS = (_approval_arm, _waiting_arm, _ack_arm, _routed_arm, _handoff_arm)


def sweep_stale(conn, *, tenant_id: str, now=None) -> dict:
    """One pass of the clock. Returns counts, never rows with people in
    them: `{"notice_tasks": n, "card_tasks": m, "ack_tasks": a,
    "routed_tasks": r, "handoff_tasks": h}` — tasks OPENED this pass (an
    already-open task is idempotently skipped by the store).

    `now` is accepted for signature symmetry with the beat's organs and
    deliberately unused: the ages below are measured by the DATABASE's
    clock against its own `created_at` stamps — one clock, the same one
    the rest of the durable machinery reads (`DbProviderHealth`'s lesson).

    ONE CARD NEVER SILENCES THE OTHERS (issue 1205). Each arm reads its own
    clock row and its due rows inside its own guard, and each card is
    opened in its own transaction and its own guard: a card that closed
    after its arm read it (the store's `stale_blocks_terminals` refusal) is
    skipped, writing nothing and counting nothing, and a card whose state
    changed is skipped by `_open`'s re-check. Any other failure of a card or
    an arm is counted, the rest run, and after the last arm the sweep raises
    `StaleSweepPartial` naming them. A missing clock row refuses only the
    arms that read it. The tenancy guard still refuses the whole sweep
    before anything is read, and a closed connection is re-raised at once.
    """
    del now  # the database's clock is the clock — see docstring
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
    out = dict.fromkeys(_ARM_COUNTS, 0)
    failed: dict = {}
    failed_arms: list = []
    failed_cards: list = []
    for name, key, arm in zip(STALE_ARMS, _ARM_COUNTS, _ARMS):
        try:
            with conn.transaction(), conn.cursor() as cur:
                due = arm(cur, tenant_id)
                rows = due(cur)
        except Exception as exc:  # noqa: BLE001 — one arm never stops another
            if conn.closed:
                raise  # the world, not the arm
            failed[type(exc).__name__] = failed.get(type(exc).__name__, 0) + 1
            failed_arms.append(name)
            continue
        for card_id, kind, literal, _payload in rows:
            try:
                out[key] += _open(
                    conn, tenant_id=tenant_id, card_id=card_id, kind=kind,
                    literal=literal,
                    recheck=lambda cur, task, card_id=card_id, due=due: due(
                        cur, card_id, task))
            except Exception as exc:  # noqa: BLE001 — one card never stops the rest
                if conn.closed:
                    raise  # the world, not the card
                if (isinstance(exc, psycopg.Error)
                        and exc.diag.constraint_name == _CLOSED_SINCE_THE_READ):
                    continue  # closed since the read: nothing is owed
                failed[type(exc).__name__] = (
                    failed.get(type(exc).__name__, 0) + 1)
                failed_cards.append(card_id)
    if failed:
        cards = sorted(failed_cards)
        raise StaleSweepPartial(
            {**out, "failed": failed, "failed_arms": failed_arms,
             "failed_cards": cards},
            _partial_sentence(out, failed, failed_arms, cards))
    return out


def _partial_sentence(out, failed, arms, cards) -> str:
    """What the beat records when part of the sweep could not run: counts,
    arms and card ids, never an exception's text (a CheckViolation's DETAIL
    can carry a row). Names `_NAMED_IN_SENTENCE` cards and says how many
    more; the report carries every id."""
    named = ", ".join(cards[:_NAMED_IN_SENTENCE])
    more = len(cards) - _NAMED_IN_SENTENCE
    kinds = ", ".join(f"{name} {n}" for name, n in sorted(failed.items()))
    return (
        f"{sum(failed.values())} failure(s) stopped part of the stale sweep "
        f"this beat ({kinds}). Arm(s) that could not run: "
        f"{', '.join(arms) or 'none'}. Card(s) that could not be escalated: "
        f"{named or 'none'}"
        + (f" and {more} more (every id is in the report)" if more > 0
           else "")
        + f". Opened this beat: {out['notice_tasks']} notice, "
        f"{out['card_tasks']} waiting-card, {out['ack_tasks']} acknowledgment, "
        f"{out['routed_tasks']} routed and {out['handoff_tasks']} handoff "
        "task(s).")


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


def _open(conn, *, tenant_id, card_id, kind, literal, recheck) -> int:
    """Q-18's three writes, one transaction: the task, the seal, the
    axis. Returns 1 if a task was OPENED, 0 if one was already open (the
    seal and the axis then stay untouched — an open task means the campus
    was already told, and telling it again every beat would bury the
    telling that mattered). The task and the axis are `open_task`'s.

    RE-CHECKED UNDER THE CARD'S LOCK (issue 1205): once `open_task` has
    written, this transaction holds the card's row lock its UPDATE took, and
    every act that ends a wait takes that lock first. `recheck(cur, task_id)`
    re-runs the arm's own statement for this card alone; if it no longer
    returns a row of this kind, the wait ended since the arm read it,
    and the transaction is rolled back: nothing written, nothing counted.
    The seal is written only after it, from the re-checked row."""
    with conn.transaction():
        with conn.cursor() as cur:
            task_id = open_task(cur, tenant_id=tenant_id, card_id=card_id,
                                kind=kind)
            if task_id is None:
                return 0
            # the statement names the card; the kind names the waiting base
            payload = next((p for _card, k, _lit, p in recheck(cur, task_id)
                            if k == kind), None)
            if payload is None:
                raise psycopg.Rollback  # the wait ended since the read
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, literal, json.dumps({
                    **payload, "kind": kind, "task_id": task_id,
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}})))
            return 1
    return 0


def resolve_stale_task(conn, *, tenant_id: str, task_id: str,
                       actor_ref: str, reason: str) -> None:
    """`stale_resolved` — a NAMED HUMAN answers the clock.

    The statespec rules this act INTERNAL ("no table literal"), so the
    record of the answer is the TASK ROW itself: `resolved_by` and
    `resolution_note`, all-or-none with the timestamp (0115's CHECK). The
    card's `stale_pending` clears ONLY when its last open task closes —
    two open clocks are two debts, and paying one does not pay the other.
    """
    if not has_visible_character(actor_ref):
        raise ValueError(
            "answering an escalation needs a named human — an unnamed "
            "resolution is the anonymous gravity the console refuses")
    if not has_visible_character(reason):
        raise ValueError(
            "answering an escalation needs a recorded reason: the clock "
            "noticed silence, and 'handled' with no sentence behind it is "
            "how silence wins twice")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "UPDATE spine.escalation_tasks SET resolved_at = now(), "
                "resolved_by = %s, resolution_note = %s "
                "WHERE tenant_id = %s AND task_id = %s "
                "  AND resolved_at IS NULL "
                "RETURNING card_id",
                (actor_ref, reason, tenant_id, task_id))
            row = cur.fetchone()
            if row is None:
                raise ValueError(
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


def read_stale_tasks(conn, *, tenant_id: str) -> list[dict]:
    """The open clocks, oldest first — ids and kinds and ages, never a
    person (C3-4's law: ids and counts in a surface, never the people).

    (2026-11-22, issue #634: and every OPEN APPEAL ESCALATION beside the
    tasks, merged by when it opened — `task_id` null, because there is no
    stale task to resolve: her answer at `POST /api/console/appeals/{id}/
    answer` is the only close. Each carries the appeal's id, its age since it
    escalated and `held_by`: the seat it was routed to while that seat is an
    active seat, otherwise nobody. Never who asked, never her words. The
    task rows keep their shape.)

    (Round one of the attack, D4: one appeal row never fails this read
    whole. Its instant and age are computed in SQL, and only for an
    instant inside the range the schema admits (`APPEAL_INSTANTS`); a row
    outside it, which only a breach of the schema can write, is still
    listed, with `opened_at` and `age_minutes` null, first. Before, one
    escalation dated before year one answered 500 and hid every open
    clock, the card's own among them.)"""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT task_id, card_id, kind, opened_at, "
            "  round(extract(epoch FROM now() - opened_at) / 60) "
            "FROM spine.escalation_tasks "
            "WHERE tenant_id = %s AND resolved_at IS NULL "
            "ORDER BY opened_at", (tenant_id,))
        rows = [(o, {"task_id": str(t), "card_id": str(c) if c else None,
                     "kind": k, "opened_at": o.isoformat(),
                     "age_minutes": int(m)})
                for t, c, k, o, m in cur.fetchall()]
        cur.execute(
            "SELECT a.appeal_id, a.card_id, "
            "  CASE WHEN k.escalated_at >= %s AND k.escalated_at < %s "
            "    THEN k.escalated_at END, "
            "  CASE WHEN k.escalated_at >= %s AND k.escalated_at < %s "
            "    THEN round(extract(epoch FROM now() - k.escalated_at) "
            "               / 60)::bigint END, "
            "  o.handle "
            "FROM spine.appeal_clocks k JOIN spine.appeals a "
            "  ON a.tenant_id = k.tenant_id AND a.appeal_id = k.appeal_id "
            "LEFT JOIN spine.operators o ON o.tenant_id = a.tenant_id "
            "  AND o.handle = a.routed_to AND o.active "
            "WHERE k.tenant_id = %s AND k.escalated_at IS NOT NULL "
            "  AND a.state <> 'answered' "
            "ORDER BY k.escalated_at, a.appeal_id",
            (*APPEAL_INSTANTS, *APPEAL_INSTANTS, tenant_id))
        rows += [(o, {"task_id": None, "card_id": str(c) if c else None,
                      "kind": APPEAL_KIND,
                      "opened_at": o.isoformat() if o is not None else None,
                      "age_minutes": int(m) if m is not None else None,
                      "appeal_id": str(a), "held_by": h})
                 for a, c, o, m, h in cur.fetchall()]
    # an instant no reader could hold sorts first: the oldest is unknown
    return [row for _, row in sorted(
        rows, key=lambda r: (r[0] is not None, r[0] or 0))]


# ── THE APPEAL'S OWN CLOCK (issue #634) ────────────────────────────────────
# "Only a named human may … answer every appeal" (3_Engineering.md), and a
# member who said "this is wrong" is not left waiting in silence: when no
# authorized human has answered her contest by the end of the campus's clock,
# her appeal escalates — sealed on its card, listed for the seat above, paged
# after hours by the page lane — and stays escalated until a named human
# answers her. Its own record, `spine.appeal_clocks` (0142), one row per
# appeal, NOT `escalation_tasks`: a task sets the card's `stale_pending`,
# which 0115 refuses on a closed case; 0115 keeps one open task per card and
# kind, which would silently swallow a second appeal on the card; and the
# generic resolve would close it without answering her. "Open" is computed
# everywhere as `escalated_at` set AND the appeal unanswered, so her answer
# (`appeal.answer_appeal`, unchanged) is the only road that ends it; the
# guard (0142) refuses every other.

#: The clock's policy row: PROVISIONAL (ruling 72; exchange/
#: PROVISIONAL_SETTINGS.md, PS-119), `{"minutes": 240}` at version 1,
#: borrowed from the founder's ratified waiting-card clock; his own number
#: supersedes it as a new version of the row.
APPEAL_CLOCK_KEY = "appeal_answer_escalation"
#: The escalation's kind: in the seal, the listing and the page's subject.
APPEAL_KIND = "appeal_unanswered"
#: The range every instant of an appeal's clock lies in (0142's
#: `appeal_clock_instants_in_range`, the 0048 to 0054 form): no contest
#: predates the product, and every reader holds every instant inside it.
APPEAL_INSTANTS = (datetime(2000, 1, 1, tzinfo=timezone.utc),
                   datetime(2100, 1, 1, tzinfo=timezone.utc))
#: The clock's bounds, in whole minutes (0142's CHECK arm and
#: `appeal_clock_minutes_in_bounds`): no setting keeps an unanswered appeal
#: silent for more than a day.
APPEAL_CLOCK_BOUNDS = (1, 1440)
#: How many of the appeals a beat could not escalate its sentence names;
#: the report names them all.
_NAMED_IN_SENTENCE = 10


class AppealClockPartial(Exception):
    """Some appeals escalated and some could not: `report` is what moved,
    the counts of what failed by exception type (never its text, which can
    carry a row) and, under `failed_appeals`, the ids of the appeals that
    could not be escalated (an appeal id is a reference, never her data),
    so a seat can find each one. The worker records both
    (`worker._Partial`)."""

    def __init__(self, report: dict, sentence: str):
        super().__init__(sentence)
        self.report = report


def _appeal_clock_row(cur) -> tuple:
    """The clock's policy row, read as SQL `numeric` (a `Decimal`, never a
    float), and its version: the seal records which version ran out.
    Refuses LOUDLY, before anything is written, when the row is missing
    (`_clock_minutes`' law) or holds what the schema refuses (only a breach
    of the schema writes one): this sweep never guesses a number. Returns
    the minutes as an `int`, exact, because they are whole."""
    cur.execute(
        "SELECT (value->>'minutes')::numeric, version FROM spine.send_policy "
        "WHERE policy_key = %s ORDER BY version DESC LIMIT 1",
        (APPEAL_CLOCK_KEY,))
    row = cur.fetchone()
    if row is None:
        raise LookupError(
            f"send_policy carries no {APPEAL_CLOCK_KEY!r} row — the floor-4 "
            "clock is unconfigured and this sweep refuses to guess a number")
    minutes, version = row
    low, high = APPEAL_CLOCK_BOUNDS
    if (minutes is None or not minutes.is_finite()
            or minutes != minutes.to_integral_value()
            or not low <= minutes <= high):
        raise ValueError(
            f"send_policy's {APPEAL_CLOCK_KEY!r} row is not a whole number "
            f"of minutes from {low} to {high} — the schema refuses it, and "
            "this sweep refuses to guess a number")
    return int(minutes), version


def start_appeal_clock(cur, *, tenant_id: str, appeal_id: str,
                       provenance: dict | None) -> None:
    """Her clock starts when the door RECEIVED her contest: the server's own
    stamped `provenance.time` (`api/app.py::_server_provenance`; a queued
    contest keeps it through the drain), never later than now. Called by
    `appeal.open_appeal` inside its own transaction, after the appeal's
    insert. An unreadable or naive time stands in as now.

    (Round one of the attack, D1 and D2: never later than now, so the
    guard's refusal of a future start never refuses her contest; and never
    before the floor, `APPEAL_INSTANTS[0]`, which the schema refuses and
    which would roll back her contest's whole transaction. A door time
    before it is clamped to it: her appeal is due sooner, never silent.)"""
    received = None
    try:
        moment = datetime.fromisoformat((provenance or {}).get("time"))
        received = moment if moment.tzinfo is not None else None
    except (TypeError, ValueError):
        received = None
    cur.execute(
        "INSERT INTO spine.appeal_clocks (tenant_id, appeal_id, started_at) "
        "VALUES (%s, %s, GREATEST(LEAST(now(), %s::timestamptz), "
        "%s::timestamptz))",
        (tenant_id, appeal_id, received, APPEAL_INSTANTS[0]))


def sweep_appeal_clocks(conn, *, tenant_id: str, now=None) -> dict:
    """One pass of the appeal's clock — the worker's `appeal_clock` organ.
    Every unanswered appeal whose clock ran out and that has no escalation
    gets one: in one transaction per appeal, the clock row's escalation and
    the seal `report.stale_escalated{kind: appeal_unanswered}` on its card.
    Returns `{"escalated": n}` (and `cardless` when an appeal had no card to
    seal on). Raises `LookupError` (missing) or `ValueError` (a value the
    schema refuses) before anything is written when the policy row cannot
    be read, and `AppealClockPartial` after the others when any appeal
    could not be escalated, naming each such appeal.

    It reads `spine.appeals` itself and LEFT JOINs the clock, so an appeal
    with no clock row (one opened before 0142) is clocked from its own
    `created_at`; the age is `LEAST(started_at, created_at)` on the
    DATABASE's clock (`sweep_stale`'s law; `now` is unused). It never reads
    the card's base, overlay or anchor, and never writes `stale_pending` or
    an escalation task: an open case, a closed one, the un-anchored
    appeal's own card and a second appeal on one card are clocked alike.

    (Round one of the attack, D3 and D4: due-ness is computed in SQL from
    the policy row's own number, a whole number of minutes, and the clock
    recorded on the escalation and in its seal is that same number, never
    passed through a float. The fetch of due appeals loads only their ids:
    no instant is loaded into Python, so no row's instant can fail it, and
    each appeal then stands alone in its own transaction. A new clock row
    starts at its appeal's `created_at`, or at the floor if that is earlier
    (0004's column has none): before, one appeal the application's role
    dated before year one failed the fetch and silenced the campus.)"""
    del now  # the database's clock is the clock
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        minutes, version = _appeal_clock_row(cur)
        cur.execute(
            "SELECT a.appeal_id, a.card_id "
            "FROM spine.appeals a LEFT JOIN spine.appeal_clocks k "
            "  ON k.tenant_id = a.tenant_id AND k.appeal_id = a.appeal_id "
            "WHERE a.tenant_id = %s AND a.state <> 'answered' "
            "  AND k.escalated_at IS NULL "
            "  AND LEAST(k.started_at, a.created_at) "
            "      <= now() - make_interval(mins => %s::integer) "
            "ORDER BY LEAST(k.started_at, a.created_at), a.appeal_id",
            (tenant_id, minutes))
        due = cur.fetchall()
    opened, cardless, failed, failed_appeals = 0, 0, {}, []
    for appeal_id, card_id in due:
        try:
            with conn.transaction(), conn.cursor() as cur:
                # her answer takes this row FOR UPDATE: under this share
                # lock an answer either committed before (no row) or waits
                cur.execute(
                    "SELECT routed_to FROM spine.appeals WHERE tenant_id = %s "
                    "AND appeal_id = %s AND state <> 'answered' FOR SHARE",
                    (tenant_id, appeal_id))
                held = cur.fetchone()
                if held is None:
                    continue   # answered since the read: nothing to escalate
                cur.execute(
                    "INSERT INTO spine.appeal_clocks (tenant_id, appeal_id, "
                    "started_at, escalated_at, clock_minutes, clock_version) "
                    "SELECT a.tenant_id, a.appeal_id, "
                    "  GREATEST(a.created_at, %s::timestamptz), now(), "
                    "  %s::numeric, %s "
                    "FROM spine.appeals a "
                    "WHERE a.tenant_id = %s AND a.appeal_id = %s "
                    "ON CONFLICT (tenant_id, appeal_id) DO UPDATE SET "
                    "  escalated_at = now(), "
                    "  clock_minutes = EXCLUDED.clock_minutes, "
                    "  clock_version = EXCLUDED.clock_version "
                    "WHERE spine.appeal_clocks.escalated_at IS NULL "
                    "RETURNING 1",
                    (APPEAL_INSTANTS[0], minutes, version, tenant_id,
                     appeal_id))
                if cur.fetchone() is None:
                    continue   # another beat escalated it first
                if card_id is None:
                    # no writer births a card-less appeal since ruling 252
                    # (`appeal.py`); a card-free seal would be quarantined by
                    # card_scope, so it opens listed and paged, unsealed
                    cardless += 1
                else:
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, card_id, "
                        "literal, payload) VALUES (%s, %s, %s, %s)",
                        (tenant_id, card_id, "report.stale_escalated",
                         json.dumps({
                             "kind": APPEAL_KIND,
                             "appeal_id": str(appeal_id),
                             "clock_minutes": minutes,
                             "clock_version": version,
                             "routed_to": held[0],
                             "_actor": {"type": "system_job",
                                        "ref": "escalation.sweep"}})))
            opened += 1
        except Exception as exc:  # noqa: BLE001 — one appeal never silences the rest
            name = type(exc).__name__
            failed[name] = failed.get(name, 0) + 1
            failed_appeals.append(str(appeal_id))
    out = {"escalated": opened}
    if cardless:
        out["cardless"] = cardless
    if failed:
        named = ", ".join(failed_appeals[:_NAMED_IN_SENTENCE])
        more = len(failed_appeals) - _NAMED_IN_SENTENCE
        raise AppealClockPartial(
            {**out, "failed": failed, "failed_appeals": failed_appeals},
            f"{sum(failed.values())} unanswered appeal(s) past their clock "
            f"could not be escalated this beat: {named}"
            + (f" and {more} more (every id is in the report)"
               if more > 0 else ""))
    return out
