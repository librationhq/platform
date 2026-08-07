"""D6 — THE ACTS THAT LET A NOTICE END (Q-30, the founder's ruled order).

Until this module, nothing in the system could end a notice: every
production writer of `spine.notices.state` stopped at `notice_active`, so
ops could clear a water outage in four hours and the institution's own
page said "in effect" for six more days — the 7-day seed clock was the
only ending, and the D3 third door named it the gravest honesty gap any
door had found. The four endings were ratified everywhere EXCEPT in an
act: states (0003), chain literals (0002), statespec edges, page
renderings. These are the acts.

**THE EDGES ARE THE STATESPEC'S, NOT MINE**, quoted from `model.py`:
resolve and expire from `notice_active` only — "the honest lifecycle end;
its audience is SERVED"; withdraw from draft/pending_approval and reject
from pending_approval — "§5.9 (B-4): … a DRAFT-side terminal; terminates
the draft, NEVER the audience obligation."

**EVERY ENDING IS A NAMED HUMAN'S ACT WITH A REASON**, in
`record_approval`'s own shape: a blank actor refuses ("an approval signed
by nobody is a false record of who was in the loop") and a blank reason
refuses ("a signature with nothing above it" — that sentence is the
REASON's, and the first version of this docstring hung it on the actor). Expiry too: canon calls it an honest
lifecycle end and says nothing that licenses a MACHINE to perform it, so
the act is human-actored and Q-35 asks the founder whether a sweeper may
enforce the expiry the human already set at dispatch (my recommendation:
yes — the clock was a human's act arriving on time; but that is a ruling,
not a default).

**NOT DONE HERE, SAID PLAINLY:** the statespec's `_serve` also marks
the AUDIENCE served (`spine.audiences.status` carries that vocabulary);
these acts do not touch it — nothing reads it today, and writing it
deserves its own measured slice rather than a rider (the audience tables
carry signed-immutability laws this module has not measured).

**A RESOLVED NOTICE'S HELD ROWS END WITH IT, IN THE SAME TRANSACTION.**
The D3 machinery holds routine rows for morning; if the incident closes
overnight, those rows must be WITHDRAWN-NOT-SENT — moved to
`endpoint_suppressed` (0077's one added edge; the `declaration_revoked`
precedent already made that state the record's
withheld-never-sent-with-a-reason terminal) with the human's reason on
the row. The alternative was rows stranded `queued` forever behind a
state `verify_hold_epoch` refuses to drive — the indefinite hold canon
forbids, created by the ending itself.
"""
from __future__ import annotations

import json

from packages.spine.tenancy import assert_session_tenant

# 0002's ratified actor vocabulary is ('human','ai_run','system_job') —
# a CHECK on the sealed chain itself. The first version wrote
# "named_human", a fifth word: every ending's seal would have raised at
# fold, been quarantined, marked folded, and NEVER retried — the one act
# that most needs to be provably a named human's, permanently absent from
# the chain, silently. record_approval says it in words: "the ACTOR is
# the NAMED HUMAN — actor_type='human'".
_ACTOR_TYPE = "human"

#: Each act: (the literal it seals, the states it may leave, the state it
#: enters, whether delivery rows may exist). The vocabulary is 0002's and
#: the edges are the statespec's — nothing here is invented.
_ACTS = {
    "resolve": ("notice.resolved", ("notice_active",), "notice_resolved",
                True),
    "expire": ("notice.expired", ("notice_active",), "expired", True),
    "withdraw": ("notice.withdrawn", ("draft", "pending_approval"),
                 "withdrawn", False),
    "reject": ("notice.rejected", ("pending_approval",), "rejected", False),
}


