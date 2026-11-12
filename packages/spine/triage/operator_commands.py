"""The owned command path's core. `parse`, `submit` and `outcome` serve the two
routes in `packages/spine/api/operator_commands.py`:
`POST /api/console/commands/{operation}` and
`GET /api/console/commands/{command_id}`. At this head `_DISPATCH` registers six
operations (ratify, not-campus, handoff-confirm, audience-discharge,
notice-resolve, stale-resolve). Each calls the same domain writer its legacy
console route calls, with the same arguments, inside one PostgreSQL
transaction keyed by (tenant_id, command_id) that also writes the command's
outcome row to `spine.operator_commands`. On a tenant whose
`spine.tenants.synthetic` is not true, `submit` and `outcome` raise
`CommandUnavailable` before any read of `spine.operator_commands` (founder
ruling F1). The legacy routes serve unchanged (A5).

The order inside `submit`'s transaction: READ COMMITTED, the session-tenant
guard, the synthetic gate, the provisional timeouts, the seat row FOR SHARE,
the advisory lock on the command id (its wait bounded by `STATEMENT_TIMEOUT`,
every other lock wait by `LOCK_TIMEOUT`), the existing row, the subject, the
writer inside its own savepoint, the outcome row, COMMIT. A stored `refused`
outcome is written only for an exception class the operation declares in
`refusals`; every other failure rolls the whole transaction back and stores
nothing. It is `NotDone` only when the press held its command's advisory lock
and read that no outcome is stored, so that no other press of that id could
commit meanwhile, and its transaction then ended without committing; a
failure before that point, or a connection lost while COMMIT is in flight, is
`OutcomeUnknown`.

`outcome` takes the shared form of the same advisory lock in a transaction of
its own, at isolation READ COMMITTED, so a read of a command whose press is in
flight waits for that press (bounded by `STATEMENT_TIMEOUT`) and then reads
its row; a read that cannot finish is `OutcomeUnknown`, never None.
"""
from __future__ import annotations

import hashlib
import json
import logging
import uuid
from dataclasses import dataclass
from typing import Any, Callable

import psycopg
from fastapi import HTTPException
from psycopg.pq import TransactionStatus
from pydantic import BaseModel, ValidationError

from packages.spine.api.console_api import (
    _FLAT_MISS, _FLAT_MISS_NOTICE, DischargeIn, DispositionIn, HandoffIn,
    RatifyIn, ResolveNoticeIn, StaleResolveIn, _a_refusal)
from packages.spine.api.session import (_SEAT_SELECT, _UNWITNESSED,
                                        WitnessedOperator)
from packages.spine.escalation import resolve_stale_task
from packages.spine.notify.lifecycle import resolve_notice
from packages.spine.protect import discharge_audience
from packages.spine.tenancy import assert_session_tenant
from packages.spine.triage.ratify import dispose_not_campus, ratify
from packages.spine.triage.release import confirm_handoff

_LOG = logging.getLogger(__name__)

#: Founder ruling F1's sentence for a not-started state.
UNAVAILABLE = "Command unavailable."

#: The console's own 409 words for a hold-consistency CHECK or a
#: serialization failure (`packages/spine/api/console_api.py:394-403`).
CONSOLE_CONFLICT = ("the current step could not complete. "
                    "Refresh and review the card before acting again.")

#: PROVISIONAL (exchange/PROVISIONAL_SETTINGS.md, the OC-1 settings row):
#: borrowed from 0127's emergency-handoff settings (`lock_timeout_ms` 250,
#: `statement_timeout_ms` 2000). `STATEMENT_TIMEOUT` bounds every statement,
#: and also the wait for a command's advisory lock in `submit` and `outcome`,
#: which lasts as long as another press of that command id; `LOCK_TIMEOUT`
#: bounds every other lock wait.
LOCK_TIMEOUT = "250ms"
STATEMENT_TIMEOUT = "2000ms"

#: Every operation the schema admits (the migration's `operation` CHECK).
#: Only the `_DISPATCH` keys are performed at this head; the rest answer
#: `CommandUnavailable` before any connection.
ENUMERATED = frozenset({
    "ratify", "not-campus", "handoff-confirm", "audience-discharge",
    "notice-resolve", "stale-resolve", "contact-attempt",
    "page-acknowledge", "handoff-claim", "handoff-ratify", "handoff-revoke",
    "notice-approve", "notice-reject", "notice-withdraw",
    "notice-instruction", "card-correction", "card-reopen",
    "card-confession", "appeal-answer", "restore-reach-resolve",
    "quarantine-readmit", "card-assign", "assignment-acknowledge",
    "assignment-reassign", "assignment-acknowledge-on-behalf",
    "send-posture-freeze", "send-posture-lift", "card-route",
    "card-attest-verification", "card-ride-back", "work-order-close"})


