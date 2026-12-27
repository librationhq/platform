"""The work order in OUR OWN store — §5.3's projection, run whole.

For a Phase-1 campus there is no CMMS: this store IS the system of
record, and the projection lifecycle runs against it with the same
states and the same seals a CMMS campus would produce — proof never
forks. Every state move and its `workorder.*` seal share one
transaction (§5.7's pattern, proven live by `route/apply.py`): the row
moves and the record says so, or neither happens.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import re
from dataclasses import asdict
from types import MappingProxyType

import psycopg

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _TX_IDLE = None
    _TX_INTRANS = None

from packages.spine.console.ledger import actor_is_implicated_cur
from packages.spine.reasons import (
    has_visible_character,
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.route.apply import _actor, _card_is_elevated, commit_action
from packages.spine.tenancy import assert_session_tenant
from packages.spine.verification import walk_facts
from packages.spine.workorder.contract import (
    CONTRACT_VERSION, Created, CreateRequest, PollResult, RedactedPacketView,
    DIVERGENT_STATUS, FOREIGN_STATUS, POLLABLE_STATES, Refused,
    _is_sealed_instance, _verify_redacted_packet,
    idempotency_key, is_name_shaped)

_SURROGATE_OR_NUL_RE = re.compile(r"[\x00\ud800-\udfff]")


@contextlib.contextmanager
def _read_only_tx(conn):
    """Wrap read-only queries on `autocommit=False, IDLE` connections inside
    `with conn.transaction(): SET TRANSACTION READ ONLY` so no read or
    pre-validation refusal leaks `IDLE -> INTRANS`."""
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if tx_status is None or _TX_IDLE is None:
        yield
        return
    if tx_status == _TX_IDLE:
        if getattr(conn, "autocommit", False):
            yield
            return
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SET TRANSACTION READ ONLY")
            yield
        return
    if tx_status == _TX_INTRANS:
        yield
        return
    raise RuntimeError(
        f"workorder read refused: connection transaction_status is "
        f"{tx_status!r} (expected IDLE or INTRANS)"
    )


def _require_exact_text(value: object, *, field: str, allow_empty: bool = False) -> str:
    if type(value) is not str:
        raise ValueError(f"{field} must be an exact str")
    if not allow_empty and not value:
        raise ValueError(f"{field} must be non-empty")
    if _SURROGATE_OR_NUL_RE.search(value) is not None:
        raise ValueError(f"{field} must not contain NUL bytes or lone surrogates")
    return value


def compose_packet(conn, *, tenant_id: str, card_id: str) -> RedactedPacketView:
    """Compose the redacted view from the RECORD — never from raw
    content.

    Sources, all of them shield-safe by construction: the sealed
    `route.*` payload (entities, graph release) — the WALK's seal, read by
    `verification.py::walk_facts`, never the newest routing seal, which
    after a human's override is the override's and carries none of the
    walk's facts (issue 1094) — and the reports'
    NON-content columns (priority, received_at, count). `reporter_ref`
    and `content_text` are never selected — and the byte witnesses
    prove the composed packet carries neither even when both hold
    distinctive values.

    **ELEVATED COMPOSES THE MINIMAL FORM** (§5.3's W6-2/W7-2
    tightening): locations + priority only. Count, provenance and
    clock are withheld — on an elevated card even metadata narrates,
    and the §5.0(iii) TIMING half of that law is a wire-cadence
    behavior that lands with the live adapter (declared not-landing in
    G-17's scope; the shield witness names it).

    Elevation is CARD-scoped through the same aggregation 0038's gate
    uses — one shared reader, not a second opinion."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_only_tx(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            card_id = require_canonical_uuid(card_id, field="card_id")
        elevated = _card_is_elevated(conn, tenant_id, card_id)
        with conn.cursor() as cur:
            walk = walk_facts(cur, tenant_id, card_id)
            cur.execute(
                "SELECT to_char(min(received_at) AT TIME ZONE 'UTC', "
                "        'YYYY-MM-DD\"T\"HH24:MI:SS\"Z\"'), count(*), "
                "       min(CASE intake_priority "
                "           WHEN 'tripwire_lexicon' THEN 0 "
                "           WHEN 'lep_low_confidence' THEN 1 ELSE 2 END) "
                "FROM spine.reports WHERE tenant_id = %s AND card_id = %s",
                (tenant_id, card_id))
            received_at, count, rank = cur.fetchone()
    # **FORMATTED EXPLICITLY, never rendered.** This read
    # `min(received_at)::text` and validated the result against a
    # pattern, so composability depended on the session's `DateStyle`:
    # a rider crashed it under three of the four standard settings.
    #
    # **MY FIRST CURE ONLY MOVED THE CRASH, and running it is what
    # showed me.** Selecting the raw `timestamptz` and formatting in
    # Python takes the GUC out of MY code and hands it to the driver —
    # psycopg refuses outright to parse a timestamptz under
    # `SQL, DMY` (`NotImplementedError`). A guard that relocates a
    # failure has not removed it. `to_char` at an explicit zone is
    # deterministic under every DateStyle and returns text, so neither
    # the GUC nor the driver's parser is in the path at all.
    priority = {0: "tripwire_lexicon", 1: "lep_low_confidence",
                2: "normal"}.get(rank)
    # **A LOCATION IS A PLACE THE RELEASE CONTAINS. Nothing else.**
    #
    # `reached` is exactly that set — `_partition_known` computed it by
    # asking `graph.nodes` which named entities the release in force
    # actually holds. `unknown_entities` is its complement: caller
    # tokens that resolved to NOTHING, which is precisely why raw
    # report text ends up there.
    #
    # My first cure let ref-SHAPED unknowns through, reasoning that an
    # operator needs to know which asset was missing. A rider destroyed
    # it: `rowan-hale-said-the-west-door-was-propped-open-at-2am` is
    # ref-shaped by any pattern that admits `asset-opener-aspen-w`.
    # **The alphabet was narrowed; the class was not.** So no unknown
    # crosses. The operator still learns that something unrecognised
    # was reported — `unresolved_count` is an integer, and an integer
    # cannot carry a name — and learns WHAT it was from the card,
    # inside the shield, where reporter-adjacent text belongs.
    unresolved = len(walk.unknown_entities or []) if walk else 0
    locations = tuple(walk.reached) if walk else ()
    if elevated:
        # 0-or-1: WHETHER anything was unrecognised, never how much.
        # `report_count` is withheld here because even metadata
        # narrates, and a tally of what a report named is that same
        # metadata — a rider caught this widening while its sibling
        # stayed withheld.
        return RedactedPacketView(
            card_id=card_id, locations=locations, priority=priority,
            received_at=None, report_count=None, graph_release=None,
            elevated=True, unresolved_count=min(unresolved, 1))
    return RedactedPacketView(
        card_id=card_id, locations=locations, priority=priority,
        received_at=received_at, report_count=count,
        graph_release=walk.graph_release if walk else None, elevated=False,
        unresolved_count=unresolved)


def packet_sha256(packet: RedactedPacketView) -> str:
    _verify_redacted_packet(packet)
    return hashlib.sha256(
        json.dumps(asdict(packet), sort_keys=True).encode()).hexdigest()


def _refuse_a_foreign_contract(request: CreateRequest) -> None:
    """**AN ACCEPTED-AND-IGNORED PARAMETER IS A LIE IN A SIGNATURE** —
    a door's Finding E. `CreateRequest` carried `contract_version` and
    no implementation ever read it, teaching every caller that the
    field mattered when nothing checked it. A version the port does not
    speak is a caller error, not an operational outcome, so it is loud
    rather than a typed refusal: a `Refused` would invite a retry loop
    against a port that can never accept."""
    if type(request) is not CreateRequest:
        raise ValueError(
            "request must be an exact CreateRequest, not a subclass or "
            "unrecognized type")
    if not _is_sealed_instance(request, CreateRequest):
        raise ValueError(
            "request was not constructed through CreateRequest.__init__")
    try:
        contract_version = object.__getattribute__(request, "contract_version")
        key = object.__getattribute__(request, "idempotency_key")
        packet = object.__getattribute__(request, "packet")
    except AttributeError as exc:
        raise ValueError(
            "request is missing a required CreateRequest attribute"
        ) from exc
    if type(contract_version) is not str:
        raise ValueError(
            f"this port speaks {CONTRACT_VERSION!r}; "
            f"request.contract_version must be an exact str, got "
            f"{type(contract_version).__name__}")
    if contract_version != CONTRACT_VERSION:
        raise ValueError(
            f"this port speaks {CONTRACT_VERSION!r}; the request "
            f"declares {contract_version!r}. A packet composed "
            "under a different contract may mean different things field "
            "for field, and guessing which is how a wire starts lying")
    _require_exact_text(key, field="idempotency_key")
    _verify_redacted_packet(packet)


def _seal(cur, tenant_id, card_id, literal, payload):
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload) VALUES (%s, %s, %s, %s)",
        (tenant_id, card_id, literal, json.dumps(payload)))