def _end_notice(conn, *, tenant_id: str, notice_id: str, actor_ref: str,
                reason: str, act: str) -> dict:
    literal, from_states, to_state, rows_may_exist = _ACTS[act]
    if not actor_ref or not actor_ref.strip():
        raise ValueError(
            f"a notice is {act}d by a NAMED human — an ending signed by "
            "nobody is a false record of who was in the loop")
    if not reason or not reason.strip():
        raise ValueError(
            f"{act} carries its reason: an ending nobody can explain is "
            "an ending nobody can appeal")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            # THE CAS DISCIPLINE: move only from a lawful state, refuse
            # with the actual state in the error otherwise — the same
            # shape every mover in this package uses.
            cur.execute(
                "UPDATE spine.notices SET state = %s "
                "WHERE tenant_id = %s AND notice_id = %s "
                "AND state = ANY(%s) "
                "RETURNING card_id",
                (to_state, tenant_id, notice_id, list(from_states)))
            row = cur.fetchone()
            if row is None:
                cur.execute("SELECT state FROM spine.notices WHERE "
                            "tenant_id = %s AND notice_id = %s",
                            (tenant_id, notice_id))
                got = cur.fetchone()
                raise ValueError(
                    f"notice {notice_id!r} cannot be {act}d: it is "
                    f"{got[0] if got else None!r} and {act} moves only "
                    f"from {'/'.join(from_states)} — the statespec's own "
                    "edge, not a preference")
            card_id = row[0]
            if not rows_may_exist:
                # §5.9 B-4: a DRAFT-side terminal. If delivery rows exist,
                # something already sent on this notice's authority and
                # the draft-side act would rewrite history.
                cur.execute("SELECT count(*) FROM "
                            "spine.delivery_projections WHERE "
                            "tenant_id = %s AND notice_id = %s",
                            (tenant_id, notice_id))
                if cur.fetchone()[0] != 0:
                    raise ValueError(
                        f"notice {notice_id!r} has delivery rows: {act} "
                        "is a draft-side terminal and cannot end a "
                        "notice that reached people — the audience "
                        "obligation is never terminated by it")
            # THE HELD-ROW HALF, same transaction: every still-queued row
            # ends with the notice — withdrawn before sending, its reason
            # on the row (0077's edge). `sending` rows are NOT touched:
            # the wire may already hold their bytes, and their outcome
            # arrives on its own honest path.
            withdrawn = 0
            if rows_may_exist:
                # Per-row endings, SEALED per row — the declaration_revoked
                # precedent's BOTH halves (the first version took the state
                # half and dropped the seal half, leaving the chain an
                # aggregate count while the projection knew 400 names). The
                # row keeps its hold reason AND gains its ending; the clock
                # moves, because a row that ends at 05:00 must not read as
                # withheld at dispatch.
                cur.execute(
                    "UPDATE spine.delivery_projections SET "
                    "state = 'endpoint_suppressed', "
                    "detail = COALESCE(detail || ' — ', '') || %s, "
                    "updated_at = now() "
                    "WHERE tenant_id = %s AND notice_id = %s "
                    "AND state = 'queued' "
                    "RETURNING recipient_ref, channel",
                    (f"notice {act}d: never sent — {reason.strip()}",
                     tenant_id, notice_id))
                ended = cur.fetchall()
                withdrawn = len(ended)
                for member_ref, channel in ended:
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, "
                        "card_id, literal, payload) VALUES (%s,%s,"
                        "'delivery.endpoint_suppressed',%s)",
                        (tenant_id, card_id, json.dumps({
                            "notice_id": str(notice_id),
                            "member_ref": member_ref,
                            "channel": channel,
                            "why": f"notice_{act}d",
                            "_actor": {"type": _ACTOR_TYPE,
                                       "ref": actor_ref.strip()}})))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, literal, json.dumps({
                    "notice_id": str(notice_id),
                    "actor_ref": actor_ref.strip(),
                    "reason": reason.strip(),
                    "held_rows_withdrawn": withdrawn,
                    "_actor": {"type": _ACTOR_TYPE,
                               "ref": actor_ref.strip()}})))
    return {"notice_id": str(notice_id), "state": to_state,
            "held_rows_withdrawn": withdrawn}


def resolve_notice(conn, *, tenant_id: str, notice_id: str, actor_ref: str,
                   reason: str) -> dict:
    """notice_active → notice_resolved: the incident is over and a named
    human says so, with the reason on the record. Still-held rows end
    with it — withdrawn, never sent, never stranded."""
    return _end_notice(conn, tenant_id=tenant_id, notice_id=notice_id,
                       actor_ref=actor_ref, reason=reason, act="resolve")


def expire_notice(conn, *, tenant_id: str, notice_id: str, actor_ref: str,
                  reason: str) -> dict:
    """notice_active → expired: the notice's window ended. Human-actored
    (Q-35 asks whether a sweeper may enforce the human's own clock)."""
    return _end_notice(conn, tenant_id=tenant_id, notice_id=notice_id,
                       actor_ref=actor_ref, reason=reason, act="expire")


def withdraw_notice(conn, *, tenant_id: str, notice_id: str,
                    actor_ref: str, reason: str) -> dict:
    """draft/pending_approval → withdrawn: the drafter abandons
    pre-approval. Refuses if any delivery row exists — §5.9 B-4
    terminates the draft, never the audience obligation."""
    return _end_notice(conn, tenant_id=tenant_id, notice_id=notice_id,
                       actor_ref=actor_ref, reason=reason, act="withdraw")


def reject_notice(conn, *, tenant_id: str, notice_id: str, actor_ref: str,
                  reason: str) -> dict:
    """pending_approval → rejected: the approver declines, with the
    reason the covenant owes the drafter."""
    return _end_notice(conn, tenant_id=tenant_id, notice_id=notice_id,
                       actor_ref=actor_ref, reason=reason, act="reject")
