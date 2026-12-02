"""WHAT HOLDS HER CONTEST, SHOWN BESIDE IT IN FACTS ONLY (issue #814, the
founder's answer 814.1 L, "The listing alone").

Since #806 a seat's answer to her contest, and a colleague's take-over,
first wait until every database transaction that began before her contest
has ended, on any campus (`appeal._settle`). One transaction left open
anywhere refuses them, and nobody was shown which. This read lists, beside
each open contest of `GET /api/console/appeals`, the database sessions that
hold it: since when, whether it has written, whether it is idle, running or
waiting, what waits behind it, whose login. It ends nothing, alerts nobody
and pages nobody; ending a session stays a person's own act on their own
database login, as it is today.

**WHO IS LISTED BESIDE A CONTEST: THE WAIT'S OWN JUDGMENT, NOT A COPY.**
`_settle` refuses for three causes (`activity_untracked`, `start_unread`,
`record_unsettled`). The legs that decide them are taken from the wait's
own SQL text at import (`appeal._POLL`, `appeal._UNSEEN`,
`appeal._OLDER_IN_FLIGHT`), never retyped: a change to the wait's SQL
changes this listing with it, or fails this import loudly (CI), never on
main. Held by the wait (`by_the_wait`): every session the unseen leg
returns (it holds every contest), and every session that passes the older
leg with that contest's own `opened_at`. Beside them, every other session
of this database joined to a held one through a lock wait, in either
direction and transitively (a session a held one waits behind; a session,
perhaps a member's request at the door, waiting behind one). When the
console's own session does not track activity, `untracked` is true beside
every contest. Nothing else is listed. Two other refusals are not this
family: her card's row held past the bound (`card_busy`: a row lock cannot
be read without trying to take one) and the record's keeper broken
(`record_unkept`: not a session).

**ONE STATEMENT, ONE LISTING AT A TIME, NEVER WAITING.** On the route's own
connection, in one short transaction: a TRY of an advisory lock of its own
(another listing in progress: "not read this time", and every contest is
still listed), then ONE statement reading the tracking leg, the unseen
leg, the older leg for every contest, every fact and every lock wait, so no
session switches between two reads (`appeal._POLL`'s warning). Reading the
lock table makes every lock request in the database wait for an instant
(the founder's option, its F8; not measured): hence one at a time.
`pg_blocking_pids` is called once for each session of this database
waiting on a lock, and for no other. No connection of its own, no write,
no cache: a session that has ended is gone at the next read.

**FACTS ONLY.** Never a session's statement, application name, client
address or host, user name, database name, `backend_xmin` or any setting:
they may carry another campus's values. The sentences are DRAFT, for the
founder's strike, and render only on a fictional campus (ruling 201's
reading; `record_requests.fictional`); elsewhere every `words` is empty
and the facts and codes stay.

Limits, said plainly: the listing reads once, and a busy session can show
"no start" for an instant where the wait refuses only at a second
sighting; a lock wait whose `pg_blocking_pids` reads empty inside the
statement reads as running; a session whose activity the console's login
cannot read (under the Fold, every other login's) is marked neither "do
not end" nor as waiting on none, which before the Fold is the founder's
to decide.
"""
from __future__ import annotations

import psycopg
from pydantic_core import to_jsonable_python

from packages.spine import appeal, record_requests
from packages.spine.api.receipt_door import NOT_SEATED

#: The listing's own advisory key: never one of the product's other keys.
LISTING_KEY = "hashtextextended('contest_sessions:listing', 0)"

#: The DRAFT sentences (issue #814's listing; the founder strikes them),
#: copied exactly, in the order of the charge's table.
WORDS = {
    "id": "Process {pid}. Its session began {session_started_at}; its "
          "transaction began {transaction_started_at}.",
    "id_unread": "Process {pid}. Its session began {session_started_at}; "
                 "when its transaction began cannot be read here.",
    "id_unread_all": "Process {pid}. When its session and its transaction "
                     "began cannot be read here.",
    "id_no_transaction": "Process {pid}. Its session began "
                         "{session_started_at}; it holds no transaction.",
    "holds": "Until its transaction ends, answering or taking over this "
             "contest is refused.",
    "nothing_yet": "It has written nothing yet.",
    "may_have": "It may have written or locked rows.",
    "idle": "It is idle.",
    "running": "It is running a statement.",
    "waiting": "It is waiting for process {pids}.",
    "activity_unread": "Whether it is idle, running or waiting cannot be "
                       "read here.",
    "behind_none": "Nothing waits behind it.",
    "behind": "Process {pids} waits behind it.",
    "login_same": "It uses the product's login.",
    "login_other": "It uses another login.",
    "login_unread": "Its login cannot be read here.",
    "head": "It waits on no other session.",
    "do_not_end": "Do not end it: it waits behind another session.",
    "untracked": "This database is not tracking the console's activity, so "
                 "every answer and take-over is refused.",
    "another_reading": "Not read this time: another reading of the database "
                       "sessions was in progress. Reload to read it.",
    "read_failed": "The database sessions could not be read this time. "
                   "Reload to read them.",
}