class CommandUnavailable(Exception):
    """404 "Command unavailable." (F1): closed readiness, an operation not
    performed here, or a command id this operator cannot see."""


class BindingMismatch(Exception):
    """409: this command id was already used for a different request."""


class InvalidInput(Exception):
    """422 "Invalid command input." (root ruling F2)."""


class NotDone(Exception):
    """503: not done, and nothing changed; this press knows it.

    Raised only when the press held its command's advisory lock, read that
    no outcome is stored, and its transaction then ended without
    committing."""

    def __init__(self, cause: BaseException):
        super().__init__(type(cause).__name__)
        self.cause = cause


class OutcomeUnknown(Exception):
    """503: whether the command is done is unknown; GET resolves.

    The press failed before it held its command and read that no outcome is
    stored (its connection, the session-tenant guard, the gate's statement,
    the seat row, the wait for another press of the same id, or the row
    read), or its connection failed while COMMIT was in flight; or a read
    could not finish. A GET reads the outcome once the press in flight
    ends."""

    def __init__(self, cause: BaseException):
        super().__init__(type(cause).__name__)
        self.cause = cause


class _FlatMiss(LookupError):
    """A subject this tenant cannot see: 404 with the sentence, no row."""


def log_cause(kind: str, exc: BaseException) -> None:
    """Logs a failure by class and SQLSTATE only, never by row values."""
    _LOG.warning("owned command %s: %s sqlstate=%s", kind,
                 type(exc).__name__, getattr(exc, "sqlstate", None))


@dataclass(frozen=True)
class CommandRequest:
    operation: str
    fields: BaseModel


@dataclass(frozen=True)
class Outcome:
    command_id: str
    operation: str
    state: str
    result: dict
    decided_at: str


def _whole(dump: dict) -> dict:
    return dump


@dataclass(frozen=True)
class Operation:
    name: str
    model: type
    subject_kind: str
    #: (cur, tenant_id, body) -> (card_id | None, target | None); raises
    #: LookupError (`_FlatMiss`) for a subject this tenant cannot see.
    resolve: Callable[..., tuple]
    #: (conn, *, tenant_id, operator, request) -> the writer's return.
    write: Callable[..., Any]
    #: the writer's return -> ids and state words only.
    result: Callable[[Any], dict]
    #: ((exception class, http status, sentence source), ...): the only
    #: exceptions stored as a `refused` outcome.
    refusals: tuple
    #: the request dump -> the part the digest binds (C-3); default whole.
    bound: Callable[[dict], dict] = _whole


# ── the request models: each subclasses its legacy route's model ─────────
class HandoffCommand(HandoffIn):
    command_id: uuid.UUID
    card_id: uuid.UUID


class RatifyCommand(RatifyIn):
    command_id: uuid.UUID
    card_id: uuid.UUID


class NotCampusCommand(DispositionIn):
    command_id: uuid.UUID
    card_id: uuid.UUID


class StaleResolveCommand(StaleResolveIn):
    command_id: uuid.UUID
    card_id: uuid.UUID
    task_id: uuid.UUID


class DischargeCommand(DischargeIn):
    command_id: uuid.UUID
    card_id: uuid.UUID
    audience_idx: int


class NoticeResolveCommand(ResolveNoticeIn):
    command_id: uuid.UUID
    card_id: uuid.UUID
    notice_id: uuid.UUID


#: The two legacy whitespace belts, byte-equal to the inline literals in
#: `console_discharge_audience` and `console_resolve_notice`
#: (`packages/spine/api/console_api.py:1595-1598`, `:1850-1853`). A window
#: duplicate: deleted with the legacy routes at OC-3.
DISCHARGE_BELT = ("a discharge carries its reason — 'why these people are "
                  "no longer owed a notice' is the whole of what this seal "
                  "records")
NOTICE_BELT = ("a resolution carries its reason — an ending nobody can "
               "explain is an ending nobody can appeal")


