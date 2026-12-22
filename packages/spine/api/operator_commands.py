"""Command-ID header seam for the six triage acts and known-ID outcome lookup.

DD-051: ONLY the six declared triage POST routes in `console_api.py` depend on
`read_command_id` (and read `COMMAND_ID_HEADER`). Every other route — starting
with `POST /api/console/send-posture/freeze` — ignores the header byte-for-byte.

DD-052: The triage act and its witnessed command outcome commit atomically in
one database transaction. A writer 409 is committed with the command claim and
replayed byte-for-byte. 401, 422, flat 404, any 5xx, commit abort, and a
house-fault tenancy-context 409 (`TenancyContextError`) are stored nowhere.

DD-053: Four command-id refusals write nothing and answer with a routine
sentence that names nobody and echoes nothing:
  1. Malformed command ID (422),
  2. Same command ID reused for another route, target, or body (409),
  3. Same command ID past its retention window (409 on submit, 404 on lookup),
  4. Second concurrent request under one command ID at the same moment (409).
"""
from __future__ import annotations

from typing import Callable

import psycopg
from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import JSONResponse

from packages.spine import roles
from packages.spine.api.session import WitnessedOperator, _conn, require_operator
from packages.spine.tenancy import TenancyContextError, assert_session_tenant
from packages.spine.triage import operator_commands


COMMAND_ID_HEADER = "X-Command-Id"

REFUSAL_MALFORMED_ID = "The command id is not valid."
REFUSAL_BINDING_CONFLICT = (
    "This command id was already used for a different request."
)
REFUSAL_WINDOW_UNAVAILABLE = (
    "This command id is outside its active retention window and cannot be used."
)
REFUSAL_CONCURRENT = (
    "This command is already in flight. Wait for the first request to finish "
    "before checking its outcome or retrying."
)
REFUSAL_UNAVAILABLE = "This command outcome is unavailable."
REFUSAL_TENANCY_CONTEXT = "The session tenant context could not be verified."
REFUSAL_UNKNOWN = (
    "The command outcome could not be confirmed. Check the command id before "
    "retrying."
)

router = APIRouter(prefix="/api/console/commands", tags=["console-commands"])


def _is_transient_db_cause(exc: BaseException) -> bool:
    """True when `assert_session_tenant()` wrapped a transient psycopg outage
    rather than a malformed `app.tenant_id` UUID (`InvalidTextRepresentation`)."""
    cause = exc.__cause__
    return (
        isinstance(cause, psycopg.Error)
        and not isinstance(cause, psycopg.errors.InvalidTextRepresentation)
    )


def _canonical_json(obj):
    """Recursively sort dict keys so stock JSONResponse emits byte-for-byte
    identical JSON on both initial replies and PostgreSQL jsonb replays."""
    if isinstance(obj, dict):
        return {k: _canonical_json(obj[k]) for k in sorted(obj)}
    if isinstance(obj, list):
        return [_canonical_json(v) for v in obj]
    return obj


def _reply(status: int, content: dict) -> JSONResponse:
    return JSONResponse(
        content=_canonical_json(content),
        status_code=status,
        headers={"Cache-Control": "no-store"},
    )


def read_command_id(
    command_id: list[str] | None = Header(default=None, alias=COMMAND_ID_HEADER),
) -> list[str] | None:
    """FastAPI dependency bound ONLY to the six declared triage POST routes."""
    return command_id


def _parse_header(values: list[str]):
    if len(values) != 1:
        raise ValueError("multiple command_id headers")
    return operator_commands.parse_command_id(values[0])


