"""G-23 slice D1 — THE SEND WORKER: authorized wire → honest per-person record.

`run_send` is the first machinery that would actually reach people, and its
whole design is that every step is either REFUSED by an existing law or
RECORDED per person:

  1. THE FENCE, UNTOUCHED: `claim_for_send` → `proceed_to_wire` (§5.7's
     epoch fence — approval, signed snapshot, freeze, cap, release; a
     refusal releases the claim and nothing below runs).
  2. THE NOTICE MOVES LAWFULLY: `approved → dispatching` is the statespec's
     own `notice_dispatch` transition, performed under CAS, sealed with the
     ratified `notice.dispatched` IN THE SAME TRANSACTION (§5.7 atomicity).
  3. THE SIGNED AUDIENCE, NEVER THE NEWEST: recipients come from the
     approval's own sealed snapshot (`inclusion_traces`) — the exact people
     the named human signed for.
  4. PER-PERSON HONEST STATES: one `spine.deliveries` row per person per
     channel — `queued → sending → provider_accepted` (or `failed` on a
     clean refusal, `outcome_ambiguous` on a transport death — the §5.7
     provider boundary: bytes-left-then-death cannot be distinguished from
     never-arrived, so the row says UNKNOWN, never a guess), every move
     sealed as `delivery.state_changed`. A person with no consented
     endpoint is `suppressed` + sealed `delivery.endpoint_suppressed` — a
     recorded fact, never a silent skip.
  5. `dispatching → notice_active` when the dispatch act completes (every
     row terminal-or-accepted). **INTERPRETIVE CHOICE, STATED:** this CAS
     stages no event of its own — `notice.dispatched` + the per-row
     `delivery.state_changed` seals ARE the act's record, and activation is
     their computed consequence; §5.7's atomicity law forbids splitting a
     mutation from its event, not minting redundant ones. A door may refuse
     this reading.

The ADAPTER IS A SEAM (`sms.py`): no provider, credential, or network
exists behind it in this repo — the real Twilio adapter lands at the wire
gate. `record_dlr` is the carrier's half (webhook-shaped); `mark_ambiguous`
sweeps rows stuck in `sending` (the true crash schedule) to the honest
state. NOT DONE (named): the landing-page URL in the body (D2); the email
fallback cascade (D3); consent webhooks (D4); resend-on-ambiguity
(`delivery.resent_on_ambiguity` awaits the reconcile worker).
"""
from __future__ import annotations

import json

from packages.spine.notify.dispatch import claim_for_send, proceed_to_wire
from packages.spine.notify.sms import SendAmbiguous, SendRefused
from packages.spine.tenancy import assert_session_tenant

_ACTOR = {"type": "system_job", "ref": "notify.send"}


def _seal(cur, tenant_id, card_id, literal, payload):
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload) VALUES (%s,%s,%s,%s)",
        (tenant_id, card_id, literal,
         json.dumps({**payload, "_actor": _ACTOR})))


def _move(conn, *, tenant_id, card_id, delivery_id, expect, to,
          detail=None, provider_ref=None):
    """One honest state move + its seal, in ONE transaction; refuses when
    the row is not where the caller believed (the CAS discipline)."""
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.deliveries SET state = %s, "
                "detail = COALESCE(%s, detail), "
                "provider_ref = COALESCE(%s, provider_ref), "
                "attempt_count = attempt_count + CASE WHEN %s = 'sending' "
                "THEN 1 ELSE 0 END, updated_at = now() "
                "WHERE tenant_id = %s AND delivery_id = %s AND state = %s",
                (to, detail, provider_ref, to, tenant_id, delivery_id,
                 expect))
            if cur.rowcount != 1:
                raise ValueError(
                    f"delivery {delivery_id!r} was not in {expect!r} — "
                    "something else moved it, and this worker must not "
                    "write over whatever that was")
            _seal(cur, tenant_id, card_id, "delivery.state_changed",
                  {"delivery_id": str(delivery_id), "from": expect,
                   "to": to, "detail": detail})