def _once(text: str, part: str) -> None:
    """A part of the wait's SQL found exactly once, or the import fails: a
    reshaped wait must carry this listing's slice with it."""
    if text.count(part) != 1:
        raise RuntimeError("the wait's SQL changed shape; issue #814's "
                           f"listing must change with it: {part!r}")


#: The wait's legs, taken from its own text. Its poll is one statement over
#: the tracking leg (written inline there), the unseen leg and the older
#: leg, each read once.
_once(appeal._POLL, "(" + appeal._UNSEEN + ")")
_once(appeal._POLL, "(" + appeal._OLDER_IN_FLIGHT + ")")
_once(appeal._POLL, ", (" + appeal._UNSEEN)
if not appeal._POLL.startswith("SELECT "):
    raise RuntimeError("the wait's poll no longer begins `SELECT `")
_TRACKING = appeal._POLL[len("SELECT "):
                         appeal._POLL.index(", (" + appeal._UNSEEN)]
_once(appeal._POLL, _TRACKING)
_once(appeal._OLDER_IN_FLIGHT, "WHERE ")
if not appeal._OLDER_IN_FLIGHT.endswith(")"):
    raise RuntimeError("the wait's older leg no longer ends its EXISTS")
_OLDER = appeal._OLDER_IN_FLIGHT[
    appeal._OLDER_IN_FLIGHT.index("WHERE ") + len("WHERE "):-1]
_once(appeal._OLDER_IN_FLIGHT, _OLDER)
if not _OLDER.endswith("xact_start < %s") or _OLDER.count("%s") != 1:
    raise RuntimeError("the wait's older leg no longer ends "
                       "`xact_start < %s`")

#: THE ONE STATEMENT. `s`: every other session of this database, each fact
#: the answer carries, and the ordinals of the contests whose moment the
#: older leg passes (its one `%s` bound to each contest's `opened_at`; its
#: unqualified columns read `pg_stat_activity`, the one relation in reach).
#: `b`: each lock wait's blockers, read once per session waiting on a lock.
#: Then the tracking leg and the unseen leg, whole.
_READ = (
    "WITH s AS MATERIALIZED (SELECT pid, backend_start, xact_start, state, "
    "wait_event_type, backend_xid IS NULL AS no_xid, usesysid, "
    "ARRAY(SELECT k.i::int FROM unnest(%s::timestamptz[]) WITH ORDINALITY "
    "AS k(since, i) WHERE " + _OLDER.replace("%s", "k.since")
    + " ORDER BY k.i) AS older "
    "FROM pg_stat_activity "
    "WHERE datname = current_database() AND pid <> pg_backend_pid()), "
    "w AS MATERIALIZED (SELECT pid FROM s WHERE wait_event_type = 'Lock'), "
    "b AS MATERIALIZED (SELECT w.pid, pg_blocking_pids(w.pid) AS blockers "
    "FROM w) "
    "SELECT " + _TRACKING + ", (" + appeal._UNSEEN + "), "
    "to_regrole(session_user)::oid, s.pid, s.backend_start, s.xact_start, "
    "s.state, s.wait_event_type, s.no_xid, s.usesysid, b.blockers, s.older "
    "FROM (SELECT 1) AS one LEFT JOIN s ON true "
    "LEFT JOIN b ON b.pid = s.pid ORDER BY s.pid")


def _read(conn, sinces: list) -> tuple | None:
    """The one read, in one short transaction on the route's connection:
    None when another listing holds the key (nothing else is read), else
    `(untracked, unseen, rows)`."""
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SELECT pg_try_advisory_xact_lock(" + LISTING_KEY + ")")
        if not cur.fetchone()[0]:
            return None
        cur.execute(_READ, (list(sinces),))
        rows = cur.fetchall()
    untracked, unseen = rows[0][0], rows[0][1]
    return untracked, unseen, [r[2:] for r in rows if r[3] is not None]


def _when(value) -> str | None:
    """A database time as the answer itself carries it (ISO 8601), so a
    sentence and its fact read the same instant the same way."""
    return None if value is None else to_jsonable_python(value)


