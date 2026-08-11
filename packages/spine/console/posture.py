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

The fence (`notify/send.py:161-167`), verbatim in its logic:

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
available here: `spine_console_reader` (migration 0015) holds named-column
grants on the intake tables and predates these switch tables entirely, so it
cannot read them at all. The tenant predicate is therefore explicit in every
statement below, the same way the fence writes it.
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

#: **THE LATEST EPISODE OF ONE SCOPE, WHATEVER ITS ACTION.** The first cut
#: asked for the latest `action = 'frozen'` episode across both scopes, and
#: `test_a_campus_freeze_carries_its_NAMED_HUMAN_and_REASON` caught what that
#: means: after any earlier global freeze has been LIFTED, its `frozen`
#: episode is still the most recent `frozen` row in the table, so a campus
#: freeze got attributed to a platform incident that ended hours ago — or, as
#: the guard below then chose, to nobody at all.
#:
#: The episode that explains a switch is the LAST thing that happened to THAT
#: switch. If that last thing was an `unfrozen`, the switch being frozen now
#: was not this log's doing, and the honest answer is no attribution.
_EPISODE = """
SELECT action, actor_ref, reason, at
FROM spine.send_freeze_episodes
WHERE scope = %(s)s
  AND (%(s)s = 'global' OR tenant_id = %(t)s)
ORDER BY at DESC, episode_id DESC
LIMIT 1
"""
# ponytail: still no index, and 0083's own note is why — an episode is written
# once per human throw, never per send. This is the first READ of the table;
# when a campus has enough episodes for a seq scan to show up in the rail's
# latency, add (tenant_id, at) as 0083 already prescribes.
# `episode_id DESC` is a determinism tiebreak only: two throws inside one
# microsecond would otherwise order arbitrarily between runs.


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
    #: Also `None` in one other case: a freeze in force whose scope's LAST
    #: episode is not a `frozen` — i.e. a switch that moved without the log.
    #: **Measured while writing the witness: that state is UNMAKEABLE in a
    #: 0083+ database.** Every guard trigger there is `ENABLE ALWAYS`, so not
    #: even `session_replication_role = replica` can slip a row past them
    #: (`test_an_UNATTRIBUTED_freeze_cannot_BE_MADE_at_all`). The branch
    #: survives for a database restored from below 0083, and the surface must
    #: render it as "frozen · no episode recorded" — never "frozen by —":
    #: an unattributed freeze is a fact about our record, not a nameless
    #: human.
    thrown_by: str | None = None
    reason: str | None = None
    at: datetime | None = None
    scope: Literal["global", "tenant"] | None = None


def read_send_posture(conn, *, tenant_id: str) -> SendPosture:
    """The `Sends` row's whole truth. Read-only; opens no transaction."""
    with conn.cursor() as cur:
        cur.execute(f"SELECT {_FENCE}", {"t": tenant_id})
        frozen_globally, frozen_for_campus = cur.fetchone()
        posture = SendPosture(
            sends_open=not frozen_globally and not frozen_for_campus,
            frozen_globally=frozen_globally,
            frozen_for_campus=frozen_for_campus)
        if posture.sends_open:
            # No episode is fetched when sends are open, deliberately: the
            # last freeze that was LIFTED is history, and showing it beside
            # an open switch reads as a live freeze.
            return posture
        # A GLOBAL freeze stops every campus's sends, so when both are thrown
        # it is the wider truth and the one this seat must be told about.
        scope = "global" if posture.frozen_globally else "tenant"
        cur.execute(_EPISODE, {"t": tenant_id, "s": scope})
        row = cur.fetchone()
        if row and row[0] == "frozen":
            _, actor_ref, reason, at = row
            posture = posture.model_copy(update={
                "scope": scope, "thrown_by": actor_ref,
                "reason": reason, "at": at})
    return posture
