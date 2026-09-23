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
  4. PER-PERSON HONEST STATES on the RATIFIED incumbent
     (`spine.delivery_projections`, 0006 — §5.6a's honesty ceiling holds
     by schema: SMS/email may NEVER claim `confirmed_read`): `queued →
     sending →` **the rung that channel's accept actually earns** (or
     `failed` on a clean refusal, `outcome_ambiguous` on a transport
     death — bytes-left-then-death cannot be distinguished from
     never-arrived, so the row says UNKNOWN), every move sealed as
     `delivery.state_changed`. A person with no consented endpoint is
     `endpoint_suppressed` + sealed — a recorded fact, never a silent
     skip.
     **THE RUNG IS PER CHANNEL, AND THIS LINE USED TO SAY
     `gateway_accepted` FOR BOTH (0088).** §5.6a's evidence table
     (ARCHITECTURE.md:799) grounds each state in what the channel can
     actually give: an SMS provider's accept IS the gateway rung, but an
     ESP's accept is `dispatched` — "our vendor took it" — and
     `gateway_accepted` belongs to the RECIPIENT MX's own SMTP 250,
     which arrives later on a webhook or never. `_ACCEPT_STATE` below
     holds that table; `record_dlr` holds the moves above it.
  5. `dispatching → notice_active` when the dispatch act completes (every
     row terminal-or-accepted). **INTERPRETIVE CHOICE, STATED:** this CAS
     stages no event of its own — `notice.dispatched` + the per-row
     `delivery.state_changed` seals ARE the act's record, and activation is
     their computed consequence; §5.7's atomicity law forbids splitting a
     mutation from its event, not minting redundant ones. A door may refuse
     this reading.

The ADAPTER IS A SEAM (`sms.py`): no provider, credential, or network
exists behind it in this repo — the real Twilio adapter lands at the wire
gate. `record_dlr` is the PROVIDER's half — the carrier's DLR on SMS and
the ESP's bounce/delivery event on email, each moved to the rung ITS OWN
channel earns. Email's half now has a door: `POST /webhooks/email/events`
in `api/app.py` translates the ESP's event names into this function's
ratified words (SMS's inbound DLR callback lands with the real Twilio
adapter at the wire gate).

**THE THREE CRASH SCHEDULES, ALL NAMED, ALL RECOVERABLE (the D1 door's
F3):** (i) a worker death mid-loop leaves rows `queued` and the notice
`dispatching` — `resume_send` picks them up and finishes activation;
(ii) a death between `proceed_to_wire` and the dispatch transaction
leaves the outbox `executed` with nothing done — `resume_send` on the
notice covers it too (the notice is still `approved`: it refuses loudly
and the operator re-runs via a fresh outbox row; a `dispatching` notice
resumes directly); (iii) a death between the wire and the record leaves
a row `sending` — `mark_ambiguous` sweeps it to `outcome_ambiguous`.
**`mark_ambiguous`'s OPERATIONAL FLOOR: `older_than_seconds` must exceed
the adapter's slowest possible call**, or the sweeper steals a row whose
provider may still answer — the threshold is the operator's promise, and
the docstring says so because a comment is a specification.

**THE BODY IS THE SIGNED ONE (D-086 clause (2), piece 2).** `_drive_queued`
sources subject+body from the approval's signed artifact — recomputing
`artifact_hash` against `approvals.rendering_hash`, refusing a legacy or
tampered seal by name, and holding the artifact's content fields to the
notice's own frozen columns (the belt against a re-pointed approval) —
and appends each recipient's own
capability link (`{base}/n/{page_token}`) outside the signed bytes
(F-A45-7 fork (a)). The old literal is gone from this module, and a
witness greps for it.

