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
its audience is SERVED"; withdraw AND reject (since D-081) both from
draft/pending_approval — "§5.9 (B-4): … a DRAFT-side terminal; terminates
the draft, NEVER the audience obligation."

**EVERY ENDING IS A NAMED HUMAN'S ACT WITH A REASON**, in
`record_approval`'s own shape: a blank actor refuses ("an approval signed
by nobody is a false record of who was in the loop") and a blank reason
refuses ("a signature with nothing above it" — that sentence is the
REASON's, and the first version of this docstring hung it on the actor).
Expiry is the one ending a MACHINE may also perform: the founder ruled
Q-35 (2026-08-08) that a sweeper (`expire_due_notices`) may move
notice_active → expired when the human-set clock passes — actor
`system_job`, the reason citing the expiry it enforces. The clock was a
human's act; the sweeper only makes it arrive on time.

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

from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

# 0002's ratified actor vocabulary is ('human','ai_run','system_job') —
# a CHECK on the sealed chain itself. The first version wrote
# "named_human", a fifth word: every ending's seal would have raised at
# fold, been quarantined, marked folded, and NEVER retried — the one act
# that most needs to be provably a named human's, permanently absent from
# the chain, silently. record_approval says it in words: "the ACTOR is
# the NAMED HUMAN — actor_type='human'".

#: Each act: (the literal it seals, the states it may leave, the state it
#: enters, whether delivery rows may exist, whether it SUPERSEDES a sealed
#: approval). The vocabulary is 0002's and the edges are the statespec's —
#: nothing here is invented.
_ACTS = {
    "resolve": ("notice.resolved", ("notice_active",), "notice_resolved",
                True, False),
    "expire": ("notice.expired", ("notice_active",), "expired", True, False),
    "withdraw": ("notice.withdrawn", ("draft", "pending_approval"),
                 "withdrawn", False, False),
    # D-081 (founder, 2026-08-14): **WIDEN REFUSE TO MATCH SIGN.** Reject left
    # `pending_approval` alone until this line — a state whose only non-test
    # writer is `reassess.py:196`, in a function with no caller — while
    # `record_approval` has always moved a `draft` too. On a real drafted
    # notice a human could SIGN and not REFUSE: the named-human seat had ONE
    # exit, which is a ratchet with a delay. The from-states are now byte-
    # identical to `withdraw`'s above, which is what §5.9 B-4 has always said
    # they are — both are DRAFT-side terminals, and its own prose speaks of "a
    # no-longer-needed or REJECTED DRAFT". `rows_may_exist` stays False: the
    # draft-side guard is unchanged and now covers the draft leg too.
    "reject": ("notice.rejected", ("draft", "pending_approval"), "rejected",
               False, False),
    # THE APPROVED-SIDE WITHDRAWAL (safety fork #1, founder ruling
    # 2026-08-12): a NAMED HUMAN ends an approved-but-undispatched notice, so
    # a wrong approval is RECALLABLE before it flies. It seals the SAME
    # ratified literal (0002's notice.withdrawn) and rides the statespec's own
    # new edge (approved → withdrawn — spec==code). rows_may_exist=False: an
    # approved notice has not dispatched, so the delivery-row guard doubles as
    # a safety check (a row means it already flew — refuse). supersedes_
    # approval=True: the sealed approval_id is cleared on the terminal row and
    # the withdrawal event points back at it — the approval event STANDS,
    # append-only (the reassess.py precedent, which clears approval_id the
    # same way when it supersedes an approval on an approved-exit).
    "withdraw_approved": ("notice.withdrawn", ("approved",), "withdrawn",
                          False, True),
}


def _end_notice(conn, *, tenant_id: str, notice_id: str, actor_ref: str,
                reason: str, act: str,
                actor_type: str = "human") -> dict:
    literal, from_states, to_state, rows_may_exist, supersedes_approval = \
        _ACTS[act]
    if not actor_ref or not actor_ref.strip():
        raise ValueError(
            f"a notice is {act}d by a NAMED human — an ending signed by "
            "nobody is a false record of who was in the loop")
    if not has_visible_character(reason):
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
                "RETURNING card_id, approval_id",
                (to_state, tenant_id, notice_id, list(from_states)))
            row = cur.fetchone()
            if row is None:
                cur.execute("SELECT state FROM spine.notices WHERE "
                            "tenant_id = %s AND notice_id = %s",
                            (tenant_id, notice_id))
                got = cur.fetchone()
                if got is None:
                    # NOT FOUND (or cross-tenant / RLS-hidden) is a distinct
                    # fact from a wrong-state refusal: LookupError so an acting
                    # route can answer the flat 404 the sibling reads use, and
                    # never leak "exists but wrong state" for an id the seat
                    # cannot see. The CAS (below) still owns the wrong-state
                    # refusal, which stays a ValueError.
                    raise LookupError(
                        f"no notice {notice_id!r} is readable in this tenant")
                raise ValueError(
                    f"notice {notice_id!r} cannot be {act}d: it is "
                    f"{got[0]!r} and {act} moves only "
                    f"from {'/'.join(from_states)} — the statespec's own "
                    "edge, not a preference")
            card_id, prior_approval_id = row[0], row[1]
            if supersedes_approval:
                # SUPERSEDE THE SEALED APPROVAL (founder ruling 2026-08-12):
                # clear approval_id on the now-terminal row so it no longer
                # points at a live approval (0004's approval_before_flight
                # CHECK permits NULL once state is terminal), and carry the
                # superseded id into the withdrawal event below — the approval
                # row and its notice.approved event are INSERT-only and STAND.
                cur.execute(
                    "UPDATE spine.notices SET approval_id = NULL "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tenant_id, notice_id))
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
                            # the held-row ending carries the SAME actor as
                            # the notice ending — a sweeper-expired notice's
                            # withdrawn rows are the system job's act, not a
                            # human's.
                            "_actor": {"type": actor_type,
                                       "ref": actor_ref.strip()}})))
            payload = {
                "notice_id": str(notice_id),
                "actor_ref": actor_ref.strip(),
                "reason": reason.strip(),
                "held_rows_withdrawn": withdrawn,
                "_actor": {"type": actor_type, "ref": actor_ref.strip()},
            }
            if supersedes_approval:
                # THE WITHDRAWAL POINTS BACK (founder ruling 2026-08-12): the
                # record reads "approved (via this approval_id), then withdrawn
                # by this human for this reason". from_state marks it as the
                # approved-side withdrawal, not a draft one, so the sealed
                # record distinguishes the two even though both seal
                # notice.withdrawn (the vocabulary door's PREFER-reuse).
                payload["from_state"] = from_states[0]
                payload["superseded_approval_id"] = (
                    str(prior_approval_id) if prior_approval_id else None)
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, literal, json.dumps(payload)))
    out = {"notice_id": str(notice_id), "state": to_state,
           "held_rows_withdrawn": withdrawn}
    if supersedes_approval:
        out["superseded_approval_id"] = (
            str(prior_approval_id) if prior_approval_id else None)
    return out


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
    """draft/pending_approval → rejected: the approver declines, with the
    reason the covenant owes the drafter. Since D-081 the from-states are
    the SIGNATURE's — the machine drafts, so refusing to sign a MACHINE's
    draft is precisely what "the approver declines" means, and the seat's
    two exits finally leave from the same place."""
    return _end_notice(conn, tenant_id=tenant_id, notice_id=notice_id,
                       actor_ref=actor_ref, reason=reason, act="reject")


