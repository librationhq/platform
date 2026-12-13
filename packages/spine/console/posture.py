"""The console's SEND POSTURE — the rail's `Sends` row, read honestly.

PILOT ARC A · phase 1. The locked design's rail carries a `This seat` card
whose second row is `Sends: open` in seal-teal (LOCK-CANDIDATE L348-353,
DESIGN.md §5.5). This is the read behind that row.

**IT IS A DISPLAY READ AND IT IS NEVER THE FENCE.** `notify/freeze.py` warns
that "two readings of one switch is a disagreement waiting to happen", and it
is right — but it also keeps the dispatch fence's own reads separate on
purpose, "because consolidating those here would put the fence's teeth behind
one import, which is how a refactor weakens a fence". So this file does not
try to become the one reading. It does the only other honest thing: it
reproduces the fence's predicate EXACTLY, including both of its asymmetric
defaults, and `test_console_posture.py` reads the fence's own SQL out of
`notify/send.py` and asserts the two agree — so drift is caught by a test
rather than discovered by an operator who was told sends were open while
every send was being refused.

**AND SINCE R2 THIS READ IS ALSO WHAT THE ACTS ANSWER WITH, WHICH CHANGES
NOTHING ABOVE.** `console_api.py::console_throw_freeze` / `console_lift_freeze`
return this function's own model, so the act's report and the rail's standing
row are one reading and cannot disagree. That makes the paragraph above matter
MORE, not less: this file is now the sentence an operator reads immediately
after stopping a campus, and it is still a DISPLAY read. It does not authorize
anything, the fence keeps its own teeth in `send.py`, and the one thing this
read must never do — say `open` while bytes are being refused — is now also
the one thing a freshly-thrown switch must never say back to the human who
threw it.

**AND SINCE ARC-ε IT CARRIES ONE FACT THAT IS NOT THE FENCE'S: THE LAST
BEAT** (§11-A38, founder ruling C3-4). It is read in its own statement, from
`spine.tenants.last_beat_at` (0098), and it is deliberately NOT folded into
the fence expression below — see `read_send_posture`. It rides this model
because this is the seat's standing readout of whether bytes can move, and
`open` is half an answer on a campus whose worker is not running.

The fence (`notify/send.py:186-192` — `_move`'s `freeze_legs`; the cite
read `:161-167` until 2026-08-21, when the re-door's freeze F7 measured it
onto that function's DOCSTRING rather than its SQL), verbatim in its logic:

    global : COALESCE((SELECT (value->>'frozen') FROM send_policy
             WHERE policy_key = 'global_send_freeze'), TRUE)   <- MISSING = FROZEN
    campus : COALESCE((SELECT frozen FROM tenant_send_freeze
             WHERE tenant_id = %s), FALSE)                     <- MISSING = OPEN

The asymmetry is deliberate and this read must not "tidy" it: a platform row
that vanished means the machine cannot prove sends are permitted, so it
refuses; a campus that has never thrown its switch has simply never thrown it.

**TENANT SCOPE IS IN THE `WHERE`, NOT IN RLS.** The application connects as
`postgres`, which is `rolsuper`/`rolbypassrls`, so the RLS policy on
`tenant_send_freeze` does not bind on this path — `console/queue.py` measured
exactly this and fixed it by dropping to a reduced role. That cure is not
available here: `spine_console_reader` can reach EXACTLY THREE VIEWS —
`console.queue`, `console.intake_backlog`, `console.card_evidence` — and
neither `spine.send_policy` nor `spine.tenant_send_freeze` is among them, so
it cannot read the switches at all. The tenant predicate is therefore
explicit in every statement below, the same way the fence writes it.

**RETIRED WORDING, NAMED** (corrected 2026-08-21, the re-door's R-2): this
said the role *"(migration 0015) holds named-column grants on the intake
tables"*. It held them for two migrations. **0017 revoked the reader's
base-table reach entirely** (0017:70-71) and moved those grants to the
DEFINER `spine_console_owner` (0017:60/65). The conclusion is unchanged and
the premise was stale — which is the more dangerous half, because a hand
reading it would go looking for a column grant to widen.
"""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