NOT DONE (named): the email fallback cascade (D3); consent webhooks (D4);
late carrier contradiction after `carrier_delivered` (refused loudly
today — recordability is D4's question).

**NO OPERATOR EVER LEARNS OF A SUPPRESSION OR A STRANDING FROM THIS
MODULE.** Every one is sealed and rowed, and `spine.delivery_projections`
holds the per-person truth — but §5.6a's own promise is that *"an
indefinite visible hold is a drop with a dashboard entry"*, and the §8.1
page that would SHOW these does not exist (`dispatch.py` names the same
gap for stranded claims). The record is honest; the human is not yet
told, and that is a gap, not a design.

**THE CEILING PROTECTS THE CHANNEL, NOT THE PERSON — say it here, because
0072 reads as if it were total.** §5.6a's ceiling makes `confirmed_read`
unreachable for sms/email on every path (direct, two-step, and INSERT —
all probed by a door). What it cannot stop is an INSERT of a NEW row on any
READ-CAPABLE channel — `in_app`, `push`, or `voice`, all three (a door
probed each; the first version of this sentence said only `in_app`, one
channel wide where the residual is three). The uniqueness is per
(notice, person, CHANNEL), so a fabricated read-capable row can sit
beside a real sms row for the same person — even carrying their phone
number in `endpoint`. INSERT-at-terminal is
deliberately ungated (the ratified 0006 harness witness inserts terminal
rows, and gating it would break a law older than this slice), so the
honest sentence is the one above: a reader must not take the ceiling for
a guarantee about a PERSON's record, only about what a CHANNEL may claim.

**THE RECONCILE WORKER'S MOVE IS CURRENTLY FORBIDDEN BY THE SCHEMA.**
`delivery.resent_on_ambiguity` is ratified, but `0070`'s transition guard
makes `outcome_ambiguous` TERMINAL — that worker will need its own
declared L6 widening, and this sentence exists so the next hand meets the
constraint before the design.

2026-09-15 exchange candidate correction to the historical claims above:
Step 1 is no longer untouched. Initial authorization consumption and all
recipient work commit together before any provider call; an expired claimed
attempt may be reclaimed, while executed work continues using its original
delivery identities. Regular-worker continuation now covers activation after
completed attempts, and an unresolved sending row keeps dispatching open.
The shared exact fold receipt can acknowledge the initial handoff only after
its own notice event is sealed and no queued/sending/ambiguous work remains.
Acknowledged does not mean reached, read, or protective duty completed; later
callbacks remain independent. The earlier ALL RECOVERABLE claim is false for
provider ambiguity and legacy orphaned work. Fresh checks after row waits
reduce stale entry but DO NOT close the commit-to-adapter revocation race.
Full AC2/AC10 and the actual provider/retry/operator recovery remain owed.
"""
from __future__ import annotations
from packages.spine.correction_origin import FORMAT as CORRECTION_FORMAT, artifact_origin

import json
import os
import uuid
from datetime import datetime, timezone

from psycopg.errors import InvalidTextRepresentation

from packages.spine.notify.cascade import plan_channels
# **THE SEAL'S OWN ARITHMETIC, reused, never re-spelled**: the send
# recomputes `artifact_hash` over the stored artifact and holds it to
# `approvals.rendering_hash` — a second spelling of the hash here would be
# a second thing that can drift from what the approver actually signed.
from packages.spine.notify.compose import artifact_hash, InvalidApprovalArtifact
from packages.spine.notify.dispatch import (
    EpochStale, claim_for_send, proceed_to_wire, verify_hold_epoch,
    dispatch_preparation, _require_preparation_entry,
    _assert_connection_contract, _verify_hold_epoch)
from packages.spine.notify.sms import SendAmbiguous, SendRefused
from packages.spine.tenancy import assert_session_tenant

_ACTOR = {"type": "system_job", "ref": "notify.send"}

#: §5.6a'S EVIDENCE TABLE AT THE ACCEPT (ARCHITECTURE.md:799): what a
#: provider's "yes" GROUNDS, per channel. This is one line of code and a
#: whole rung of honesty.
#:
#:   * SMS — "provider API accept" IS the gateway-accepted cell. Twilio
#:     taking the message is that channel's gateway fact; the rung above
#:     it (`carrier_delivered`) is the carrier's DLR, and `record_dlr`
#:     is where it is earned.
#:   * EMAIL — "ESP accept" is the DISPATCHED cell, and the
#:     gateway-accepted cell reads "recipient MX SMTP 250 (bounces
#:     demote)". Two different mail servers, and only the second is the
#:     recipient's. A returned SES message id proves the first alone —
#:     bounces arrive minutes or hours later, long after the call
#:     returned success — so recording it at `gateway_accepted` said the
#:     recipient's own mail server had answered when nothing had.
#:
#: A channel absent from this table raises KeyError, LOUDLY: the rung a
#: new channel's accept earns is a canon question, and defaulting it
#: would answer that question by accident (the same fail-loud discipline
#: the policy reads in `run_send` carry).
_ACCEPT_STATE = {"sms": "gateway_accepted", "email": "dispatched"}


def _seal(cur, tenant_id, card_id, literal, payload):
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload) VALUES (%s,%s,%s,%s) RETURNING staging_id",
        (tenant_id, card_id, literal,
         json.dumps({**payload, "_actor": _ACTOR})))
    return str(cur.fetchone()[0])


def _move(conn, *, tenant_id, card_id, delivery_id, expect, to,
          detail=None, provider_ref=None):
    """One honest state move + its seal, in ONE transaction; refuses when
    the row is not where the caller believed (the CAS discipline).

    **THE FREEZE RIDES THE SENDING MOVE ITSELF (the D1 door's F2):** the
    kill switch fences AUTHORIZATION at the outbox — but the worker
    writes to the DB between every two wire calls, and that is exactly
    where an emergency stop must bite. The `queued → sending` UPDATE
    carries the same freeze legs as the outbox fence (a missing global
    row reads FROZEN, fail-closed), so a freeze thrown MID-LOOP stops
    the next person's send; already-authorized bytes for the CURRENT
    person are the per-item boundary §5.7's two-transaction design
    rules. Recording a carrier's DLR or an ambiguity during a freeze is
    NOT a send and is not blocked.

    **THE ACCEPT MOMENT IS STAMPED HERE, AND ONLY THE FIRST ONE (0089).**
    Q-28's prefetch window has to measure from the moment the bytes left,
    and every timestamp on the row before this one MOVED: `updated_at` is
    the mover's clock, and the state the old filter keyed on is a state
    the record leaves. So the first move to an accept-class rung —
    `_ACCEPT_STATE`'s own values, `gateway_accepted` for sms and
    `dispatched` for email — records `accepted_at`, and the COALESCE means
    email's SECOND accept-class rung (`dispatched → gateway_accepted`,
    when the MX answers) cannot re-date it. The schema refuses a re-stamp
    too; this expression simply never asks."""
    freeze_legs = ""
    if to == "sending":
        freeze_legs = (
            " AND NOT COALESCE((SELECT (p.value->>'frozen')::boolean "
            "FROM spine.send_policy p "
            "WHERE p.policy_key = 'global_send_freeze'), true) "
            "AND NOT COALESCE((SELECT f.frozen "
            "FROM spine.tenant_send_freeze f "
            "WHERE f.tenant_id = %(t)s), false)")
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.delivery_projections SET state = %(to)s, "
                "detail = COALESCE(%(detail)s, detail), "
                "receipt_ref = COALESCE(%(ref)s, receipt_ref), "
                "accepted_at = COALESCE(accepted_at, CASE WHEN "
                "%(to)s = ANY(%(accept)s) THEN clock_timestamp() END), "
                "attempt_count = attempt_count + CASE WHEN "
                "%(to)s = 'sending' THEN 1 ELSE 0 END, updated_at = clock_timestamp() "
                "WHERE tenant_id = %(t)s AND delivery_id = %(d)s "
                "AND state = %(expect)s" + freeze_legs,
                {"to": to, "detail": detail, "ref": provider_ref,
                 "accept": sorted(set(_ACCEPT_STATE.values())),
                 "t": tenant_id, "d": delivery_id, "expect": expect})
            if cur.rowcount != 1:
                if to == "sending":
                    cur.execute(
                        "SELECT state FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND delivery_id = %s",
                        (tenant_id, delivery_id))
                    still = cur.fetchone()
                    if still and still[0] == "queued":
                        from packages.spine.notify.dispatch import EpochStale
                        raise EpochStale(
                            "the send FREEZE engaged mid-loop: this and "
                            "every remaining recipient stays honestly "
                            "queued for `resume_send` after the thaw")
                from packages.spine.notify.dispatch import EpochStale
                raise EpochStale(
                    f"delivery {delivery_id!r} was not in {expect!r} — "
                    "something else moved it (a concurrent resumer or "
                    "sweeper), and this worker must not write over "
                    "whatever that was")
            _seal(cur, tenant_id, card_id, "delivery.state_changed",
                  {"delivery_id": str(delivery_id), "from": expect,
                   "to": to, "detail": detail})


def _consent_why(cur, *, tenant_id, legs, urgency, safety_adjacent,
                 harm_correction, withdrawn=frozenset()) -> dict:
    """THE CONSENT DECISION — one rule, asked at the mint and asked again
    at the drive (D-24 / F-22: the blind investigation's door, 2026-09-01).

    `legs` are `(member_ref, channel, endpoint)` triples. `endpoint` is
    None at the MINT — no address has been chosen yet, so the member's
    live contact row supplies it — and is the ROW'S OWN at the DRIVE: the
    bytes go to that address, so that is the address whose STOP is asked
    (a roster sync may have moved the live contact since the mint; the
    row it left behind did not move). Returns `{(member_ref, channel):
    (endpoint, why)}`, `why` one of `declaration_revoked` / `no_endpoint`
    / `opted_out` / None (send).

    The two reads are `run_send`'s own, moved here so they are spelled
    exactly once: the LIVE contact belief per (member, channel)
    (`member_contacts`, `superseded_at IS NULL`) and the LIVE endpoint
    suppression (`channel_suppressions`, `superseded_at IS NULL AND
    suppressed` — Q-37, the STOP heard before we knew whose number it
    was), loaded for exactly the endpoints these legs might use. A
    withdrawn member is not looked up at all: their row is minted with no
    address, as it always was — and at the DRIVE (arc 5b) the row's own
    address rides along unread, because `declaration_revoked` is answered
    before any address or class is consulted. `withdrawn` is the set
    `_signed_audience` derives from the sealed traces, at the mint and at
    the drive alike.

    **WHY THE DRIVE ASKS AGAIN.** `_drive_queued` used to hand every due
    row to the seam with no consent read of its own — the mint's answer,
    hours old, was the only one. A comfort-class notice held for morning
    whose member texted STOP at midnight went out at 08:00 to a number
    that had said stop. Canon's legal floor (ten business days) was not
    breached; this module's own promise — the STOP we heard still stops
    the send — was. Every held row is comfort-class by construction
    (`plan_channels` never holds an override), so the carve-out below
    never meets a held row; but the same loop drives the NULL-clock rows
    of ANY class on a resume, an emergency's included, and canon exempts
    those from consent — so the rule at the drive is THIS rule, classed
    off the notice row, never a blanket withhold. The read precedes the
    loop that drives the rows, at the drive exactly as at the mint: a
    STOP that lands between this read and a later row's send is the same
    window the mint has always had, and the next pass that meets the row
    — there is none for a sent row — is not a cure for it.

    THE EMERGENCY CARVE-OUT'S BAND (Q-38, RATIFIED 2026-08-08 EXACTLY AS
    BUILT — five classes, no code change): a consent opt-out is
    overridden by safety-adjacent, urgent, critical. Routine and elevated
    honor the opt-out — deliberately narrower than Q-32's quiet-hours
    band, because an opt-out is a member's affirmative act and a quiet
    hour is a comfort.
    **R1 — FORK #3, RULED 2026-08-12 (THE FRONTIER COUNCIL): A
    HARM_CORRECTION NEVER TRANSMITS THROUGH A STOP / REVOKED CONSENT.**
    The founder's words: *"the suppressed endpoint's obligation opens the
    restore-reach path and a NAMED HUMAN carries the apology by hand. The
    machine binds its own power where it feels most righteous."* So
    `harm_correction` is not a third override term here — it is a VETO
    on the override, and the distinction is the whole ruling.

    **WHAT THIS LINE DID BEFORE THE GUARD, MEASURED AND NOT SOFTENED.**
    The paragraph that stood here reasoned that `harm_correction` was
    "deliberately not added" and that the question changed "nothing
    either way on any production path today" — because every confession
    `compose_and_approve_confession` composes also carries
    `safety_adjacent`. That was true and it was the defect: the sibling
    flag put EVERY production confession INSIDE the band, so every
    confession rode past every member STOP, and
    `test_confession.py::test_the_reach_tally_…` measured it doing
    exactly that with a live `channel_suppressions` row. The class
    riding on a sibling flag is what made the dangerous shape the
    DEFAULT rather than a corner.

    **Q-38 IS UNTOUCHED — SETTLED LAW AS BUILT (R7).** Its five classes
    still decide every other notice: safety_adjacent / urgent / critical
    override a consent opt-out, routine / elevated honor it, and an
    ordinary URGENT evacuation still reaches a member who opted out of
    routine texts (`test_consent_carveout`, `test_cascade_wire`). One
    class is held out of the band, and only where the band meets a STOP:
    `plan_channels` still takes `harm_correction` and still ranks the
    confession ABOVE quiet hours (never held, never staggered —
    ARCHITECTURE.md:635-641). The comfort feature is still outranked;
    the member's own affirmative act is not.

    **THE CLASSING COMES OFF THE NOTICE ROW, NEVER OFF A CALLER'S MEMORY
    (0086).** `plan_channels` has accepted `harm_correction` since piece
    A and NOTHING HAS EVER PASSED IT — the never-held, never-staggered
    law canon states in the same breath as the window reached the wire
    only by way of `safety_adjacent`, which a confession happens to also
    carry. A law that holds only while a sibling flag is set correctly
    is one edit away from silence, so the notice says what it IS and
    both callers read it off the row."""
    if not legs:
        return {}
    members = sorted({m for m, _, _ in legs if m not in withdrawn})
    channels = sorted({ch for _, ch, _ in legs})
    cur.execute(
        "SELECT member_ref, channel, endpoint, opted_out FROM "
        "spine.member_contacts WHERE tenant_id = %s AND "
        "channel = ANY(%s) AND superseded_at IS NULL AND "
        "member_ref = ANY(%s)",
        (tenant_id, channels, members))
    contacts = {(m, c): (e, o) for m, c, e, o in cur.fetchall()}
    resolved = {}
    for m, ch, endpoint in legs:
        live_endpoint, opted_out = contacts.get((m, ch), (None, None))
        resolved[(m, ch)] = (endpoint if endpoint is not None
                             else live_endpoint, opted_out)
    # Q-37: the endpoint's OWN opt-out, keyed by endpoint not member.
    # This is where an UNMATCHED STOP lives — member_contacts may say
    # opted_out=false (a roster sync that never saw the STOP) or know
    # no member at all, and this is what still stops the send. Loaded
    # for exactly the endpoints this notice might use.
    endpoints = sorted({e for e, _ in resolved.values() if e})
    suppressed_endpoints = set()
    if endpoints:
        cur.execute(
            "SELECT channel, endpoint FROM spine.channel_suppressions "
            "WHERE tenant_id = %s AND superseded_at IS NULL "
            "AND suppressed AND channel = ANY(%s) AND endpoint = ANY(%s)",
            (tenant_id, channels, endpoints))
        suppressed_endpoints = {(c, e) for c, e in cur.fetchall()}
    emergency_override = not harm_correction and (
        safety_adjacent or urgency in ("urgent", "critical"))
    out = {}
    for (m, ch), (endpoint, opted_out) in resolved.items():
        if m in withdrawn:
            # the member's own withdrawal — recorded per person per
            # channel, with its reason, exactly like a consent opt-out.
            why = "declaration_revoked"
        elif endpoint is None:
            why = "no_endpoint"
        elif ((opted_out or (ch, endpoint) in suppressed_endpoints)
              and not emergency_override):
            # opted_out from the member belief OR a live endpoint
            # suppression (Q-37 — the STOP we heard before we knew whose
            # number it was). Same emergency carve-out: an opt-out never
            # silences an evacuation. **AND THIS IS WHERE R1 LANDS:** a
            # harm_correction can no longer clear `emergency_override`,
            # so a confession to a STOPPED endpoint arrives HERE and is
            # written `opted_out` — the exact word
            # `restore_reach.py::_OBLIGATION_SURVIVES` reads to open the
            # last-inch task. The apology is not dropped; it is handed to
            # a named human.
            why = "opted_out"
        else:
            # opted_out AND emergency_override → SEND. Canon
            # (ARCHITECTURE.md:833): the FCC school ruling exempts the
            # emergency exception from consent — "routine notices are
            # expressly not emergencies". A member who opts out of
            # routine texts is still on the evacuation list because they
            # live there; the opt-out governs the comfort feature, never
            # the life-safety one. The exact class boundary was the
            # founder's (Q-38) and he RULED it 2026-08-08 — this band
            # CONFIRMED AS BUILT, narrower than Q-32's quiet-hours
            # override.
            why = None
        out[(m, ch)] = (endpoint, why)
    return out


def _signed_audience(cur, *, tenant_id, traces):
    """THE SIGNED AUDIENCE, RESOLVED THROUGH THE SHIELD — asked at the
    mint and, since arc 5b (arc 5's door, F-1), asked again at the
    drive. Returns `(signed_people, members, withdrawn)`: every person
    the human signed for; those still in the LIVE set; and the
    difference — the members whose own revocation removed them.

    THE SEALED TRACES CARRY NO PERSON — BY DESIGN (the minimization
    shield: "row references and the shape of the reasoning, and no
    person and no place"). Who the human signed for is resolved by
    JOINING THROUGH THE GUARDED MIRROR: reason_refs → memberships →
    member_ref. The reference survives, the person-content shreds, and
    this worker walks the join the shield intends.

    BOTH HALVES OF THE SHIELD (the D1 door's F1): a membership reason
    lives in spine.memberships; a DECLARATION reason (step 4 — the
    high_need class, §5.5's most-at-risk) lives in
    spine.declared_dependencies. The first cut walked only the first
    half and SILENTLY DROPPED declaration-only people on the happy path.

    **THE ASYMMETRY IS PRINCIPLED, AND IT IS THE MEMBER'S SIDE THAT
    MOVES (the re-door's F7).** Two ratified laws meet here:
      * A SUPERSEDED MEMBERSHIP still resolves — the INSTITUTION's
        belief changed after the human signed, and a signed audience
        is not re-derived by a mirror update.
      * A REVOKED DECLARATION DOES NOT NOTIFY — `criteria/people.py`
        states it in bold under E10.6, and `0054` makes revocation
        something the system cannot undo precisely because it "would
        put a person back into an audience they removed themselves
        from". That is the MEMBER'S OWN ACT, and a revocation that
        only bound future assessments would be a lie to the person
        who performed it.
    So the signed set resolves BOTH halves unfiltered (the belt's
    subject), and the LIVE set filters revoked declarations. A person
    the withdrawal removes is WITHHELD — recorded per person with its
    reason, never silently dropped.

    **WHY THE DRIVE ASKS AGAIN (arc 5b).** These two reads stood inline
    in `run_send` (the paragraphs above stood beside them), so
    `revoked_at` was read at the mint and nowhere else: a member who
    revoked while their row was HELD was driven at release, and the
    sentence above about a revocation that only bound future
    assessments was, for that member, exactly the lie it names. The
    drive now derives the same set from the same sealed traces and
    hands it to `_consent_why`, which answers `declaration_revoked`
    before any class is consulted — at the drive exactly as at the
    mint; `restore_reach.py::_OBLIGATION_ENDED` holds that word, so no
    last-inch task chases a person who removed themselves. The count
    belt (signed = sealed) stays the MINT's refusal: the drive's rows
    were minted under it."""
    reason_refs = sorted({ref for t in traces
                          for ref in t.get("reason_refs", ())})
    if not reason_refs and traces:
        raise ValueError("sealed traces carry no reason_refs — "
                         "refusing to guess who the approver signed for")
    cur.execute(
        "SELECT DISTINCT member_ref FROM spine.memberships "
        "WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
        "UNION "
        "SELECT DISTINCT member_ref FROM spine.declared_dependencies "
        "WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[]) "
        "ORDER BY member_ref",
        (tenant_id, reason_refs, tenant_id, reason_refs))
    signed_people = [m for (m,) in cur.fetchall()]
    cur.execute(
        "SELECT DISTINCT member_ref FROM spine.memberships "
        "WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
        "UNION "
        "SELECT DISTINCT member_ref FROM spine.declared_dependencies "
        "WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[]) "
        "  AND revoked_at IS NULL "
        "ORDER BY member_ref",
        (tenant_id, reason_refs, tenant_id, reason_refs))
    members = [m for (m,) in cur.fetchall()]
    withdrawn = [m for m in signed_people if m not in set(members)]
    return signed_people, members, withdrawn


def run_send(conn, *, tenant_id: str, outbox_id: str, claimant: str,
             adapter, preparation_dsn: str, email_adapter=None) -> dict:
    """Drive one authorized outbox item to per-person, PER-CHANNEL
    outcomes. Returns `{notice_id, accepted, failed, ambiguous, deferred,
    unroutable, suppressed, withdrawn, withheld}`.

    **THE CHANNELS COME FROM THE SEAMS, NOT FROM AN ARGUMENT.** SMS is the
    primary (the founder's channel pivot); email rows are minted ONLY when
    an `email_adapter` is supplied — an email row with no seam to drive it
    would be STRANDED the day it was born, a queue in name only.

    `accepted`/`failed`/`ambiguous` count ROWS driven to the wire NOW;
    `deferred` counts rows minted with a future clock (quiet hours or the
    cascade window — slates G/H, ratified 2026-08-07); `suppressed`
    counts PEOPLE with no drivable row on ANY channel — the documented
    meaning ("every person not messaged"), kept true under channel
    multiplicity, where the old subtraction went NEGATIVE the moment one
    person carried two rows; `withdrawn` is the subset withheld by the
    member's own revocation."""
    # Refuse missing configuration or an unusable legacy connection before
    # claiming. The configured database identity is the caller's contract.
    preparation_dsn = _require_preparation_entry(
        conn, tenant_id=tenant_id, preparation_dsn=preparation_dsn)
    # A reused worker label must not let an expired attempt release or
    # consume a later attempt that happens to run in the same process.
    claimant = f"{claimant}/{uuid.uuid4()}"
    claim_for_send(conn, tenant_id=tenant_id, outbox_id=outbox_id,
                   claimant=claimant, lease_seconds=60)
    with dispatch_preparation(conn, tenant_id=tenant_id, outbox_id=outbox_id,
                              claimant=claimant,
                              preparation_dsn=preparation_dsn) as preparation:
        with preparation.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute("SELECT payload_ref FROM spine.outbox WHERE "
                        "tenant_id = %s AND outbox_id = %s",
                        (tenant_id, outbox_id))
            notice_id = cur.fetchone()[0]["notice_id"]
            cur.execute(
                "SELECT n.card_id, s.inclusion_traces, n.urgency, "
                "       n.safety_adjacent, n.harm_correction, n.approval_id "
                "FROM spine.notices n "
                "JOIN spine.approvals a ON a.approval_id = n.approval_id "
                "JOIN spine.impact_snapshots s "
                # census R4: the approvals join above is held by a composite
                # FK (0006); this one was not — the tenant leg is the belt
                # that FK would be.
                "  ON s.tenant_id = n.tenant_id "
                "  AND s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (tenant_id, notice_id))
            row = cur.fetchone()
            if row is None:
                raise ValueError(
                    f"notice {notice_id!r} has no approved signed snapshot — "
                    "the fence should have refused this; refusing to send to "
                    "an audience nobody signed")
            card_id, traces, urgency, safety_adjacent, harm_correction, approval_id = row
            card_id = str(card_id)
            # THE SIGNED AUDIENCE, through the shield: the two reads and the
            # law beside them live in `_signed_audience` now (arc 5b), because
            # the drive derives the same withdrawn set from the same sealed
            # traces, and one law spelled twice is one edit from drifting.
            signed_people, members, withdrawn = _signed_audience(
                cur, tenant_id=tenant_id, traces=traces)
            # THE COUNT BELT, over the SIGNED set: every person the human
            # signed for is accounted for — messaged or recorded-withheld. A
            # resolution that names fewer than the snapshot sealed is someone
            # being silently dropped, and the send REFUSES.
            if len(signed_people) != len(traces):
                raise ValueError(
                    f"the signed snapshot sealed {len(traces)} people and the "
                    f"shield join resolved {len(signed_people)} — refusing to "
                    "send an audience that does not match what the approver "
                    "signed")
            # **THE PLAN: policy rows (slates G/H, ratified 2026-08-07) +
            # the campus's own clock (Q-31) + the notice's class (0075) →
            # when each channel may fire.** Nothing here is defaulted: a
            # missing policy row is a broken schema and fails loud on the
            # KeyError, never quiet on a fallback number.
            channels = ["sms"] + (["email"] if email_adapter is not None
                                  else [])
            cur.execute("SELECT policy_key, value FROM spine.send_policy "
                        "WHERE policy_key IN ('fallback_cascade_window',"
                        "'quiet_hours')")
            policy = dict(cur.fetchall())
            cur.execute("SELECT timezone FROM spine.tenants WHERE "
                        "tenant_id = %s", (tenant_id,))
            tenant_tz = cur.fetchone()[0]
            # THE EMERGENCY CARVE-OUT'S BAND (Q-38), R1's VETO on it, and the
            # 0086 law that the class comes OFF THE NOTICE ROW all live in
            # `_consent_why` now — with the paragraphs that used to stand
            # here — because the drive asks the same question again (D-24 /
            # F-22) and one law spelled twice is one edit from drifting.
            # `plan_channels` reads the same row-classing: `harm_correction`
            # is passed so the confession is never held and never staggered.
            plan = {pl.channel: pl for pl in plan_channels(
                urgency=urgency, safety_adjacent=safety_adjacent,
                harm_correction=harm_correction,
                channels=channels, tenant_timezone=tenant_tz,
                quiet_hours=policy["quiet_hours"],
                cascade_window_minutes=int(
                    policy["fallback_cascade_window"]["minutes"]),
                now=datetime.now(timezone.utc))}
            if any(pl.refused for pl in plan.values()):
                # **Q-31'S RUNTIME BACKSTOP, LOUD ON PURPOSE.** The founder
                # ruled the campus clock an ACTIVATION constraint, so a live
                # tenant without one is an impossible state — and an
                # impossible state gets a refusal that names itself, never a
                # guessed clock. Only a notice that WOULD have been held can
                # land here (urgent never consults the window), so no
                # emergency is ever blocked. Nothing has been minted and the
                # notice has not moved: after a human sets the clock,
                # re-dispatch goes through the FENCE with a fresh outbox
                # item, never around it.
                raise ValueError(
                    "this campus has no configured timezone, so the ratified "
                    "quiet-hours window cannot be evaluated (Q-31 — the clock "
                    "is an activation constraint): refusing to send a "
                    f"holdable notice on a guessed clock. Refused: "
                    f"{sorted(ch for ch, pl in plan.items() if pl.refused)}")
            # THE CONSENT DECISION, per (person, channel), from the live
            # contact belief and the live endpoint suppression — the mint's
            # reads, spelled in `_consent_why` and nowhere else.
            consent = _consent_why(
                cur, tenant_id=tenant_id,
                legs=[(m, ch, None) for m in members + withdrawn
                      for ch in channels],
                urgency=urgency, safety_adjacent=safety_adjacent,
                harm_correction=harm_correction, withdrawn=set(withdrawn))

        # ② the lawful notice move + its seal, one transaction.
        with preparation.transaction():
            with preparation.cursor() as cur:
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
                    "AND state = 'approved' RETURNING expiry",
                    (tenant_id, notice_id))
                moved = cur.fetchall()
                if len(moved) != 1:
                    raise ValueError(
                        f"notice {notice_id!r} was not 'approved' at dispatch "
                        "— the fence authorized a state that then moved")
                staging_id = _seal(cur, tenant_id, card_id, "notice.dispatched",
                      {"notice_id": str(uuid.UUID(str(notice_id))),
                       "dispatch_outbox_id": str(uuid.UUID(str(outbox_id))),
                       "approval_id": str(approval_id),
                       # ONE "channel" key would be false the moment there are
                       # two — the seal names every channel and what its clock
                       # says, because a held leg is part of what was decided.
                       "channels": {
                           ch: {"deferred_until": (
                                    pl.deferred_until.isoformat()
                                    if pl.deferred_until else None),
                                "reason": pl.reason}
                           for ch, pl in plan.items()},
                       # the SIGNED count and the LIVE count, both stated: a
                       # seal that reported only one would hide the other.
                       "signed_count": len(signed_people),
                       "recipient_count": len(members),
                       "withdrawn_count": len(withdrawn),
                       "expiry": moved[0][0].isoformat()})
                # This association is operational provenance, never an audience
                # or approval. Its exact staging ID came from THIS INSERT.
                reference = {"format": "dispatch-preparation/v1",
                             "staging_id": staging_id, "card_id": card_id,
                             "notice_id": str(uuid.UUID(str(notice_id))),
                             "approval_id": str(approval_id)}
                cur.execute("UPDATE spine.outbox SET payload_ref=jsonb_set(payload_ref,"
                            "'{dispatch_preparation}',%s::jsonb) WHERE tenant_id=%s "
                            "AND outbox_id=%s AND state='executed' AND claimant=%s "
                            "AND NOT payload_ref ? 'dispatch_preparation'",
                            (json.dumps(reference),tenant_id,outbox_id,claimant))
                if cur.rowcount != 1:
                    raise EpochStale('The dispatch preparation reference could not be recorded.')
                # ④a queued/suppressed rows, in the same transaction as the
                # act they belong to.
                # ONE ROW PER (PERSON, CHANNEL) — the UNIQUE key's own
                # grain (0070). A withdrawal or an opt-out is recorded on
                # every channel it withholds, and each queued leg carries the
                # PLAN's clock, so a held leg is a fact with a release moment
                # and never an unexplained wait.
                for m in members + withdrawn:
                    for ch in channels:
                        # the address and the why (or None), decided in
                        # `_consent_why` — its branches carry the Q-37 / R1
                        # / FCC-ruling comments that used to sit here.
                        endpoint, why = consent[(m, ch)]
                        if why is not None:
                            cur.execute(
                                "INSERT INTO spine.delivery_projections "
                                "(tenant_id, notice_id, recipient_ref, "
                                "channel, endpoint, state, detail) VALUES "
                                "(%s,%s,%s,%s,%s,'endpoint_suppressed',%s)",
                                (tenant_id, notice_id, m, ch, endpoint, why))
                            _seal(cur, tenant_id, card_id,
                                  "delivery.endpoint_suppressed",
                                  {"notice_id": str(notice_id),
                                   "member_ref": m, "channel": ch,
                                   "why": why})
                        else:
                            cur.execute(
                                "INSERT INTO spine.delivery_projections "
                                "(tenant_id, notice_id, recipient_ref, "
                                "channel, endpoint, state, deferred_until, "
                                "detail) VALUES "
                                "(%s,%s,%s,%s,%s,'queued',%s,%s)",
                                (tenant_id, notice_id, m, ch, endpoint,
                                 plan[ch].deferred_until,
                                 # 0075: "detail says why it WAITS" — so only
                                 # a row with a clock carries one. The
                                 # decision-level reason (an exemption, the
                                 # hold) lives in the notice.dispatched seal's
                                 # channels dict either way.
                                 plan[ch].reason
                                 if plan[ch].deferred_until is not None
                                 else None))

    # ④b the wire — the shared loop `resume_send` re-enters.
    counts = _drive_queued(conn, tenant_id=tenant_id, card_id=card_id,
                           notice_id=notice_id,
                           adapters={"sms": adapter,
                                     "email": email_adapter})
    with conn.cursor() as cur:
        # **THE BELT, RE-CUT FOR CHANNEL MULTIPLICITY.** The old line
        # subtracted ROW outcomes from a PEOPLE total — one person on two
        # channels drove `suppressed` NEGATIVE, silently (the F4 class:
        # "netting churn records replacements as additions … P0 the day a
        # fence believes it"). `suppressed` is now COUNTED, never
        # derived: people whose EVERY minted row is a suppression — the
        # documented meaning, "every person not messaged".
        cur.execute(
            "SELECT count(*) FROM ("
            "  SELECT recipient_ref FROM spine.delivery_projections "
            "  WHERE tenant_id = %s AND notice_id = %s "
            "  GROUP BY recipient_ref "
            "  HAVING bool_and(state = 'endpoint_suppressed')) unreached",
            (tenant_id, notice_id))
        counts["suppressed"] = cur.fetchone()[0]
        # rows minted with a future clock: neither delivered nor dropped —
        # PENDING, and visible, because an accepted=0 return for a fully
        # held routine notice would read as failure when it is the law
        # working.
        cur.execute(
            "SELECT count(*) FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s "
            "AND state = 'queued' AND deferred_until > now()",
            (tenant_id, notice_id))
        counts["deferred"] = cur.fetchone()[0]
    counts["withdrawn"] = len(withdrawn)
    _activate(conn, tenant_id=tenant_id, notice_id=notice_id)
    return {"notice_id": str(notice_id), **counts}


#: The tail of the refusal an approval WITHOUT signed words earns. A
#: constant because it is now said in TWO places and they may never drift:
#: here, at the wire, and in `console/notice_read.py`, where the console
#: read meets the same artifact and must refuse it in the same words. The
#: notice id is prepended by each caller (`f"notice {nid!r}{NO_SIGNED_WORDS}"`)
#: so the sentence a legacy seal earns is byte-identical on both.
NO_SIGNED_WORDS = (
    "'s approval carries no signed rendered body (a seal from before D-086 "
    "piece 2): its words were never signed, so it does not send — "
    "re-approval through the fresh gate is the lawful path, never a generic "
    "line")


class ApprovalRecordRefused(ValueError):
    """An explicit stored-approval prerequisite refused this notice's drive.

    Remains ValueError-compatible at single-notice callers. Only the named
    record checks below raise this subtype; engine and database failures do
    not acquire record-local semantics merely because they interrupted a read.
    """


def signed_words(artifact) -> str | None:
    """`rendered_body` — THE ONE LAWFUL TEXT — out of an approval's stored
    artifact, or `None` when that artifact carries none.

    **ONE QUESTION, ASKED IN ONE PLACE, BECAUSE TWO SURFACES ASK IT.** The
    wire below takes these bytes as the words it sends; `console/
    notice_read.py` takes the SAME bytes as the words it shows, for the
    reason D-086 (2) exists — *"what the operator read and what the phone
    carries cannot differ"*. A second spelling of "does this approval carry
    signed words" is exactly how a console starts showing a body the wire
    will refuse.

    `None` for a jsonb that is not an object at all, and for the
    pre-piece-2 seal whose artifact has no `rendered_body` key. **A key
    present with a JSON `null` now answers `None` too, where the old
    `"rendered_body" not in artifact` let it through** — it went on to
    `artifact_hash`, which called `.encode()` on it and died as
    an `AttributeError` rather than as this named refusal. Strictly a refusal
    where there was a crash; nothing that used to send stops sending.
    """
    if not isinstance(artifact, dict):
        return None
    return artifact.get("rendered_body")


def _drive_queued(conn, *, tenant_id, card_id, notice_id,
                  adapters) -> dict:
    """The wire loop: every DUE queued row → one adapter call → one
    honest outcome, each move sealed. A mid-loop freeze raises typed out
    of `_move` and leaves the remainder honestly queued for
    `resume_send`.

    **THE WORDS COME FROM THE SIGNED ARTIFACT — D-086 clause (2), his
    ruling verbatim: "run_send sources the wire text FROM THAT SAME
    SIGNED ARTIFACT — so what the operator read and what the phone
    carries cannot differ."** Before any row moves, this loop loads the
    approval's artifact through `notices.approval_id`, RECOMPUTES
    `artifact_hash(artifact)` against the sealed `rendering_hash`
    (nothing else re-checks it at the wire — this is what makes the seal
    a SEAL), and takes `rendered_body` as the one lawful text. Four
    refusals, each by name, none with a fallback: no approved artifact
    at all; an artifact without signed words (a pre-piece-2 legacy
    seal); a hash mismatch; and the BELT — an artifact whose content
    fields are not THIS notice's own frozen columns (a re-pointed
    `approval_id` carries a VALID hash for the wrong words, so the hash
    alone cannot see it). There is no generic line to fall back to —
    that literal was F-D's byte-identity, and it is gone from this
    module.

    `adapters` maps channel → seam (None = no seam on this pass). A due
    row whose channel has no adapter is SKIPPED AND COUNTED
    (`unroutable`) — visible, still queued, driven by the next properly
    equipped pass. Skipping silently would be a strand; raising would let
    one misconfigured pass kill every other channel's sends.

    **CONSENT IS ASKED AGAIN HERE, OF THE NOTICE ROW'S CLASS (D-24 /
    F-22).** Before a due row is handed to its seam, `_consent_why` — the
    mint's own decision — is asked for the row's (person, channel,
    address): a STOP recorded while the row was held (or while the
    notice sat `dispatching` across a crash) withholds it — moved
    `queued → endpoint_suppressed` down 0089's own edge with `detail` =
    the why, sealed `delivery.endpoint_suppressed` in the same
    transaction, never handed to the adapter, and COUNTED (`withheld`).
    The class is read off the notice row in the same SELECT as the
    signed words, so the carve-out at the drive is the carve-out at the
    mint: an emergency's NULL-clock row still reaches a STOPped endpoint
    on a resume; a harm_correction's does not, and survives into the
    last-inch queue. A row whose channel has no seam on this pass is read
    with the others but never withheld — it is not driven, and the pass
    that drives it decides.

    **AND THE WITHDRAWAL IS ASKED AGAIN TOO (arc 5b — arc 5's door,
    F-1).** `_consent_why` has taken a `withdrawn` set since arc 5 and
    this loop handed it none, so a member who revoked their declaration
    DURING the hold was driven at release — `revoked_at` was read in
    `run_send` and nowhere else. The set is now derived here by the
    mint's own `_signed_audience`, from the sealed traces the signed
    artifact's own `snapshot_id` names, and a withdrawn member's due row
    is withheld `declaration_revoked` with the mint's seal — before any
    class is consulted, an emergency's included: a revocation is the
    member's own act, and no urgency puts them back (0054). It is
    counted in `withheld`, and `restore_reach.py::_OBLIGATION_ENDED`
    keeps the last-inch queue from chasing them."""
    _assert_connection_contract(conn)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT a.artifact, a.rendering_hash, n.urgency, "
            "n.safety_adjacent, n.harm_correction, n.template_release, "
            "n.template_id, n.template_slots, n.instruction, n.card_id, n.audience_idx "
            "FROM spine.notices n "
            "JOIN spine.approvals a ON a.approval_id = n.approval_id "
            "WHERE n.tenant_id = %s AND n.notice_id = %s",
            (tenant_id, notice_id))
        sealed = cur.fetchone()
    if sealed is None:
        raise ApprovalRecordRefused(
            f"notice {notice_id!r} has no approved rendering artifact to "
            "source the wire text from — the wire carries only words a "
            "named human signed (D-086 (2)), and there is no generic "
            "line to fall back to")
    (artifact, rendering_hash, urgency, safety_adjacent, harm_correction,
     *own_columns) = sealed
    own_content, own_card, own_audience = own_columns[:4], own_columns[4], own_columns[5]
    if signed_words(artifact) is None:
        raise ApprovalRecordRefused(f"notice {notice_id!r}{NO_SIGNED_WORDS}")
    try:
        actual_hash = artifact_hash(artifact)
    except InvalidApprovalArtifact as exc:
        raise ApprovalRecordRefused(f"notice {notice_id!r}: {exc}") from None
    if actual_hash != bytes(rendering_hash):
        raise ApprovalRecordRefused(
            f"notice {notice_id!r}'s stored artifact does not match its "
            "sealed rendering_hash: the content moved after approval, "
            "and §5.6 makes that an INVALID approval — nothing sends "
            "under a broken seal")
    # **THE BELT (a door's blocking finding): the hash check alone is
    # beatable by RE-POINTING `approval_id` at another approval, whose
    # artifact matches its OWN rendering_hash.** So the wire ALSO holds
    # the artifact's four content fields to THIS notice's own frozen
    # columns — the independent layer that stands even where the trigger
    # sealing the pointer could be bypassed. Nothing here trusts the
    # pointer; the artifact must be FOR these columns.
    if [artifact.get(k) for k in ("template_release", "template_id",
                                  "template_slots", "instruction")] \
            != own_content:
        raise ApprovalRecordRefused(
            f"notice {notice_id!r}'s approval carries another notice's "
            "signed content: the artifact's selection and instruction do "
            "not match this notice's own frozen columns — a re-pointed "
            "approval is a forged seal made of two real ones, and "
            "nothing sends under it")
    if artifact.get('artifact_format') == CORRECTION_FORMAT:
        captured = artifact_origin(artifact['correction_origin'])
        if (not harm_correction or captured['anchor_card_id'] != str(own_card)
                or captured['anchor_audience_idx'] != own_audience):
            raise ApprovalRecordRefused('The correction notice no longer matches its approved obligation anchor.')
    # Validate with the database parser used by the epoch query. Python's
    # UUID parser also accepts spellings (for example URNs) PostgreSQL rejects.
    # Roll back this pure parse before converting only its input error.
    try:
        with conn.transaction(), conn.cursor() as cur:
            cur.execute('SELECT %s::uuid', (artifact['snapshot_id'],))
            snapshot_id = str(cur.fetchone()[0])
    except InvalidTextRepresentation:
        raise ApprovalRecordRefused('The approved snapshot identity has an unsupported database UUID spelling.') from None
    # Validate stored hash inputs before the hold checker passes snapshot_id
    # to PostgreSQL. Every caller reaches the same current-epoch check here,
    # before any delivery mutation or adapter call.
    verify_hold_epoch(conn, tenant_id=tenant_id, notice_id=notice_id)
    rendered = artifact["rendered_body"]
    with conn.cursor() as cur:
        # **THE CLOCK IS PART OF "QUEUED", AND THIS LINE IS WHERE QUIET
        # HOURS BECOME REAL.** `plan_channels` can be perfect and 0075's
        # guard can refuse every unlawful move, and a routine notice still
        # goes out at 2:14 AM if this loop picks the row up anyway — the
        # feature would be a comment. A deferred row is queued and NOT YET
        # DUE; NULL means due now, which is every row that predates D3.
        cur.execute("SELECT delivery_id, recipient_ref, endpoint, "
                    "page_token, channel FROM "
                    "spine.delivery_projections WHERE tenant_id = %s AND "
                    "notice_id = %s AND state = 'queued' AND "
                    "(deferred_until IS NULL OR deferred_until <= now()) "
                    "ORDER BY recipient_ref, channel",
                    (tenant_id, notice_id))
        queued = cur.fetchall()
        # arc 5b: the WITHDRAWN set, re-derived from the sealed traces
        # the signed artifact names (`snapshot_id` is inside the hash
        # checked above, so it is present and the approver's own). A
        # notice with no signed snapshot is one the mint would have
        # refused; refusing it here too is the same law at the drive.
        cur.execute("SELECT inclusion_traces FROM spine.impact_snapshots "
                    "WHERE tenant_id = %s AND snapshot_id = %s",
                    (tenant_id, snapshot_id))
        snap = cur.fetchone()
        if snap is None:
            raise ApprovalRecordRefused(
                f"notice {notice_id!r} has no approved signed snapshot — "
                "refusing to drive an audience nobody signed")
        traces = snap[0]
    counts = {"accepted": 0, "failed": 0, "ambiguous": 0, "unroutable": 0,
              "withheld": 0}
    # F-A45-7 FORK (a), the ruled composition: the SIGNED body is
    # person-free and one-per-notice; the capability link is PER PERSON
    # (each row's own `page_token`) and is appended HERE, at the wire,
    # OUTSIDE the signed bytes — the artifact records the rule
    # (`compose.LINK_RULE`), never a person's token. The base is SUPPLIED
    # VISIBLY (a pilot seed — the branded short domain canon names is a
    # founder/config choice at the wire gate, not something to invent
    # here).
    base = os.environ.get("SPINE_PAGE_BASE_URL", "https://notice.example.edu")
    # The email SUBJECT is the signed bytes too: the one text a named
    # human signed is the one text any channel may carry, and a
    # subjectless email is junk-foldered — the fallback channel would be
    # a fallback in name only. (No ratified subject exists; composing a
    # shorter one HERE would be the machine authoring member-facing
    # prose, the one thing this architecture refuses.)
    subject = rendered
    for delivery_id, recipient_ref, endpoint, page_token, channel in queued:
        seam = adapters.get(channel)
        if seam is None:
            counts["unroutable"] += 1
            continue
        why = _begin_delivery(conn, tenant_id=tenant_id, card_id=card_id,
                              notice_id=notice_id, delivery_id=delivery_id,
                              recipient_ref=recipient_ref, endpoint=endpoint,
                              channel=channel, traces=traces)
        if why is not None:
            counts["withheld"] += 1
            continue
        body = f"{rendered}\n{base}/n/{page_token}"
        try:
            if channel == "email":
                ref = seam.send(endpoint=endpoint, subject=subject,
                                body=body, client_ref=str(delivery_id))
            else:
                ref = seam.send(endpoint=endpoint, body=body,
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
            # THE ACCEPT LANDS ON ITS OWN CHANNEL'S RUNG (§5.6a, via
            # `_ACCEPT_STATE`) — `accepted` counts a row DRIVEN, which is
            # not the same fact as a row REACHED, and the two channels
            # prove different amounts with the same API call.
            _move(conn, tenant_id=tenant_id, card_id=card_id,
                  delivery_id=delivery_id, expect="sending",
                  to=_ACCEPT_STATE[channel], provider_ref=ref)
    return counts


def _activate(conn, *, tenant_id, notice_id) -> bool:
    """Report whether activation is recorded, with no guessed completion.

    The historical computed-consequence interpretation is retained. A
    dispatching notice blocked by a sending row stays dispatching and returns
    False; an actual activation or an already-active notice returns True.

    Own the READ COMMITTED transaction. Lock the notice before observing the
    deliveries: one UPDATE's subquery can retain a pre-wait snapshot even
    after another transaction's notice SHARE holder commits a sending row.
    NO KEY UPDATE conflicts with that entry lock but remains compatible with
    foreign-key KEY SHARE holders. No delivery write lock is acquired here;
    the existing notice-to-parent deferred guard order remains unchanged.
    """
    _assert_connection_contract(conn)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT state FROM spine.notices WHERE tenant_id=%s AND notice_id=%s "
            "FOR NO KEY UPDATE", (tenant_id, notice_id))
        got = cur.fetchone()
        if got and got[0] == 'notice_active':
            # Later deferred attempts do not undo a recorded activation.
            return True
        if not got or got[0] != 'dispatching':
            raise ValueError(
                "activation expected 'dispatching' and found "
                f"{got[0] if got else None!r}")
        # A separate statement AFTER the lock wait sees the winning entry.
        # Its SHARE lock cannot admit another queued -> sending transition
        # while this transaction owns the notice lock.
        cur.execute(
            "SELECT EXISTS (SELECT 1 FROM spine.delivery_projections "
            "WHERE tenant_id=%s AND notice_id=%s AND state='sending')",
            (tenant_id, notice_id))
        if cur.fetchone()[0]:
            return False
        cur.execute(
            "UPDATE spine.notices SET state = 'notice_active' "
            "WHERE tenant_id = %s AND notice_id = %s "
            "AND state = 'dispatching'", (tenant_id, notice_id))
    return True


def resume_send(conn, *, tenant_id: str, notice_id: str, adapter,
                email_adapter=None) -> dict:
    """Crash schedule (i)/(ii)'s recovery: a `dispatching` notice's queued
    rows are driven to outcomes and activation completes. Refuses any
    other state loudly — an `approved` notice goes through the FENCE (a
    fresh outbox item), never around it."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT state, card_id FROM spine.notices WHERE "
                    "tenant_id = %s AND notice_id = %s",
                    (tenant_id, notice_id))
        row = cur.fetchone()
    if row is None:
        raise ValueError(f"no notice {notice_id!r} in this tenant")
    state, card_id = row
    if state != "dispatching":
        raise ValueError(
            f"resume_send is for a stranded 'dispatching' notice; "
            f"{notice_id!r} is {state!r} — an approved notice goes "
            "through the fence, never around it")
    # **Q-33: the resume is the other door into the drive for a notice
    # whose fence ran long ago — same hold, same gap, same law.** A
    # single-notice operator act refuses LOUDLY rather than in a return
    # value; the rows stay queued and recoverable.
    counts = _drive_queued(conn, tenant_id=tenant_id, card_id=str(card_id),
                           notice_id=notice_id,
                           adapters={"sms": adapter,
                                     "email": email_adapter})
    _activate(conn, tenant_id=tenant_id, notice_id=notice_id)
    # **NO FALSE ZEROS (the door's P3).** ~~A resumer never re-computes
    # suppression — the dispatch transaction already recorded it per
    # person — so it OMITS those keys~~ — AMENDED 2026-09-02 (D-24 /
    # F-22): the drive now re-asks CONSENT per row (`_consent_why` in
    # `_drive_queued`) and reports what it withheld as `withheld`, a ROW
    # count of this pass. ~~It still does not re-derive a WITHDRAWAL (a
    # `declaration_revoked` needs the sealed snapshot's reason_refs, and
    # a revocation during the hold is a residue named, not built)~~ —
    # AMENDED again 2026-09-02 (arc 5b): the drive re-derives the
    # WITHDRAWAL too (`_signed_audience`, from the sealed traces), and a
    # revoked member's row counts in `withheld`. `suppressed` —
    # `run_send`'s PEOPLE count over the whole notice — is still omitted
    # rather than reported as 0 by a pass that sees only its due rows.
    # Stating a false number is worse than omitting the key.
    return {"notice_id": str(notice_id), **counts}


def release_deferred(conn, *, tenant_id: str, adapter,
                     email_adapter=None) -> list[dict]:
    """Drive every delivery whose HOLD HAS ELAPSED — the other half of the
    quiet-hours law, and the reason the first half is not a trap.

    **WITHOUT THIS, MAKING THE WIRE OBEY THE CLOCK CREATES A ROW NOTHING
    EVER PICKS UP.** `_drive_queued` now skips a row that is not yet due,
    and `resume_send` refuses any notice that is not `dispatching` — but
    `_activate` moves a notice to `notice_active` as soon as its DUE rows
    are driven, which is correct (a held notice really is in effect) and
    which locks the resume door behind the held rows. A hold that nothing
    can lift is not a hold: canon calls it exactly what it is — *"an
    indefinite visible hold is a drop with a dashboard entry, and this
    machine does not take that trade for anyone"*. My own witness found
    this by resuming twice; the cure for the first defect had quietly
    built the second one rung down.

    So this sweeper takes the notices the resume path may not: it works
    `notice_active` as well as `dispatching`, because by construction the
    held rows outlive activation.

    **IT ALSO TAKES THE NULL-CLOCK ROWS** (NULL = due now): a due row
    skipped as `unroutable` on an earlier pass — or left behind by a
    mid-loop freeze — outlives activation exactly like a held one, and
    the first version's `deferred_until IS NOT NULL` filter made such a
    row invisible to every path in the repo: `resume_send` refuses an
    active notice, `_drive_queued` never runs without a caller, and this
    scan looked away. The D3 door found it as a permanent strand.

    It NEVER lengthens a deferral and never re-defers — it only drives what
    is already due. 0075's guard would refuse a push-back in SQL anyway,
    but the worker must not attempt one, and a loop that re-defers on each
    pass is the shape that turns a clock into a hold forever.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        # Due rows only, and their notices' identities — one statement, so
        # a notice that activates between the scan and the drive cannot
        # strand its own rows a second time.
        cur.execute(
            # NULL genuinely means DUE NOW this time. `24482a8` claimed
            # this cure and deleted a REDUNDANT clause while
            # `deferred_until <= now()` — which NULL fails — sat one line
            # below; the RED-first witness this cure lacked now exists
            # and went red against that tree. Ordered by OLDEST DUE
            # FIRST (not by uuid): the longest-waiting notice releases
            # first, and the order is a fact a witness can arrange
            # rather than a die roll.
            "SELECT d.notice_id, n.card_id, "
            "       min(d.deferred_until) AS due_since "
            "FROM spine.delivery_projections d "
            "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
            "  AND n.notice_id = d.notice_id "
            "WHERE d.tenant_id = %s AND d.state = 'queued' "
            "  AND (d.deferred_until IS NULL OR d.deferred_until <= now()) "
            "  AND n.state IN ('dispatching','notice_active') "
            "GROUP BY d.notice_id, n.card_id "
            "ORDER BY due_since ASC NULLS FIRST, d.notice_id",
            (tenant_id,))
        due = [(n, c) for n, c, _ in cur.fetchall()]
    released = []
    for notice_id, card_id in due:
        # **Q-33: THE EPOCH MUST SURVIVE THE HOLD.** The fence ran hours
        # ago; the world may have moved — a revocation, a lowered cap, a
        # thrown freeze. Re-verify per notice, refuse LOUDLY-IN-THE-RETURN
        # and continue: one notice's stop order must not silence another
        # notice's morning release, and the rows stay queued because an
        # epoch refusal is recoverable, never an ending.
        try:
            counts = _drive_queued(conn, tenant_id=tenant_id,
                                   card_id=str(card_id),
                                   notice_id=str(notice_id),
                                   adapters={"sms": adapter,
                                             "email": email_adapter})
        except ApprovalRecordRefused as exc:
            # A legacy/mismatched record is still a standing queued duty.
            # Return its exact existing refusal and continue independent work;
            # do not remint, discard, or call it an epoch refusal. 0079's
            # delivery.release_refused names the epoch check specifically.
            # No domain mutation occurs here, so no new event is inferred.
            released.append({"notice_id": str(notice_id),
                             "record_refused": str(exc)})
            continue
        except EpochStale as exc:
            # The refusal — whether at the head or raised by `_move`
            # mid-drive (a freeze thrown between the check and a row, or
            # this sweep losing a CAS race to a concurrent driver) —
            # refuses THIS notice and never the whole sweep. And it is
            # written ONTO THE ROWS (`detail` is mutable; a same-state
            # UPDATE is lawful): a row refused every morning for a week
            # must not be byte-identical to one merely pending. The
            # sealed word for this fact awaits ratification (Q-34).
            with conn.transaction(), conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.delivery_projections SET detail = %s "
                    "WHERE tenant_id = %s AND notice_id = %s "
                    "AND state = 'queued'",
                    (f"release refused: {exc}", tenant_id,
                     str(notice_id)))
                # Q-34, ratified 2026-08-08: the refusal is SEALED, not
                # only row-detail'd — an operator asking "why didn't the
                # morning batch go?" gets a chain fact. The row-write and
                # the seal commit together (§5.7). The actor is the sweep
                # itself: no named human refused this — the epoch did, and
                # `_seal` stamps `_ACTOR` for that reason.
                #
                # A caller-supplied `_actor` USED TO SIT HERE and never
                # reached the chain: `_seal` spreads `{**payload, "_actor":
                # _ACTOR}`, so its own key wins and the seal always read
                # `notify.send`. Dead intent — deleted so the source says
                # what the record says. Nothing was misattributed (both were
                # `system_job`) and nothing pinned the unreachable ref;
                # `notify.send` is what `test_proof_chain.py:214` and
                # `test_console_ledger.py:550` pin.
                _seal(cur, tenant_id, str(card_id),
                      "delivery.release_refused",
                      {"notice_id": str(notice_id), "reason": str(exc)})
            released.append({"notice_id": str(notice_id),
                             "epoch_refused": str(exc)})
            continue
        # Same no-false-zeros rule as `resume_send`: ~~suppression was
        # recorded per person in the dispatch transaction and is NOT
        # re-derived here~~ — AMENDED 2026-09-02 (D-24 / F-22): CONSENT
        # is re-derived at the drive, per row, and `withheld` counts what
        # this release withheld; ~~a WITHDRAWAL is not~~ — and since arc
        # 5b the WITHDRAWAL is too (`_signed_audience`), counted in the
        # same `withheld`; `suppressed` (people, whole-notice) is still
        # omitted rather than reported as 0 by a pass that sees only
        # its due rows.
        released.append({"notice_id": str(notice_id), **counts})
    return released


def record_endpoint_suppression(cur, *, tenant_id: str, channel: str,
                                endpoint: str, suppressed: bool,
                                source: str) -> None:
    """THE ONE SUPPRESSION STORE'S ONE WRITE IDIOM (0081; founder ruling
    5, 2026-08-11: *"one store for one law"* — 0007's
    `endpoint_suppressions` is declared dead by 0090).

    SUPERSEDE-THEN-INSERT, and ONLY when the endpoint's state actually
    changes. The order is not a preference: the one-live partial index
    refuses the reverse, and the table is undeletable by design (a
    delivery may have relied on it), so a repeated STOP that
    re-superseded and re-inserted an identical row would grow unbounded,
    unremovable churn from an unauthenticated port. `suppressed IS
    DISTINCT FROM` writes the act exactly once until it changes.

    **A LIVE ROW STANDS EVEN WHEN A NEW SOURCE ARRIVES**, and that is the
    honest reading rather than a shortcut: an endpoint already stopped is
    not stopped harder by a second STOP, and re-sourcing it in place is
    the in-place rewrite 0081's supersession law exists to forbid. The
    first record of the stop is the one that holds.

    Extracted from `api/app.py`'s `_sms_consent`, which was the only
    writer until founder ruling 7 gave the ESP complaint the same
    treatment — one store, one law, and now one write idiom, so the two
    doors cannot drift apart in their spelling of it."""
    cur.execute(
        "UPDATE spine.channel_suppressions SET superseded_at = now() "
        "WHERE tenant_id = %s AND channel = %s AND endpoint = %s "
        "AND superseded_at IS NULL AND suppressed IS DISTINCT FROM %s",
        (tenant_id, channel, endpoint, suppressed))
    cur.execute(
        "SELECT 1 FROM spine.channel_suppressions WHERE tenant_id = %s "
        "AND channel = %s AND endpoint = %s AND superseded_at IS NULL",
        (tenant_id, channel, endpoint))
    if cur.fetchone() is None:
        cur.execute(
            "INSERT INTO spine.channel_suppressions (tenant_id, channel, "
            "endpoint, suppressed, source, as_of) "
            "VALUES (%s,%s,%s,%s,%s,now())",
            (tenant_id, channel, endpoint, suppressed, source))


#: THE PROVIDER'S ANSWER → THE RUNG IT GROUNDS: (channel, the provider's
#: word, the rung the row is ON) → the rung it moves TO. §5.6a's evidence
#: table (ARCHITECTURE.md:799) read as a state machine.
#:
#: **THE TWO WORDS ARE THE SAME ON BOTH CHANNELS AND PROVE DIFFERENT
#: THINGS, WHICH IS THE TABLE'S WHOLE POINT.** No status vocabulary is
#: invented here: `delivered`/`failed` are the ratified DLR words this
#: function has always taken, and the CHANNEL — read off the row, never
#: off the caller — decides the rung. On SMS a carrier's "delivered" is
#: the hand-off fact `carrier_delivered`. On EMAIL the same notification
#: is the recipient MX's SMTP 250, which canon puts at `gateway_accepted`
#: and calls the honest ceiling — *"accepted by their mail server"* — with
#: NOTHING above it, ever. The provider's own event names (SES's
#: `Delivery`/`Bounce`/`Complaint`) are translated at the webhook, where
#: the provider's shape belongs; `api/app.py` carries that map beside its
#: Twilio-shaped sibling.
#:
#: The three EMAIL moves are the three §5.6a licenses, and no more:
#:   * `dispatched → gateway_accepted` — the MX answered 250;
#:   * `dispatched → failed` — it bounced before any MX ever accepted it;
#:   * `gateway_accepted → failed` — the ASYNC bounce, which is what the
#:     table's *"(bounces demote)"* means: this record moves DOWN when
#:     the evidence does, or `gateway_accepted` would stand forever for a
#:     person nothing ever reached.
#: And one identity move, which is not a move at all: an MX answering
#: twice is one fact told twice (see the idempotence leg below).
#:
#: **AND `complaint` IS THE THIRD WORD, RULED 2026-08-11 (founder ruling
#: 7).** A complaint is not evidence about any mail server: it is the
#: RECIPIENT's own act — *"this is spam"* said to their provider instead
#: of to us — and the ruling honors it exactly like the STOP it is. Two
#: consequences, and the record makes both: the endpoint is suppressed in
#: `channel_suppressions` (source='complaint', the one store — founder
#: ruling 5), and the row lands `failed` down its own ratified edge. It
#: was refused BY NAME until this ruling, which was the honest posture
#: while the question was open and would be a silent drop the day it was
#: answered. The suppression is not a silence: the ratified Q-38 band
#: (safety_adjacent · urgent · critical) still overrides it at the mint,
#: exactly as it overrides a texted STOP — an opt-out governs the comfort
#: feature, never the life-safety one. **WITH ONE CLASS HELD OUT SINCE
#: R1 (2026-08-12): a `harm_correction` never rides the band through a
#: suppression** — see the mint's own comment. An apology is not an
#: evacuation, and the person it is owed to said stop.
#:
#: A triple absent from this table is REFUSED BY NAME. That is where a
#: bounce arriving after `carrier_delivered` dies: no such edge exists in
#: the schema either (0070's list), and a late contradiction to a
#: reported delivery is a recordability question nobody has ruled.
#:
#: **THE IDENTITY TRIPLES ARE LOAD-BEARING, NOT DECORATION (lens A's
#: F1).** A provider retries, and the retry reads a row already carrying
#: its answer: `to == state` takes the silent idempotent return below.
#: The duplicate DELIVERY had that key from the start; the duplicate
#: BOUNCE did not, so it fell through to the loud refusal and the
#: webhook logged that this bounce is NOT on the record — about a bounce
#: that is on the record, by this function's own hand. Noise on the one
#: line an operator reads to learn a provider is answering about sends we
#: do not have, arriving with every real SNS retry.
#: **THE SAME SHAPE IS STILL OPEN ON SMS AND IS DELIBERATELY NOT CLOSED
#: HERE:** ("sms","delivered","carrier_delivered") and
#: ("sms","failed","failed") are absent, so a duplicate carrier DLR takes
#: the loud refusal too. No door reaches it today — the SMS DLR path is
#: library-only, with no inbound route — so nothing is measured, and
#: widening a canon-derived table on a defect nobody has seen is how a
#: table stops meaning what §5.6a says. Docketed, not fixed by guess.
_DLR_MOVE = {
    ("sms", "delivered", "gateway_accepted"): "carrier_delivered",
    ("sms", "failed", "gateway_accepted"): "failed",
    ("email", "delivered", "dispatched"): "gateway_accepted",
    ("email", "delivered", "gateway_accepted"): "gateway_accepted",
    ("email", "failed", "dispatched"): "failed",
    ("email", "failed", "gateway_accepted"): "failed",
    ("email", "failed", "failed"): "failed",
    ("email", "complaint", "dispatched"): "failed",
    ("email", "complaint", "gateway_accepted"): "failed",
    ("email", "complaint", "failed"): "failed",
}

#: THE CHANNELS WHOSE COMPLAINT LAW IS RATIFIED — derived from the table
#: above so the SUPPRESSION can never outrun the MOVES. Founder ruling 7
#: is about an ESP complaint; `_dlr_row` finds a row by its provider ref
#: and does not care which door the event came through, so without this
#: an SMS receipt posted to the email webhook would stop a PHONE on a
#: ruling that never mentioned one — a consent act invented at an
#: unauthenticated port. A complaint on a channel with no ratified law
#: suppresses nothing and refuses loudly, which is what "unruled" means.
_COMPLAINT_CHANNELS = frozenset(
    channel for channel, status, _state in _DLR_MOVE if status == "complaint")

#: HOW MANY TIMES A LOST RACE IS RE-DECIDED before the record gives up.
#: Two provider events answering about one send settle in ONE extra pass
#: — the loser re-reads what the winner wrote and asks `_DLR_MOVE`
#: again. The bound is what stops a webhook thread from spinning under
#: pathological contention, and exhausting it is not a silent outcome:
#: the sentence raised there says the answer did NOT land.
_DLR_ATTEMPTS = 3


def _dlr_row(conn, *, tenant_id, provider_ref):
    """The ONE delivery a provider ref answers about, or the refusal that
    says why there is not one. Re-read on EVERY attempt: after a lost CAS
    the row is no longer what this thread read, and re-deciding against
    the stale read is exactly how a losing answer gets thrown away."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT d.delivery_id, n.card_id, d.notice_id, "
            "       d.recipient_ref, d.channel, d.state, d.endpoint "
            "FROM spine.delivery_projections d "
            "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
            "AND n.notice_id = d.notice_id "
            "WHERE d.tenant_id = %s AND d.receipt_ref = %s",
            (tenant_id, provider_ref))
        rows = cur.fetchall()
    if not rows:
        raise ValueError(
            f"no delivery carries ref {provider_ref!r} — "
            "a DLR for a send this record does not know is refused, "
            "never absorbed")
    if len(rows) > 1:
        # A receipt fills once and never moves (0071's law, schema-held),
        # so two rows answering to one ref is a provider or an ingestion
        # bug — and moving an arbitrary one of them would write a
        # provider's answer onto some other person's record.
        raise ValueError(
            f"{len(rows)} deliveries carry ref {provider_ref!r} — refusing "
            "to guess which person this answer is about")
    return rows[0]


def record_dlr(conn, *, tenant_id: str, provider_ref: str,
               status: str) -> None:
    """The PROVIDER's half (webhook-shaped): `delivered` or `failed` for a
    row that is still answerable, moved to the rung ITS OWN CHANNEL earns
    (`_DLR_MOVE`). Anything else refuses — an unknown status must never be
    guessed into a state, and a known one must never be guessed into the
    wrong channel's rung.

    **THIS FUNCTION WAS SMS-SHAPED IN EVERY JOINT AND TOOK EMAIL ANYWAY.**
    It hard-filtered `state='gateway_accepted'` and carried NO channel
    predicate, so an email "delivered" fed to it wrote `carrier_delivered`
    — a carrier hand-off fact on a channel with no carrier, one rung above
    the ceiling §5.6a states in the table's own last column — while an
    email row at its honest `dispatched` rung was invisible to it
    entirely. Both halves are cured by reading the channel off the row.

    **A HARD BOUNCE LANDS AT `failed` WITH ITS DETAIL AND WRITES NO
    SUPPRESSION — the interim posture, RE-RULED rather than inherited.**
    Founder ruling 6 (2026-08-11) settles the eventual policy — hard →
    failed + endpoint suppression, soft → failed + detail and retryable,
    no suppression, the diagnostic sealed with the row — and leaves the
    INTERIM exactly as it stands, because the hard-vs-soft evidence it
    turns on does not exist yet: `EmailEventIn` refuses extra fields by
    design and `bounceType` arrives with the real SES adapter at
    wire-gate 2c. So the record says the send FAILED and only that
    (detail 'dlr:failed'), and no address is retired on a guess.

    **A COMPLAINT IS THE OTHER ANSWER, AND IT LANDS (founder ruling 7,
    2026-08-11).** *"This is spam"* is not evidence about a mail server;
    it is the recipient's own STOP, said to a third party, and it is
    honored like one: the endpoint is suppressed in
    `channel_suppressions` (source='complaint' — ruling 5's one store)
    and the row moves to `failed` down its own ratified edge, detail
    'dlr:complaint' so the seal says WHICH fact ended it. A complaint and
    a hard bounce are different things about a person and the record does
    not blur them into one word. THE SUPPRESSION IS WRITTEN FIRST AND
    OUTSIDE THE MOVE'S CAS, deliberately: it is the consumer-protection
    half, it is idempotent by construction, and behind the identity
    return it would be LOST for the complaint that arrives after a
    bounce already parked the row at `failed`. THE BAND STILL OVERRIDES
    IT — Q-38 (ratified 2026-08-08): safety_adjacent, urgent and critical
    reach a suppressed endpoint anyway, so a complaint about a routine
    notice never silences an evacuation — EXCEPT for a `harm_correction`,
    which R1 (2026-08-12) holds out of the band entirely. And the port is still
    unauthenticated in the sandbox (SES/SNS signature = wire gate 2c),
    which this ruling makes worth restating: a spoofer who already knows
    a provider ref can now suppress that endpoint for ROUTINE mail. The
    band is why that is bounded, and the signature is why it ends.

    **A LOST CAS IS RE-DECIDED HERE, BECAUSE TWO PROVIDER EVENTS CAN
    CARRY DIFFERENT FACTS (the email re-door's F1-half).** A Delivery and
    a Bounce both read `dispatched`; the Delivery wins the CAS and the
    Bounce's `_move` refuses. Treating that refusal as a duplicate — the
    route's anti-oracle 200, correct when both racers carry the SAME word
    — STOPS the ESP's retries, so the bounce is gone forever and the row
    claims the recipient's mail server accepted a message that bounced.
    So the loser re-reads what the winner wrote and asks `_DLR_MOVE`
    again, bounded by `_DLR_ATTEMPTS`. Three outcomes, every one of them
    already law: the winner wrote OUR answer (identity — the idempotent
    return below), a lawful move still exists (the losing bounce lands
    `gateway_accepted → failed`, the ratified async-bounce edge), or the
    table has no key for the state the winner left (the loud refusal
    below, now saying so). Only exhaustion reaches the route's backstop
    — and it says, in the log, that the answer did not land. This is the
    RECORD's half, not the route's, so the SMS DLR path inherits it.

    **WHAT THE TWO SENTENCES ACTUALLY CARRY — the commit that shipped
    them claimed more than they say (lens A's F2, corrected here because
    the log cannot be).** That commit body reads *"both DLR sentences
    carry from → attempted → now-reads"*. They do not. Only the
    EXHAUSTION sentence can: it names the state it read, the rung it
    attempted, and what the row reads now. The REFUSAL sentence has no
    attempted rung to name — it is raised precisely because the table had
    no key, so nothing was ever attempted — and it carries the channel,
    the state the row reads NOW, and the provider's word, plus the tail
    clause naming ANOTHER PROVIDER EVENT when a race put it there. That
    is enough to tell a destroyed fact from a harmless duplicate, which
    was the point; it is not what the commit said."""
    if status not in ("delivered", "failed", "complaint"):
        raise ValueError(f"unknown DLR status {status!r} — refusing to "
                         "guess what the carrier meant")
    if status == "complaint":
        # **FOUNDER RULING 7's FIRST HALF, AND IT RUNS BEFORE THE MOVE.**
        # The suppression is the consequence the ruling is ABOUT; the
        # state move is bookkeeping beside it. Ordering it first is not
        # style: a complaint arriving after a bounce already parked the
        # row at `failed` takes the identity return below and never
        # reaches a line after it, so a suppression written there would
        # be silently dropped for exactly the person who asked hardest.
        # It is idempotent by construction (supersede-then-insert on
        # CHANGE only), so running it on every retry writes nothing new.
        _, _, _, _, channel, _, endpoint = _dlr_row(
            conn, tenant_id=tenant_id, provider_ref=provider_ref)
        if endpoint and channel in _COMPLAINT_CHANNELS:
            with conn.transaction(), conn.cursor() as cur:
                record_endpoint_suppression(
                    cur, tenant_id=tenant_id, channel=channel,
                    endpoint=endpoint, suppressed=True, source="complaint")
    lost = None
    for _ in range(_DLR_ATTEMPTS):
        (delivery_id, card_id, notice_id, recipient_ref, channel,
         state, _endpoint) = _dlr_row(conn, tenant_id=tenant_id,
                                      provider_ref=provider_ref)
        to = _DLR_MOVE.get((channel, status, state))
        if to is None:
            raise ValueError(
                f"a {channel!r} delivery at {state!r} has no lawful move "
                f"for a provider {status!r} — §5.6a licenses no such rung, "
                "and a late contradiction to a state already recorded is "
                "refused loudly rather than written over"
                + ("" if lost is None else
                   " — and ANOTHER PROVIDER EVENT put the row at "
                   f"{state!r} while this one was deciding, so this "
                   f"{status!r} is NOT on the record"))
        if to == state:
            # **IDEMPOTENT, AND THE REASON IS NOT TIDINESS.** ESPs retry,
            # and a same-state move is LAWFUL in the schema (`OLD.state =
            # NEW.state` returns NEW) — so without this line every retry
            # would rewrite the row and seal another
            # `delivery.state_changed`, handing anything that can reach
            # the webhook port an unbounded chain-append primitive.
            # `api/app.py` carries the same law twice already
            # (`_sms_consent`'s `IS DISTINCT FROM`, the notice page's
            # first-counted-fetch-only seal); this is the third door.
            # It is ALSO the whole answer for the racer that lost to
            # another event carrying the SAME word.
            return
        try:
            _move(conn, tenant_id=tenant_id, card_id=str(card_id),
                  delivery_id=delivery_id, expect=state, to=to,
                  detail=f"dlr:{status}")
        except EpochStale as exc:
            # THE ROW MOVED UNDER US — re-read and re-decide against what
            # the winner wrote. `_move`'s own sentence names a resumer or
            # a sweeper, which cannot be true here (neither can touch a
            # row at a DLR-answerable rung); the exhaustion sentence
            # below names who it really was.
            lost = exc
            continue
        break
    else:
        now = _dlr_row(conn, tenant_id=tenant_id,
                       provider_ref=provider_ref)[5]
        raise EpochStale(
            f"delivery {delivery_id!r} lost {_DLR_ATTEMPTS} races to "
            f"ANOTHER PROVIDER EVENT: {state!r} → attempted {to!r}, the "
            f"row now reads {now!r} — this {channel!r} {status!r} is NOT "
            "on the record") from lost
    if to == "carrier_delivered":
        # **THE CASCADE FINALLY CANCELS ITS FALLBACK (D3 docket d).** The
        # stagger holds the fallback channel behind the primary by the
        # policy window; if the primary is CONFIRMED delivered while the
        # fallback still waits, the person already has this notice and the
        # second copy is noise. A still-`queued` sibling of the same
        # (notice, recipient) is cancelled — withdrawn-not-sent, its
        # reason on the row (0077's edge), each cancellation sealed. A
        # sibling already at the wire (`sending`/`gateway_accepted`) is
        # NOT touched: its bytes may already be out, and canon's
        # duplicates-over-drops tolerates that — the cancel prevents a
        # send that has not happened, never unsends one that has.
        #
        # **KEYED ON THE RUNG REACHED, NOT ON THE WORD RECEIVED — AND
        # EMAIL DELIBERATELY DOES NOT REACH IT.** This test read
        # `status == "delivered"`, which the day email learned this
        # function would have silently extended the law: an MX 250 would
        # have cancelled a queued SMS. It must not. Canon's ceiling for
        # email is *"accepted by their mail server"* — not a person — and
        # the mailbox can still bounce afterwards, which is precisely why
        # the demote edge above exists. Cancelling on that evidence trades
        # a DUPLICATE (canon: a tolerated harm) for a possible DROP
        # (canon: *"this machine does not take that trade for anyone"*),
        # backwards. `carrier_delivered` is the only rung in the whole
        # table that means a network handed the message to the person's
        # own device, and it is the only one that may cancel.
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.delivery_projections SET "
                "state = 'endpoint_suppressed', "
                "detail = COALESCE(detail || ' — ', '') || %s, "
                "updated_at = now() "
                "WHERE tenant_id = %s AND notice_id = %s "
                "AND recipient_ref = %s AND channel <> %s "
                "AND state = 'queued' "
                "RETURNING delivery_id, channel",
                (f"cancelled: {channel} delivered first", tenant_id,
                 notice_id, recipient_ref, channel))
            for sib_id, sib_channel in cur.fetchall():
                # (the same dead caller-supplied `_actor` was deleted here —
                # `_seal`'s own `_ACTOR` has always won the spread, so the
                # chain reads `notify.send` and now the source does too.)
                _seal(cur, tenant_id, str(card_id),
                      "delivery.endpoint_suppressed",
                      {"notice_id": str(notice_id),
                       "member_ref": recipient_ref, "channel": sib_channel,
                       "why": "sibling_delivered"})


def mark_ambiguous(conn, *, tenant_id: str,
                   older_than_seconds: int) -> int:
    """Crash schedule (iii)'s recovery: rows STUCK in `sending` (the
    worker died between the wire and the record) sweep to
    `outcome_ambiguous`, each sealed. **The threshold is the operator's
    promise: `older_than_seconds` MUST exceed the adapter's slowest
    possible call**, or this steals a row whose provider may still
    answer. Returns the count swept."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT d.delivery_id, n.card_id FROM spine.delivery_projections d "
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


def continue_dispatching(conn, *, tenant_id: str, limit: int = 100) -> list[dict]:
    """Finish only activation-ready initial dispatches.

    release_deferred remains the regular worker's one queued-delivery driver.
    A completed release becomes eligible on the next beat. Sending-only and
    due-queued notices cannot consume this completion budget or starve a
    later ready notice. Their rows and responsibility remain unchanged.
    """
    _assert_connection_contract(conn)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError('Recovery batch size must be a positive integer.')
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT n.notice_id FROM spine.notices n WHERE n.tenant_id=%s "
            "AND n.state='dispatching' AND NOT EXISTS ("
            "SELECT 1 FROM spine.delivery_projections d WHERE d.tenant_id=n.tenant_id "
            "AND d.notice_id=n.notice_id AND (d.state='sending' OR "
            "(d.state='queued' AND (d.deferred_until IS NULL OR "
            "d.deferred_until<=clock_timestamp())))) "
            "ORDER BY n.created_at,n.notice_id LIMIT %s", (tenant_id, limit))
        notices=[str(row[0]) for row in cur.fetchall()]
    results=[]
    for notice_id in notices:
        try:
            activated=_activate(conn, tenant_id=tenant_id, notice_id=notice_id)
            results.append({'notice_id':notice_id, 'continued':
                            'notice_active' if activated else 'dispatching'})
        except (EpochStale, ValueError) as exc:
            results.append({'notice_id':notice_id, 'refused':str(exc)})
    return results


def _begin_delivery(conn, *, tenant_id, card_id, notice_id, delivery_id,
                    recipient_ref, endpoint, channel, traces):
    """One current authorization entry; the external call follows its commit.

    Notice -> delivery order matches notice endings. Supported freeze writers
    coordinate via their existing shared scope locks. The database transaction
    cannot make a later external provider call atomic with revocation: the
    committed entry is only a database preparation fact, not the required
    full wire fence. The remaining gap is an unfinished AC2/AC10 obligation.
    """
    from packages.spine.notify.freeze import lock_correction_freeze
    _assert_connection_contract(conn)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur,tenant_id)
        cur.execute('SELECT notice_id FROM spine.notices WHERE tenant_id=%s '
                    'AND notice_id=%s FOR SHARE',(tenant_id,notice_id))
        if cur.fetchone() is None:
            raise EpochStale('The notice is unavailable at delivery entry.')
        cur.execute('SELECT state,notice_id,recipient_ref,channel,endpoint FROM '
                    'spine.delivery_projections WHERE tenant_id=%s AND delivery_id=%s '
                    'FOR UPDATE',(tenant_id,delivery_id))
        row=cur.fetchone()
        if (row is None or row[0]!='queued' or str(row[1])!=str(notice_id)
                or row[2:]!=(recipient_ref,channel,endpoint)):
            raise EpochStale('The delivery changed before this attempt entered.')
        lock_correction_freeze(cur,tenant_id)
        # Fresh statements AFTER every blocking lock above. Reuse the live
        # hold reading rather than invent another token/expiry/cap policy.
        _verify_hold_epoch(conn,tenant_id=tenant_id,notice_id=notice_id)
        cur.execute('SELECT urgency,safety_adjacent,harm_correction FROM spine.notices '
                    'WHERE tenant_id=%s AND notice_id=%s',(tenant_id,notice_id))
        urgency,safety_adjacent,harm_correction=cur.fetchone()
        _,_,withdrawn=_signed_audience(cur,tenant_id=tenant_id,traces=traces)
        consent=_consent_why(cur,tenant_id=tenant_id,
                            legs=[(recipient_ref,channel,endpoint)],
                            urgency=urgency,safety_adjacent=safety_adjacent,
                            harm_correction=harm_correction,withdrawn=set(withdrawn))
        _,why=consent[(recipient_ref,channel)]
        if why is not None:
            cur.execute("UPDATE spine.delivery_projections SET state='endpoint_suppressed',"
                        "detail=%s,updated_at=clock_timestamp() WHERE tenant_id=%s "
                        "AND delivery_id=%s AND state='queued'",(why,tenant_id,delivery_id))
            if cur.rowcount!=1:
                raise EpochStale('The delivery changed before its withholding was recorded.')
            _seal(cur,tenant_id,card_id,'delivery.endpoint_suppressed',
                  {'notice_id':str(notice_id),'member_ref':recipient_ref,
                   'channel':channel,'why':why})
            return why
        _move(conn,tenant_id=tenant_id,card_id=card_id,delivery_id=delivery_id,
              expect='queued',to='sending')
        return None


def _reconcile_dispatch_receipt(conn, *, tenant_id: str, outbox_id: str):
    """Consume one exact producer-bound fold outcome; preserve blocked work."""
    from packages.spine.store.fold_receipts import FoldBinding, resolve_fold_receipt
    _assert_connection_contract(conn)
    # No child or parent write lock follows this outbox lock. Reads below
    # concern immutable proof and the current recorded lifecycle only.
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT payload_ref,claimed_epoch FROM spine.outbox WHERE tenant_id=%s "
            "AND outbox_id=%s AND state='executed' FOR UPDATE SKIP LOCKED",
            (tenant_id, outbox_id))
        row = cur.fetchone()
        if row is None:
            return
        payload, epoch = row
        reference = payload.get('dispatch_preparation') if isinstance(payload, dict) else None
        available = isinstance(reference, dict) and set(reference) == {
            'format', 'staging_id', 'card_id', 'notice_id', 'approval_id'}
        if available:
            try:
                available = (
                    reference['format'] == 'dispatch-preparation/v1'
                    and all(isinstance(reference[k], str)
                            and str(uuid.UUID(reference[k])) == reference[k]
                            for k in ('staging_id', 'card_id', 'notice_id', 'approval_id'))
                    and isinstance(payload.get('notice_id'), str)
                    and str(uuid.UUID(payload['notice_id'])) == reference['notice_id']
                    and isinstance(epoch, dict)
                    and isinstance(epoch.get('approval'), dict)
                    and epoch['approval'].get('approval_id') == reference['approval_id'])
            except (ValueError, TypeError):
                available = False
        if not available:
            return {'outbox_id': outbox_id, 'proof': 'unavailable'}
        binding = FoldBinding(reference['staging_id'], reference['card_id'],
                              'notice.dispatched', dict(_ACTOR))
        outcome = resolve_fold_receipt(conn, tenant_id=tenant_id, binding=binding)
        if outcome['status'] != 'sealed':
            return {'outbox_id': outbox_id, 'proof': outcome['status']}
        # A sibling notice may share card/actor/literal. It cannot supply
        # this producer's outbox/notice/approval identity, even after folding.
        cur.execute(
            'SELECT e.payload,n.state,n.approval_id,n.card_id FROM spine.events e '
            'LEFT JOIN spine.notices n ON n.tenant_id=e.tenant_id AND n.notice_id=%s '
            'WHERE e.tenant_id=%s AND e.event_id=%s',
            (reference['notice_id'], tenant_id, outcome['event_id']))
        evidence = cur.fetchone()
        if (evidence is None or not isinstance(evidence[0], dict)
                or evidence[0].get('notice_id') != reference['notice_id']
                or evidence[0].get('dispatch_outbox_id') != outbox_id
                or evidence[0].get('approval_id') != reference['approval_id']
                or str(evidence[2]) != reference['approval_id']
                or str(evidence[3]) != reference['card_id']):
            return {'outbox_id': outbox_id, 'proof': 'unavailable'}
        cur.execute(
            "SELECT EXISTS (SELECT 1 FROM spine.delivery_projections "
            "WHERE tenant_id=%s AND notice_id=%s AND state IN "
            "('queued','sending','outcome_ambiguous'))",
            (tenant_id, reference['notice_id']))
        unfinished = cur.fetchone()[0]
        if evidence[1] not in ('notice_active', 'notice_resolved', 'expired') or unfinished:
            return {'outbox_id': outbox_id, 'proof': 'sealed', 'handoff': 'incomplete'}
        cur.execute(
            "UPDATE spine.outbox SET state='acknowledged' WHERE tenant_id=%s "
            "AND outbox_id=%s AND state='executed'", (tenant_id, outbox_id))
        return {'outbox_id': outbox_id, 'proof': 'sealed', 'handoff': 'acknowledged'}


def reconcile_dispatch_receipts(conn, *, tenant_id: str, limit: int = 100) -> dict:
    """Progress past blocked history, without calling it acknowledged.

    Keyset pages use an entry ordering watermark. No cursor is persisted and
    no blocked operation is changed. limit bounds successful acknowledgments,
    not scanned work or runtime; late concurrent entries can wait for another
    sweep. Every selected row contributes exactly one observed category.
    Memory holds at most one 100-row page and limit acknowledged identities.
    These are initial-work facts, never delivery/read/protective completion.
    """
    _assert_connection_contract(conn)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError('Recovery batch size must be a positive integer.')
    result={'scanned':0, 'not_acquired':0, 'pending':0, 'quarantined':0,
            'unavailable':0, 'incomplete':0, 'acknowledged':0,
            'acknowledged_outbox_ids':[]}
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT created_at,outbox_id FROM spine.outbox WHERE tenant_id=%s "
                    "AND side_effect_type='notice.dispatch' AND state='executed' "
                    "ORDER BY created_at DESC,outbox_id DESC LIMIT 1", (tenant_id,))
        watermark=cur.fetchone()
    if watermark is None:
        return result
    cursor=None
    while result['acknowledged'] < limit:
        query=("SELECT created_at,outbox_id FROM spine.outbox WHERE tenant_id=%s "
               "AND side_effect_type='notice.dispatch' AND state='executed' "
               "AND (created_at,outbox_id)<=(%s,%s)")
        params=[tenant_id,*watermark]
        if cursor is not None:
            query += " AND (created_at,outbox_id)>(%s,%s)"
            params.extend(cursor)
        query += " ORDER BY created_at,outbox_id LIMIT 100"
        with conn.cursor() as cur:
            cur.execute(query,params)
            page=cur.fetchall()
        if not page:
            break
        for created_at,outbox_id in page:
            cursor=(created_at,outbox_id)
            result['scanned'] += 1
            outcome=_reconcile_dispatch_receipt(conn, tenant_id=tenant_id,
                                                outbox_id=str(outbox_id))
            if outcome is None:
                category='not_acquired'
            elif outcome['proof']=='sealed':
                category=('acknowledged' if outcome['handoff']=='acknowledged'
                          else 'incomplete')
            else:
                category=outcome['proof']
            result[category] += 1
            if category=='acknowledged':
                result['acknowledged_outbox_ids'].append(str(outbox_id))
                if result['acknowledged']==limit:
                    break
    return result


def dispatch_recovery_debt(conn, *, tenant_id: str) -> dict:
    """Aggregate unfinished responsibility, not a claim it is recovered.

    No operator task, page, retry threshold, provider lookup, or legacy send
    evidence is fabricated by this read. A visible count is not that cure.
    """
    _assert_connection_contract(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur,tenant_id)
        cur.execute("SELECT count(*) FILTER (WHERE state='sending'),"
                    "count(*) FILTER (WHERE state='outcome_ambiguous') "
                    "FROM spine.delivery_projections WHERE tenant_id=%s",(tenant_id,))
        sending,ambiguous=cur.fetchone()
        cur.execute("SELECT count(*) FROM spine.outbox WHERE tenant_id=%s "
                    "AND side_effect_type='notice.dispatch' AND state='executed' "
                    "AND NOT payload_ref ? 'dispatch_preparation'",(tenant_id,))
        unbound=cur.fetchone()[0]
    return {'sending':sending,'outcome_ambiguous':ambiguous,
            'executed_without_preparation_binding':unbound,
            'ambiguity_reconciliation':'unqualified',
            'poison_retry_and_paging':'unimplemented'}
