"""The owned command routes: `POST /api/console/commands/{operation}` and
`GET /api/console/commands/{command_id}`, both behind `require_operator`. This
module holds only the HTTP mapping; `packages/spine/triage/operator_commands.py`
holds `parse`, `submit`, `outcome` and the six operations performed at this
head. On a tenant that is not synthetic both routes answer 404
"Command unavailable." (founder ruling F1) before any read of
`spine.operator_commands`; a POST's body is checked first, so a malformed body
answers 422 on any campus. The legacy console routes serve unchanged (A5).

The answers: 200 the stored outcome (a first POST, its replay and the GET read
one stored row through `_body`); 401 the session guard's own refusal, before
the body is read; 404 "Command unavailable." or the legacy flat miss for a
subject this tenant cannot see; 409 a stored refusal (the writer's own
sentence, replayed), a reused command id with a different request, or the
console's conflict words (not stored); 422 "Invalid command input." (root
ruling F2) or the legacy whitespace belt. A press that held its command,
read that no outcome is stored and then failed re-reads the command id under
the shared form of its lock and answers what it holds: the stored outcome
(200, or the stored refusal), or 404 or 409 as a first read of that row
would, or 404 when the campus closed after its gate; 503 not done only when
that re-read found no outcome stored and no press of that command id waiting
for the lock. 503 outcome unknown for every other failure: the connection,
the session tenant, the gate's statement, the wait for another press of the
same command id, the seat row, the row read, a connection lost while COMMIT
is in flight, a re-read that finds a press of that id waiting for the lock
or cannot finish, and a GET that finds such a press or cannot finish its
read. A GET waits for a press of that command id that holds the lock or
asked for it first, and never answers not done; it answers 404 for this
operator's command id only when no row is stored for this operator and no
press of the id holds or awaits its lock at the read. A press asks for that
lock right after its gate, so a press not yet past its gate is not seen.
Every answer this module builds carries `Cache-Control: no-store`; the
session guard's 401 is built in `packages/spine/api/session.py` and does not.
"""
from __future__ import annotations

import os
import uuid

import psycopg
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

from packages.spine.api.session import (WitnessedOperator, _conn,
                                        require_operator)
from packages.spine.reasons import has_visible_character
from packages.spine.triage import operator_commands as oc

router = APIRouter(prefix="/api/console/commands",
                   tags=["console-commands"])

_NO_STORE = {"Cache-Control": "no-store"}

#: Founder ruling F2's sentence for invalid input.
INVALID = "Invalid command input."

# DRAFT (A6): operator words, unseated
MISMATCH = ("This command was already used for a different request. "
            "Nothing new was done.")
# DRAFT (A6): operator words, unseated
NOT_DONE = ("Not done: the database could not complete this command. "
            "Nothing changed. Try again.")
# DRAFT (A6): operator words, unseated
UNKNOWN = ("Command outcome unknown. Check this command's outcome before "
           "acting again.")

#: The legacy whitespace belts, per operation (the triage module's copies).
_BELTS = {"audience-discharge": oc.DISCHARGE_BELT,
          "notice-resolve": oc.NOTICE_BELT}


def _answer(status: int, content: dict) -> JSONResponse:
    return JSONResponse(status_code=status, content=content,
                        headers=_NO_STORE)


def _body(outcome: oc.Outcome) -> dict:
    return {"command_id": outcome.command_id,
            "operation": outcome.operation, "state": outcome.state,
            "result": outcome.result, "decided_at": outcome.decided_at}


def _post(operation: str, raw: bytes,
          operator: WitnessedOperator) -> JSONResponse:
    try:
        request = oc.parse(operation, raw)
    except oc.CommandUnavailable:
        return _answer(404, {"detail": oc.UNAVAILABLE})
    except oc.InvalidInput:
        return _answer(422, {"detail": INVALID})
    belt = _BELTS.get(operation)
    if belt is not None and not has_visible_character(request.fields.reason):
        return _answer(422, {"detail": belt})
    tenant_id = os.environ["SPINE_TENANT_ID"]
    try:
        with _conn() as conn:
            outcome = oc.submit(conn, tenant_id=tenant_id, operator=operator,
                                request=request)
    except oc.CommandUnavailable:
        return _answer(404, {"detail": oc.UNAVAILABLE})
    except oc.BindingMismatch:
        return _answer(409, {"detail": MISMATCH})
    except oc.OutcomeUnknown:
        return _answer(503, {"detail": UNKNOWN})
    except oc.NotDone:
        return _answer(503, {"detail": NOT_DONE})
    except HTTPException as exc:
        return _answer(exc.status_code, {"detail": exc.detail})
    except psycopg.Error as exc:
        # The connection itself (connect, or the session GUC before submit):
        # no press held its command, so whether it is done is unknown.
        oc.log_cause("outcome unknown", exc)
        raise oc.OutcomeUnknown(exc) from exc
    return _stored(outcome)


def _stored(outcome: oc.Outcome) -> JSONResponse:
    if outcome.state == "done":
        return _answer(200, _body(outcome))
    return _answer(outcome.result["status"],
                   {"detail": outcome.result["detail"], **_body(outcome)})


@router.post("/{operation}")
async def post_command(
    operation: str, http: Request,
    operator: WitnessedOperator = Depends(require_operator),
) -> JSONResponse:
    """One owned command. The guard runs before the body is read."""
    raw = await http.body()
    try:
        return await run_in_threadpool(_post, operation, raw, operator)
    except oc.OutcomeUnknown:
        return _answer(503, {"detail": UNKNOWN})


def _get(command_id: str, operator: WitnessedOperator) -> JSONResponse:
    try:
        canonical = str(uuid.UUID(command_id))
    except ValueError:
        return _answer(422, {"detail": INVALID})
    tenant_id = os.environ["SPINE_TENANT_ID"]
    try:
        with _conn() as conn:
            outcome = oc.outcome(conn, tenant_id=tenant_id,
                                 operator_id=operator.operator_id,
                                 command_id=canonical)
    except oc.CommandUnavailable:
        return _answer(404, {"detail": oc.UNAVAILABLE})
    except psycopg.Error as exc:
        oc.log_cause("outcome unknown", exc)
        raise oc.OutcomeUnknown(exc) from exc
    if outcome is None:
        return _answer(404, {"detail": oc.UNAVAILABLE})
    return _answer(200, _body(outcome))


@router.get("/{command_id}")
async def get_command(
    command_id: str,
    operator: WitnessedOperator = Depends(require_operator),
) -> JSONResponse:
    """This operator's stored outcome for one command id."""
    try:
        return await run_in_threadpool(_get, command_id, operator)
    except oc.OutcomeUnknown:
        return _answer(503, {"detail": UNKNOWN})
