"""THE LAST INCH — the OPEN restore-reach tasks a named human must work.

PILOT ARC · SAFETY FORK #2 (founder ruling: the ascent's safety forks close
as a HARD PRECONDITION before any realness). Today the gravest escalation is
a MARK NO ONE RECEIVES: `notify/restore_reach.py` opens a
`spine.restore_reach_tasks` row and sets `high_need = true` — and nothing
surfaces it to the named human. ~~`restore_reach.py`'s own header says
"no paging channel exists anywhere in `packages/`"~~ — **THE PAGE LANE
LANDED 2026-08-28** (`paging.py`, the seam), and the SAME NIGHT the
founder ruled the high-need class onto it ("Both, staged", council):
arm 3 + 0121 page the ON-CALL for every open unreached-high-need task
at ANY HOUR (his 4AM-council lift, 2026-08-29 — "immediately" honored
literally); the NAMED-HUMAN leg is staged for the operator-contacts
lane, ⚑ on sheets/PAGE_LANE.md. During business hours THIS READ is
still the watcher — the mark surfaces here, high_need first — and at
any hour a seam-channel page proves the law ran, not that the member
was reached. This read remains the coming-to-look-at: the CARE half of
the loop made visible on the console.

**THIS IS NOT A PRETENDED NOC, AND THAT IS THE COVENANT LAW MEASURED.**
Canon §8.4 (ARCHITECTURE.md:1880-1884): *"the 2:14 AM promise is safe
degradation and honest visibility, **never a pretended NOC**."* So the
"page" the escalation law names (ARCHITECTURE.md:803-807 — *"an unreached
high-need recipient opens an escalation task routed to a named human who
works the last inch"*) is NOT a fake pager wired to nothing. At T0 it is the
console making the unreached-high-need land LOUDLY on the operator's seat,
visible and undeniable, read from the record the machine already wrote.
There is no `paged_at`, no bell, no simulated alert — only the honest
rendering of a mark that already exists. A reader must not take an open task
for someone having been told; the surface says *unreached*, and unreached is
the whole of it.

**THIS MODULE IS A READ, AND ONLY A READ — AND THE ACT IT USED TO SAY WAS
UNBUILT IS NOW BUILT BESIDE IT (R4a, founder ruling 2026-08-12).** This
paragraph said *"the seam where the 'work it' act plugs in is named in the
route and nowhere built here"*, and that sentence is FALSE as of the resolve
slice: `POST /api/console/escalations/{task_id}/resolve` (`api/console_api.py`)
is that act, behind the same `require_operator` this read now carries, and
`notify/restore_reach.py::resolve_restore_reach_task` is where it lands —
setting `resolved_at`/`resolved_by`/`resolved_reason` together (0095's CHECK
admits no other shape) and staging `restore_reach.resolved` in the same
transaction.

What has NOT changed is this function: it still surfaces and never resolves,
which is why it stays a pure read any worker or witness may call against a
connection. **The one thing the act needed from it is `task_id`** — the
surface cannot offer a resolve on a row it cannot name, and the (notice,
member) pair the surface keyed on is not the act's identity. So the read
carries the task's own id, and nothing else about the person moved.

**THE ROLE THIS RUNS AS IS A MEASUREMENT — the same wall `console/ledger.py`,
`console/notice_read.py` and `console/posture.py` all met.** `spine_console_
reader` (migration 0015) holds SELECT on three `console.` views and **no base
table** (0015:139/0017:128 `queue`, 0020:50 `intake_backlog`, 0028:151
`card_evidence`; a fourth, `console.card_assignment`, was granted at 0048:164
and DROPPED at 0049:78, so it is three today, not four; 0017:70-71 REVOKE the
two base tables it once had). `spine.restore_reach_tasks` (0007 + 0091) and
`spine.notices` are both outside its grants, and minting a `console.`
DEFINER view over them is a migration `db/migrations` owns and this arc may
not write. So this read does what its three siblings did: **it runs as the
connected role with the tenant predicate written explicitly into every
statement.** The application connects as `postgres` — `rolsuper`/
`rolbypassrls` — so RLS does not bind and the `WHERE tenant_id = %s` is the
whole belt. `assert_session_tenant` proves the SESSION may see that tenant
before any row is read, so an unset GUC refuses LOUDLY rather than reading
empty (the silent-zero law) — and empty here is the calm best-state (§7.1),
which is exactly why a silent RLS-empty would be the most dangerous possible
lie: "no one is unreached" said because the tenant context was forgotten.
`test_console_escalations.py` holds both the role-denial and the unset-GUC
refusal as live witnesses.

**IT NAMES THE PERSON, AND THAT IS A DEPARTURE THIS ARC OWES A FLAG.** Every
other console read keeps person-data OFF the seat — `notice_read.py`
aggregates deliveries to `(channel, state) → count` carrying no
`recipient_ref`, which is 0015's whole reason. This read CANNOT: a last-inch
task is *"a task for a named human, never a dashboard number nobody works"*
(§7.3, CONSOLE_VISION.md job 6), and a human cannot work the last inch
without knowing WHO to reach. `restore_reach_tasks.member_ref` is therefore
carried. This is the follow-up-list DESIGN.md §11-A26 flagged as *"real and
unbuilt… whether it lives on this seat, behind a named lawful reach, or on a
different surface is his to rule"*. **HE RULED BOTH HALVES: built (safety
fork #2), and — on 2026-08-12 (R3) — it STAYS ON THIS SEAT, behind the
seat's own auth.** `GET /api/console/escalations` carries
`Depends(require_operator)`, which is what makes serving a person's ref here
honest.

**~~"the sibling reads stay open per the declared T0 posture (the export among
them is NOT aggregate-only … its route flags it and the founder's queue
carries the question)"~~ — RETIRED 2026-08-21 (the re-door's WAVE-2 F-02),
because it contradicted the line above it inside four lines.** It counted the
export as one of the OPEN sibling reads while the same sentence recorded it as
GATED under C2-3, and "its route flags it" stopped being true the day the
flagged question was drained: `console_api.py::console_card_export` now
carries the gate, not the flag. Kept as a strikethrough rather than deleted —
the reader who remembers the old sentence is the one who needs the correction.

**WHAT THE ROUTER ACTUALLY LOOKS LIKE, MEASURED 2026-08-21 on main (4d41ebc),
from the route table itself and not from memory.** FOUR reads on this router
are gated — `/health`, `/escalations` (R3), `/quarantine` (C4-3) and
`/cards/{card_id}/export` (C2-3). The rest answer without a session per the
declared T0 posture (§6 — SSO is Phase 2): `/send-posture`,
`/cards/{card_id}/notices`, `/cards/{card_id}/ledger`, and `/api/console/queue`
over on `api/app.py`. (2026-11-24, #534: that was the 2026-08-21 measurement;
the ledger was gated on 2026-08-27, and ruling 213 gated the rest, so no
console read answers without a session now.)

**AND ONE OF THOSE OPEN READS DOES NAME A PERSON — SAID HERE BECAUSE THIS IS
THE MODULE THAT OWES THE FLAG.** The ledger's entries carry `actor_ref`, and a
`report.received`'s actor is the REPORTER's own contact, so a cookieless caller
reads a card id off the open queue and a person's phone number off the open
ledger. That is the declared posture and NOT this arc's departure, but a
paragraph that says "the person-naming read is gated" without saying "and one
open read names a person too" is the same half-truth this correction is
retiring. The LEDGER joined the C2-3 class on 2026-08-27 (the reckoning's
reporter-shield ruling); the QUEUE stays open (it serves no `actor_ref`).
`api/session.py`'s docstring and `DESIGN.md` §11-A26 · CORRECTION carry the
same measurement, and
`test_console_ledger.py::test_the_LEDGER_REFUSES_without_a_session_and_NAMES_NOBODY`
is the event that re-graded the pin, so the posture change did not land quietly.
And `/stale` — floor 4's waiting-lane read (2026-08-27, a SEPARATE surface from
this module's last-inch lane, two names for two tables) — was born gated beside
its acting sibling, making the gated reads SIX. **SEVEN since 2026-08-29:**
`/dispatch` (the dispatcher lane's pages-and-assignments read,
`console/dispatch_read.py`) was born gated beside its three acts — no member
data on it, but the seat that answers is the seat that sees; its own module
carries the reasoning. `/beat-alarm` (0143) was born gated too, because it names
a seat and who answered: `api/console_api.py` keeps the current count.

**The gate is the ROUTE's, not this function's, deliberately** — this stays
a pure read that any worker or
witness may call against a connection, exactly like its sibling reads, and
`api/console_api.py` is the one place the HTTP posture is stated. It invents
no `endpoint` and no more of the person than the one ref the task itself
already holds.

**AND EACH ROW NOW NAMES THE SEAT THAT HOLDS IT (issues #1041 and #560,
first slice; DD-001).** `notice_owner_ref` stays what it is, the notice's
owner, which on a routed notice is a duty seat of the graph that nobody signs
in as. Beside it the row carries the follow-up's own holder from
`spine.last_inch_holders` (`notify/owed.py`): a console seat of this campus,
or null when nobody holds it, when no seat could be named, or when the seat
named has left or is a shield seat. The holder is named and listed here and
on the dispatch lane; telling that seat stays STAGED (the operator-contacts
lane above), so a held row is not a human told.

**DERIVED FROM THE RECORD, INVENTING NOTHING.** Every field traces to a
column: who/why/high-need/opened from `restore_reach_tasks` (the mark the
opener wrote), the notice's own context (owner · urgency · class · state)
from `spine.notices`. The notice is LEFT-joined, not INNER, ON PURPOSE:
0091's FK makes an unresolvable notice unreachable today, but an INNER join
would DROP an escalation whose context did not resolve — hiding an unreached
high-need person is the one failure this surface exists to prevent. So a
task whose notice will not resolve surfaces anyway, its context shown
honestly as unreadable, never faked and never dropped. (Defensive, and named
as such: the FK closes the branch today, exactly as `notify/confession.py`
names its own unreachable-by-construction arms rather than trusting the
reader to know they cannot fire.)
"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from packages.spine.console.pages import ListPage, Place, read_page
from packages.spine.notify.owed import SEAT_HOLDS
from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

_ROW = """
SELECT t.task_id, t.member_ref, t.notice_id, t.reason, t.high_need,
       t.opened_at,
       n.owner_ref, n.urgency, n.harm_correction, n.state,
       h.holding_id,
       CASE WHEN """ + SEAT_HOLDS + """ THEN h.holder_ref END,
       CASE WHEN """ + SEAT_HOLDS + """ THEN h.basis END,
       h.assigned_at, h.ack_deadline
