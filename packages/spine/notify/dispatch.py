"""§5.7's AUTHORIZATION EPOCH — lock 3's one buildable leg.

§5.7, and it states its own reason: *"cures FX-4 — the founder lane's
TOCTOU: a worker paused after its final preflight check, its approval
revoked or the freeze engaged, resumes and still calls the provider —
**checks without a fence are a race, not a lock**"*. So: *"every outbox
claim pins the authorization epoch at claim time — approval row +
version, kill-switch/send-freeze state version, policy-cap version,
graph release — and the provider call is lawful only while that epoch
is CURRENT … a stale-epoch claimant **fails closed back to
re-validation before the wire** (compare-and-proceed inside the claim,
not check-then-hope before it)."*

**⚠ LOCK 3 IS NOT COMPLETE, AND THIS MODULE IS NOT IT.** §5.6.3 names
FOUR re-verifications — **approval, POLICY FLOORS, blast-radius caps,
the kill switch** — and *then*, as a separate clause, the SEC-17
render-hash recheck. **An earlier version of this list substituted
SEC-17 for POLICY FLOORS and so dropped policy floors entirely** — a
door counted it. Of the five obligations:

  * **SEC-17 — BLOCKED ONLY IN ITS CONTENT TERM; the earlier
    concession was TOO WIDE.** The column is absent and a notice has no
    CONTENT, so the check as WORDED is unbuildable. **But the artifact
    §5.6 defines and this repo already seals carries no content term at
    all** — count, criteria version, criteria trace, sample,
    suppression, k — and every one recomputes today over storage
    `record_approval` populates. **Declaring the whole recheck blocked
    is what left the audience-swap hole open.** The recomputable part is
    enforced at the fence now; only the content term remains blocked.
  * **POLICY FLOORS — NEITHER BUILT NOR PREVIOUSLY DECLARED.** The
    word appears nowhere in this module or its tests. **A list of what
    is missing that is itself missing an item is the same defect one
    layer out**, so it is named here now.
  * **the kill switch** (tenant + global send-freeze) — no storage.
  * **blast-radius caps** — no storage, and E9.2's cap has **no ratified
    value**; §7d row 6 is §5.5's magnitude guard and row 7 is B-5's
    envelope, and neither is this. Filed as **Q-22**, because that
    number says how many people one named human's signature may reach
    before a second is required. Inventing it would be fabricating a
    floor.

**AND TWO MORE OF §5.7's OWN PARAGRAPH ARE UNBUILT, NEITHER PREVIOUSLY
DECLARED — a door found them in the sentence this module quotes.** It
says *"an expired claim returns to the queue, a repeatedly-failing item
dead-letters VISIBLY on the §8.1 page list, never silently."*

  * **NO REAPER.** `claim_for_send` only accepts a `pending` row, so a
    claim whose lease expired sits in `claimed` forever — no code in
    this repo returns it to the queue. The fence now REFUSES an expired
    claim (§5.7's "with expiry" was decorative before), which turns a
    wrong send into a stuck one; **a stuck notification is still a
    notification that silently never goes out**, and §5.6a is explicit
    that *"an indefinite visible hold is a drop with a dashboard entry,
    and this machine does not take that trade for anyone."*
  * **NO DEAD-LETTER.** `attempt_count` increments and nothing ever
    writes `dead_letter` or `dead_lettered_at`. A door drove six
    fail-closed cycles and watched the counter climb with no ceiling
    and no page.

Both are mechanism, not ratified values, so they are mine to build —
they are named here rather than built because they belong with the
§8.1 page surface, which does not exist either.

What IS buildable now is the epoch, because `0002` already carries its
state. **Nothing here sends: there is no provider, and `proceed_to_wire`
authorizes a call it does not make.**
"""
from __future__ import annotations

import json

from packages.spine.tenancy import assert_session_tenant

#: §5.7's OWN list, quoted rather than summarised: *"approval row +
#: version, kill-switch/send-freeze state version, policy-cap version,
#: graph release"*. A literal list is lawful here because it is a
#: quotation of the law — the same ground `SEC_5_6_THRESHOLDS` stands on.
EPOCH_COMPONENTS = ("approval", "freeze_state", "policy_cap",
                    "graph_release")


