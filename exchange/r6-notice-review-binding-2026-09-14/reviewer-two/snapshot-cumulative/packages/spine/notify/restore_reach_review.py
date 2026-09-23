"""Exact last-inch review precondition; no business write or new authority."""
import hashlib
import hmac
import json

from packages.spine.console.escalation_read import Escalation
from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

_DOMAIN = b"libration/restore-reach-resolution-review/v1\0"
# Candidate consequence copy: requires the applicable exact-copy review.
REVIEW_REFUSED = (
    "This contact-task review cannot be used for this closure. "
    "This attempt did not close the task. Review it again before confirming.")


def _locked_review(cur, *, tenant_id, task_id, actor, reason, review_key, reauthorize=None):
    """Caller owns one transaction. Locks survive through the caller's write.

    Lock notice before task, then the live operator and campus. The initial
    task lookup supplies only the lock target: its relationship is rechecked
    after locking, so a concurrently substituted notice is never rebound.
    No absent/cross-tenant target is distinguished at the HTTP boundary.
    """
    assert_session_tenant(cur, tenant_id)
    if not isinstance(review_key, bytes) or not review_key:
        raise ValueError("A contact-task review requires its server binding key.")
    if not has_visible_character(reason):
        raise ValueError("Closing the last inch requires a visible reason.")
    cur.execute("SELECT notice_id FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND task_id = %s", (tenant_id, task_id))
    initial = cur.fetchone()
    if initial is None:
        raise LookupError("No readable contact task.")
    notice_id = str(initial[0])
    cur.execute("SELECT card_id, owner_ref, urgency, harm_correction, state "
                "FROM spine.notices WHERE tenant_id = %s AND notice_id = %s "
                "FOR SHARE", (tenant_id, notice_id))
    notice = cur.fetchone()
    if notice is None:
        raise ValueError(REVIEW_REFUSED)
    cur.execute("SELECT notice_id, member_ref, reason, high_need, opened_at, "
                "resolved_at, resolved_by FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND task_id = %s FOR UPDATE",
                (tenant_id, task_id))
    row = cur.fetchone()
    if row is None:
        raise LookupError("No readable contact task.")
    if row[5] is not None:
        raise ValueError(
            f"restore-reach task {task_id!r} was already closed at "
            f"{row[5].isoformat()} by {row[6]!r} — the last inch is "
            "walked once, and a second closing would record a walk "
            "that did not happen")
    if str(row[0]) != notice_id or actor.get("tenant_id") != tenant_id:
        raise ValueError(REVIEW_REFUSED)
    cur.execute("SELECT o.operator_id, o.handle, o.display_name, t.display_name "
                "FROM spine.operators o JOIN spine.tenants t "
                "ON t.tenant_id = o.tenant_id WHERE o.tenant_id = %s "
                "AND o.operator_id = %s AND o.active FOR SHARE OF o, t",
                (tenant_id, actor.get("operator_id")))
    seat = cur.fetchone()
    if seat is None:
        raise ValueError(REVIEW_REFUSED)
    current_actor = {
        "operator_id": str(seat[0]), "handle": seat[1],
        "display_name": seat[2], "tenant_id": tenant_id,
        "seat": f"{seat[3]} · {seat[2]}",
    }
    if current_actor != actor:
        raise ValueError(REVIEW_REFUSED)
    # The same request cookie is checked again after lock waits. No new TTL
    # is minted; a session expiring while blocked cannot authorize a close.
    if reauthorize is not None:
        fresh_actor, review_key = reauthorize()
        if fresh_actor != current_actor:
            raise ValueError(REVIEW_REFUSED)
    task = Escalation(
        task_id=str(task_id), notice_id=notice_id, member_ref=row[1],
        reason=row[2], high_need=row[3], opened_at=row[4],
        notice_owner_ref=notice[1], notice_urgency=notice[2],
        notice_harm_correction=notice[3], notice_state=notice[4],
    ).model_dump(mode="json")
    review = {"task": task, "actor": current_actor, "reason": reason.strip()}
    # Card identity is seal-significant but does not expand the public read.
    canonical = json.dumps({**review, "card_id": str(notice[0])},
                           sort_keys=True, separators=(",", ":"),
                           ensure_ascii=True, allow_nan=False).encode("utf-8")
    commitment = hmac.new(review_key, _DOMAIN + canonical,
                          hashlib.sha256).hexdigest()
    return {**review, "commitment": commitment}


def read_restore_reach_review(conn, *, tenant_id, task_id, actor, reason,
                             review_key, reauthorize=None):
    """Read-only, coherent snapshot. Existing session lifetime is not extended."""
    if not conn.autocommit:
        raise ValueError("A contact-task review requires AUTOCOMMIT.")
    with conn.transaction(), conn.cursor() as cur:
        return _locked_review(cur, tenant_id=tenant_id, task_id=task_id,
                              actor=actor, reason=reason, review_key=review_key,
                              reauthorize=reauthorize)


def verify_restore_reach_review(cur, *, tenant_id, task_id, actor, reason,
                               review_key, review_commitment, reauthorize=None):
    """Recompute immediately before the CAS under the same held input locks."""
    current = _locked_review(cur, tenant_id=tenant_id, task_id=task_id,
                             actor=actor, reason=reason, review_key=review_key,
                             reauthorize=reauthorize)
    if (not isinstance(review_commitment, str)
            or len(review_commitment) != 64
            or any(c not in "0123456789abcdef" for c in review_commitment)
            or not hmac.compare_digest(current["commitment"], review_commitment)):
        raise ValueError(REVIEW_REFUSED)