def run_send(conn, *, tenant_id: str, outbox_id: str, claimant: str,
             adapter, channel: str = "sms") -> dict:
    """Drive one authorized outbox item to per-person outcomes. Returns
    `{notice_id, accepted, failed, suppressed, ambiguous}`."""
    claim_for_send(conn, tenant_id=tenant_id, outbox_id=outbox_id,
                   claimant=claimant, lease_seconds=60)
    proceed_to_wire(conn, tenant_id=tenant_id, outbox_id=outbox_id,
                    claimant=claimant)

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT payload_ref FROM spine.outbox WHERE "
                    "tenant_id = %s AND outbox_id = %s",
                    (tenant_id, outbox_id))
        notice_id = cur.fetchone()[0]["notice_id"]
        cur.execute(
            "SELECT n.card_id, s.inclusion_traces "
            "FROM spine.notices n "
            "JOIN spine.approvals a ON a.approval_id = n.approval_id "
            "JOIN spine.impact_snapshots s "
            "  ON s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
            "WHERE n.tenant_id = %s AND n.notice_id = %s",
            (tenant_id, notice_id))
        row = cur.fetchone()
        if row is None:
            raise ValueError(
                f"notice {notice_id!r} has no approved signed snapshot — "
                "the fence should have refused this; refusing to send to "
                "an audience nobody signed")
        card_id, traces = row
        card_id = str(card_id)
        # THE SEALED TRACES CARRY NO PERSON — BY DESIGN (the minimization
        # shield: "row references and the shape of the reasoning, and no
        # person and no place"). Who the human signed for is resolved by
        # JOINING THROUGH THE GUARDED MIRROR: reason_refs → memberships →
        # member_ref. The reference survives, the person-content shreds,
        # and this worker walks the join the shield intends.
        reason_refs = sorted({ref for t in traces
                              for ref in t.get("reason_refs", ())})
        if not reason_refs and traces:
            raise ValueError("sealed traces carry no reason_refs — "
                             "refusing to guess who the approver signed for")
        cur.execute(
            "SELECT DISTINCT member_ref FROM spine.memberships "
            "WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
            "ORDER BY member_ref",
            (tenant_id, reason_refs))
        members = [m for (m,) in cur.fetchall()]
        if len(members) == 0 and traces:
            raise ValueError(
                "the signed snapshot's reason_refs resolve to no members "
                "through the mirror — refusing a send to nobody the "
                "record can name")
        cur.execute(
            "SELECT member_ref, endpoint, opted_out FROM "
            "spine.member_contacts WHERE tenant_id = %s AND channel = %s "
            "AND superseded_at IS NULL AND member_ref = ANY(%s)",
            (tenant_id, channel, members))
        contacts = {m: (e, o) for m, e, o in cur.fetchall()}

    # ② the lawful notice move + its seal, one transaction.
    with conn.transaction():
        with conn.cursor() as cur:
            # §5.6's triad: an in-flight notice CARRIES its expiry
            # (the schema's expiry_in_flight CHECK). Nothing upstream
            # sets one yet, so the dispatch move SUPPLIES IT VISIBLY —
            # 7 days, a seed awaiting ratification (the value slate's
            # pattern) — while COALESCE respects any policy-set expiry
            # composition later provides.
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE tenant_id = %s AND notice_id = %s "
                "AND state = 'approved'",
                (tenant_id, notice_id))
            if cur.rowcount != 1:
                raise ValueError(
                    f"notice {notice_id!r} was not 'approved' at dispatch "
                    "— the fence authorized a state that then moved")
            _seal(cur, tenant_id, card_id, "notice.dispatched",
                  {"notice_id": str(notice_id), "channel": channel,
                   "recipient_count": len(members)})
            # ④a queued/suppressed rows, in the same transaction as the
            # act they belong to.
            for m in members:
                endpoint, opted_out = contacts.get(m, (None, None))
                if endpoint is None or opted_out:
                    why = "opted_out" if opted_out else "no_endpoint"
                    cur.execute(
                        "INSERT INTO spine.deliveries (tenant_id, "
                        "notice_id, member_ref, channel, endpoint, state, "
                        "detail) VALUES (%s,%s,%s,%s,%s,'suppressed',%s)",
                        (tenant_id, notice_id, m, channel, endpoint, why))
                    _seal(cur, tenant_id, card_id,
                          "delivery.endpoint_suppressed",
                          {"notice_id": str(notice_id), "member_ref": m,
                           "channel": channel, "why": why})
                else:
                    cur.execute(
                        "INSERT INTO spine.deliveries (tenant_id, "
                        "notice_id, member_ref, channel, endpoint) VALUES "
                        "(%s,%s,%s,%s,%s)",
                        (tenant_id, notice_id, m, channel, endpoint))

    # ④b the wire, one person at a time, each move sealed.
    with conn.cursor() as cur:
        cur.execute("SELECT delivery_id, member_ref, endpoint FROM "
                    "spine.deliveries WHERE tenant_id = %s AND "
                    "notice_id = %s AND state = 'queued' ORDER BY "
                    "member_ref", (tenant_id, notice_id))
        queued = cur.fetchall()
    counts = {"accepted": 0, "failed": 0, "ambiguous": 0,
              "suppressed": len(members) - len(queued)}
    # D2 brings the landing-page URL; until then the body is the minimal
    # honest line (the CONTENT piece is a named founder item).
    body = ("Campus notice from your institution. Details will follow at "
            "your notice page.")
    for delivery_id, member_ref, endpoint in queued:
        _move(conn, tenant_id=tenant_id, card_id=card_id,
              delivery_id=delivery_id, expect="queued", to="sending")
        try:
            ref = adapter.send(endpoint=endpoint, body=body,
                               client_ref=str(delivery_id))
        except SendRefused as exc:
            counts["failed"] += 1
            _move(conn, tenant_id=tenant_id, card_id=card_id,
                  delivery_id=delivery_id, expect="sending", to="failed",
                  detail=str(exc))
        except SendAmbiguous as exc:
            counts["ambiguous"] += 1
            _move(conn, tenant_id=tenant_id, card_id=card_id,
                  delivery_id=delivery_id, expect="sending",
                  to="outcome_ambiguous", detail=str(exc))
        else:
            counts["accepted"] += 1
            _move(conn, tenant_id=tenant_id, card_id=card_id,
                  delivery_id=delivery_id, expect="sending",
                  to="provider_accepted", provider_ref=ref)

    # ⑤ activation — the computed consequence (choice stated in the
    # module docstring).
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE spine.notices SET state = 'notice_active' "
            "WHERE tenant_id = %s AND notice_id = %s "
            "AND state = 'dispatching'",
            (tenant_id, notice_id))
    return {"notice_id": str(notice_id), **counts}