def _assert_connection_contract(conn) -> None:
    """**A FENCE HAS A CONNECTION CONTRACT, AND THIS ONE WENT UNSTATED.**
    A door measured two ways the promise below fails on connections
    PostgreSQL and psycopg both support:

    * **At REPEATABLE READ** the fence's re-derivation reads the
      transaction's snapshot, so a revocation that COMMITTED elsewhere
      is invisible and the send executes. No serialization failure is
      raised, because the revocation touches `approval_tokens` — which
      the UPDATE only READS in a subquery — so there is no write
      conflict. **The re-derivation faithfully re-derives stale rows:
      check-then-hope again, one layer down.**
    * **Without autocommit**, the fail-closed `_release` write is inside
      the caller's transaction, so an ordinary `except → rollback()`
      erases it and the item stays claimed forever.

    Every test used autocommit at READ COMMITTED, so the suite
    structurally could not see either. The contract is now refused
    rather than assumed."""
    if not conn.autocommit:
        raise EpochStale(
            "this fence requires an autocommit connection: its "
            "fail-closed release must survive the caller's rollback, "
            "and inside a caller transaction it would not")
    with conn.cursor() as cur:
        cur.execute("SHOW transaction_isolation")
        level = cur.fetchone()[0]
    if level != "read committed":
        raise EpochStale(
            f"this fence requires READ COMMITTED and this connection is "
            f"{level!r}: at a snapshot isolation the re-derivation would "
            f"faithfully re-derive STALE rows, which is the race §5.7 "
            f"calls 'not a lock'")


class EpochStale(Exception):
    """The authorization moved between the claim and the wire.

    Its own type because the caller must fail CLOSED on it — §5.7 says
    a stale claimant *"fails closed back to re-validation before the
    wire"*, which is a different act from a transport error or a
    provider refusal, and a bare `ValueError` would invite one `except`
    to swallow all three.
    """


def _not_stored(what: str, why: str) -> dict:
    """A component §5.7 names that this repo cannot observe.

    **AN EPOCH THAT SILENTLY OMITTED A COMPONENT WOULD BE WORSE THAN ONE
    THAT REFUSED.** The comparison would run, find no difference on an
    axis it never looked at, and proceed — while this module's own
    docstring quotes a law promising a freeze would stop it. That is
    presumed-versus-confirmed wearing a fence's clothes, and the
    criteria engine already paid for the same shape.
    """
    return {"stored": False, "what": what, "why": why}


#: The only trace of a send-freeze anywhere in `0001`–`0065` is `0002`'s
#: own comment on what the epoch pins — so the epoch expects a version
#: the repo does not store.
FREEZE_NOT_STORED = _not_stored(
    "tenant + global send-freeze flags (§5.6.3's kill switch)",
    "no freeze storage exists in 0001-0065; the only mention is 0002's "
    "comment naming 'freeze-state version' among what this epoch pins")

POLICY_CAP_NOT_STORED = _not_stored(
    "the policy-cap version behind E9.2's blast-radius cap",
    "no cap storage exists, and E9.2's cap has no ratified value — "
    "GROUNDWORK §7d row 6 is §5.5's magnitude guard and row 7 is B-5's "
    "envelope, neither of which is this. Filed as Q-22 for the founder; "
    "inventing the number would be fabricating a floor")