def _move(conn, *, tenant_id, wo_id, card_id, expect, to, literal, payload):
    """One state move + its seal, one transaction, CAS on the expected
    state — a concurrent mover makes this fail loudly rather than
    write over whatever it was doing.

    `expect` is a state, or a tuple of the states this arc may LAWFULLY
    depart from. **It is never "whatever the row happens to say."** A
    door found `record_poll` passing the state it had just read, which
    turns a state-machine guard into "move it from wherever it is" and
    resurrected a `closed` work order back into the per-card lease.
    Every other caller passed a literal; now every caller must."""
    sources = (expect,) if isinstance(expect, str) else tuple(expect)
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "UPDATE spine.work_orders SET state = %s, "
                "updated_at = now() WHERE tenant_id = %s AND wo_id = %s "
                "AND state = ANY(%s)", (to, tenant_id, wo_id, list(sources)))
            if cur.rowcount != 1:
                raise ValueError(
                    f"work order {wo_id} was not in {sources!r}: something "
                    "else moved it, and this path must not write over "
                    "whatever that was")
            _seal(cur, tenant_id, card_id, literal, payload)


def draft_work_order(conn, *, tenant_id: str, card_id: str,
                     port, refuse_elevated: bool = False
                     ) -> tuple[str, Created | Refused] | Refused:
    """Draft under the LEASE, then offer the packet to the port.

    Returns ``(wo_id, port_outcome)`` — or a bare ``Refused(in_flight)``
    when the lease already has a live holder for this card, or a bare
    ``Refused(elevated_withheld)`` when ``refuse_elevated=True`` and any
    report on the card has ``shield_level = 'elevated'`` under the card's
    ``FOR SHARE`` lock (founder ruling 75).

    THE LEASE IS THE SCHEMA (0040): the partial unique index makes the
    INSERT simultaneously the pre-write search and the lease
    acquisition. 100 concurrent callers on one correlation key produce
    exactly one row and 99 of these refusals — AC-10's founder leg,
    proven in `test_workorder.py` at the full floor number.

    THE SHIELD CHECK AND PACKET COMPOSITION SHARE THE INSERT TRANSACTION
    UNDER ``spine.cards FOR SHARE`` (issue #2357): a concurrent promotion
    to ``shield_level = 'elevated'`` serializes against the card lock
    before any report read, packet composition, or lease INSERT runs, and
    the lock is released at commit before ``port.create`` is called.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                if type(refuse_elevated) is not bool:
                    raise TypeError("refuse_elevated must be an exact bool")
                card_id = require_canonical_uuid(card_id, field="card_id")
                cur.execute(
                    "SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                    "AND card_id = %s FOR SHARE",
                    (tenant_id, card_id))
                if cur.fetchone() is None:
                    raise ValueError(f"no card {card_id}")
                cur.execute(
                    "SELECT bool_or(shield_level = 'elevated') "
                    "FROM spine.reports "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (tenant_id, card_id))
                elevated_row = cur.fetchone()
                if refuse_elevated and bool(elevated_row and elevated_row[0]):
                    return Refused(cause="elevated_withheld")
            packet = _verify_redacted_packet(
                compose_packet(conn, tenant_id=tenant_id, card_id=card_id)
            )
            if refuse_elevated and packet.elevated:
                return Refused(cause="elevated_withheld")
            sha = packet_sha256(packet)
            with conn.cursor() as cur:
                # The GENERATION is read inside the inserting
                # transaction: the count of this card's CLOSED work
                # orders. Concurrent racers read the same count and
                # mint the same key — and then the lease admits one.
                cur.execute(
                    "SELECT count(*) FROM spine.work_orders WHERE "
                    "tenant_id = %s AND card_id = %s AND state = 'closed'",
                    (tenant_id, card_id))
                key = idempotency_key(tenant_id, card_id,
                                      generation=cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO spine.work_orders (tenant_id, card_id, "
                    "idempotency_key, packet_sha256) VALUES (%s, %s, %s, %s) "
                    "RETURNING wo_id", (tenant_id, card_id, key, sha))
                wo_id = str(cur.fetchone()[0])
                _seal(cur, tenant_id, card_id, "workorder.drafted", {
                    "wo_id": wo_id, "packet_sha256": sha,
                    "idempotency_key": key,
                    "contract_version": CONTRACT_VERSION,
                    "elevated_minimal": packet.elevated,
                    "absent_fields": list(packet.absent_fields),
                    **_actor("workorder.draft"),
                })
    except psycopg.errors.UniqueViolation:
        # The lease refused a second writer. Typed, never silent —
        # and never a crash: a refusal is an OUTCOME of this contract.
        # (The key is recomputed for the refusal: the loser's aborted
        # transaction owns nothing.)
        with _read_only_tx(conn):
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                cur.execute(
                    "SELECT count(*) FROM spine.work_orders WHERE "
                    "tenant_id = %s AND card_id = %s AND state = 'closed'",
                    (tenant_id, card_id))
                gen = cur.fetchone()[0]
        return Refused(cause="in_flight",
                       idempotency_key=idempotency_key(
                           tenant_id, card_id, generation=gen))

    raw_outcome = port.create(CreateRequest(idempotency_key=key, packet=packet))
    created_ref: str | None = None
    if type(raw_outcome) is Created:
        if _is_sealed_instance(raw_outcome, Created):
            try:
                raw_their_ref = object.__getattribute__(raw_outcome, "their_ref")
            except AttributeError:
                raw_their_ref = None
            if type(raw_their_ref) is str and is_name_shaped(raw_their_ref):
                created_ref = raw_their_ref
                outcome: Created | Refused = Created(their_ref=created_ref)
            else:
                # **THE FILTER WAS ON THE TRUSTED HALF.** `record_manual_entry`
                # checked the id a human types; this path wrote whatever a PORT
                # answered with, straight into the store and the seal. A rider
                # returned `Created(their_ref="Rowan Hale said the west door was
                # propped, call 555-0164")` from a contract-conformant port and
                # watched it land in both — in the cure whose own comment says
                # `their_ref` is "precisely the field a Phase-2 wire polls on".
                # A foreign system is the LESS trusted of the two, not the more.
                # **A TYPED REFUSAL, NOT A CRASH** — the module's own ratio
                # (`_refuse_a_foreign_contract`): a caller error is loud, an
                # operational outcome is a refusal. A foreign system answering
                # badly is an operational outcome, and raising here left the
                # draft row committed, the card's lease HELD, and no
                # `sync_degraded` seal — the outage invisible in the record and
                # the card recoverable only by an explicit abandonment.
                outcome = Refused(cause="their_ref_not_a_name",
                                  packet_sha256=sha, idempotency_key=key)
        else:
            outcome = Refused(cause="port_outcome_invalid",
                              packet_sha256=sha, idempotency_key=key)
    elif type(raw_outcome) is Refused:
        if _is_sealed_instance(raw_outcome, Refused):
            try:
                raw_cause = object.__getattribute__(raw_outcome, "cause")
            except AttributeError:
                raw_cause = None
            safe_cause = (
                raw_cause
                if (type(raw_cause) is str and is_name_shaped(raw_cause))
                else "port_refused_unvalidated"
            )
            outcome = Refused(cause=safe_cause,
                              packet_sha256=sha, idempotency_key=key)
        else:
            outcome = Refused(cause="port_outcome_invalid",
                              packet_sha256=sha, idempotency_key=key)
    else:
        outcome = Refused(cause="port_outcome_invalid",
                          packet_sha256=sha, idempotency_key=key)

    if created_ref is not None:
        _move(conn, tenant_id=tenant_id, wo_id=wo_id, card_id=card_id,
              expect="draft", to="pushed", literal="workorder.pushed",
              payload={"wo_id": wo_id, "idempotency_key": key,
                       "packet_sha256": sha, **_actor("workorder.push")})
        with conn.transaction():
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                cur.execute(
                    "UPDATE spine.work_orders SET state = 'linked', "
                    "their_ref = %s, updated_at = now() WHERE tenant_id = %s "
                    "AND wo_id = %s AND state = 'pushed'",
                    (created_ref, tenant_id, wo_id))
                if cur.rowcount != 1:
                    raise ValueError(
                        f"work order {wo_id} left 'pushed' before linking")
                _seal(cur, tenant_id, card_id, "workorder.linked", {
                    "wo_id": wo_id, "their_ref": created_ref,
                    **_actor("workorder.link")})
    else:
        # **THE WIRE DID NOT CONVEY, AND THE RECORD SAYS SO.** The
        # closed vocabulary has no `push_failed` literal; the outage
        # seals `workorder.sync_degraded` with its cause — the
        # interpretive choice stated in the ledger. The row's state IS
        # `push_failed` (visible, never silent), and past the retry
        # budget the manual-entry packet is the never-decommissioned
        # path (§5.3).
        _move(conn, tenant_id=tenant_id, wo_id=wo_id, card_id=card_id,
              expect="draft", to="push_failed",
              literal="workorder.sync_degraded",
              payload={"wo_id": wo_id, "cause": outcome.cause,
                       "packet_sha256": sha,
                       "idempotency_key": key,
                       "manual_entry_available": True,
                       **_actor("workorder.push")})
    return wo_id, outcome


def _walk_to_work_done(conn, tenant_id, card_id, tracks) -> None:
    """§5.4's `closed → work_done` edge and the walk-through from
    `acknowledged` — ONE copy, ridden by THEIR close (`record_poll`) and,
    since F-008 (A), by OUR close typed `done` (`close_work_order`). The
    caller holds the card lock and passes the tuple it read under it;
    each CAS re-asserts the tuple the previous one wrote. Both edges are
    INTERNAL, so the caller's `workorder.closed` seal is the whole
    record — `work_done` and nothing past it, never a `verification.*`
    word. Any other tuple (nobody acknowledged, off an active base) is
    left alone."""
    if tracks not in (("active", "acknowledged"), ("active", "in_progress")):
        return
    if tracks[1] == "acknowledged":
        commit_action(conn, tenant_id, card_id, "resolve_start", None,
                      expect_base="active", expect_resolve="acknowledged")
    commit_action(conn, tenant_id, card_id, "resolve_work_done", None,
                  expect_base="active", expect_resolve="in_progress")


def record_poll(conn, *, tenant_id: str, wo_id: str,
                result: PollResult) -> str:
    """§5.3's POLL-TO-TRACK, as far as Phase 1 can honestly take it.

    **THE FEED IS ABSENT AND THAT IS DECLARED, NOT HIDDEN.** Nothing in
    this phase polls anything: the bulk-change damper, the unlinked-WO
    reverse scan, and real divergence detection all need a foreign
    system that moves, and G-17's scope entry names them not-landing.
    What lands is what the scope entry says lands — the conflict matrix
    as data and the path that SEALS a divergence — driven by a
    `PollResult` the caller supplies. When Phase 2 wires a tracker, it
    calls this; nothing else changes.

    **THEIR RECORD WINS WORK-ORDER FIELDS; THE CARD OWNS ITS OWN
    TRACKS** (`CONFLICT_MATRIX`). So a foreign status moves the
    PROJECTION ~~and never the card~~ **and, by ~~exactly ONE edge~~
    the resolve track's own edges (arcs 2 and 3 of the back half,
    2026-09-02), the card's resolve track**: §5.4
    lets a CMMS `closed` advance the resolve track to `work_done` ONLY
    — and one edge before it, by the same mechanism, a foreign
    `in_progress` recorded for a card at `('active', 'acknowledged')`
    fires §5.9's `resolve_start` (`acknowledged → in_progress`) through
    the statespec's engine (`route/apply.py::commit_action`), in the
    SAME transaction as the `workorder.status_changed` seal it rides —
    `resolve_start` is INTERNAL and seals nothing itself. Any other
    tuple is left alone: a card nobody has acknowledged has no edge to
    take, and `assign/store.py::acknowledge` takes it when the ack
    arrives after this status did. **The card lock is taken ONCE, FOR
    UPDATE, as the transaction's first act** (arc 1's lock law; a
    later, stronger read is a lock upgrade and a door drove that shape
    into a deadlock). ~~A foreign `closed` still moves the projection
    only — `resolve_work_done` has no caller, and this path does not
    walk a card through `in_progress` on the way to it; that is the
    next arc's question, named here.~~ **A foreign `closed` (arc 3)
    recorded for a card at `('active', 'in_progress')` fires
    `resolve_work_done` (`in_progress → work_done`) in the same
    transaction as the `workorder.closed` seal — `work_done` ONLY,
    never `verified_resolved`: verification is the card's own, and
    ~~`resolve_verified` has no caller~~ **`resolve_verified` is fired by
    `verification.py::attest_verification` (arc 4a, 2026-09-02) — a named
    operator's attestation, never this projection**. Recorded for a card at
    `('active', 'acknowledged')` — a fast job that closed between
    polls, no `in_progress` ever polled — it walks through:
    `resolve_start`, then `resolve_work_done`, each guard holding in
    sequence, both INTERNAL; a closed projection over a card left at
    `acknowledged` would be a promise the code does not keep. At
    `owner_assigned` (nobody acknowledged) or off an active base the
    projection closes and the track does not move. ~~Our OWN close
    (`close_work_order`) fires nothing — determined, not defaulted;
    its docstring says why.~~ **Our OWN close fires the same walk when
    its typed cause is `done`, and nothing otherwise — F-008 (A), ruled
    2026-09-02; both ride `_walk_to_work_done`.** ~~This function does
    not touch `spine.cards`, and a witness asserts that.~~ Impact, notification
    and verification stay the card's own, and a witness asserts that.

    Divergence — canceled, merged, reassigned — does not sync at all.
    It seals `workorder.conflict_detected` and leaves the projection
    where it stands, because "their record won" is a rule about
    FIELDS, not a licence for a foreign system to decide that a card
    nobody is working on is finished."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    conflict_reason: str | None = None
    unchanged = False
    with _read_only_tx(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            wo_id = require_canonical_uuid(wo_id, field="wo_id")
            if (type(result) is not PollResult
                    or not _is_sealed_instance(result, PollResult)):
                raise ValueError("result must be an exact PollResult")
            try:
                polled_status = object.__getattribute__(result, "status")
                polled_ref = object.__getattribute__(result, "their_ref")
                polled_assignee = object.__getattribute__(result, "assignee")
            except AttributeError as exc:
                raise ValueError(
                    "result is missing a required PollResult attribute"
                ) from exc
            if type(polled_status) is not str or polled_status not in FOREIGN_STATUS:
                # The foreign word is NOT echoed: it is untrusted input and this
                # message reaches logs, where `pii-lint` is an unwired
                # GATE_CHECK. Its length is enough to debug an adapter.
                status_len = (
                    len(polled_status) if type(polled_status) is str else -1
                )
                raise ValueError(
                    f"a status of {status_len} characters is not in the "
                    f"translated vocabulary {FOREIGN_STATUS}. An adapter maps "
                    "its vendor's words into this set; a status we cannot read "
                    "is one we must not act on")
            if (type(polled_ref) is not str
                    or not is_name_shaped(polled_ref)):
                raise ValueError(
                    "a port answered with a their_ref that is not a name, "
                    "and a sentence sealed into an append-only store cannot "
                    "be un-sealed. **This is the BELT, not the shield**: "
                    "shape cannot tell a duty seat from a person, so "
                    "`rowan.hale@example.edu` passes it. §10's "
                    "minimization is enforced by what we ASK a vendor for, "
                    "not by this check")
            if polled_assignee is not None and (
                    type(polled_assignee) is not str
                    or not is_name_shaped(polled_assignee)):
                raise ValueError(
                    "a port answered with a assignee that is not a name, "
                    "and a sentence sealed into an append-only store cannot "
                    "be un-sealed. **This is the BELT, not the shield**: "
                    "shape cannot tell a duty seat from a person, so "
                    "`rowan.hale@example.edu` passes it. §10's "
                    "minimization is enforced by what we ASK a vendor for, "
                    "not by this check")
            cur.execute("SELECT card_id, state, their_ref FROM "
                        "spine.work_orders WHERE tenant_id = %s AND wo_id = %s",
                        (tenant_id, wo_id))
            row = cur.fetchone()
        if row is None:
            raise ValueError(f"no work order {wo_id}")
        card_id, state, their_ref = str(row[0]), row[1], row[2]
        if their_ref is None:
            raise ValueError(
                f"work order {wo_id} has not crossed: there is no foreign "
                "record to poll, and treating one as polled would invent a "
                "crossing")
        if state not in POLLABLE_STATES:
            # **`closed` IS TERMINAL.** A door polled a closed row and
            # watched it return to `status_synced` — back inside the
            # per-card lease, with the generation counter running
            # BACKWARDS, so the card could never lawfully open another work
            # order and the refusal it got was mislabelled `in_flight`.
            raise ValueError(
                f"work order {wo_id} is {state!r}, which is not a state a "
                f"poll may depart from ({POLLABLE_STATES}). A closed work "
                "order is finished; reopening one on a foreign system's "
                "say-so would put it back inside the per-card lease")
        snapshot = PollResult(
            their_ref=polled_ref,
            status=polled_status,
            assignee=polled_assignee,
        )
        if polled_ref != their_ref:
            conflict_reason = "the poll answered for a different work-order id"
        elif polled_status in DIVERGENT_STATUS:
            conflict_reason = (
                f"their record reports {polled_status!r}, which "
                "diverges from a card that believes this work is "
                "in hand"
            )
        elif _already_recorded(conn, tenant_id, card_id, wo_id, snapshot):
            # **A CADENCE IS NOT A CHANGE.** §5.3 polls "on per-campus
            # cadence", so an unchanged answer is the NORMAL case — and
            # sealing `status_changed` for it would write one false change
            # event per interval, forever, into a store that forbids repair.
            unchanged = True
    if conflict_reason is not None:
        _seal_conflict(conn, tenant_id, card_id, wo_id, snapshot, conflict_reason)
        return "conflict_detected"
    if unchanged:
        return "unchanged"

    to = "closed" if polled_status == "closed" else "status_synced"
    literal = ("workorder.closed" if to == "closed"
               else "workorder.status_changed")
    payload = {"wo_id": wo_id, "their_ref": their_ref,
               "their_status": polled_status,
               "their_assignee": polled_assignee,
               # `card_tracks_untouched: True` used to sit here. **A
               # self-attested "I did not do X" with no mechanism
               # behind it is worse than silence** — a door flipped it
               # to False and nothing noticed, then wrote the card and
               # watched the seal still claim otherwise. Witnesses
               # assert the property on every branch instead.
               "tracker": "absent — the caller supplied this result",
               **_actor("workorder.record_poll")}
    if to == "closed":
        payload["reason"] = (
            f"their record reports {polled_status!r}; the projection "
            "follows their work-order fields (§5.3)")
    # **I CLAIMED THESE TWO FORMS WERE EQUIVALENT AND I WAS WRONG —
    # AND I PUT THE CLAIM IN THE PERMANENT LEDGER AS "PROVED".**
    #
    # A rider measured the race I had reasoned about instead of
    # running: two concurrent polls of one `linked` row, twelve
    # iterations. With `expect=POLLABLE_STATES` both writers succeed
    # 12/12 — two `workorder.status_changed` seals for ONE change, in a
    # store that forbids repair, which is verbatim the harm this same
    # commit cured for the cadence case. With the row's own state, the
    # second writer is refused loudly 12/12, which is exactly what
    # `_move`'s docstring promises.
    #
    # `(state,)` keeps both: the signature still states a SOURCE SET
    # rather than an accident, and the set is the one state this write
    # may lawfully depart from. The terminal guard above has already
    # proved `state` is in `POLLABLE_STATES`.
    #
    # **A FALSE PROOF IN THE RECORD IS THE ONE DEFECT THIS CAMPAIGN
    # CANNOT METABOLISE**, and I wrote one because a sabotage that
    # "survived" felt like evidence of equivalence when it was only
    # evidence that my witnesses could not tell two forms apart.
    with conn.transaction():
        # arc 1's lock law: the card lock, ONCE, FOR UPDATE, first —
        # before the projection's own row moves — and never upgraded.
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute("SELECT base, resolve FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s FOR UPDATE",
                        (tenant_id, card_id))
            tracks = cur.fetchone()
        _move(conn, tenant_id=tenant_id, wo_id=wo_id, card_id=card_id,
              expect=(state,), to=to, literal=literal, payload=payload)
        # §5.9's second resolve transition rides THIS seal: their
        # `in_progress`, recorded for an acknowledged card, IS the
        # card's `in_progress` — one edge before the `closed →
        # work_done` edge §5.4 names, by the same mechanism.
        if polled_status == "in_progress" and tracks == ("active",
                                                         "acknowledged"):
            commit_action(conn, tenant_id, card_id, "resolve_start", None,
                          expect_base="active",
                          expect_resolve="acknowledged")
        # §5.4's named edge rides THIS seal: their `closed`, recorded for
        # a card whose work is in hand, IS the card's `work_done` — and
        # nothing past it. A card still at `acknowledged` (the job closed
        # before any poll saw it start) takes the track's own edge first
        # (`_walk_to_work_done`, the one copy our own `done` close rides).
        if polled_status == "closed":
            _walk_to_work_done(conn, tenant_id, card_id, tracks)
    return to


def _already_recorded(conn, tenant_id, card_id, wo_id, result) -> bool:
    """Has this exact answer already been sealed for this work order?"""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal IN ('workorder.status_changed', "
            "'workorder.closed') ORDER BY created_at DESC LIMIT 1",
            (tenant_id, card_id))
        row = cur.fetchone()
    if row is None:
        return False
    last = row[0]
    return (last.get("wo_id") == wo_id
            and last.get("their_status") == result.status
            and last.get("their_assignee") == result.assignee)


def _seal_conflict(conn, tenant_id, card_id, wo_id, result, reason):
    """Seal `workorder.conflict_detected` and leave the projection
    standing. §5.3: divergence "raises an operator task" — and the task
    surface is the operator screen, which is AC-7 debt. Named here so
    the gap is visible where the code is: today the conflict is SEALED
    and no screen shows it."""
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            _seal(cur, tenant_id, card_id, "workorder.conflict_detected", {
                "wo_id": wo_id, "their_ref": result.their_ref,
                "their_status": result.status,
                "their_assignee": result.assignee,
                "reason": reason,
                "operator_task_surface": "absent (AC-7)",
                # The same label as its sibling at the sync branch: a
                # rider found this cured at one call site of two.
                "tracker": "absent — the caller supplied this result",
                **_actor("workorder.record_poll")})


def record_manual_entry(conn, *, tenant_id: str, wo_id: str,
                        their_ref: str, actor_ref: str) -> None:
    """§5.3's NEVER-DECOMMISSIONED MANUAL PATH, completed — a rider's P1.

    `push_failed` was a one-way street, and it is the state Phase 1's
    vendor adapter ALWAYS lands in: `StubbedVendor.create` can only
    refuse, so every draft through it permanently consumed its card's
    lease. Nothing moved a row out — `close_work_order` wanted
    `linked`, `abandon_draft` wanted `draft`, and `manual_entry_packet`
    rendered a packet and moved nothing. **The suite CODIFIED the trap
    instead of catching it.** A card could be worked on exactly once,
    ever, and then never again.

    §5.3 already names the exit: a `push_failed` past its retry budget
    "surfaces a formatted manual-entry packet for the operator to key
    into the CMMS by hand", and "their work-order ID is the record of
    record". Keying it in is what makes it real, so recording that id
    is what closes the loop: the row becomes `linked` and seals
    `workorder.linked`, exactly as a machine push would — because from
    the record's point of view the same thing happened. A NAMED HUMAN
    did it, and `actor_ref` says who; the machine never invents this
    transition for itself."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            wo_id = require_canonical_uuid(wo_id, field="wo_id")
            cur.execute("SELECT card_id FROM spine.work_orders WHERE "
                        "tenant_id = %s AND wo_id = %s", (tenant_id, wo_id))
            row = cur.fetchone()
            if row is None:
                raise ValueError(f"no work order {wo_id}")
            # **BOTH REFS ARE NAMES.** A rider keyed `their_ref = "Rowan Hale
            # said the west door was propped open at 2am, call 555-0164"` and
            # watched it land in the store and the seal verbatim — in the
            # commit that says every field crossing a wire carries a name, a
            # number or a timestamp. `their_ref` is precisely the field a
            # Phase-2 wire polls on.
            if type(their_ref) is not str or not is_name_shaped(their_ref):
                raise ValueError(
                    "a manual entry must record THEIR work-order id as a NAME — "
                    "bounded and whitespace-free. It is the record of record "
                    "(§5.3) and the key a wire will poll on; a blank one would "
                    "seal a link to nothing, and prose would seal a sentence as "
                    "an identifier")
            if type(actor_ref) is not str or not is_name_shaped(actor_ref):
                raise ValueError(
                    "a manual entry names the human who keyed it in, and the "
                    "name is a reference, not a sentence")
            card_id = str(row[0])
            # `manually_entered` on the ROW (0044): a human ASSERTING
            # they keyed this in and a wire CONFIRMING it are different
            # kinds of fact, and an auditor must tell them apart
            # without joining the event record — 0042's own ratio,
            # which this path had quietly broken one state over.
            cur.execute(
                "UPDATE spine.work_orders SET state = 'linked', "
                "their_ref = %s, manually_entered = true, "
                "entered_by = %s, updated_at = now() WHERE tenant_id = %s "
                "AND wo_id = %s AND state = 'push_failed'",
                (their_ref, actor_ref, tenant_id, wo_id))
            if cur.rowcount != 1:
                raise ValueError(
                    f"work order {wo_id} is not in push_failed: the manual "
                    "path exists for a wire that did not convey, and "
                    "offering it elsewhere invites double entry")
            _seal(cur, tenant_id, card_id, "workorder.linked", {
                "wo_id": wo_id, "their_ref": their_ref,
                "manual_entry": True,
                "_actor": {"type": "human", "ref": actor_ref}})


def _free_if_never_crossed(cur, tenant_id: str, wo_id: str) -> bool:
    """Close an order that never crossed, `abandoned` on the row (0042).
    One UPDATE decides and writes, so an order linked a moment earlier is
    left alone."""
    # ponytail: `draft` and `pushed` mean "nothing exists outside" only while
    # no port writes outside our own store. A live adapter must first look
    # its order up by idempotency key: its create may have succeeded and the
    # answer been lost, and a freed card is drafted again (#1429).
    cur.execute(
        "UPDATE spine.work_orders SET state = 'closed', "
        "abandoned = true, updated_at = now() WHERE tenant_id = %s "
        "AND wo_id = %s AND state IN ('draft', 'pushed', "
        "'push_failed')",
        (tenant_id, wo_id))
    return cur.rowcount == 1


def abandon_draft(conn, *, tenant_id: str, wo_id: str, reason: str) -> None:
    """Release the lease from a work order that never reached a CMMS —
    a door's Finding D, widened by a rider's P1.

    `draft_work_order` COMMITS the draft row and its seal before
    calling the port (it must: the lease has to exist before anything
    crosses). If the process dies in that window the row sits in
    `draft`, which is `<> 'closed'`, so it HOLDS the lease — and
    nothing could release it: a re-draft hit the lease, `close` wanted
    `linked`, the manual packet wanted `push_failed`. **The card could
    never get a work order again.** Visible and honest, but a trap.

    **AND `push_failed` IS THE SAME TRAP ONE STATE OVER.** A rider
    found that the operator may also decide NOT to key a failed push
    into the CMMS by hand — and had no way to say so, so the card
    stayed consumed. **And `pushed` was a FOURTH trap** — the window
    between `draft_work_order`'s two transactions, which is the very
    crash window this function exists for: a rider parked a row there
    and every exit refused it, so the lease was held forever.
    Migration `0040`'s own `work_orders_linked_carries_their_ref` CHECK
    names THREE pre-crossing states and this released two.
    **Every pre-crossing state releases here** — the phrase is "every",
    and it is checked against `0040`'s CHECK by a witness, because
    "both" was true when it was written and false one commit later.
    Nothing that CROSSED releases this way: a released work order is
    one that never reached anyone.

    So the release is an explicit, RECORDED act with a reason — never
    a silent sweep, and never a timeout heuristic that guesses a crash
    from a clock. **INTERPRETIVE CHOICE, STATED:** the closed
    vocabulary has no `workorder.abandoned`, so this seals
    `workorder.closed` with an `abandoned: true` payload naming why; a
    dedicated literal would be a `0002` ratification, the founder's act.
    **NOT LANDING (named):** the automatic sweeper that would find
    orphans without a human looking — that is crash-recovery, Phase 2,
    and inventing it here would be a scheduler nobody asked for."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            wo_id = require_canonical_uuid(wo_id, field="wo_id")
            reason = _require_exact_text(reason, field="reason", allow_empty=True)
            cur.execute("SELECT card_id FROM spine.work_orders WHERE "
                        "tenant_id = %s AND wo_id = %s", (tenant_id, wo_id))
            row = cur.fetchone()
            if row is None:
                raise ValueError(f"no work order {wo_id}")
            card_id = str(row[0])
            if not _free_if_never_crossed(cur, tenant_id, wo_id):
                raise ValueError(
                    f"work order {wo_id} has CROSSED (or does not exist): "
                    "abandonment releases a work order that never reached "
                    "anyone, and must not become a shortcut around the "
                    "reasoned close")
            _seal(cur, tenant_id, card_id, "workorder.closed",
                  {"wo_id": wo_id, "abandoned": True, "reason": reason,
                   **_actor("workorder.abandon")})


#: F-008 (A)'s TYPED CAUSE — a closed set, the program's scrub note's three
#: (`exchange/PROGRAM_2026-09-02.md`). Only `done` says the work is finished,
#: so only `done` walks the resolve track; `released` (the lease let go with
#: the work not finished here — the CMMS went quiet, the job moved on) and
#: `cancelled` (the work will not be done) walk nothing. A fourth word is
#: a ruling, not an edit.
CLOSE_CAUSES = ("done", "released", "cancelled")


class WorkOrderImplicatedRefused(LookupError):
    """W6-3 existence-scoping refusal for an implicated seat acting on a
    work order belonging to an elevated card.

    Subclasses ``LookupError`` so callers mapping unreadable resources to
    flat 404 collapse an implicated refusal onto the exact same answer as
    a missing or cross-campus work order (no 403/409 oracle)."""


def _actor_is_implicated_cur(
    cur,
    *,
    tenant_id: str,
    actor_ref: object,
    implicated_refs,
) -> bool:
    """Thin wrapper over ``console.ledger.actor_is_implicated_cur`` failing
    closed on empty/NULL ``implicated_refs`` for elevated cards."""
    return actor_is_implicated_cur(
        cur,
        tenant_id=tenant_id,
        actor_ref=actor_ref,
        implicated_refs=implicated_refs,
        fail_closed_on_empty=True,
    )


def close_work_order(conn, *, tenant_id: str, wo_id: str, cause: str,
                     reason: str | None = None,
                     actor_ref: str | None = None) -> None:
    """`closed` is the ONLY state that releases the lease (0040), and a
    close is a recorded act with ~~a reason~~ **a typed `cause` (and a
    reason when one is given)** — never a silent vanish. The move and
    its `workorder.closed` seal share one transaction.

    Both crossed states close here, on any cause. An order that never
    crossed (`draft`, `pushed`, `push_failed`) closes only when a named
    person says `released`: that frees the card, and the worker's next pass
    drafts it a new order.

    ~~**AND THE CARD'S RESOLVE TRACK DOES NOT MOVE HERE — determined, not
    defaulted (arc 3, 2026-09-02).** §5.4's `closed → work_done` edge
    rides `record_poll`'s `workorder.closed` seal because it is a rule
    about THEIR record ("their record wins on close", §5.3). This close
    is OURS — a `system_job` with a reason string, admitted from
    `status_synced` precisely for a CMMS that went quiet: a lease
    release, not a foreign status — and the row cannot tell that close
    from a finished one (0042's `abandoned` marks only a release that
    never crossed; both rows read `('closed', false)`, driven). The
    resolve track has no backward edge, so a `work_done` written on a
    lease release could never be taken back. The cost, stated: on a
    no-CMMS campus this IS the only close (`record_poll` refuses a
    closed row, and the own store's poll reads this same row), so that
    campus's card reaches `work_done` only when the act that closes by
    hand — the console close, AC-7 debt; this function has zero
    production callers today — fires the edges itself under arc 1's
    lock law as `assign/store.py::acknowledge` does, or this store
    grows a typed cause. Which is the founder's fork; the build takes
    neither.~~

    **HE RULED IT — F-008 (A), 2026-09-02: "our own close finishes the
    work, with a typed cause"** (`FORKS.md`). The row still cannot tell
    a finished close from a release — `('closed', false)` either way —
    so the CAUSE says it, in the seal: one of `CLOSE_CAUSES`, refused at
    this boundary otherwise. `done` walks `_walk_to_work_done` — the one
    copy `record_poll`'s foreign close rides — under arc 1's lock law
    (the card lock, once, FOR UPDATE, first) in the transaction that
    seals `workorder.closed {cause}`; `released` and `cancelled` walk
    nothing. `work_done` is where a close stops, theirs or ours: no
    `verification.*` word is ever sealed here. And when the owner's ack
    arrives AFTER a `done` close, `assign/store.py::acknowledge` walks
    it, exactly as it walks theirs.

    **THE ACTOR IS WHERE THE RULING STOPS, and this says so rather than
    choosing.** Without `actor_ref` the seal is the store's own
    `system_job` (`workorder.close`), as it always was; the console
    close (`console_api.py`, `POST /work-orders/{id}/close`) passes the
    SESSION's human. ~~Whether a machine may assert `done` at all is not
    in the ruling's text — his question, not this function's.~~

    **HE RULED IT — ruling 115 (2026-09-25, `exchange/RULINGS_2026-09-25.md`):
    *"A `system_job` may assert `work_done` with itself named as the actor;
    the proof records that no human asserted it."*** The first clause is the
    actor above, unchanged. The second is one payload key on the machine's
    seal alone, `human_asserted: false`: inside the canonical bytes, so the
    export a stranger verifies carries it under the proof, not beside it. A
    human's close carries no such key; its actor names the human. So the
    key's absence means two things, which only the actor tells apart:
    under `human`, the named human asserted it; under `system_job`
    `workorder.record_poll`, a foreign close was relayed and the proof says
    nothing about who asserted it (the `ponytail:` ceiling at `who` below;
    `verifier/EXPORT_FORMAT.md`, *Reading a completion*)."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_only_tx(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            wo_id = require_canonical_uuid(wo_id, field="wo_id")
            if type(cause) is not str or cause not in CLOSE_CAUSES:
                # The word itself is not echoed (this module's law for a word it
                # cannot read, `record_poll`); the set it must come from is.
                raise ValueError(
                    f"a close carries one of the typed causes {CLOSE_CAUSES} "
                    "(F-008 (A)): the cause decides whether the card's work is "
                    "finished, and a word this store cannot read is one it must "
                    "not act on")
            if actor_ref is not None:
                actor_ref = require_visible_single_line(
                    actor_ref,
                    empty_message=(
                        "a close made by a person names that person — a human act "
                        "sealed under a blank name is a close nobody can answer for"),
                    field="actor_ref",
                )
            if reason is not None:
                reason = _require_exact_text(
                    reason, field="reason", allow_empty=True)
    # ponytail: only OUR machine close says "no human"; THEIR close
    # (`record_poll`) relays a foreign record a person may have closed, so
    # it states nothing. Upgrade when a tracker's PollResult says who closed.
    who = ({**_actor("workorder.close"), "human_asserted": False}
           if actor_ref is None
           else {"_actor": {"type": "human", "ref": actor_ref}})
    with conn.transaction():
        # arc 1's lock law, as `record_poll` keeps it: the card lock,
        # ONCE, FOR UPDATE, first — before the projection's row moves.
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute("SELECT card_id FROM spine.work_orders WHERE "
                        "tenant_id = %s AND wo_id = %s", (tenant_id, wo_id))
            row = cur.fetchone()
            if row is None:
                raise ValueError(f"no work order {wo_id}")
            card_id = str(row[0])
            cur.execute("SELECT base, resolve FROM spine.cards WHERE "
                        "tenant_id = %s AND card_id = %s FOR UPDATE",
                        (tenant_id, card_id))
            tracks = cur.fetchone()
            if tracks is None:
                raise WorkOrderImplicatedRefused(
                    f"no readable work order {wo_id}")
            # W6-3 existence-scoping (0038 belt): lock `spine.reports` under
            # `cards FOR UPDATE` (canonical order `cards -> reports`), derive
            # elevation from the locked rows (no unlocked nested-cursor read),
            # and refuse an implicated seat — or an unrouted/empty/corrupted
            # elevated card (#3167) — BEFORE `_move` and `_walk_to_work_done`.
            if actor_ref is not None:
                cur.execute(
                    "SELECT report_id, shield_level FROM spine.reports "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY report_id FOR SHARE",
                    (tenant_id, card_id),
                )
                report_rows = cur.fetchall()
                if any(r[1] == "elevated" for r in report_rows):
                    cur.execute(
                        "SELECT implicated_refs FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (tenant_id, card_id),
                    )
                    imp_row = cur.fetchone()
                    if imp_row is None or _actor_is_implicated_cur(
                        cur,
                        tenant_id=tenant_id,
                        actor_ref=actor_ref,
                        implicated_refs=imp_row[0],
                    ):
                        raise WorkOrderImplicatedRefused(
                            f"no readable work order {wo_id}")
        payload = {"wo_id": wo_id, "cause": cause, "reason": reason, **who}
        if cause == "released" and actor_ref is not None:
            with conn.cursor() as cur:
                # A row somebody else holds is refused below, at once: waiting
                # for it would keep the card's lock as long as they do.
                cur.execute("SELECT 1 FROM spine.work_orders WHERE tenant_id "
                            "= %s AND wo_id = %s AND state IN ('draft', "
                            "'pushed', 'push_failed') FOR UPDATE SKIP LOCKED",
                            (tenant_id, wo_id))
                if cur.fetchone() and _free_if_never_crossed(
                        cur, tenant_id, wo_id):
                    _seal(cur, tenant_id, card_id, "workorder.closed",
                          {**payload, "abandoned": True})
                    return
        # **`status_synced` WAS A ONE-WAY STREET** — the third time this
        # module built one, after `draft` and `push_failed`. A door
        # measured it: `close_work_order` wanted `linked`, `abandon_draft`
        # wants a pre-crossing state, and a synced work order whose CMMS
        # went quiet held its card's lease forever.
        _move(conn, tenant_id=tenant_id, wo_id=wo_id, card_id=card_id,
              expect=("linked", "status_synced"), to="closed",
              literal="workorder.closed", payload=payload)
        if cause == "done":
            _walk_to_work_done(conn, tenant_id, card_id, tracks)


class OwnStore:
    """Phase 1's system of record. `create` answers with our row's own
    id as `their_ref` — for a no-CMMS campus, we ARE their system, and
    the projection interface is identical to a vendor's so proof never
    forks."""

    def __init__(self, conn, tenant_id: str):
        self._conn = conn
        self._tenant = require_canonical_uuid(tenant_id, field="tenant_id")

    def create(self, request: CreateRequest) -> Created | Refused:
        tenant_id = self._tenant
        with _read_only_tx(self._conn):
            with self._conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                _refuse_a_foreign_contract(request)
                key = _require_exact_text(
                    object.__getattribute__(request, "idempotency_key"),
                    field="idempotency_key",
                )
                cur.execute(
                    "SELECT wo_id FROM spine.work_orders WHERE tenant_id = %s "
                    "AND idempotency_key = %s", (tenant_id, key))
                row = cur.fetchone()
        if row is None:
            # NOT a refusal: for the own-store port the drafted row IS
            # the record being "created", so its absence here means the
            # caller skipped the lease path entirely. Labeling that
            # `in_flight` would teach the caller a lease lie — loud
            # beats mislabeled.
            raise ValueError(
                f"no drafted work order carries key "
                f"{key!r}: OwnStore.create answers "
                "for rows the lease admitted, and nothing else")
        return Created(their_ref=str(row[0]))

    #: **THIS STORE IS AN ADAPTER TOO, AND IT MUST TRANSLATE.** It
    #: used to answer with OUR row state (`linked`, `push_failed`…),
    #: which `record_poll` cannot read — so the claim "each adapter
    #: maps its vendor's status into this closed set" was false of
    #: BOTH adapters, and §5.3's "campuses with no CMMS use our own
    #: work-order store — SAME PROJECTION INTERFACE, so proof never
    #: forks" forked: a CMMS campus could reach `status_synced` and a
    #: no-CMMS campus could not.
    _AS_FOREIGN = MappingProxyType({
        "linked": "in_progress",
        "status_synced": "in_progress",
        "closed": "closed",
    })

    def poll(self, their_ref: str) -> PollResult:
        tenant_id = self._tenant
        with _read_only_tx(self._conn):
            with self._conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                their_ref = require_canonical_uuid(
                    their_ref, field="their_ref")
                cur.execute(
                    "SELECT state FROM spine.work_orders WHERE tenant_id = %s "
                    "AND wo_id = %s", (tenant_id, their_ref))
                row = cur.fetchone()
        if row is None:
            raise ValueError(f"no work order {their_ref} in the store")
        state = row[0]
        if state not in self._AS_FOREIGN:
            raise ValueError(
                f"work order {their_ref} is {state!r}, which has not "
                "crossed: this store answers as a foreign system only "
                "about records a foreign system could have")
        return PollResult(their_ref=their_ref,
                          status=self._AS_FOREIGN[state])


def manual_entry_packet(conn, *, tenant_id: str, wo_id: str) -> dict:
    """§5.3's never-decommissioned path: `push_failed` past its budget
    surfaces a FORMATTED packet for the operator to key into the CMMS
    by hand. The operator SCREEN is AC-7 debt (named); this is the
    typed content it will render. The packet is re-composed through the
    same shield — the manual path may not carry one byte more than the
    wire may. Its §5.0(iii) cadence on an elevated card is declared
    not-landing with the live adapter (W8-P3b), and the composition
    here is already the minimal form for elevated cards."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_only_tx(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            wo_id = require_canonical_uuid(wo_id, field="wo_id")
            cur.execute(
                "SELECT card_id, state, idempotency_key FROM spine.work_orders "
                "WHERE tenant_id = %s AND wo_id = %s", (tenant_id, wo_id))
            row = cur.fetchone()
        if row is None:
            raise ValueError(f"no work order {wo_id}")
        card_id, state, key = str(row[0]), row[1], row[2]
        if state != "push_failed":
            raise ValueError(
                f"work order {wo_id} is {state!r}, not push_failed — the "
                "manual path exists for a wire that did not convey, and "
                "offering it elsewhere invites double entry")
        packet = _verify_redacted_packet(
            compose_packet(conn, tenant_id=tenant_id, card_id=card_id)
        )
    return {"work_order": wo_id, "correlation_key": key,
            "packet": asdict(packet)}
