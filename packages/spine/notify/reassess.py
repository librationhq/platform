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
      must re-see — never a silent rewrite. (The ruling's CONTENT half is
      NOT discharged here or anywhere: the snapshot digest binds
      MEMBERSHIP evidence only — `compose.py`'s own header names content
      as the missing piece its hash can never break. It stays named,
      not claimed.)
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

**THE DELTA IS COUNT-BASED (ceiling, named — and NOT conservative under
churn, Q-19 door F4):** classification compares sealed recipient COUNTS,
so replacements netting within band ride as "addition" — 3-for-3 churn
records `+0 within band` while three removals really happened; only a NET
shrink re-touches. The truth stays recoverable from the sealed snapshots,
and today's fence refuses every post-reassess send anyway (F1), so nobody
unseen is reachable — but any future band-aware fence MUST NOT trust
these rows without the set-diff upgrade (over the sealed people lists);
that trust would be a P0.

**NOT BUILT (named, G-21-gated):** the `notice_active` → `corrected`
REVISION branch. Nothing can reach `notice_active` until delivery exists,
so building it now would be dead code no witness can reach through real
producers; this function REFUSES that state by name and the branch lands
with G-21.

**AND A CONFESSION IS NOT REASSESSABLE AT ALL (0086's lineage; the C1b
cure-3 door's F1) — APPENDED, because this file's law grew one lineage
after it was written.** `notify/confession.py` has said in words since
C1b that *"a confession notice must never be fed to `reassess.py`"* and
said in the same bullet that *"no caller does it and no guard stops it"*.
A door then drove the whole path: an approved confession fed here
re-runs the §5.5 GRAPH WALK over CURRENT memberships and diffs that
answer against a HUMAN's NAMING of who was harmed — two different acts'
audiences, so the delta is meaningless in either direction. On `retouch`
or `invalidated` the CAS below moves the notice out of `approved` and
clears `approval_id` under the MACHINE actor this module stages
(`system_job` / `notify.reassess`) — an edge NO statespec Action carries
— and the re-approval that follows binds the newest of the CONFESSION
lineage, which is a SIBLING confession's snapshot. The record then says
a named human confessed to a set of people they never named. So the
FIRST thing this function does is refuse that class by name; the law was
already written, and this is where it became a guard.
"""
from __future__ import annotations

import json
from datetime import datetime

from packages.spine.notify.draft import CRITERIA_VERSION, _assess
from packages.spine.notify.lifecycle import complete_protect
from packages.spine.notify.locking import lock_notice_parent
from packages.spine.tenancy import assert_session_tenant


def reassess_notice(conn, *, tenant_id: str, card_id: str, notice_id: str,
                    entities: list[str], now: datetime,
                    criteria_version: str = CRITERIA_VERSION) -> dict:
    """The ruled second assessment. Returns `{classification, snapshot_id,
    recipient_count, previous_count}` where classification ∈
    `rides | retouch | invalidated`."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        # the notice↔card BINDING is verified, not trusted (door F5: a
        # caller pairing card X with card Y's notice CAS'd Y's notice and
        # recorded the event on X).
        cur.execute("SELECT card_id, harm_correction, audience_idx FROM spine.notices "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tenant_id, notice_id))
        bound = cur.fetchone()
        if bound is None:
            raise ValueError(f"no notice {notice_id!r} in this tenant")
        if str(bound[0]) != str(card_id):
            raise ValueError(
                f"notice {notice_id!r} belongs to card {bound[0]!r}, not "
                f"{card_id!r} — refusing a cross-card reassessment")
        if bound[1]:
            # THE LINEAGE REFUSAL (see the header's own chapter). It reads
            # off the SAME row the binding check just read — one statement,
            # both facts — and it lands BEFORE `_assess` runs, so a
            # confession's "second look" computes nothing, seals nothing
            # and stages nothing. A refusal after the graph walk would
            # leave a sealed ordinary snapshot on the card as the record of
            # a computation that should never have been made.
            raise ValueError(
                f"notice {notice_id!r} is a CONFESSION (harm_correction), "
                "and a confession is not reassessable: its audience is the "
                "people a named human NAMED as harmed, sealed at mint "
                "against the guidance that harmed them. Re-running the "
                "§5.5 graph walk against today's memberships answers a "
                "DIFFERENT question — 'who is affected now?' — so the "
                "delta would diff a graph answer against a human's naming, "
                "and a re-touch would strip the confession's approval "
                "under a machine actor and re-bind it to whichever "
                "confession sealed last. `notify/confession.py` states "
                "this law in its own docstring; this is where it is "
                "enforced. A confession that needs a different audience is "
                "a NEW confession through C1a + C1b. A wrong APPROVED "
                "confession currently has NO exit at all short of "
                "dispatch: this refusal closes the machine exit by law, "
                "and no human act moves any notice out of 'approved' "
                "today (withdraw/reject/resolve/expire all refuse that "
                "state) — whether a named human may withdraw one is the "
                "founder's open fork, recorded in fix_plan, not a remedy "
                "this guard may promise")
        cur.execute(
            "SELECT n.state, n.approval_id, s.criteria_version, "
            "s.recipient_count "
            "FROM spine.notices n "
            "JOIN spine.approvals a ON a.approval_id = n.approval_id "
            "JOIN spine.impact_snapshots s "
            # census R5: the approvals join above is held by a composite
            # FK (0006); this one was not — the tenant leg is the belt
            # that FK would be.
            "  ON s.tenant_id = n.tenant_id "
            "  AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
            "WHERE n.tenant_id = %s AND n.notice_id = %s",
            (tenant_id, notice_id))
        row = cur.fetchone()
    if row is None:
        # the notice exists (bound above) but joins no approval: a
        # draft/pending notice has no approved baseline, and reassessment
        # is ABOUT an approval.
        with conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "tenant_id = %s AND notice_id = %s",
                        (tenant_id, notice_id))
            state = cur.fetchone()[0]
        raise ValueError(
            f"notice {notice_id!r} is {state!r} with no approved baseline — "
            "reassessment diffs against an APPROVAL; run assess_and_draft "
            "for a first look")
    state, baseline_approval, approved_criteria, previous_count = row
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
    elif delta <= max(int(previous_count * 0.10), 20):
        # §7d row 7's band: within +10% OR +20 members. int() floors:
        # banker's round() admitted a 1-member overrun past BOTH prongs
        # at half-boundaries (door P3).
        classification = "rides"
        cause = f"+{delta} within band (max(10%, 20) of {previous_count})"
    else:
        classification = "retouch"
        cause = f"+{delta} beyond band (max(10%, 20) of {previous_count})"

    with conn.transaction():
        with conn.cursor() as cur:
            if classification in ("invalidated", "retouch"):
                # PR-38: assessment remains outside the parent lock. Its
                # baseline must still be this notice's current ceremony.
                try:
                    locked = lock_notice_parent(cur, tenant_id=tenant_id,
                                                notice_id=notice_id)
                except LookupError as exc:
                    raise ValueError(str(exc)) from exc
                if (locked.card_id != str(card_id) or locked.harm_correction
                        or locked.audience_idx != bound[2]
                        or locked.state != "approved"
                        or str(locked.approval_id) != str(baseline_approval)):
                    raise ValueError(f"notice {notice_id!r} changed under this reassessment")
                # THE CAS — the approval is re-seen, never silently kept.
                # the CAS pins the APPROVAL, not just the state (door
                # P3, live since F3 opened re-approval): a classification
                # diffed against approval A must not move a notice that
                # has since been re-approved as B — refuse and let the
                # caller re-diff against the approval that now stands.
                cur.execute(
                    "UPDATE spine.notices SET state = 'pending_approval', "
                    "approval_id = NULL WHERE tenant_id = %s AND "
                    "notice_id = %s AND state = 'approved' "
                    "AND approval_id = %s",
                    (tenant_id, notice_id, baseline_approval))
                if cur.rowcount != 1:
                    raise ValueError(
                        f"notice {notice_id!r} moved out of 'approved' "
                        "under this reassessment — refusing to write over "
                        "whatever moved it")
                # AND THE LAW (U11g, door 4463 A6): the notice just left
                # flight, and every act that ends a flight evaluates the
                # protect track (`_end_notice`'s law) — if it was the last
                # in flight over ended obligations, the track completes.
                # Historical order was notice then card; PR-38 holds the
                # parent before the CAS and through this nested evaluation.
                complete_protect(cur, tenant_id=tenant_id, card_id=card_id)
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