def _facts(row, unseen_pids: set[int], waited_on_by: dict) -> dict:
    """One session's facts (rule 5 of the charge), the same beside every
    contest; `by_the_wait` and `words` are added per contest."""
    (reader, pid, backend_start, xact_start, state, wait_event_type,
     no_xid, usesysid, blockers, _older) = row
    unread = state is None or state == "disabled"
    in_transaction = (pid in unseen_pids) if unread else state != "idle"
    waits_on = (sorted(blockers or []) if wait_event_type == "Lock"
                else [])
    if unread:
        activity = "unread"
    elif state == "idle" or state.startswith("idle in transaction"):
        activity = "idle"
    elif wait_event_type == "Lock" and waits_on:
        activity = "waiting"
    else:
        activity = "running"
    return {
        "pid": pid,
        "session_started_at": backend_start,
        "in_transaction": in_transaction,
        "transaction_started_at": xact_start if in_transaction else None,
        "start_read": (xact_start is not None) if in_transaction else None,
        "activity": activity,
        "written": (("nothing_yet" if no_xid else "may_have")
                    if in_transaction else None),
        "login": ("unread" if usesysid is None
                  else "same" if usesysid == reader else "other"),
        "waits_on": waits_on,
        "waited_on_by": sorted(waited_on_by.get(pid, ())),
    }


def _said(f: dict, by_the_wait: bool) -> list[str]:
    """Its sentences, in the charge's order of composition."""
    pid = f["pid"]
    began = _when(f["session_started_at"])
    if not f["in_transaction"] and began is not None:
        out = [WORDS["id_no_transaction"].format(pid=pid,
                                                 session_started_at=began)]
    elif f["start_read"]:
        out = [WORDS["id"].format(
            pid=pid, session_started_at=began,
            transaction_started_at=_when(f["transaction_started_at"]))]
    elif began is not None:
        out = [WORDS["id_unread"].format(pid=pid, session_started_at=began)]
    else:
        out = [WORDS["id_unread_all"].format(pid=pid)]
    if by_the_wait:
        out.append(WORDS["holds"])
    if f["written"] is not None:
        out.append(WORDS[f["written"]])
    if f["activity"] == "waiting":
        out.append(WORDS["waiting"].format(
            pids=", ".join(str(p) for p in f["waits_on"])))
    elif f["activity"] == "unread":
        out.append(WORDS["activity_unread"])
    else:
        out.append(WORDS[f["activity"]])
    out.append(WORDS["behind"].format(
        pids=", ".join(str(p) for p in f["waited_on_by"]))
        if f["waited_on_by"] else WORDS["behind_none"])
    out.append(WORDS["login_" + f["login"]])
    if f["activity"] in ("idle", "running"):
        out.append(WORDS["head"])
    elif f["activity"] == "waiting":
        out.append(WORDS["do_not_end"])
    return out


def _unread(because: str, fictional: bool) -> dict:
    return {"read": False, "unread_because": because, "untracked": None,
            "sessions": [], "words": [WORDS[because]] if fictional else [],
            "mark": NOT_SEATED if fictional else None}


def what_holds_them(conn, appeals: list[dict], *, tenant_id: str
                    ) -> list[dict]:
    """One `what_holds_it` per item of `appeal.open_appeals`, in its order,
    keyed by each item's own `opened_at` (the moment the wait compares).
    No contest, no read. A failed read hides no contest."""
    if not appeals:
        return []
    fictional = record_requests.fictional(conn, tenant_id)
    try:
        got = _read(conn, [a["opened_at"] for a in appeals])
    except psycopg.Error:
        return [_unread("read_failed", fictional) for _ in appeals]
    if got is None:
        return [_unread("another_reading", fictional) for _ in appeals]
    untracked, unseen, rows = got
    unseen_pids = {int(v.split(":", 1)[0]) for v in unseen}
    present = {row[1] for row in rows}
    edges: dict[int, set[int]] = {}
    waited_on_by: dict[int, set[int]] = {}
    for row in rows:
        if row[5] != "Lock":
            continue
        for blocker in row[8] or []:
            waited_on_by.setdefault(blocker, set()).add(row[1])
            if blocker in present:
                edges.setdefault(row[1], set()).add(blocker)
                edges.setdefault(blocker, set()).add(row[1])
    facts = {row[1]: _facts(row, unseen_pids, waited_on_by) for row in rows}
    out = []
    for i, _ in enumerate(appeals, start=1):
        held = {row[1] for row in rows if i in (row[9] or [])}
        held |= unseen_pids & present
        listed, todo = set(held), list(held)
        while todo:
            for other in edges.get(todo.pop(), ()):
                if other not in listed:
                    listed.add(other)
                    todo.append(other)
        sessions = []
        for pid in sorted(listed):
            by_the_wait = pid in held
            sessions.append({**facts[pid], "by_the_wait": by_the_wait,
                             "words": (_said(facts[pid], by_the_wait)
                                       if fictional else [])})
        out.append({
            "read": True, "unread_because": None, "untracked": untracked,
            "sessions": sessions,
            "words": [WORDS["untracked"]] if untracked and fictional else [],
            "mark": NOT_SEATED if fictional else None})
    return out
