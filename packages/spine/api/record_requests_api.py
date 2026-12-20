"""THE SHIELD SEATS' READ AND ACTS ON RECORD REQUESTS (issue #528, slice 0).

`GET /api/console/record-requests` lists every request on this campus for a
witnessed seat holding `shield_officer` or `shield_backup` (0137;
`roles.holds`): both seats read every request from the moment it is filed.
Any other seat gets one fixed 403; no session gets the guard's 401.

  * `POST …/{request_id}/answer {answer_class}`: one of the closed four
    (`proofing_needed` interim; `answered_after_proof`, `not_proved`,
    `not_a_record_request` final). No free text: nothing a seat types
    reaches her page or the seal.
  * `POST …/{request_id}/pass {reason}`: the officer passes a request to the
    backup, with a reason from a closed set; it never returns to her, and she
    cannot answer it after.
  * `POST …/floods/{flood_id}/end {answer_all_not_a_record_request}`: a seat
    closes a flood episode, and may give the set it marked one bulk
    `not_a_record_request`.

Each act is sealed in the witnessed seat's name (`record_requests`). The
short reference is a reference, never proof of who asked: the list says so
in its own field. The words here are routine errors, the hand's.
"""
from __future__ import annotations

import os
import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict

from packages.spine import access, record_requests as rr
from packages.spine.api import json_strict, session
from packages.spine.api.session import (
    WitnessedOperator, _conn, require_operator)
from packages.spine.pii import non_fictional_pii
from packages.spine.reasons import is_visible_single_line, require_canonical_uuid

router = APIRouter(prefix="/api/console/record-requests", tags=["console"])

NOT_A_SHIELD_SEAT = ("this seat does not hold the shield officer's or the "
                     "shield backup's role on this campus; record requests "
                     "are read and answered by those two seats only")
FLAT_MISS = ("no record request is readable for that id from this seat — it "
             "may not exist or may belong to another campus. This refusal "
             "does not say which, deliberately.")
REFUSED = {
    "passed": ("this seat passed the request to the backup; it does not "
               "return to this seat while an active backup holds it"),
    "answered": "this request already has that answer, or a final one",
    "closed": "this flood episode is already closed",
    "officer_only": "only the shield officer passes a request to the backup",
    # (round two, decision A) a pass needs someone to receive it
    "no_backup": ("no active seat holds the backup's role, so nobody could "
                  "receive this request: it stays yours to answer"),
}
REFERENCE_IS = "a reference for finding the request, never proof of identity"


class AnswerIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    answer_class: Literal["proofing_needed", "answered_after_proof",
                          "not_proved", "not_a_record_request"]


class PassIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: Literal["may_concern_me", "conflict_of_interest",
                    "cannot_answer_in_time"]


class FloodCloseIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    answer_all_not_a_record_request: bool


def _require_campus_operator(
    operator: WitnessedOperator,
) -> tuple[str, WitnessedOperator]:
    """Verify exact `WitnessedOperator` bound to this campus's canonical
    `SPINE_TENANT_ID`, returning `(canonical_tenant_id, clean_operator)` or
    raising HTTP 403 before opening any database connection or seal (#3310)."""
    if type(operator) is not session.WitnessedOperator:
        raise HTTPException(
            status_code=403,
            detail="this seat does not belong to this campus",
        )
    try:
        if (
            operator.model_extra is not None
            or operator.__pydantic_private__ is not None
            or operator.__private_attributes__
            is not session.WitnessedOperator.__private_attributes__
        ):
            raise HTTPException(
                status_code=403,
                detail="this seat does not belong to this campus",
            )
        op_id_raw = operator.operator_id
        op_tenant_raw = operator.tenant_id
        op_handle = operator.handle
        op_display_name = operator.display_name
        op_campus = operator.campus
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=403,
            detail="this seat does not belong to this campus",
        ) from None
    raw_env = os.environ.get("SPINE_TENANT_ID")
    if (
        type(raw_env) is not str
        or type(op_id_raw) is not str
        or type(op_tenant_raw) is not str
        or type(op_handle) is not str
        or type(op_display_name) is not str
        or type(op_campus) is not str
        or access._HANDLE.fullmatch(op_handle) is None
        or "email" in non_fictional_pii(op_handle)
        or not is_visible_single_line(op_handle)
        or not is_visible_single_line(op_display_name)
        or not is_visible_single_line(op_campus)
    ):
        raise HTTPException(
            status_code=403,
            detail="this seat does not belong to this campus",
        )
    try:
        configured = require_canonical_uuid(
            raw_env, field="SPINE_TENANT_ID"
        )
        op_tenant = require_canonical_uuid(
            op_tenant_raw, field="operator.tenant_id"
        )
        op_id = require_canonical_uuid(
            op_id_raw, field="operator.operator_id"
        )
    except (KeyError, ValueError):
        raise HTTPException(
            status_code=403,
            detail="this seat does not belong to this campus",
        ) from None
    if op_tenant != configured:
        raise HTTPException(
            status_code=403,
            detail="this seat does not belong to this campus",
        )
    clean_operator = session.WitnessedOperator(
        operator_id=op_id,
        handle=op_handle,
        display_name=op_display_name,
        tenant_id=op_tenant,
        campus=op_campus,
    )
    return op_tenant, clean_operator


