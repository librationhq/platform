"""The six known-ID command routes. The direct operator routes are unchanged."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable
from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ValidationError
from starlette.concurrency import run_in_threadpool

from packages.spine.api.console_api import (
    DischargeIn, DispositionIn, HandoffIn, RatifyIn, ResolveNoticeIn, StaleResolveIn,
)
from packages.spine.api.session import WitnessedOperator, _conn, require_operator
from packages.spine.escalation import resolve_stale_task
from packages.spine.notify.lifecycle import resolve_notice
from packages.spine.protect import discharge_audience
from packages.spine.reasons import has_visible_character
from packages.spine.triage import operator_commands
from packages.spine.triage.ratify import dispose_not_campus, ratify
from packages.spine.triage.release import confirm_handoff


router = APIRouter(prefix="/api/console/commands")


class Command(BaseModel):
    command_id: UUID
    card_id: UUID


class HandoffCommand(Command, HandoffIn):
    pass


class RatifyCommand(Command, RatifyIn):
    pass


class NotCampusCommand(Command, DispositionIn):
    pass


class StaleCommand(Command, StaleResolveIn):
    task_id: UUID


class DischargeCommand(Command, DischargeIn):
    audience_idx: int


class NoticeCommand(Command, ResolveNoticeIn):
    notice_id: UUID


@dataclass(frozen=True)
class Operation:
    model: type[Command]
    writer: Callable
    # Only commands with targets other than the card have a separate check.
    target: str | None = None
    target_query: str | None = None


_OPERATIONS = {
    "handoff-confirm": Operation(HandoffCommand, confirm_handoff),
    "ratify": Operation(RatifyCommand, ratify),
    "not-campus": Operation(NotCampusCommand, dispose_not_campus),
    "stale-resolve": Operation(
        StaleCommand, resolve_stale_task, "task_id",
        "SELECT 1 FROM spine.escalation_tasks "
        "WHERE tenant_id = %s AND card_id = %s AND task_id = %s",
    ),
    "audience-discharge": Operation(
        DischargeCommand, discharge_audience, "audience_idx",
        "SELECT 1 FROM spine.audiences "
        "WHERE tenant_id = %s AND card_id = %s AND audience_idx = %s",
    ),
    "notice-resolve": Operation(
        NoticeCommand, resolve_notice, "notice_id",
        "SELECT 1 FROM spine.notices "
        "WHERE tenant_id = %s AND card_id = %s AND notice_id = %s",
    ),
}


def _reply(status: int, **body) -> JSONResponse:
    return JSONResponse(status_code=status, content=body, headers={"Cache-Control": "no-store"})


def _receipt(outcome: operator_commands.Outcome, status: int):
    return _reply(status, command_id=str(outcome.command_id), operation=outcome.operation,
                  state=outcome.state)


def _submit(name: str, spec: Operation, command: Command, operator: WitnessedOperator):
    tenant_id = operator.tenant_id
    fields = command.model_dump(mode="json", exclude={"command_id"})
    if name in {"audience-discharge", "notice-resolve"} and not has_visible_character(fields["reason"]):
        return _reply(422, state="invalid")
    # The task and notice writers take their own identifiers. Their declared
    # card is still bound into the command and checked in the transaction.
    writer_fields = fields
    if spec.target in {"task_id", "notice_id"}:
        writer_fields = {key: value for key, value in fields.items() if key != "card_id"}
    try:
        with _conn() as conn:
            def check_target(cur):
                if spec.target_query:
                    cur.execute(spec.target_query, (tenant_id, fields["card_id"], fields[spec.target]))
                    if cur.fetchone() is None:
                        raise operator_commands.Unavailable

            def write(handle):
                spec.writer(conn, tenant_id=tenant_id, actor_ref=handle, **writer_fields)

            result = operator_commands.submit(
                conn, tenant_id=tenant_id, operator_id=operator.operator_id,
                command_id=command.command_id, operation=name, fields=fields,
                write=write, check_target=check_target,
            )
    except operator_commands.Unavailable:
        return _reply(404, state="unavailable")
    except operator_commands.BindingConflict:
        return _reply(409, state="conflict")
    except psycopg.Error:
        # A driver error may be a lost COMMIT response. Do not say the act
        # failed, and do not repeat it before the caller asks about its ID.
        return _reply(503, state="unknown")
    return _receipt(result, 200 if result.state == "committed" else 409)


@router.post("/{operation}")
async def submit_command(
    operation: str, request: Request, operator: WitnessedOperator = Depends(require_operator),
) -> JSONResponse:
    spec = _OPERATIONS.get(operation)
    if spec is None:
        return _reply(404, state="unavailable")
    try:
        command = spec.model.model_validate_json(await request.body())
        operator_commands.command_issued_at(command.command_id)
    except (ValidationError, ValueError):
        return _reply(422, state="invalid")
    return await run_in_threadpool(_submit, operation, spec, command, operator)


@router.get("/{command_id}")
def known_outcome(
    command_id: str, operator: WitnessedOperator = Depends(require_operator),
) -> JSONResponse:
    try:
        identifier = UUID(command_id)
        operator_commands.command_issued_at(identifier)
    except ValueError:
        return _reply(422, state="invalid")
    try:
        with _conn() as conn:
            result = operator_commands.outcome(
                conn, tenant_id=operator.tenant_id, operator_id=operator.operator_id,
                command_id=identifier,
            )
    except operator_commands.Unavailable:
        return _reply(404, state="unavailable")
    except psycopg.Error:
        return _reply(503, state="unknown")
    return _receipt(result, 200)