#: The fence's own two defaults, as one expression. Kept as a single string so
#: the drift witness has one thing to compare against.
_FENCE = (
    "COALESCE((SELECT (p.value->>'frozen')::boolean FROM spine.send_policy p "
    "WHERE p.policy_key = 'global_send_freeze'), true) AS frozen_globally, "
    "COALESCE((SELECT f.frozen FROM spine.tenant_send_freeze f "
    "WHERE f.tenant_id = %(t)s), false) AS frozen_for_campus"
)

#: **THE LATEST `frozen` EPISODE OF THIS SCOPE.** Both halves are load-bearing
#: and each was learned the hard way.
#:
#: SCOPE, because the first cut asked across both: after any earlier global
#: freeze has been LIFTED, its `frozen` episode is still the most recent
#: `frozen` row in the table, so a campus freeze got attributed to a platform
#: incident that ended hours ago (`test_a_campus_freeze_carries_its_NAMED_
#: HUMAN_and_REASON` caught it).
#:
#: `action`, because dropping it was measured LIVE and wrong. **`at` DEFAULTs
#: to `now()`, which is TRANSACTION start — every episode written in one
#: transaction carries the SAME timestamp, to the microsecond — and
#: `episode_id` is `gen_random_uuid()`, so `ORDER BY at DESC, episode_id DESC`
#: resolved that tie by a COIN TOSS.** Measured at 30 lawful
#: frozen→unfrozen→frozen runs with the three throws in one transaction: 13
#: correct, 12 attributed to the superseded freeze, 5 attributed to NOBODY —
#: the read landing on the `unfrozen` row and reporting a live freeze as
#: unrecorded, which is the branch the class docstring below once called
#: unmakeable.
#:
#: A frozen switch is ALWAYS explained by a `frozen` episode of its own scope,
#: so asking for one costs nothing and removes the no-attribution answer
#: entirely.
#:
#: **AND THE RESIDUAL THAT WAS NAMED HERE IS NOW CLOSED — `episode_seq`
#: (0093, founder ruling R7a 2026-08-12).** Among several `frozen` throws
#: sharing ONE transaction the tie used to be a coin toss, so the reason shown
#: could be a SUPERSEDED one — real, named, of this scope, but not the act
#: that shut the switch (measured 52/100 correct on the adversarial shape the
#: day before the migration; the ledger's earlier run of the same shape read
#: 44/100 — a coin toss has no stable rate). The monotonic key orders
#: insertions, which is exactly what a shared transaction timestamp cannot do.
#:
#: **`at DESC` STAYS FIRST, and the order of these two clauses is a law, not a
#: style.** Sequence values are drawn before COMMIT, so two SEPARATE
#: transactions can commit in the opposite order to the values they drew;
#: between two different throws the human-meaningful order is the clock.
#: Inside one transaction the clock is a constant and this key is the whole
#: answer.
#: **THE WHOLE POSTURE READ IN ONE ATOMIC SQL STATEMENT** (issues #1180,
#: #1188). Composes `_FENCE`, the campus heartbeat (`spine.tenants`), the
#: campus's own episode (`campus_ep`), and the effective displayed episode
#: (`effective_ep`) in one CTE query so both idle connections and `in_tx`
#: `READ COMMITTED` callers observe a single MVCC snapshot with zero torn reads
#: between the switches, `campus_episode`, `campus_thrown_by`,
#: `reason_confirmation_pending`, and the effective `thrown_by`/`reason`.
#:
#: **`campus_ep` orders by `e.episode_seq DESC` ALONE, AND NOT `at` FIRST.**
#: For one campus 0083's AFTER trigger draws the sequence value while
#: `set_freeze`'s upsert holds that campus's switch row until COMMIT, so the
#: campus's episodes' sequence order is their commit order. `at` is transaction
#: start: a lift that began before another seat's lift and throw, and committed
#: after them, has the smaller `at`, and it is still the lift that put the
#: switch where it stands.
#:
#: **`effective_ep` preserves `_EPISODE`'s exact predicate and ordering:**
#: global freezes order by `e.at DESC, e.episode_seq DESC` (between two
#: separate platform throws the clock is the human's order; inside one
#: transaction `episode_seq` breaks ties deterministically, 0093 / R7a); campus
#: freezes order strictly by `e.episode_seq DESC` so a clock step-back can
#: never pair Freeze 2's `campus_episode` with Freeze 1's `thrown_by`/`reason`.
#:
#: The tenant predicate is explicit in every WHERE/JOIN, as everywhere in this
#: file (RLS does not bind as `postgres`). Only `episode_id` is served, never
#: `episode_seq` (which is global across campuses, 0093).
_POSTURE_QUERY = f"""
WITH fence(frozen_globally, frozen_for_campus) AS (
    SELECT {_FENCE}
),
beat AS (
    SELECT last_beat_at
    FROM spine.tenants
    WHERE tenant_id = %(t)s
    LIMIT 1
),
campus_ep AS (
    SELECT e.episode_id::text AS episode_id,
           e.actor_ref,
           e.situation_changed,
           r.decision
    FROM fence f
    JOIN spine.send_freeze_episodes e
      ON e.scope = 'tenant'
     AND e.tenant_id = %(t)s
     AND e.action = CASE WHEN f.frozen_for_campus THEN 'frozen' ELSE 'unfrozen' END
    LEFT JOIN spine.send_freeze_reason_reviews r
      ON r.tenant_id = e.tenant_id AND r.episode_id = e.episode_id
    ORDER BY e.episode_seq DESC
    LIMIT 1
),
effective_ep AS (
    SELECT CASE WHEN f.frozen_globally THEN 'global' ELSE 'tenant' END AS scope,
           e.actor_ref,
           CASE WHEN e.scope = 'tenant' AND e.situation_changed
                     AND r.decision = 'replaced'
                THEN r.reason ELSE e.reason END AS reason,
           e.at
    FROM fence f
    JOIN spine.send_freeze_episodes e
      ON (f.frozen_globally OR f.frozen_for_campus)
     AND e.scope = CASE WHEN f.frozen_globally THEN 'global' ELSE 'tenant' END
     AND e.action = 'frozen'
     AND (f.frozen_globally OR e.tenant_id = %(t)s)
    LEFT JOIN spine.send_freeze_reason_reviews r
      ON r.tenant_id = e.tenant_id AND r.episode_id = e.episode_id
    ORDER BY CASE WHEN f.frozen_globally THEN e.at END DESC, e.episode_seq DESC
    LIMIT 1
)
SELECT f.frozen_globally,
       f.frozen_for_campus,
       b.last_beat_at,
       c.episode_id,
       c.actor_ref,
       c.situation_changed,
       c.decision,
       ee.scope,
       ee.actor_ref,
       ee.reason,
       ee.at
FROM fence f
LEFT JOIN beat b ON true
LEFT JOIN campus_ep c ON true
LEFT JOIN effective_ep ee ON true
"""
# ponytail: still no index, and 0083's own note is why — an episode is written
# once per human throw, never per send. This is the first READ of the table;
# when a campus has enough episodes for a seq scan to show up in the rail's
# latency, add (tenant_id, at) as 0083 already prescribes.