def current_epoch(conn, *, tenant_id: str, notice_id: str) -> dict:
    """What can be observed of §5.7's epoch, right now.

    **THE APPROVAL LEG IS THE ROW *AND* ITS LIVE TOKENS**, because
    §5.7 says *"any revocation … bumps the epoch"* and revocation in
    this repo is `approval_tokens.revoked_at` — the approval row itself
    is INSERT-only, so the row alone could never move.
    """
    _assert_connection_contract(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT n.state, n.approval_id, s.graph_release_ref "
            "FROM spine.notices n "
            "LEFT JOIN spine.impact_snapshots s "
            "  ON s.tenant_id = n.tenant_id AND s.card_id = n.card_id "
            "WHERE n.tenant_id = %s AND n.notice_id = %s "
            "ORDER BY s.created_at DESC, s.snapshot_id DESC LIMIT 1",
            (tenant_id, notice_id))
        row = cur.fetchone()
        if row is None:
            raise EpochStale(f"no notice {notice_id!r} in this tenant")
        state, approval_id, graph_release = row
        if state != "approved" or approval_id is None:
            # The worker RE-READS rather than trusting the claim: lock 3
            # is an INDEPENDENT re-verification, and a notice withdrawn
            # after the claim must not reach the wire because the claim
            # once said it was fine.
            raise EpochStale(
                f"notice {notice_id!r} is {state!r} with approval "
                f"{approval_id!r}: the approval that authorized this "
                f"send is no longer the notice's state")
        cur.execute(
            "SELECT token_id FROM spine.approval_tokens WHERE "
            "tenant_id = %s AND approval_id = %s AND revoked_at IS NULL "
            "ORDER BY token_id", (tenant_id, approval_id))
        live = [str(t[0]) for t in cur.fetchall()]
    with conn.cursor() as cur:
        # **THE APPROVAL'S OWN SNAPSHOT — what the human actually
        # signed.** Without it the epoch was SELF-REFERENTIAL: it pinned
        # the card's newest snapshot at CLAIM time and compared claim to
        # wire, never comparing either to the APPROVAL. A door landed a
        # new assessment under the SAME release — 8 people becoming
        # 4000 — and the send executed while the sealed and live digests
        # disagreed. That is §5.6's crown-jewel negative AC defeated,
        # and it is §5.6.3's FIRST check, the one this module claims to
        # have built. **My release witness used a DIFFERENT release, so
        # it stopped at exactly the boundary of its own demonstration.**
        cur.execute("SELECT artifact->>'snapshot_id' FROM spine.approvals "
                    "WHERE tenant_id = %s AND approval_id = %s",
                    (tenant_id, approval_id))
        signed = cur.fetchone()
    return {
        "approval": {"approval_id": str(approval_id), "live_tokens": live,
                     "signed_snapshot_id": signed[0] if signed else None},
        "freeze_state": FREEZE_NOT_STORED,
        "policy_cap": POLICY_CAP_NOT_STORED,
        "graph_release": graph_release,
    }


def _canonical(epoch: dict) -> str:
    """The comparison form. Sorted so two equal epochs compare equal
    whatever order they were built in — the same property the snapshot
    commitment needed, for the same reason."""
    missing = [c for c in EPOCH_COMPONENTS if c not in epoch]
    if missing:
        raise EpochStale(
            f"this epoch omits {missing}, which §5.7 names: a claimant "
            f"comparing it would find no difference on an axis it never "
            f"looked at, and proceed")
    return json.dumps(epoch, sort_keys=True, separators=(",", ":"))


def claim_for_send(conn, *, tenant_id: str, outbox_id: str, claimant: str,
                   lease_seconds: int) -> dict:
    """Take a single-claimant lease and PIN the epoch inside the claim.

    `0002`'s `lease_shape` CHECK already requires a claimed row to carry
    claimant + expiry + epoch together, so the pin is not optional here
    — the database refuses a claim without one.
    """
    _assert_connection_contract(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT payload_ref FROM spine.outbox WHERE "
                    "tenant_id = %s AND outbox_id = %s",
                    (tenant_id, outbox_id))
        row = cur.fetchone()
    if row is None:
        raise EpochStale(f"no outbox item {outbox_id!r} in this tenant")
    notice_id = row[0]["notice_id"]
    epoch = current_epoch(conn, tenant_id=tenant_id, notice_id=notice_id)
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE spine.outbox SET state = 'claimed', claimant = %s, "
            "claimed_at = now(), lease_expires_at = now() + "
            "make_interval(secs => %s), claimed_epoch = %s "
            "WHERE tenant_id = %s AND outbox_id = %s AND state = 'pending'",
            (claimant, lease_seconds, json.dumps(epoch), tenant_id,
             outbox_id))
        if cur.rowcount != 1:
            raise EpochStale(
                f"outbox item {outbox_id!r} was not pending: a claim is a "
                f"single-claimant lease and someone else holds it")
    return epoch