def _seat(conn, operator: WitnessedOperator, *,
          tenant_id: str | None = None) -> str:
    canonical_tenant, clean_operator = _require_campus_operator(operator)
    if tenant_id is not None:
        if type(tenant_id) is not str:
            raise HTTPException(
                status_code=403,
                detail="this seat does not belong to this campus",
            )
        try:
            expected = require_canonical_uuid(tenant_id, field="tenant_id")
        except ValueError:
            raise HTTPException(
                status_code=403,
                detail="this seat does not belong to this campus",
            ) from None
        if expected != canonical_tenant:
            raise HTTPException(
                status_code=403,
                detail="this seat does not belong to this campus",
            )
    role = rr.shield_role(conn, tenant_id=canonical_tenant,
                          handle=clean_operator.handle)
    if role is None:
        raise HTTPException(403, detail=NOT_A_SHIELD_SEAT)
    return role


def _refused(exc: rr.Refused) -> HTTPException:
    return HTTPException(409, detail=REFUSED[exc.why])


@router.get("")
def read_requests(operator: WitnessedOperator = Depends(require_operator)):
    tenant_id, clean_operator = _require_campus_operator(operator)
    with _conn() as conn:
        _seat(conn, clean_operator, tenant_id=tenant_id)
        out = rr.list_requests(conn, tenant_id=tenant_id,
                               seat=clean_operator.handle)
        served = {**out, "reference_is": REFERENCE_IS}
        with conn.cursor() as cur:
            access.seal(cur, "GET /api/console/record-requests",
                        tenant_id=tenant_id, seat=clean_operator, served=served)
    return served


@router.post("/{request_id}/answer")
def answer_request(
    request_id: uuid.UUID,
    body: AnswerIn,
    operator: WitnessedOperator = Depends(require_operator),
    _strict_json: None = Depends(json_strict.require_strict_json),
):
    tenant_id, clean_operator = _require_campus_operator(operator)
    with _conn() as conn:
        _seat(conn, clean_operator, tenant_id=tenant_id)
        try:
            rr.answer(conn, tenant_id=tenant_id, request_id=str(request_id),
                      seat=clean_operator.handle, answer_class=body.answer_class)
        except rr.NotFound:
            raise HTTPException(404, detail=FLAT_MISS) from None
        except rr.Refused as exc:
            raise _refused(exc) from None
    return {"request_id": str(request_id), "answer_class": body.answer_class,
            "answered_by": clean_operator.handle}


@router.post("/{request_id}/pass")
def pass_request(
    request_id: uuid.UUID,
    body: PassIn,
    operator: WitnessedOperator = Depends(require_operator),
    _strict_json: None = Depends(json_strict.require_strict_json),
):
    tenant_id, clean_operator = _require_campus_operator(operator)
    with _conn() as conn:
        if _seat(conn, clean_operator, tenant_id=tenant_id) != "shield_officer":
            raise _refused(rr.Refused("officer_only"))
        try:
            rr.pass_to_backup(conn, tenant_id=tenant_id,
                              request_id=str(request_id),
                              seat=clean_operator.handle, reason=body.reason)
        except rr.NotFound:
            raise HTTPException(404, detail=FLAT_MISS) from None
        except rr.Refused as exc:
            raise _refused(exc) from None
    return {"request_id": str(request_id), "passed_to": "shield_backup",
            "passed_by": clean_operator.handle, "reason": body.reason}


@router.post("/floods/{flood_id}/end")
def close_flood(
    flood_id: uuid.UUID,
    body: FloodCloseIn,
    operator: WitnessedOperator = Depends(require_operator),
    _strict_json: None = Depends(json_strict.require_strict_json),
):
    tenant_id, clean_operator = _require_campus_operator(operator)
    with _conn() as conn:
        _seat(conn, clean_operator, tenant_id=tenant_id)
        try:
            n = rr.close_flood(
                conn, tenant_id=tenant_id, flood_id=str(flood_id),
                seat=clean_operator.handle,
                answer_all=body.answer_all_not_a_record_request)
        except rr.NotFound:
            raise HTTPException(404, detail=FLAT_MISS) from None
        except rr.Refused as exc:
            raise _refused(exc) from None
    return {"flood_id": str(flood_id), "answered": n,
            "closed_by": clean_operator.handle}