# ── subjects ─────────────────────────────────────────────────────────────
def _card(cur, tenant_id, body):
    cur.execute("SELECT 1 FROM spine.cards c WHERE c.tenant_id = %s "
                "AND c.card_id = %s", (tenant_id, str(body.card_id)))
    if cur.fetchone() is None:
        raise _FlatMiss(_FLAT_MISS)
    return str(body.card_id), None


def _task(cur, tenant_id, body):
    cur.execute("SELECT t.card_id FROM spine.escalation_tasks t "
                "WHERE t.tenant_id = %s AND t.task_id = %s",
                (tenant_id, str(body.task_id)))
    row = cur.fetchone()
    if row is None or str(row[0]) != str(body.card_id):
        raise _FlatMiss(UNAVAILABLE)
    return str(body.card_id), str(body.task_id)


def _audience(cur, tenant_id, body):
    cur.execute("SELECT 1 FROM spine.audiences a WHERE a.tenant_id = %s "
                "AND a.card_id = %s AND a.audience_idx = %s",
                (tenant_id, str(body.card_id), body.audience_idx))
    if cur.fetchone() is None:
        raise _FlatMiss(_FLAT_MISS)
    return str(body.card_id), str(body.audience_idx)


def _notice(cur, tenant_id, body):
    cur.execute("SELECT n.card_id FROM spine.notices n "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (tenant_id, str(body.notice_id)))
    row = cur.fetchone()
    if row is None or str(row[0]) != str(body.card_id):
        raise _FlatMiss(_FLAT_MISS_NOTICE)
    return str(body.card_id), str(body.notice_id)


# ── writers: each the legacy route's call, argument for argument ─────────
def _write_handoff(conn, *, tenant_id, operator, request):
    confirm_handoff(conn, tenant_id=tenant_id, card_id=str(request.card_id),
                    actor_ref=operator.handle, reason=request.reason)


def _write_ratify(conn, *, tenant_id, operator, request):
    ratify(conn, tenant_id=tenant_id, card_id=str(request.card_id),
           issue_class=request.issue_class, entity_ref=request.entity_ref,
           urgency=request.urgency, safety_adjacent=request.safety_adjacent,
           actor_ref=operator.handle, reason=request.reason)


def _write_not_campus(conn, *, tenant_id, operator, request):
    dispose_not_campus(conn, tenant_id=tenant_id,
                       card_id=str(request.card_id),
                       actor_ref=operator.handle, reason=request.reason)


def _write_stale(conn, *, tenant_id, operator, request):
    resolve_stale_task(conn, tenant_id=tenant_id,
                       task_id=str(request.task_id),
                       actor_ref=operator.handle, reason=request.reason)


def _write_discharge(conn, *, tenant_id, operator, request):
    try:
        return discharge_audience(
            conn, tenant_id=tenant_id, card_id=str(request.card_id),
            audience_idx=request.audience_idx, actor_ref=operator.handle,
            reason=request.reason)
    except LookupError as exc:
        raise _FlatMiss(_FLAT_MISS) from exc


def _write_notice(conn, *, tenant_id, operator, request):
    try:
        return resolve_notice(
            conn, tenant_id=tenant_id, notice_id=str(request.notice_id),
            actor_ref=operator.handle, reason=request.reason)
    except LookupError as exc:
        raise _FlatMiss(_FLAT_MISS_NOTICE) from exc


def _picked(*keys):
    def project(written):
        return {k: written[k] for k in keys}
    return project


def _nothing(written):
    return {}


def _discharged(written):
    """The audience's own status under its own key: `status` is the HTTP
    status in every done row."""
    return {"card_id": written["card_id"],
            "audience_idx": written["audience_idx"],
            "audience_status": written["status"]}


_STORE_REFUSAL = ((ValueError, 409, _a_refusal),
                  (psycopg.errors.IntegrityError, 409, _a_refusal))
_VALUE_REFUSAL = ((ValueError, 409, str),)