def _forbid_shield_seat(
    conn, tenant_id: str, operator: WitnessedOperator,
) -> None:
    """Ruling 140 defense-in-depth shield-seat exclusion."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        if roles.is_shield_seat(cur, tenant_id, operator.handle):
            raise HTTPException(
                status_code=403,
                detail={
                    "code": "shield_seat",
                    "message": roles.SHIELD_SEAT_MESSAGE,
                },
            )


def _require_non_shield_command_lookup_operator(
    operator: WitnessedOperator = Depends(require_operator),
) -> WitnessedOperator:
    """Pre-validation Ruling-140 shield-seat exclusion for
    `GET /api/console/commands/{command_id}` preserving DD-052/DD-053
    503/409 `no-store` contracts on DB outages and tenancy mismatches."""
    from packages.spine.api import console_api  # noqa: PLC0415

    try:
        with console_api._shield_conn() as conn:
            _forbid_shield_seat(conn, operator.tenant_id, operator)
    except TenancyContextError as exc:
        if _is_transient_db_cause(exc):
            raise HTTPException(
                status_code=503,
                detail=REFUSAL_UNKNOWN,
                headers={"Cache-Control": "no-store"},
            ) from None
        raise HTTPException(
            status_code=409,
            detail=REFUSAL_TENANCY_CONTEXT,
            headers={"Cache-Control": "no-store"},
        ) from None
    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail=REFUSAL_UNKNOWN,
            headers={"Cache-Control": "no-store"},
        ) from None
    return operator


def execute_with_command_id(
    *,
    conn_factory: Callable,
    tenant_id: str,
    operator: WitnessedOperator,
    command_id_values: list[str],
    operation: str,
    target: dict,
    body: dict,
    resolve_card: Callable[[object], str],
    write: Callable[[object, str], dict],
    refusal_exceptions: tuple[type[BaseException], ...],
    format_refusal: Callable[[Exception], str],
) -> JSONResponse:
    """Run one of the six triage acts under a command ID and replay on repeat."""
    try:
        identifier = _parse_header(command_id_values)
    except ValueError:
        return _reply(422, {"detail": REFUSAL_MALFORMED_ID})
    try:
        with conn_factory() as conn:
            _forbid_shield_seat(conn, tenant_id, operator)
            submission = operator_commands.submit(
                conn,
                tenant_id=tenant_id,
                operator_id=operator.operator_id,
                command_id=identifier,
                operation=operation,
                target=target,
                body=body,
                resolve_card=resolve_card,
                write=lambda handle: write(conn, handle),
                refusal_exceptions=refusal_exceptions,
                format_refusal=format_refusal,
            )
    except TenancyContextError as exc:
        if _is_transient_db_cause(exc):
            return _reply(503, {"detail": REFUSAL_UNKNOWN})
        return _reply(409, {"detail": REFUSAL_TENANCY_CONTEXT})
    except operator_commands.BindingConflict:
        return _reply(409, {"detail": REFUSAL_BINDING_CONFLICT})
    except operator_commands.ConcurrentCommand:
        return _reply(409, {"detail": REFUSAL_CONCURRENT})
    except operator_commands.WindowUnavailable:
        return _reply(409, {"detail": REFUSAL_WINDOW_UNAVAILABLE})
    except (
        operator_commands.TargetUnavailable,
        LookupError,
        operator_commands.Unavailable,
    ):
        # Collapse missing targets, foreign-tenant targets, W6-3 disentitled
        # cards, and cross-operator command IDs into one flat 404 so no
        # existence oracle separates a missing card from an implicated one.
        return _reply(404, {"detail": REFUSAL_UNAVAILABLE})
    except psycopg.Error:
        # A driver error may be a lost COMMIT response. Never claim the act
        # failed; the caller can ask GET /api/console/commands/{command_id}.
        return _reply(503, {"detail": REFUSAL_UNKNOWN})
    return _reply(submission.status_code, submission.body)


@router.get(
    "/{command_id}",
    response_class=JSONResponse,
    dependencies=[Depends(_require_non_shield_command_lookup_operator)],
)
def known_outcome(
    command_id: str,
    operator: WitnessedOperator = Depends(require_operator),
) -> JSONResponse:
    """Read a known command outcome for one exact ID (ruling 312).

    Enforces current operator, tenant, entitlement (card readability), and
    retention window. Excludes other operators, report text, claims, reasons,
    and expired or revoked associations.
    """
    try:
        identifier = operator_commands.parse_command_id(command_id)
    except ValueError:
        return _reply(422, {"detail": REFUSAL_MALFORMED_ID})
    try:
        with _conn() as conn:
            _forbid_shield_seat(conn, operator.tenant_id, operator)
            result = operator_commands.outcome(
                conn,
                tenant_id=operator.tenant_id,
                operator_id=operator.operator_id,
                command_id=identifier,
            )
    except operator_commands.Unavailable:
        return _reply(404, {"detail": REFUSAL_UNAVAILABLE})
    except TenancyContextError as exc:
        if _is_transient_db_cause(exc):
            return _reply(503, {"detail": REFUSAL_UNKNOWN})
        return _reply(409, {"detail": REFUSAL_TENANCY_CONTEXT})
    except psycopg.Error:
        return _reply(503, {"detail": REFUSAL_UNKNOWN})
    return _reply(200, {
        "command_id": str(result.command_id),
        "card_id": str(result.card_id),
        "operation": result.operation,
        "state": result.state,
    })