#: DRAFT — issue #1180 (founder ruling 2026-12-01, "Refuse the lift, never the
#: stop"): sentence returned on `SendPosture.situation_notice` while a stale
#: stop's confirmation or replacement is pending.
_SITUATION_CHANGED_NOTICE = (
    "The situation changed since your reason was typed; sending is stopped. "
    "Confirm your reason or replace it."
)


class SendPosture(BaseModel):
    """What the rail's `Sends` row may truthfully say.

    `extra="forbid"` — this crosses the API boundary, and a field that
    appears here without passing through this docstring is a claim nobody
    checked.
    """

    model_config = ConfigDict(extra="forbid")

    #: The fence's own answer: may bytes move for this campus right now.
    sends_open: bool
    #: WHY, separately, because the rail must never show a bare state
    #: (DESIGN.md §7.3 — every refusal carries its reason).
    frozen_globally: bool
    frozen_for_campus: bool

    #: The named human and the reason, from the INSERT-only episode log
    #: (migration 0083). **`None` while sends are open** — a lifted freeze is
    #: history, and showing its name beside an open switch reads as a live
    #: one.
    #:
    #: Also `None` in one other case: a freeze in force whose scope has NO
    #: `frozen` episode at all — a switch that moved without the log.
    #:
    #: **THE UNMAKEABLE CLAIM THAT USED TO STAND HERE WAS TRUE OF THE SCHEMA
    #: AND FALSE OF THIS READ.** What 0083 makes unmakeable is an
    #: *unrecorded throw*: every guard trigger is `ENABLE ALWAYS`, so not even
    #: `session_replication_role = replica` slips one past
    #: (`test_an_UNATTRIBUTED_freeze_cannot_BE_MADE_at_all`, which still
    #: holds). It could not make this field's `None` unreachable, because the
    #: read reached it on its own: while the query ranked episodes by a
    #: timestamp that ties inside a transaction, a live freeze whose episode
    #: exists could still be read as unattributed — measured 5 times in 30
    #: (see `_EPISODE`). The schema was never the thing being asserted.
    #: **What is true now** is that no lawful sequence produces it: this scope
    #: is frozen, so a `frozen` episode of it exists, so the query finds one.
    #: The branch survives for a database restored from below 0083, and the
    #: surface must render it as "frozen · no episode recorded" — never
    #: "frozen by —": an unattributed freeze is a fact about our record, not a
    #: nameless human.
    thrown_by: str | None = None
    reason: str | None = None
    at: datetime | None = None
    scope: Literal["global", "tenant"] | None = None

    #: **WHEN THIS CAMPUS'S WORKER LAST FINISHED A BEAT — §11-A38's honest
    #: middle, ruled C3-4 (THE THIRD COUNCIL 2026-08-13).** It rides this
    #: model because this is the seat's standing readout of whether bytes
    #: can move, and "the switch is open" without "and something is
    #: running" is half an answer: at T0 no worker is deployed anywhere, so
    #: an open campus with a dead heartbeat is the ordinary state and the
    #: rail was saying `open` about it.
    #:
    #: **IT IS A FACT AND NEVER A VERDICT, and this field must never grow
    #: one.** No threshold, no `healthy` boolean, no colour — §8.4 forbids
    #: the pretended NOC more than it forbids the missing one, and a
    #: `worker_healthy: bool` computed here would be this build inventing
    #: the number of seconds a campus may go unbeaten.
    #:
    #: **`None` MEANS NO BEAT HAS EVER BEEN RECORDED** (0098 seeds no
    #: default, deliberately), and the surface must render that as "no
    #: heartbeat recorded" in the ordinary register — never an alarm, and
    #: never a blank. It is unlike the `None`s above it in one way worth
    #: stating: those are absences of an EXPLANATION for a state that is
    #: true, this one is the absence of the fact itself.
    last_beat_at: datetime | None = None

    #: **THE CAMPUS'S OWN EPISODE, AS A KEY, AND NEVER SHOWN** (issue 941,
    #: slice 0b-1). The `episode_id` of the episode in which this campus's
    #: own switch took its present position (`campus_ep`): its latest
    #: `frozen` episode while `frozen_for_campus`, its latest `unfrozen`
    #: one otherwise, whatever the platform's switch says; `None` for a
    #: campus that has never thrown its switch. The console keys her unsent
    #: freeze reasons by it, so a reason typed for one freeze, or for one
    #: open period, is not offered beside the act of another. It is served
    #: while sends are open, unlike the four fields above, because it names
    #: no human and no reason: nothing renders it.
    campus_episode: str | None = None

    #: **THE NAMED HUMAN WHO THREW THIS CAMPUS'S STANDING FREEZE** (issue
    #: #1180). Populated **ONLY while `frozen_for_campus` is `True`** — `None`
    #: while the campus switch is open (even when a platform freeze stays
    #: active), preserving the "never show a lifted human's name beside an
    #: open switch" law above. Under an active platform freeze
    #: (`scope == "global"`), `thrown_by` carries the platform thrower while
    #: `campus_thrown_by` still identifies the campus thrower so the console
    #: knows which operator owns a pending stale-stop reason review.
    campus_thrown_by: str | None = None

    #: Issue #1180 (founder ruling 2026-12-01, "Refuse the lift, never the
    #: stop"): true while `frozen_for_campus` and the standing campus freeze
    #: episode was recorded after an intervening campus freeze/lift occurred
    #: since the operator's screen mounted.
    situation_changed: bool = False
    #: True while `situation_changed` is true and no operator confirmation or
    #: replacement has yet been recorded in `spine.send_freeze_reason_reviews`.
    reason_confirmation_pending: bool = False
    #: Server-supplied prompt sentence while `reason_confirmation_pending` is
    #: true; `None` otherwise.
    situation_notice: str | None = None