_DISPATCH: dict[str, Operation] = {op.name: op for op in (
    Operation("handoff-confirm", HandoffCommand, "card", _card,
              _write_handoff, _nothing, _VALUE_REFUSAL),
    Operation("ratify", RatifyCommand, "card", _card, _write_ratify,
              _nothing, _STORE_REFUSAL),
    Operation("not-campus", NotCampusCommand, "card", _card,
              _write_not_campus, _nothing, _STORE_REFUSAL),
    Operation("stale-resolve", StaleResolveCommand, "escalation-task",
              _task, _write_stale, _nothing, _STORE_REFUSAL),
    Operation("audience-discharge", DischargeCommand, "audience",
              _audience, _write_discharge,
              _discharged, _VALUE_REFUSAL),
    Operation("notice-resolve", NoticeResolveCommand, "notice", _notice,
              _write_notice, _picked("notice_id", "state"), _VALUE_REFUSAL),
)}


# ── parse ────────────────────────────────────────────────────────────────
def _no_duplicates(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise InvalidInput("duplicate key")
    return dict(pairs)


def parse(operation: str, raw: bytes) -> CommandRequest:
    """The operation and body, validated strictly before any connection."""
    if operation not in ENUMERATED or operation not in _DISPATCH:
        raise CommandUnavailable(operation)
    op = _DISPATCH[operation]
    try:
        json.loads(raw, object_pairs_hook=_no_duplicates)
        body = op.model.model_validate_json(raw, strict=True)
    except (ValueError, ValidationError, RecursionError) as exc:
        # RecursionError: a body nested past the interpreter's bound.
        raise InvalidInput(type(exc).__name__) from exc
    return CommandRequest(operation, body)


def request_digest(op: Operation, request: CommandRequest) -> str:
    """sha256 over the canonical JSON of what `op.bound` keeps (C-3)."""
    dump = {"operation": request.operation,
            **request.fields.model_dump(mode="json")}
    text = json.dumps(op.bound(dump), sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ── the shared reads ─────────────────────────────────────────────────────
def _gate(cur, tenant_id: str) -> None:
    cur.execute("SELECT t.synthetic FROM spine.tenants t "
                "WHERE t.tenant_id = %s", (tenant_id,))
    row = cur.fetchone()
    if row is None or row[0] is not True:
        raise CommandUnavailable(UNAVAILABLE)


def _lock_key(tenant_id: str, command_id: str) -> str:
    """The command's advisory-lock key under `hashtext`: exclusive in
    `submit`, shared in `outcome`."""
    return f"operator-command:{tenant_id}:{command_id}"


_COMMAND_ROW = ("SELECT c.command_id, c.operation, c.state, c.result, "
                "c.decided_at, c.operator_id, c.request_sha256 "
                "FROM spine.operator_commands c "
                "WHERE c.tenant_id = %s AND c.command_id = %s")


def _outcome(row) -> Outcome:
    return Outcome(command_id=str(row[0]), operation=row[1], state=row[2],
                   result=row[3], decided_at=row[4].isoformat())


def _rollback(conn) -> None:
    if not conn.closed and \
            conn.info.transaction_status != TransactionStatus.IDLE:
        try:
            conn.execute("ROLLBACK")
        except psycopg.Error as exc:
            log_cause("rollback failed", exc)


def _console_conflict(exc: BaseException) -> bool:
    if isinstance(exc, psycopg.errors.SerializationFailure):
        return True
    return (isinstance(exc, psycopg.errors.CheckViolation)
            and exc.diag.constraint_name in {"card_hold_consistency",
                                             "card_hold_context"})


# ── submit ───────────────────────────────────────────────────────────────
def submit(conn, *, tenant_id: str, operator: WitnessedOperator,
           request: CommandRequest) -> Outcome:
    """One command, one transaction this function owns, begun and committed
    here; the connection must be idle (autocommit, no transaction open)."""
    if conn.info.transaction_status != TransactionStatus.IDLE:
        raise ValueError("submit() owns its transaction: it refuses a "
                         "connection that is already inside one")
    op = _DISPATCH[request.operation]
    body = request.fields
    digest = request_digest(op, request)
    command_id = str(body.command_id)
    committing = False
    claimed = False
    try:
        with conn.cursor() as cur:
            cur.execute("BEGIN")
            cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
            assert_session_tenant(cur, tenant_id)
            _gate(cur, tenant_id)
            cur.execute(f"SET LOCAL lock_timeout = '{LOCK_TIMEOUT}'")
            cur.execute(f"SET LOCAL statement_timeout = '{STATEMENT_TIMEOUT}'")
            cur.execute(_SEAT_SELECT + "o.operator_id = %s FOR SHARE OF o",
                        (tenant_id, operator.operator_id))
            if cur.fetchone() is None:
                raise _UNWITNESSED
            # ponytail: the same-command wait reuses STATEMENT_TIMEOUT, so a
            # first press longer than that leaves its twin outcome unknown; a
            # bound of its own is the upgrade if measured latency needs one.
            cur.execute(f"SET LOCAL lock_timeout = '{STATEMENT_TIMEOUT}'")
            cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                        (_lock_key(tenant_id, command_id),))
            cur.execute(f"SET LOCAL lock_timeout = '{LOCK_TIMEOUT}'")
            cur.execute(_COMMAND_ROW, (tenant_id, command_id))
            existing = cur.fetchone()
            if existing is not None:
                if str(existing[5]) != operator.operator_id:
                    raise CommandUnavailable(UNAVAILABLE)
                if existing[6] != digest:
                    raise BindingMismatch(command_id)
                _rollback(conn)
                return _outcome(existing)
            claimed = True
            card_id, target = op.resolve(cur, tenant_id, body)
            try:
                with conn.transaction():
                    written = op.write(conn, tenant_id=tenant_id,
                                       operator=operator, request=body)
                # `status` last: no projection can overwrite it.
                state, result = "done", {**op.result(written), "status": 200}
            except tuple(r[0] for r in op.refusals) as exc:
                status, sentence = next(
                    (s, src(exc)) for cls, s, src in op.refusals
                    if isinstance(exc, cls))
                state, result = "refused", {"status": status,
                                            "detail": sentence}
            cur.execute(
                "INSERT INTO spine.operator_commands (tenant_id, command_id, "
                "operator_id, operation, subject_kind, card_id, target, "
                "request_sha256, state, result) VALUES "
                "(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) "
                "RETURNING command_id, operation, state, result, decided_at",
                (tenant_id, command_id, operator.operator_id, op.name,
                 op.subject_kind, card_id, target, digest, state,
                 json.dumps(result)))
            row = cur.fetchone()
        if conn.info.transaction_status != TransactionStatus.INTRANS:
            raise RuntimeError("the command transaction is not open at COMMIT")
        committing = True
        conn.execute("COMMIT")
        return _outcome(row)
    except (CommandUnavailable, BindingMismatch, HTTPException):
        _rollback(conn)
        raise
    except _FlatMiss as exc:
        _rollback(conn)
        raise HTTPException(status_code=404, detail=exc.args[0]) from exc
    except psycopg.Error as exc:
        _rollback(conn)
        if _console_conflict(exc):
            raise HTTPException(status_code=409,
                                detail=CONSOLE_CONFLICT) from exc
        lost = committing and isinstance(exc, psycopg.OperationalError) \
            and not isinstance(exc, psycopg.errors.QueryCanceled)
        raise _failure(exc, unknown=lost or not claimed) from exc
    except Exception as exc:
        _rollback(conn)
        raise _failure(exc, unknown=not claimed) from exc


def _failure(exc: BaseException, *, unknown: bool) -> Exception:
    if unknown:
        log_cause("outcome unknown", exc)
        return OutcomeUnknown(exc)
    log_cause("not done", exc)
    return NotDone(exc)


# ── outcome ──────────────────────────────────────────────────────────────
def outcome(conn, *, tenant_id: str, operator_id: str,
            command_id: str) -> Outcome | None:
    """The stored outcome of this operator's command, or None if none is.

    It reads in a transaction this function owns, on an idle connection,
    and waits for a press of the same command id in flight (the shared form
    of its advisory lock, bounded by `STATEMENT_TIMEOUT`); a wait past that
    bound, or any other failure, raises `OutcomeUnknown`."""
    try:
        with conn.cursor() as cur:
            cur.execute("BEGIN")
            cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
            assert_session_tenant(cur, tenant_id)
            _gate(cur, tenant_id)
            cur.execute(f"SET LOCAL statement_timeout = '{STATEMENT_TIMEOUT}'")
            cur.execute("SELECT pg_advisory_xact_lock_shared(hashtext(%s))",
                        (_lock_key(tenant_id, command_id),))
            cur.execute(_COMMAND_ROW + " AND c.operator_id = %s",
                        (tenant_id, command_id, operator_id))
            row = cur.fetchone()
        conn.execute("COMMIT")
    except CommandUnavailable:
        _rollback(conn)
        raise
    except Exception as exc:
        _rollback(conn)
        raise _failure(exc, unknown=True) from exc
    return None if row is None else _outcome(row)