def record_dlr(conn, *, tenant_id: str, provider_ref: str,
               status: str) -> None:
    """The carrier's half (webhook-shaped): `delivered` or `failed` for a
    provider-accepted row. Anything else refuses — an unknown carrier
    status must never be guessed into a state."""
    if status not in ("delivered", "failed"):
        raise ValueError(f"unknown DLR status {status!r} — refusing to "
                         "guess what the carrier meant")
    to = "carrier_delivered" if status == "delivered" else "failed"
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT d.delivery_id, n.card_id FROM spine.deliveries d "
            "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
            "AND n.notice_id = d.notice_id "
            "WHERE d.tenant_id = %s AND d.provider_ref = %s "
            "AND d.state = 'provider_accepted'",
            (tenant_id, provider_ref))
        row = cur.fetchone()
    if row is None:
        raise ValueError(
            f"no provider_accepted delivery carries ref {provider_ref!r} — "
            "a DLR for a send this record does not know is refused, "
            "never absorbed")
    delivery_id, card_id = row
    _move(conn, tenant_id=tenant_id, card_id=str(card_id),
          delivery_id=delivery_id, expect="provider_accepted", to=to,
          detail=f"dlr:{status}")


def mark_ambiguous(conn, *, tenant_id: str,
                   older_than_seconds: int) -> int:
    """Sweep rows STUCK in `sending` (the true §5.7 crash schedule — the
    worker died between the wire and the record) to `outcome_ambiguous`,
    each sealed. Returns the count swept."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT d.delivery_id, n.card_id FROM spine.deliveries d "
            "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
            "AND n.notice_id = d.notice_id "
            "WHERE d.tenant_id = %s AND d.state = 'sending' "
            "AND d.updated_at < now() - make_interval(secs => %s)",
            (tenant_id, older_than_seconds))
        stuck = cur.fetchall()
    for delivery_id, card_id in stuck:
        _move(conn, tenant_id=tenant_id, card_id=str(card_id),
              delivery_id=delivery_id, expect="sending",
              to="outcome_ambiguous",
              detail=f"stuck in sending > {older_than_seconds}s")
    return len(stuck)
