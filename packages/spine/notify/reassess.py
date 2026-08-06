"""Q-19, RULED — the SECOND assessment ("it depends on what changed").

`reassess_notice` is the lawful second look at a card whose notice a named
human already APPROVED. It re-runs §5.5 (the SAME `_assess` core the first
look used — never a second copy), seals a fresh snapshot, stages the
ratified `impact.reassessed` literal so the second look is IN the record
whatever it concluded, and then does what the founder ruled:

  (a) a CRITERIA change → **INVALIDATES**: the notice returns to
      `pending_approval` under a compare-and-swap (the `route/apply`
      lesson: on an autocommit connection a read-then-write races), the
      stale `approval_id` is cleared, and the dispatch fence
      (`current_epoch`: `state != 'approved'` → EpochStale) refuses the
      old authorization from that moment. A domain event the approver
      must re-see — never a silent rewrite. (A CONTENT change is already
      structural at the fence: the approval binds the sealed snapshot
      digest, so changed content fails the fence's own legs.)
  (b) a WITHIN-BAND, growth-only membership delta under UNCHANGED
      criteria → **RIDES** the standing approval (§5.6/B-5, §7d row 7:
      within +10% OR +20 members): recorded as an UNRATIFIED
      `impact_deltas` row — `kind='reassessed'`, `direction='addition'` —
      per 0007's own constraint law: *only rule-computed additions ride
      the standing approval unratified* (`kind='expanded'` is an
      operator-RATIFIED beyond-the-rules claim, not this).
  (c) OUT-OF-BAND growth — or ANY shrink, which 0007 forbids riding
      unratified — → **RE-TOUCHES** the approver: the same CAS back to
      `pending_approval`, a fresh gate.

**THE DELTA IS COUNT-BASED (ceiling, named):** classification compares the
sealed recipient COUNTS, so a churn that nets within-band (adds and drops
balancing) reads as pure addition. The upgrade path is a set-diff over the
sealed people lists; until then the conservative edge holds — any NET
shrink re-touches.

**NOT BUILT (named, G-21-gated):** the `notice_active` → `corrected`
REVISION branch. Nothing can reach `notice_active` until delivery exists,
so building it now would be dead code no witness can reach through real
producers; this function REFUSES that state by name and the branch lands
with G-21.
"""
from __future__ import annotations

import json
from datetime import datetime

from packages.spine.notify.draft import CRITERIA_VERSION, _assess


def reassess_notice(conn, *, tenant_id: str, card_id: str, notice_id: str,
                    entities: list[str], now: datetime,
                    criteria_version: str = CRITERIA_VERSION) -> dict:
    """The ruled second assessment. Returns `{classification, snapshot_id,
    recipient_count, previous_count}` where classification ∈
    `rides | retouch | invalidated`."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT n.state, s.criteria_version, s.recipient_count "
            "FROM spine.notices n "
            "JOIN spine.approvals a ON a.approval_id = n.approval_id "
            "JOIN spine.impact_snapshots s "
            "  ON s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
            "WHERE n.tenant_id = %s AND n.notice_id = %s",
            (tenant_id, notice_id))
        row = cur.fetchone()
    if row is None:
        # no approved baseline to diff against: a draft/pending notice has
        # no approval joined, and reassessment is ABOUT an approval.
        with conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s",
                        (tenant_id, notice_id))
            found = cur.fetchone()
        state = found[0] if found else None
        raise ValueError(
            f"notice {notice_id!r} is {state!r} with no approved baseline — "
            "reassessment diffs against an APPROVAL; run assess_and_draft "
            "for a first look")
    state, approved_criteria, previous_count = row
    if state == "notice_active":
        raise ValueError(
            "the notice is ACTIVE: its second look is the corrected-REVISION "
            "branch (a new revision with a fresh gate, never a silent "
            "rewrite), which lands with delivery (G-21) — nothing can reach "
            "notice_active until then")
    if state != "approved":
        raise ValueError(
            f"notice {notice_id!r} is {state!r} — only a standing APPROVED "
            "notice is reassessed; a terminal or in-dispatch notice is not "
            "this function's to move")

    # §5.5 again, the same core as the first look; the fresh snapshot and
    # its `impact.assessed` seal are the record of the second computation.
    assessed = _assess(conn, tenant_id=tenant_id, card_id=card_id,
                       entities=entities, now=now,
                       criteria_version=criteria_version)
    new_count = assessed["recipient_count"]
    delta = new_count - previous_count

    if criteria_version != approved_criteria:
        classification = "invalidated"
        cause = (f"criteria changed {approved_criteria!r} → "
                 f"{criteria_version!r}")
    elif delta < 0:
        # 0007: a removal cannot ride unratified — the approver re-sees.
        classification = "retouch"
        cause = f"audience shrank by {-delta} (removals never ride)"
    elif delta <= max(round(previous_count * 0.10), 20):
        # §7d row 7's band: within +10% OR +20 members.
        classification = "rides"
        cause = f"+{delta} within band (max(10%, 20) of {previous_count})"
    else:
        classification = "retouch"
        cause = f"+{delta} beyond band (max(10%, 20) of {previous_count})"

    with conn.transaction():
        with conn.cursor() as cur:
            if classification in ("invalidated", "retouch"):
                # THE CAS — the approval is re-seen, never silently kept.
                cur.execute(
                    "UPDATE spine.notices SET state = 'pending_approval', "
                    "approval_id = NULL WHERE tenant_id = %s AND "
                    "notice_id = %s AND state = 'approved'",
                    (tenant_id, notice_id))
                if cur.rowcount != 1:
                    raise ValueError(
                        f"notice {notice_id!r} moved out of 'approved' "
                        "under this reassessment — refusing to write over "
                        "whatever moved it")
            else:
                # RIDES: the rule-computed addition, recorded UNRATIFIED —
                # exactly the one shape 0007 admits without a human.
                cur.execute(
                    "INSERT INTO spine.impact_deltas (tenant_id, card_id, "
                    "kind, direction, delta, cause) VALUES "
                    "(%s,%s,'reassessed','addition',%s,%s)",
                    (tenant_id, card_id,
                     json.dumps({"previous": previous_count,
                                 "current": new_count,
                                 "snapshot_id": assessed["snapshot_id"]}),
                     cause))
            # the second look is IN the record whatever it concluded.
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,'impact.reassessed',%s)",
                (tenant_id, card_id, json.dumps({
                    "notice_id": str(notice_id),
                    "classification": classification, "cause": cause,
                    "previous_count": previous_count,
                    "recipient_count": new_count,
                    "snapshot_id": assessed["snapshot_id"],
                    "_actor": {"type": "system_job",
                               "ref": "notify.reassess"}})))

    return {"classification": classification,
            "snapshot_id": assessed["snapshot_id"],
            "recipient_count": new_count, "previous_count": previous_count}
