"""§5.6 composition — the canonical rendering artifact, and lock 2.

§5.6 makes the approval carry *"the hash of the evidence view as
approved — which is a **canonical rendering artifact**: the exact
summary document the console displayed (content, audience count and
sample, criteria trace), stored with the approval; the console renders
byte-derivably from it and an oracle test asserts that derivation
(cures S3-10 — a rendering bug can no longer seal a lie with extra
ceremony)."*

**AND IT IS SHRED-COMPATIBLE (B-11), which is what shapes this module:**
*"it stores the audience as a count + criteria trace + a k-thresholded
sample by person-reference (refs into the shreddable content store, per
D-022's envelope law), **never inline names in one hash-bound blob**;
the hash binds the refs and structure, so shredding a person nulls
their referenced content while the commitment still verifies the
artifact's shape and the approval's integrity."*

**WHAT IS NOT HERE, and neither is it hidden:** the console does not
exist, so S3-10's byte-derivability oracle has nothing to assert
against; and SEC-14's `access.audience_viewed{by, card,
approval_context}` seal fires at FULL-LIST RENDER, which is a surface
this repo does not yet have. Both are named in the ledger as owed.
"""
from __future__ import annotations

import hashlib
import json

from packages.spine.notify.token import commit_fields, snapshot_commitment
from packages.spine.tenancy import assert_session_tenant

#: **RATIFIED, NOT INVENTED.** GROUNDWORK §7d row 21 — *"k-threshold
#: (audience samples / trace survival) | **k = 5** | §5.6/B-11"* — one
#: of the Registry seeds the founder ratified wholesale in D-048. The
#: last three review rounds were bought partly by inventing numbers that
#: were already law, so this one was looked up before it was used.
K_THRESHOLD = 5


def rendering_artifact(conn, *, tenant_id: str, snapshot_id: str) -> dict:
    """The restrained view §5.6 lets exist outside a live approval.

    §5.6's audience-view restraint: *"aggregate counts + k-thresholded
    samples outside an active approval context; full recipient lists
    render only inside a live approval and are never exportable."* This
    builds the restrained form, because it is the form that gets STORED
    and HASHED — a stored full list would be an export by another name.

    **THE SAMPLE IS DETERMINISTIC** (sorted, first k). `rendering_hash`
    binds it, so a random sample would make the artifact unreproducible
    — the same property §5.6 demands of the snapshot digest, and the
    reason `0065` exists at all.

    **AND IT IS SUPPRESSED ENTIRELY BELOW k — AN INTERPRETIVE CHOICE,
    SAID OUT LOUD.** §5.6 says *"a k-thresholded sample"* without saying
    whether k is the sample's SIZE or a floor beneath which it is
    withheld. This implements both, because a sample of 3 drawn from an
    audience of 3 **is** the audience, and the restraint would be
    ceremony. If the founder reads k as size-only, this is the line to
    change — it is not a law I am claiming, it is a reading I am
    declaring.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT recipient_count, inclusion_traces, criteria_version "
            "FROM spine.impact_snapshots WHERE tenant_id = %s AND "
            "snapshot_id = %s", (tenant_id, snapshot_id))
        row = cur.fetchone()
    if row is None:
        raise ValueError(f"no impact snapshot {snapshot_id!r} in this tenant")
    count, traces, criteria_version = row

    # **THE TRACE IS SHAPES, NOT PEOPLE AND NOT PLACES.** §5.5's sealed
    # traces already carry references rather than the person↔place pair
    # (a door rebuilt the forbidden map from an earlier version), and
    # this artifact must not undo that by re-inlining what the snapshot
    # was careful to leave out.
    trace = sorted({
        (t.get("declared", False), t.get("high_need", False),
         t.get("under_doubt", False), t.get("stale", False),
         tuple(t.get("edge_types") or ()))
        for t in traces})
    criteria_trace = [
        {"declared": d, "high_need": h, "under_doubt": u, "stale": s,
         "edge_types": list(e),
         "people": sum(1 for t in traces
                       if (t.get("declared", False), t.get("high_need", False),
                           t.get("under_doubt", False), t.get("stale", False),
                           tuple(t.get("edge_types") or ())) == (d, h, u, s, e))}
        for d, h, u, s, e in trace]

    refs = sorted(t["member_ref"] for t in traces if t.get("member_ref"))
    if len(refs) < K_THRESHOLD:
        sample, suppressed = [], "below_k"
    else:
        sample, suppressed = refs[:K_THRESHOLD], None

    return {
        "recipient_count": count,
        "criteria_version": criteria_version,
        "criteria_trace": criteria_trace,
        "sample": sample,
        "sample_suppressed": suppressed,
        "k_threshold": K_THRESHOLD,
    }


def artifact_hash(artifact: dict) -> bytes:
    """`rendering_hash` — the hash of the evidence view AS APPROVED.

    Binds *"the refs and structure"* (B-11) so that shredding a person
    nulls their referenced content while the commitment still verifies
    the artifact's shape. Built on `commit_fields` so the field-boundary
    property is the one already witnessed by a golden vector rather than
    a second encoding nobody pinned.
    """
    return commit_fields((
        str(artifact["recipient_count"]).encode(),
        artifact["criteria_version"].encode(),
        json.dumps(artifact["criteria_trace"], sort_keys=True,
                   separators=(",", ":")).encode(),
        json.dumps(artifact["sample"], separators=(",", ":")).encode(),
        str(artifact["sample_suppressed"]).encode(),
        str(artifact["k_threshold"]).encode(),
    ))


def compose_notice(conn, *, tenant_id: str, card_id: str, audience_idx: int,
                   owner_ref: str, snapshot_id: str) -> str:
    """Draft a notice against a §5.5 audience. **DRAFT, and no further.**

    `0004`'s `approval_before_flight` CHECK is lock 2 and it is already
    in the schema: `state NOT IN ('approved','dispatching',
    'notice_active') OR approval_id IS NOT NULL`. This writes a `draft`
    with a NULL approval, which is the only state a machine may put a
    notice in by itself.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        # The snapshot must exist and belong to this card: a notice
        # composed against another card's audience would seal an
        # approval over people this card never assessed.
        cur.execute("SELECT card_id FROM spine.impact_snapshots WHERE "
                    "tenant_id = %s AND snapshot_id = %s",
                    (tenant_id, snapshot_id))
        row = cur.fetchone()
        if row is None or str(row[0]) != card_id:
            raise ValueError(
                f"snapshot {snapshot_id!r} does not belong to card "
                f"{card_id!r}: composing across cards would seal an "
                f"approval over an audience this card never assessed")
        cur.execute(
            "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, "
            "state, owner_ref) VALUES (%s,%s,%s,'draft',%s) "
            "RETURNING notice_id",
            (tenant_id, card_id, audience_idx, owner_ref))
        return str(cur.fetchone()[0])