def proceed_to_wire(conn, *, tenant_id: str, outbox_id: str,
                    claimant: str) -> dict:
    """Authorize the provider call — **compare-and-proceed INSIDE the
    claim**, which is the whole of FX-4's cure.

    §5.7's words are *"not check-then-hope before it"*, so the epoch
    comparison rides in the UPDATE's own WHERE clause: a revocation
    landing between the recomputation and the write makes the statement
    match nothing, and the claimant fails closed rather than reaching
    the wire on a comparison that was true a moment ago.

    **This authorizes a call it does not make.** There is no provider in
    this repo, which is exactly why "zero provider calls" is trivially
    true here and must NOT be reported as AC-2's worker-race leg met.
    """
    _assert_connection_contract(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT payload_ref, claimed_epoch, state, claimant "
                    "FROM spine.outbox WHERE tenant_id = %s AND "
                    "outbox_id = %s", (tenant_id, outbox_id))
        row = cur.fetchone()
    if row is None:
        raise EpochStale(f"no outbox item {outbox_id!r} in this tenant")
    payload, pinned, state, holder = row
    # **THIS CHECK AND THE NOTICE RE-READ ABOVE ARE COURTESY, NOT THE
    # LOCK — measured, and said rather than left to read as guards.**
    # Sabotaging either one leaves the suite green, because the FENCE
    # below catches the same cases: its WHERE clause carries
    # `o.claimant = %(c)s` and re-derives the notice's approval state.
    # They earn their place by giving a caller a sentence instead of a
    # bare "rowcount 0", and by failing before any work is done. **The
    # fence is what makes them unnecessary, which is the right order for
    # a lock and its courtesies.**
    if state != "claimed" or holder != claimant:
        raise EpochStale(
            f"outbox item {outbox_id!r} is {state!r} held by {holder!r}, "
            f"not a live claim of {claimant!r}")

    # Recompute. `current_epoch` itself refuses a notice that is no
    # longer approved, which is the independent re-read.
    try:
        now_epoch = current_epoch(conn, tenant_id=tenant_id,
                                  notice_id=payload["notice_id"])
    except EpochStale:
        _release(conn, tenant_id, outbox_id, claimant)
        raise
    if _canonical(now_epoch) != _canonical(pinned):
        _release(conn, tenant_id, outbox_id, claimant)
        raise EpochStale(
            f"the authorization epoch moved between claim and wire "
            f"(approval, freeze, cap or release): outbox {outbox_id!r} "
            f"fails closed back to re-validation before the wire")

    with conn.cursor() as cur:
        # **THE FIRST VERSION OF THIS "FENCE" DID NOT FENCE, AND ITS OWN
        # WITNESS CAUGHT IT.** It put the RECOMPUTED epoch in the WHERE
        # clause and compared it to the stored one — but if the
        # recomputation happened before the revocation landed, the two
        # matched and the update proceeded. Comparing two values read at
        # the same stale moment detects nothing; `claimed_epoch` never
        # moves when a token is revoked, so it can never disagree with a
        # value derived from the same read. **That is check-then-hope
        # wearing a WHERE clause**, which is the precise thing §5.7 says
        # is "a race, not a lock".
        #
        # The fence is that the statement RE-DERIVES the authorization
        # from its source tables, so a revocation landing at any point
        # before this UPDATE executes makes it match nothing:
        #   · the notice must still be `approved` with this approval,
        #   · the LIVE token set must still equal the pinned one,
        #   · the graph release must still equal the pinned one.
        cur.execute(
            "UPDATE spine.outbox o SET state = 'executed' "
            "WHERE o.tenant_id = %(t)s AND o.outbox_id = %(o)s "
            "  AND o.state = 'claimed' AND o.claimant = %(c)s "
            "  AND EXISTS (SELECT 1 FROM spine.notices n "
            "              WHERE n.tenant_id = o.tenant_id "
            "                AND n.notice_id = %(n)s "
            "                AND n.state = 'approved' "
            "                AND n.approval_id::text = "
            "                    o.claimed_epoch->'approval'->>'approval_id') "
            "  AND COALESCE((SELECT jsonb_agg(t.token_id::text "
            "                                 ORDER BY t.token_id) "
            "                FROM spine.approval_tokens t "
            "                WHERE t.tenant_id = o.tenant_id "
            "                  AND t.approval_id::text = "
            "                      o.claimed_epoch->'approval'->>'approval_id' "
            "                  AND t.revoked_at IS NULL), '[]'::jsonb) "
            "      = o.claimed_epoch->'approval'->'live_tokens' "
            # **THIS LEG IS NOW SUBSUMED BY THE ONE BELOW, and a
            # sabotage of it survives — measured, and said rather than
            # left to read as load-bearing.** `graph_release_ref` is a
            # COLUMN ON THE SNAPSHOT, so a release cannot change
            # without a new snapshot, and the signed-snapshot leg
            # catches every such case first. It is kept because §5.7's
            # own list names "graph release" as a component of the
            # epoch, and the fence reads better as that list than as
            # the minimal set implying it.
            "  AND (SELECT s.graph_release_ref FROM spine.impact_snapshots s "
            "       JOIN spine.notices n2 ON n2.tenant_id = s.tenant_id "
            "                            AND n2.card_id = s.card_id "
            "       WHERE n2.notice_id = %(n)s AND n2.tenant_id = o.tenant_id "
            "       ORDER BY s.created_at DESC, s.snapshot_id DESC LIMIT 1) "
            "      = o.claimed_epoch->>'graph_release' "
            # **THE APPROVAL LEG — the one the epoch could not see.**
            # The card's newest assessment must still be the one the
            # approver SIGNED. Without this, a fresh snapshot under the
            # same release replaced the audience and the send proceeded.
            "  AND (SELECT s2.snapshot_id::text "
            "       FROM spine.impact_snapshots s2 "
            "       JOIN spine.notices n3 ON n3.tenant_id = s2.tenant_id "
            "                            AND n3.card_id = s2.card_id "
            "       WHERE n3.notice_id = %(n)s AND n3.tenant_id = o.tenant_id "
            "       ORDER BY s2.created_at DESC, s2.snapshot_id DESC LIMIT 1) "
            "      = o.claimed_epoch->'approval'->>'signed_snapshot_id' "
            # **F1: THE LEASE WAS DECORATIVE.** §5.7 says claims are
            # "single-claimant leases WITH EXPIRY", and nothing read
            # `lease_expires_at` — a door claimed with a negative lease,
            # confirmed it had expired, and reached the wire.
            "  AND o.lease_expires_at > now()",
            {"t": tenant_id, "o": outbox_id, "c": claimant,
             "n": payload["notice_id"]})
        if cur.rowcount != 1:
            _release(conn, tenant_id, outbox_id, claimant)
            raise EpochStale(
                f"outbox {outbox_id!r} failed the compare-and-proceed "
                f"INSIDE the claim: the authorization moved at some "
                f"point before the wire, and this fails closed back to "
                f"re-validation rather than calling a provider on a "
                f"comparison that was true a moment ago")
    return now_epoch


def _release(conn, tenant_id: str, outbox_id: str, claimant: str) -> None:
    """Fail CLOSED — §5.7's *"back to re-validation before the wire"*.

    The item returns to `pending` so it is re-claimed and re-validated,
    rather than being dropped (which would lose a send) or left claimed
    (which would wait out a lease for nothing).
    """
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE spine.outbox SET state = 'pending', claimant = NULL, "
            "claimed_at = NULL, lease_expires_at = NULL, "
            "claimed_epoch = NULL, attempt_count = attempt_count + 1 "
            # **`AND state = 'claimed'` — a door un-executed a
            # COMMITTED send without it.** Two `proceed_to_wire` calls
            # under one claimant: the winner committed `executed`, the
            # loser's fence matched nothing, fell here, and rewrote the
            # committed row to `pending` — destroying the record that
            # the side effect happened AND queueing it to send again.
            # §5.7's recovery is `claimed → executed → acknowledged`;
            # `executed → pending` is not in it.
            "WHERE tenant_id = %s AND outbox_id = %s AND claimant = %s "
            "AND state = 'claimed'",
            (tenant_id, outbox_id, claimant))