FROM spine.restore_reach_tasks t
LEFT JOIN spine.notices n
       ON n.tenant_id = t.tenant_id AND n.notice_id = t.notice_id
LEFT JOIN spine.last_inch_holders h
       ON h.tenant_id = t.tenant_id AND h.task_id = t.task_id
      AND h.ended_at IS NULL
WHERE t.tenant_id = %(t)s"""

# THE OPEN QUEUE, HIGH-NEED FIRST. The founder's page mark sorts to the top
# (`high_need DESC`), then the person waiting longest (`opened_at ASC`) — the
# most-at-risk, longest-unreached person is the first thing the seat meets.
# `member_ref` is the stable final tiebreak so two reads render one order.
_OPEN = _ROW + """ AND t.resolved_at IS NULL
ORDER BY t.high_need DESC, t.opened_at ASC, t.member_ref
"""

# THE SAME ORDER FOR A PAGE, but the final tiebreak is the task's id: a page's
# place travels in a URL and names no person.
_OPEN_PLACES = """
SELECT CASE WHEN t.high_need THEN 0 ELSE 1 END AS rank,
       (extract(epoch FROM t.opened_at) * 1000000)::bigint AS moment,
       t.task_id AS id
FROM spine.restore_reach_tasks t
WHERE t.tenant_id = %(t)s AND t.resolved_at IS NULL"""


class Escalation(BaseModel):
    """One OPEN restore-reach task — a person a named human is owed.

    `extra="forbid"` — this crosses the API boundary, and a field that
    arrives without passing through this docstring is a claim nobody read.
    """

    model_config = ConfigDict(extra="forbid")

    #: THE TASK'S OWN ID — what the RESOLVE act (R4a) is performed against.
    #: Carried because the surface cannot offer an act on a row it cannot
    #: name, and because the act's identity is the TASK, not the (notice,
    #: member) pair the surface renders by: the same person unreached again
    #: on the same notice is a NEW task (0091's partial unique index makes
    #: that so), and a resolve must close the one the human is looking at.
    task_id: str
    #: WHO is unreached — the machine-minted member ref the task itself holds.
    #: The one piece of person-data on this seat, and the reason the module
    #: docstring flags a departure from the aggregate posture.
    member_ref: str
    #: WHICH notice/incident this person is owed.
    notice_id: str
    #: WHY the task opened — 0091's CHECK admits exactly two words:
    #: `unreached_timeout` (a channel window ran out with no accept) and
    #: `endpoint_suppressed` (the obligation SURVIVES a suppression). The raw
    #: word, in the machine voice; the surface renders each as a sentence.
    reason: str
    #: THE FOUNDER'S PAGE MARK. `true` is the §5.5 most-at-risk person, the
    #: one the ruling pages immediately. This is the boolean the surface's
    #: loudness is earned by — never a decoration.
    high_need: bool
    #: When the machine marked it. The age a human reads as "how long has this
    #: person been waiting on the last inch".
    opened_at: datetime

    #: THE NOTICE'S OWN CONTEXT, LEFT-joined and therefore `None` when the
    #: notice does not resolve (unreachable today under 0091's FK; carried so
    #: the person surfaces honestly rather than being dropped). `owner_ref` is
    #: the accountable human §5.6's triad hangs the notice on; `harm_correction`
    #: is load-bearing — a `true` means this unreached person is a HARMED
    #: person owed a confession, graver than an ordinary reach.
    notice_owner_ref: str | None
    notice_urgency: str | None
    notice_harm_correction: bool | None
    notice_state: str | None

    #: THE SEAT THAT HOLDS THIS FOLLOW-UP (DD-001; `notify/owed.py`): the
    #: live holding's id, or None when no holding was written.
    holding_id: str | None
    #: The console seat that holds it now: None when there is no live
    #: holding, when no seat could be named (basis `none`), or when the seat
    #: named has left or is a shield seat. A seat named is listed, not told.
    held_by: str | None
    #: Why that seat (`card_assignee`, `notice_owner`, `on_call_contact`,
    #: `on_call_backup`, `campus_on_call`, `campus_approver`); None exactly
    #: when `held_by` is None.
    holder_basis: str | None
    #: When the live holding was named (the database's clock).
    held_since: datetime | None
    #: The live holding's acknowledgement deadline: the follow-up's opening
    #: plus the routing policy's window, never later on a later naming.
    ack_due: datetime | None


class OpenEscalations(BaseModel):
    """The whole open last-inch queue for this seat. An EMPTY list is not a
    miss and never a 404 — it is §7.1's best state, the calm near-dark page
    that says no one is unreached. The surface renders it as a sentence, and
    the distinction between empty-because-empty and empty-because-the-read-
    failed is the surface's to keep honest (it never shows the calm sentence
    on a failed read)."""

    model_config = ConfigDict(extra="forbid")

    escalations: list[Escalation]


class OpenEscalationsPage(OpenEscalations):
    """The page of that queue which was asked for. Its list may be empty while
    others are unreached: only `page.total` of 0 says that no one is."""

    page: ListPage


def read_escalations(conn, *, tenant_id: str,
                     after: Place | None = None) -> OpenEscalations:
    """The open restore-reach tasks a named human must work, high-need first.

    Read-only; opens no transaction. Returns every OPEN task for the tenant,
    or the one page of them that starts after the place `after` —
    a RESOLVED task has been worked and drops out, which is what makes this
    the live queue rather than a history. Never raises `LookupError`: this is
    a seat-scoped read like `read_send_posture`, and its empty answer is a
    truthful calm, not a missing record.
    """
    with conn.cursor() as cur:
        # PROVE THE SESSION MAY SEE THIS TENANT BEFORE READING A ROW.
        # ~~"Both tables are FORCE-RLS; with `app.tenant_id` unset RLS returns
        # EMPTY"~~ — RETIRED 2026-08-21 (the re-door's quarantine F-2, whose
        # class this is): the app connects as `postgres`
        # (rolsuper/rolbypassrls) and RLS does not bind on this path — this
        # module's own header says so fifty lines up, which is how the two
        # sentences came to contradict each other. The guard's real job:
        # nothing below refuses a tenant this SESSION may not see, so "no one
        # is unreached" said about the wrong campus is the silent zero that
        # actually reaches this seat. Refuse loudly (naming the GUC) instead.
        assert_session_tenant(cur, tenant_id)
        try:
            tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
        except ValueError:
            raise ValueError(
                "tenant_id must be a valid UUID "
                "(hyphenated, 32-hex, or braced)"
            ) from None
        if after is None:
            cur.execute(_OPEN, {"t": tenant_id})
            rows, page = cur.fetchall(), None
        else:
            rows, page = read_page(
                cur, open_rows=_OPEN_PLACES,
                body=_ROW + " AND t.task_id = cut.id",
                params={"t": tenant_id}, after=after)
    tasks = [
        Escalation(
            task_id=str(task_id),
            member_ref=member_ref, notice_id=str(notice_id), reason=reason,
            high_need=high_need, opened_at=opened_at,
            notice_owner_ref=owner_ref, notice_urgency=urgency,
            notice_harm_correction=harm_correction, notice_state=state,
            holding_id=None if holding_id is None else str(holding_id),
            held_by=held_by, holder_basis=basis, held_since=held_since,
            ack_due=ack_due)
        for (task_id, member_ref, notice_id, reason, high_need, opened_at,
             owner_ref, urgency, harm_correction, state, holding_id, held_by,
             basis, held_since, ack_due) in rows]
    if page is None:
        return OpenEscalations(escalations=tasks)
    return OpenEscalationsPage(escalations=tasks, page=page)