def record_approval(conn, *, tenant_id: str, notice_id: str,
                    approver_ref: str, reason: str, snapshot_id: str) -> str:
    """A named human's approval, and the notice's only lawful way to fly.

    §5.6's schema lock: the approval row carries *"the approver's
    identity ref (a named human in the tenant registry), the recorded
    reason, the timestamp, and the hash of the evidence view as
    approved"* — and `notices.approval_id` plus `0004`'s CHECK is what
    makes a notice unable to reach `approved` without one.

    **`snapshot_digest` IS BOUND HERE, AND THAT IS THIS PIECE'S POINT.**
    `snapshot_commitment` computed the four-column composite and had NO
    CALLER; `approvals.snapshot_digest` was written by NOTHING. A door
    called that out, the claim "the debt is paid" was struck, and this
    is where it is actually discharged.
    """
    if not reason or not reason.strip():
        raise ValueError(
            "§5.6 has the approval carry a RECORDED REASON; an approval "
            "with no reason is a signature with nothing above it")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT card_id, audience_idx, state FROM spine.notices "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (tenant_id, notice_id))
        row = cur.fetchone()
        if row is None:
            raise ValueError(f"no notice {notice_id!r} in this tenant")
        card_id, _idx, state = str(row[0]), row[1], row[2]
        if state != "draft":
            raise ValueError(
                f"notice {notice_id!r} is {state!r}, not a draft: an "
                f"approval is the act that MOVES a draft, and re-signing "
                f"something already in flight would record a ceremony "
                f"that did not happen")
    artifact = rendering_artifact(conn, tenant_id=tenant_id,
                                  snapshot_id=snapshot_id)
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
            "reason, rendering_hash, artifact, snapshot_digest) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING approval_id",
            (tenant_id, card_id, approver_ref, reason,
             artifact_hash(artifact), json.dumps(artifact),
             snapshot_commitment(conn, tenant_id=tenant_id,
                                 snapshot_id=snapshot_id)))
        approval_id = str(cur.fetchone()[0])
        cur.execute(
            "UPDATE spine.notices SET state = 'approved', approval_id = %s "
            "WHERE tenant_id = %s AND notice_id = %s AND state = 'draft'",
            (approval_id, tenant_id, notice_id))
        if cur.rowcount != 1:
            # **THE CAS IS DEFENSIVE AND ITS SABOTAGE SURVIVES —
            # measured, and said rather than left to read as a live
            # guard.** The `state != "draft"` check above already
            # refuses a notice in flight, so dropping `AND state =
            # 'draft'` here changes nothing a single-threaded test can
            # observe. It earns its place only against the interleaving
            # the check cannot see: another writer moving the notice
            # between the read and this UPDATE. **Witnessing that needs
            # a concurrency harness this piece does not have, and the
            # gap is docketed rather than implied away** — G-17 paid for
            # a FALSE PROOF about exactly this kind of race, recorded as
            # "proved EQUIVALENT" about something never run.
            raise ValueError(
                f"notice {notice_id!r} moved out of draft while this "
                f"approval was being recorded")
    return approval_id
