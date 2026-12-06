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
BEAT** (§11-A38, founder ruling C3-4). It is read from
`spine.tenants.last_beat_at` (0098), and it is deliberately NOT folded into
`_FENCE` below — `read_send_posture` embeds `_FENCE` verbatim inside a `fence`
CTE and reads the heartbeat, campus episode, and shown episode in ONE atomic
SQL statement so all four share one snapshot without mixing liveness into the
fence predicate. It rides this model because this is the seat's standing
readout of whether bytes can move, and `open` is half an answer on a campus
whose worker is not running.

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
explicit in every tenant-scoped leg of the query below, the same way the
fence writes it.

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
_EPISODE = """
SELECT actor_ref, reason, at
FROM spine.send_freeze_episodes
WHERE scope = %(s)s
  AND action = 'frozen'
  AND (%(s)s = 'global' OR tenant_id = %(t)s)
ORDER BY at DESC, episode_seq DESC
LIMIT 1
"""
# ponytail: still no index, and 0083's own note is why — an episode is written
# once per human throw, never per send. This is the first READ of the table;
# when a campus has enough episodes for a seq scan to show up in the rail's
# latency, add (tenant_id, at) as 0083 already prescribes.

#: **THE EPISODE IN WHICH THIS CAMPUS'S OWN SWITCH TOOK ITS PRESENT POSITION**
#: (issue 941, slice 0b-1): its latest `frozen` episode while the campus is
#: frozen, its latest `unfrozen` one otherwise, whatever the platform's
#: switch says. It is an IDENTITY, the console's key for her unsent reasons,
#: and it never names a human, so it does not follow `_EPISODE`'s law.
#:
#: **`episode_seq DESC` ALONE, AND NOT `at` FIRST.** For one campus 0083's
#: AFTER trigger draws the sequence value while `set_freeze`'s upsert holds
#: that campus's switch row, which it keeps until COMMIT, so the campus's
#: episodes' sequence order is their commit order. `at` is the transaction's
#: START: a lift that began before another seat's lift and throw, and
#: committed after them, has the smaller `at`, and it is still the lift that
#: put the switch where it stands. `_EPISODE` orders by the clock first
#: because between two throws the clock is the human's order; here the one
#: question is which act the switch's present position belongs to.
#:
#: The tenant predicate is in the WHERE, as everywhere in this file (RLS does
#: not bind as `postgres`). The id is served, never `episode_seq`: the
#: sequence is global across campuses (0093), so serving it would tell a
#: campus's seats how many switch writes the rest of the platform made.
_CAMPUS_EPISODE = """
SELECT episode_id::text
FROM spine.send_freeze_episodes
WHERE scope = 'tenant' AND tenant_id = %(t)s AND action = %(a)s
ORDER BY episode_seq DESC
LIMIT 1
"""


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
    #: own switch took its present position (`_CAMPUS_EPISODE`): its latest
    #: `frozen` episode while `frozen_for_campus`, its latest `unfrozen`
    #: one otherwise, whatever the platform's switch says; `None` for a
    #: campus that has never thrown its switch. The console keys her unsent
    #: freeze reasons by it, so a reason typed for one freeze, or for one
    #: open period, is not offered beside the act of another. It is served
    #: while sends are open, unlike the four fields above, because it names
    #: no human and no reason: nothing renders it.
    campus_episode: str | None = None


#: All four posture reads (`_FENCE`, `last_beat_at`, `_CAMPUS_EPISODE`'s own
#: campus key, and `_EPISODE`'s shown attribution) combined into ONE SQL
#: statement (#1188). `_FENCE` is embedded verbatim inside the `fence` CTE so
#: `last_beat_at` never alters the fence predicate and the whole `SendPosture`
#: is read from one atomic snapshot without opening a transaction.
_POSTURE_QUERY = f"""
WITH fence AS (SELECT {_FENCE})
SELECT
  fence.frozen_globally,
  fence.frozen_for_campus,
  (SELECT t.last_beat_at FROM spine.tenants t WHERE t.tenant_id = %(t)s) AS last_beat_at,
  ce.episode_id AS campus_episode,
  ep.found AS episode_found,
  ep.actor_ref,
  ep.reason,
  ep.at
FROM fence
LEFT JOIN LATERAL (
  SELECT episode_id::text AS episode_id
  FROM spine.send_freeze_episodes
  WHERE scope = 'tenant'
    AND tenant_id = %(t)s
    AND action = CASE WHEN fence.frozen_for_campus THEN 'frozen' ELSE 'unfrozen' END
  ORDER BY episode_seq DESC
  LIMIT 1
) ce ON true
LEFT JOIN LATERAL (
  SELECT TRUE AS found, actor_ref, reason, at
  FROM spine.send_freeze_episodes
  WHERE (fence.frozen_globally OR fence.frozen_for_campus)
    AND scope = CASE WHEN fence.frozen_globally THEN 'global' ELSE 'tenant' END
    AND action = 'frozen'
    AND (fence.frozen_globally OR tenant_id = %(t)s)
  ORDER BY at DESC, episode_seq DESC
  LIMIT 1
) ep ON true
"""


def read_send_posture(conn, *, tenant_id: str) -> SendPosture:
    """The `Sends` row's whole truth. Read-only; opens no transaction."""
    with conn.cursor() as cur:
        cur.execute(_POSTURE_QUERY, {"t": tenant_id})
        (
            frozen_globally,
            frozen_for_campus,
            last_beat_at,
            campus_episode,
            episode_found,
            actor_ref,
            reason,
            at,
        ) = cur.fetchone()
    sends_open = not frozen_globally and not frozen_for_campus
    # No episode is SHOWN when sends are open, deliberately: the last freeze
    # that was LIFTED is history, and showing its human, reason or time beside
    # an open switch reads as a live freeze. `episode_found` distinguishes a
    # matched row from `LEFT JOIN` NULLs, while `campus_episode` is fetched even
    # while open (nothing renders it). A missing `spine.tenants` row (or RLS-
    # filtered session) yields NULL for `last_beat_at` without dropping the
    # `fence` row — honest "no heartbeat recorded".
    show_episode = not sends_open and bool(episode_found)
    # A GLOBAL freeze stops every campus's sends, so when both are thrown it is
    # the wider truth and the one this seat must be told about.
    scope: Literal["global", "tenant"] | None = (
        ("global" if frozen_globally else "tenant") if show_episode else None
    )
    return SendPosture(
        sends_open=sends_open,
        frozen_globally=frozen_globally,
        frozen_for_campus=frozen_for_campus,
        thrown_by=actor_ref if show_episode else None,
        reason=reason if show_episode else None,
        at=at if show_episode else None,
        scope=scope,
        last_beat_at=last_beat_at,
        campus_episode=campus_episode,
    )