def withdraw_from_approved_notice(conn, *, tenant_id: str, notice_id: str,
                                  actor_ref: str, reason: str) -> dict:
    """approved → withdrawn: a NAMED HUMAN ends an approved-but-undispatched
    notice (safety fork #1, founder ruling 2026-08-12). Before this act, an
    approval was unrecallable — a wrong one flew and only another confession
    could answer it. Here the approval is SUPERSEDED (approval_id cleared,
    the superseded id carried into the withdrawal event) while the approval
    event itself STANDS: the record shows "approved by X, then withdrawn by Y
    for reason Z". Refuses a notice that is not 'approved' (the CAS), a blank
    withdrawer, and a blank reason; raises LookupError for a notice this
    tenant cannot see. The withdrawer is the acting route's session-witnessed
    operator, never a body field."""
    return _end_notice(conn, tenant_id=tenant_id, notice_id=notice_id,
                       actor_ref=actor_ref, reason=reason,
                       act="withdraw_approved")


def expire_due_notices(conn, *, tenant_id: str, now) -> list[dict]:
    """Q-35, ruled 2026-08-08: a SWEEPER MAY expire a notice on the clock
    a human already set. The expiry timestamp is itself a named human's
    act (set at dispatch, §5.6's triad); a sweeper moving
    notice_active → expired when that clock passes is the human's own
    decision arriving on time, and a notice that stays "active" past its
    own printed expiry is its own small dishonesty (the D6 door's Q-35
    wire half: an un-swept notice's held rows would otherwise still drive
    at the next release).

    The actor is the SYSTEM JOB — ratified vocabulary (0002:
    'human','ai_run','system_job'), never a fifth word — and the reason
    CITES the human-set expiry it enforces, so the seal says whose clock
    this was. Each expiry is the SAME ending act as a hand expiry
    (`expire_notice`'s machinery): the held rows end with the notice.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT notice_id, expiry FROM spine.notices "
            "WHERE tenant_id = %s AND state = 'notice_active' "
            "  AND expiry IS NOT NULL AND expiry < %s "
            "ORDER BY expiry",
            (tenant_id, now))
        due = cur.fetchall()
    expired = []
    for notice_id, expiry in due:
        expired.append(_end_notice(
            conn, tenant_id=tenant_id, notice_id=str(notice_id),
            actor_ref="notify.expiry_sweeper",
            reason=(f"the notice's own expiry {expiry.isoformat()} passed "
                    "— a human set this clock at dispatch and the sweeper "
                    "enforces it"),
            act="expire", actor_type="system_job"))
    return expired