def _read_send_posture(cur, tenant_id: str) -> SendPosture:
    # Single-statement CTE composing `_FENCE` verbatim with `beat`,
    # `campus_ep`, and `effective_ep`, so BOTH idle connections AND `in_tx`
    # `READ COMMITTED` callers observe one atomic MVCC snapshot with zero
    # torn reads between the switches, `campus_episode`, `campus_thrown_by`,
    # `reason_confirmation_pending`, and the displayed `thrown_by`/`reason`.
    #
    # **A MISSING CAMPUS ROW READS THE SAME AS AN UNBEATEN ONE, and that is
    # not a swallowed error.** `spine.tenants` is FORCE-RLS'd on
    # `spine.current_tenant()`, so a session whose GUC does not match reads
    # NO row from `beat` — `LEFT JOIN beat` yields `NULL`, and the honest
    # answer for "no row" and for "row with no beat" is the identical
    # sentence, *no heartbeat recorded*, which is the safe direction in both
    # worlds.
    cur.execute(_POSTURE_QUERY, {"t": tenant_id})
    (
        frozen_globally,
        frozen_for_campus,
        last_beat_at,
        campus_episode,
        campus_actor,
        campus_situation_changed,
        campus_review_decision,
        effective_scope,
        effective_actor,
        effective_reason,
        effective_at,
    ) = cur.fetchone()
    sends_open = not frozen_globally and not frozen_for_campus
    sit_changed = bool(frozen_for_campus and campus_situation_changed)
    pending = bool(sit_changed and campus_review_decision is None)
    # No episode is SHOWN when sends are open, deliberately: the last freeze
    # that was LIFTED is history, and showing its human, reason or time
    # beside an open switch reads as a live freeze. Likewise,
    # `campus_thrown_by` is populated ONLY while `frozen_for_campus` is True.
    return SendPosture(
        sends_open=sends_open,
        frozen_globally=frozen_globally,
        frozen_for_campus=frozen_for_campus,
        thrown_by=None if sends_open else effective_actor,
        reason=None if sends_open else effective_reason,
        at=None if sends_open else effective_at,
        scope=None if sends_open else effective_scope,
        last_beat_at=last_beat_at,
        campus_episode=campus_episode,
        campus_thrown_by=campus_actor if frozen_for_campus else None,
        situation_changed=sit_changed,
        reason_confirmation_pending=pending,
        situation_notice=_SITUATION_CHANGED_NOTICE if pending else None,
    )


def read_send_posture(conn, *, tenant_id: str) -> SendPosture:
    """The `Sends` row's whole truth. Read-only, from ONE consistent snapshot.

    `_read_send_posture` executes ONE single CTE statement (`_POSTURE_QUERY`),
    so both idle connections and `in_tx` `READ COMMITTED` callers observe one
    atomic MVCC snapshot with zero torn reads across `fence`, `campus_ep`, and
    `effective_ep` (issues #1180 and #1188). When `conn` is idle (including
    autocommit connections), it also wraps the call in a `REPEATABLE READ,
    READ ONLY` transaction for defense-in-depth.
    """
    info = getattr(conn, "info", None)
    in_tx = (
        info is not None
        and getattr(info, "transaction_status", 0) != 0
    )
    if in_tx:
        with conn.cursor() as cur:
            return _read_send_posture(cur, tenant_id)
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        return _read_send_posture(cur, tenant_id)
