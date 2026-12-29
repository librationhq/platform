"""Issue #3743 (Founder Ruling B3) — Retention Policies (two-human dual control),
Legal Holds, and Retention Clock Pauses HTTP router.

Routes mounted at `/api/console/retention`:
  * `GET  /api/console/retention` — overview of active schedule, policy history,
    pending proposals, W6-3/C3-4-filtered legal holds, and retention clocks +
    open pauses (with `access.seal` E10.2). `?clocks_after=` reads the clocks a
    page at a time; without it the answer holds every clock, as before.
  * `POST /api/console/retention/policies/proposals` — Step 1 of two-human dual
    control (`approver` | `shield_officer`, campus-wide `zone IS NULL`).
  * `POST /api/console/retention/policies/proposals/{proposal_id}/co-sign` —
    Step 2 of two-human dual control by a distinct authorized operator;
    atomically establishes/supersedes `spine.retention_policies`.
  * `POST /api/console/retention/policies/proposals/{proposal_id}/refuse` —
    terminal refusal by a distinct authorized operator.
  * `POST /api/console/retention/policies/proposals/{proposal_id}/revoke` —
    retraction of a pending proposal by initiator or authorized peer.
  * `POST /api/console/retention/legal-holds` — place a legal hold
    (`shield_officer` | `shield_backup` | `approver`, `zone IS NULL`).
  * `POST /api/console/retention/legal-holds/{hold_id}/lift` — lift a legal hold.
  * `POST /api/console/retention/clocks/{clock_id}/pause` — manual clock pause.
  * `POST /api/console/retention/clocks/{clock_id}/resume` — resume manual pause
    (worker-managed pauses refused 409).

Never exposes a single-human policy establish endpoint. Does NOT apply
`_forbid_shield_seat`: Ruling 140 explicitly authorizes `shield_officer` /
`shield_backup` on retention governance and holds.
"""
from __future__ import annotations

from datetime import datetime
import logging
import os
import re
from typing import Annotated, Any, Literal
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
import psycopg
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from packages.spine import access, dual_control, retention
from packages.spine.api import json_strict, session
from packages.spine.api.session import WitnessedOperator, _conn, require_operator
from packages.spine.pii import non_fictional_pii
from packages.spine.reasons import (
    has_visible_character,
    is_visible_single_line,
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.tenancy import TenancyContextError, assert_session_tenant

router = APIRouter(prefix="/api/console/retention", tags=["console"])
_LOG = logging.getLogger(__name__)

_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f]")
_POLICY_REF_RE = re.compile(r"\A[!-~]{1,128}\Z")
_HEX64_RE = re.compile(r"\A[0-9a-fA-F]{64}\Z")

_NOT_THIS_CAMPUS = "this seat does not belong to this campus"
_NOT_AUTHORIZED = (
    "this seat does not hold an active campus-wide retention role on this campus"
)
_FLAT_MISS_RETENTION = (
    "no retention record is readable for that id from this seat — it may not "
    "exist or may belong to another campus. This refusal does not say which, "
    "deliberately."
)
_STATE_CONFLICT = (
    "that retention action conflicts with the current state; refresh and "
    "review before acting again"
)


def _validate_plain_reason(value: object) -> str:
    if type(value) is not str:
        raise ValueError("reason must be a single-line plain text string")
    if _CONTROL_RE.search(value):
        raise ValueError(
            "a recorded reason is one line of plain text without control characters"
        )
    require_visible_single_line(
        value,
        empty_message="a recorded reason must contain a visible character",
        field="reason",
    )
    dual_control.validate_visible_reason(
        value, field_name="reason", max_length=retention.MAX_REASON_LENGTH
    )
    return value


def _require_strict_int(value: object, *, field: str) -> int:
    if type(value) is not int:
        raise ValueError(f"{field} must be an integer")
    return value


def _require_strict_str(value: object, *, field: str) -> str:
    if type(value) is not str:
        raise ValueError(f"{field} must be a string")
    return value


# ── Request schemas (`extra="forbid"`) ────────────────────────────────────


class PolicyProposalCreateIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    policy_ref: str
    retention_seconds: int
    reason: str
    data_class: Literal["report_content"] = "report_content"
    ttl_seconds: int = retention.DEFAULT_PROPOSAL_TTL_SECONDS

    @field_validator("policy_ref", mode="before")
    @classmethod
    def _v_policy_ref(cls, v: object) -> str:
        s = _require_strict_str(v, field="policy_ref")
        if not _POLICY_REF_RE.fullmatch(s):
            raise ValueError(
                "policy_ref must be 1..128 printable ASCII non-whitespace characters"
            )
        return s

    @field_validator("retention_seconds", mode="before")
    @classmethod
    def _v_retention_seconds(cls, v: object) -> int:
        n = _require_strict_int(v, field="retention_seconds")
        if not (
            retention.MIN_RETENTION_SECONDS <= n <= retention.MAX_RETENTION_SECONDS
        ):
            raise ValueError(
                f"retention_seconds must be between "
                f"{retention.MIN_RETENTION_SECONDS} and "
                f"{retention.MAX_RETENTION_SECONDS}"
            )
        return n

    @field_validator("ttl_seconds", mode="before")
    @classmethod
    def _v_ttl_seconds(cls, v: object) -> int:
        n = _require_strict_int(v, field="ttl_seconds")
        if not (
            retention.MIN_PROPOSAL_TTL_SECONDS
            <= n
            <= retention.MAX_PROPOSAL_TTL_SECONDS
        ):
            raise ValueError(
                f"ttl_seconds must be between "
                f"{retention.MIN_PROPOSAL_TTL_SECONDS} and "
                f"{retention.MAX_PROPOSAL_TTL_SECONDS}"
            )
        return n

    @field_validator("reason", mode="before")
    @classmethod
    def _v_reason(cls, v: object) -> str:
        return _validate_plain_reason(v)


class PolicyProposalCoSignIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_commitment: str
    reason: str

    @field_validator("expected_commitment", mode="before")
    @classmethod
    def _v_commitment(cls, v: object) -> str:
        s = _require_strict_str(v, field="expected_commitment")
        if not _HEX64_RE.fullmatch(s):
            raise ValueError(
                "expected_commitment must be a 64-character hexadecimal SHA-256 digest"
            )
        return s.lower()

    @field_validator("reason", mode="before")
    @classmethod
    def _v_reason(cls, v: object) -> str:
        return _validate_plain_reason(v)


class ReasonIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str

    @field_validator("reason", mode="before")
    @classmethod
    def _v_reason(cls, v: object) -> str:
        return _validate_plain_reason(v)


class TenantScopeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["tenant"]


class CardScopeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["card"]
    card_id: uuid.UUID

    @field_validator("card_id", mode="before")
    @classmethod
    def _v_card_id(cls, v: object) -> uuid.UUID:
        s = _require_strict_str(v, field="card_id")
        try:
            return uuid.UUID(require_canonical_uuid(s, field="card_id"))
        except ValueError:
            raise ValueError("card_id must be a canonical lowercase UUID") from None


class ReportScopeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["report"]
    report_id: uuid.UUID

    @field_validator("report_id", mode="before")
    @classmethod
    def _v_report_id(cls, v: object) -> uuid.UUID:
        s = _require_strict_str(v, field="report_id")
        try:
            return uuid.UUID(require_canonical_uuid(s, field="report_id"))
        except ValueError:
            raise ValueError("report_id must be a canonical lowercase UUID") from None


class PersonScopeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["person"]
    person_ref: str

    @field_validator("person_ref", mode="before")
    @classmethod
    def _v_person_ref(cls, v: object) -> str:
        s = _require_strict_str(v, field="person_ref")
        if not is_visible_single_line(s) or len(s) > 256:
            raise ValueError("person_ref must be 1..256 visible single-line characters")
        dual_control.validate_visible_reason(
            s, field_name="person_ref", max_length=256
        )
        return s.strip()


LegalHoldScopeIn = Annotated[
    TenantScopeIn | CardScopeIn | ReportScopeIn | PersonScopeIn,
    Field(discriminator="kind"),
]


class LegalHoldCreateIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    scope: LegalHoldScopeIn
    reason: str

    @field_validator("reason", mode="before")
    @classmethod
    def _v_reason(cls, v: object) -> str:
        return _validate_plain_reason(v)


class ClockPauseIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cause: Literal["hold", "discovery", "restore", "exit"]
    reason: str

    @field_validator("reason", mode="before")
    @classmethod
    def _v_reason(cls, v: object) -> str:
        return _validate_plain_reason(v)


class ClockResumeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str
    pause_id: uuid.UUID | None = None

    @field_validator("reason", mode="before")
    @classmethod
    def _v_reason(cls, v: object) -> str:
        return _validate_plain_reason(v)

    @field_validator("pause_id", mode="before")
    @classmethod
    def _v_pause_id(cls, v: object) -> uuid.UUID | None:
        if v is None:
            return None
        s = _require_strict_str(v, field="pause_id")
        try:
            return uuid.UUID(require_canonical_uuid(s, field="pause_id"))
        except ValueError:
            raise ValueError("pause_id must be a canonical lowercase UUID") from None


# ── Response schemas ──────────────────────────────────────────────────────


class PolicyOut(BaseModel):
    policy_id: str
    data_class: str
    policy_ref: str
    retention_seconds: int
    established_by: str
    established_at: datetime
    superseded_at: datetime | None = None
    superseded_by: str | None = None
    co_signed_by: str | None = None
    proposal_id: str | None = None


class ProposalOut(BaseModel):
    proposal_id: str
    data_class: str
    policy_ref: str
    retention_seconds: int
    action_commitment: str
    state: str
    proposed_by: str
    proposal_reason: str
    proposed_at: datetime
    ttl_seconds: int
    expires_at: datetime
    co_signed_by: str | None = None
    co_sign_reason: str | None = None
    co_signed_at: datetime | None = None
    decided_by: str | None = None
    decision_reason: str | None = None
    decided_at: datetime | None = None
    resulting_policy_id: str | None = None


class ProposalCoSignOut(BaseModel):
    proposal: ProposalOut
    policy: PolicyOut


class LegalHoldOut(BaseModel):
    hold_id: str
    scope: dict[str, Any]
    placed_by: str
    placed_at: datetime
    lifted_at: datetime | None = None


class LegalHoldLiftOut(BaseModel):
    hold_id: str
    lifted_by: str
    lifted_at: datetime


class OpenPauseOut(BaseModel):
    pause_id: str
    cause: str
    paused_by: str | None = None
    paused_at: datetime
    is_worker_pause: bool


class RetentionClockOut(BaseModel):
    clock_id: str
    card_id: str | None = None
    report_id: str | None = None
    subject_ref: str
    data_class: str
    policy_ref: str
    state: str
    expires_at: datetime
    shredded: bool = False
    open_pauses: list[OpenPauseOut] = Field(default_factory=list)


class RetentionPauseOut(BaseModel):
    pause_id: str
    clock_id: str
    cause: str
    paused_at: datetime
    state: str


class RetentionClockResumeOut(BaseModel):
    clock_id: str
    resumed_pause_ids: list[str]
    state: str
    effective_expires_at: datetime


class ClocksPageOut(BaseModel):
    """What `clocks` is of the whole list. `readable` false: the clocks could not
    be read, `clocks` is empty for that reason, and the rest of the answer stands."""

    readable: bool
    total: int | None = None
    before: int | None = None
    next_after: str | None = None
    kept: RetentionClockOut | None = None


class RetentionOverviewOut(BaseModel):
    active_policy: PolicyOut | None
    policy_history: list[PolicyOut]
    pending_proposals: list[ProposalOut]
    legal_holds: list[LegalHoldOut]
    clocks: list[RetentionClockOut]
    can_manage_policy: bool
    can_manage_holds: bool
    can_manage_person_holds: bool
    #: Set only when a page was asked for (`response_model_exclude_unset`).
    clocks_page: ClocksPageOut | None = None


# ── Auth & W6-3 session GUC discipline ────────────────────────────────────


def _require_campus_operator(
    operator: WitnessedOperator,
) -> tuple[str, WitnessedOperator]:
    """Verify exact `WitnessedOperator` bound to `SPINE_TENANT_ID` before DB open."""
    if type(operator) is not session.WitnessedOperator:
        raise HTTPException(status_code=403, detail=_NOT_THIS_CAMPUS)
    try:
        if (
            operator.model_extra is not None
            or operator.__pydantic_private__ is not None
            or operator.__private_attributes__
            is not session.WitnessedOperator.__private_attributes__
        ):
            raise HTTPException(status_code=403, detail=_NOT_THIS_CAMPUS)
        op_id_raw = operator.operator_id
        op_tenant_raw = operator.tenant_id
        op_handle = operator.handle
        op_display_name = operator.display_name
        op_campus = operator.campus
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=403, detail=_NOT_THIS_CAMPUS) from None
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
        raise HTTPException(status_code=403, detail=_NOT_THIS_CAMPUS)
    try:
        configured = require_canonical_uuid(raw_env, field="SPINE_TENANT_ID")
        op_tenant = require_canonical_uuid(op_tenant_raw, field="operator.tenant_id")
        op_id = require_canonical_uuid(op_id_raw, field="operator.operator_id")
    except (KeyError, ValueError):
        raise HTTPException(status_code=403, detail=_NOT_THIS_CAMPUS) from None
    if op_tenant != configured:
        raise HTTPException(status_code=403, detail=_NOT_THIS_CAMPUS)
    clean_operator = session.WitnessedOperator(
        operator_id=op_id,
        handle=op_handle,
        display_name=op_display_name,
        tenant_id=op_tenant,
        campus=op_campus,
    )
    return op_tenant, clean_operator


def _set_w63_session_gucs(
    cur, *, tenant_id: str, operator: WitnessedOperator
) -> None:
    """Bind all transaction-local W6-3 identity GUCs so `_elevated_implicated_card_ids`
    and `assert_session_tenant` see exact campus and seat identity."""
    cur.execute(
        "SELECT set_config('app.tenant_id', %s, true), "
        "       set_config('app.operator_id', %s, true), "
        "       set_config('app.reader_operator_id', %s, true), "
        "       set_config('app.operator_ref', %s, true), "
        "       set_config('app.reader_seat', %s, true)",
        (
            tenant_id,
            operator.operator_id,
            operator.operator_id,
            operator.handle,
            operator.handle,
        ),
    )


def _translate_retention_error(exc: Exception) -> HTTPException:
    if isinstance(exc, TenancyContextError):
        raise exc
    if isinstance(exc, PermissionError):
        return HTTPException(status_code=403, detail=_NOT_AUTHORIZED)
    if isinstance(exc, LookupError):
        return HTTPException(status_code=404, detail=_FLAT_MISS_RETENTION)
    if isinstance(
        exc,
        (
            retention.RetentionConflictError,
            ValueError,
            psycopg.errors.UniqueViolation,
            psycopg.errors.CheckViolation,
            psycopg.errors.SerializationFailure,
        ),
    ):
        return HTTPException(status_code=409, detail=_STATE_CONFLICT)
    raise exc


def _policy_to_out(item: dict[str, Any]) -> PolicyOut:
    return PolicyOut(
        policy_id=str(item["policy_id"]),
        data_class=str(item["data_class"]),
        policy_ref=str(item["policy_ref"]),
        retention_seconds=int(item["retention_seconds"]),
        established_by=str(item["established_by"]),
        established_at=item["established_at"],
        superseded_at=item.get("superseded_at"),
        superseded_by=item.get("superseded_by"),
        co_signed_by=item.get("co_signed_by"),
        proposal_id=item.get("proposal_id"),
    )


def _proposal_to_out(item: dict[str, Any]) -> ProposalOut:
    return ProposalOut(
        proposal_id=str(item["proposal_id"]),
        data_class=str(item["data_class"]),
        policy_ref=str(item["policy_ref"]),
        retention_seconds=int(item["retention_seconds"]),
        action_commitment=str(item["action_commitment"]),
        state=str(item["state"]),
        proposed_by=str(item["proposed_by"]),
        proposal_reason=str(item["proposal_reason"]),
        proposed_at=item["proposed_at"],
        ttl_seconds=int(item["ttl_seconds"]),
        expires_at=item["expires_at"],
        co_signed_by=item.get("co_signed_by"),
        co_sign_reason=item.get("co_sign_reason"),
        co_signed_at=item.get("co_signed_at"),
        decided_by=item.get("decided_by"),
        decision_reason=item.get("decision_reason"),
        decided_at=item.get("decided_at"),
        resulting_policy_id=item.get("resulting_policy_id"),
    )


def _clock_to_out(item: dict[str, Any]) -> RetentionClockOut:
    return RetentionClockOut(
        clock_id=str(item["clock_id"]),
        card_id=item.get("card_id"),
        report_id=item.get("report_id"),
        subject_ref=str(item["subject_ref"]),
        data_class=str(item["data_class"]),
        policy_ref=str(item["policy_ref"]),
        state=str(item["state"]),
        expires_at=item["expires_at"],
        shredded=bool(item.get("shredded", False)),
        open_pauses=[
            OpenPauseOut(
                pause_id=str(p["pause_id"]),
                cause=str(p["cause"]),
                paused_by=p.get("paused_by"),
                paused_at=p["paused_at"],
                is_worker_pause=bool(p["is_worker_pause"]),
            )
            for p in item.get("open_pauses", [])
        ],
    )


def _read_clocks_page(conn, **asked: Any) -> dict[str, Any] | None:
    """One page of clocks, or None when they cannot be read: legal holds and
    proposals must not be lost with them. The read runs in its own savepoint, so
    a failed one leaves the transaction whole for the access record."""
    try:
        return retention.page_retention_clocks(conn, **asked)
    except (PermissionError, TenancyContextError):
        raise
    except Exception as exc:
        if retention._is_fatal_world_error(conn, exc):
            raise
        _LOG.exception("the retention clocks could not be read; the rest of the screen was served")
        return None


def _parse_canonical_uuid_param(raw: str, *, field: str) -> str:
    try:
        return require_canonical_uuid(raw, field=field)
    except ValueError:
        raise HTTPException(
            status_code=422,
            detail=f"{field} must be a canonical lowercase UUID",
        ) from None


def _authorize_retention_seat(
    operator: WitnessedOperator,
    *,
    require_policy_seat: bool,
) -> WitnessedOperator:
    """Pre-validation AuthZ gate: wrong-campus operator -> 403 before DB open;
    unauthorized seat (`on_call`, or `shield_backup` on policy routes) -> 403
    before strict-JSON, query, path, or Pydantic 422/415 validation."""
    tenant_id, clean_operator = _require_campus_operator(operator)
    with _conn() as conn:
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    _set_w63_session_gucs(
                        cur, tenant_id=tenant_id, operator=clean_operator
                    )
                    assert_session_tenant(cur, tenant_id)
                caps = retention.retention_seat_capabilities(
                    conn,
                    tenant_id=tenant_id,
                    viewer_ref=clean_operator.handle,
                    viewer_operator_id=clean_operator.operator_id,
                )
        except PermissionError:
            raise HTTPException(status_code=403, detail=_NOT_AUTHORIZED) from None
    if require_policy_seat and not caps.get("can_manage_policy", False):
        raise HTTPException(status_code=403, detail=_NOT_AUTHORIZED)
    return clean_operator


def _require_retention_hold_seat(
    operator: WitnessedOperator = Depends(require_operator),
) -> WitnessedOperator:
    return _authorize_retention_seat(operator, require_policy_seat=False)


def _require_retention_policy_seat(
    operator: WitnessedOperator = Depends(require_operator),
) -> WitnessedOperator:
    return _authorize_retention_seat(operator, require_policy_seat=True)


def _strict_json_body(model_cls: type[BaseModel]):
    """Parse and validate a strict RFC-8259 JSON request body as a post-AuthZ
    FastAPI dependency so FastAPI never decodes JSON or raises 422/415 before
    `_require_retention_*_seat` authorizes the caller."""

    async def _parse_body(req: Request):
        if not any(
            json_strict.is_json_content_type(ct)
            for ct in json_strict._content_type_values(req)
        ):
            raise RequestValidationError(
                [
                    {
                        "type": "json_invalid",
                        "loc": ("body",),
                        "msg": json_strict.STRICT_JSON_ERROR_DETAIL,
                    }
                ]
            )
        raw = await req.body()
        if not raw:
            raise RequestValidationError(
                [
                    {
                        "type": "missing",
                        "loc": ("body",),
                        "msg": json_strict.STRICT_JSON_ERROR_DETAIL,
                    }
                ]
            )
        try:
            data = json_strict.loads_strict_json(raw)
        except (UnicodeDecodeError, ValueError, RecursionError):
            raise RequestValidationError(
                [
                    {
                        "type": "json_invalid",
                        "loc": ("body",),
                        "msg": json_strict.STRICT_JSON_ERROR_DETAIL,
                    }
                ]
            ) from None
        if type(data) is not dict:
            raise RequestValidationError(
                [
                    {
                        "type": "model_type",
                        "loc": ("body",),
                        "msg": "Invalid input.",
                    }
                ]
            )
        try:
            return model_cls.model_validate(data)
        except ValidationError as exc:
            body_errors = [
                {**err, "loc": ("body", *err.get("loc", ()))}
                for err in exc.errors()
            ]
            raise RequestValidationError(body_errors) from None

    return _parse_body


# ── Routes (exact 9 routes; zero single-human policy establish route) ────


@router.get("", response_model=RetentionOverviewOut, response_model_exclude_unset=True)
def get_retention_overview(
    operator: WitnessedOperator = Depends(_require_retention_hold_seat),
    include_lifted: bool = Query(default=False),
    card_id: str | None = Query(default=None),
    clocks_after: str | None = Query(default=None),
    keep_clock: str | None = Query(default=None),
) -> RetentionOverviewOut:
    tenant_id, clean_operator = _require_campus_operator(operator)
    clean_card_id = (
        _parse_canonical_uuid_param(card_id, field="card_id")
        if card_id is not None
        else None
    )
    clean_keep = (
        _parse_canonical_uuid_param(keep_clock, field="keep_clock")
        if keep_clock is not None
        else None
    )
    try:
        # Empty: the first page.
        after = retention.parse_clock_page_cursor(clocks_after) if clocks_after else None
    except ValueError:
        raise HTTPException(
            status_code=422,
            detail="clocks_after must be the next_after of a page of clocks",
        ) from None
    with _conn() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                _set_w63_session_gucs(
                    cur, tenant_id=tenant_id, operator=clean_operator
                )
                assert_session_tenant(cur, tenant_id)
            try:
                caps = retention.retention_seat_capabilities(
                    conn,
                    tenant_id=tenant_id,
                    viewer_ref=clean_operator.handle,
                    viewer_operator_id=clean_operator.operator_id,
                )
            except PermissionError:
                raise HTTPException(status_code=403, detail=_NOT_AUTHORIZED) from None
            policies = retention.list_retention_policies(
                conn, tenant_id=tenant_id
            )
            active_pol = next((p for p in policies if p.get("active")), None)
            history = [p for p in policies if not p.get("active")]
            proposals = retention.list_retention_policy_proposals(
                conn, tenant_id=tenant_id, include_closed=False
            )
            holds = retention.list_legal_holds(
                conn,
                tenant_id=tenant_id,
                viewer_ref=clean_operator.handle,
                viewer_operator_id=clean_operator.operator_id,
                include_lifted=include_lifted,
            )
            asked = {
                "tenant_id": tenant_id,
                "viewer_ref": clean_operator.handle,
                "viewer_operator_id": clean_operator.operator_id,
                "card_id": clean_card_id,
            }
            page = None
            if clocks_after is None:
                # A client that names no page cannot say that clocks are missing: it gets all.
                clocks = retention.list_retention_clocks(conn, **asked)
            else:
                page = _read_clocks_page(conn, **asked, after=after, keep_clock_id=clean_keep)
                clocks = page["clocks"] if page is not None else []
            served = RetentionOverviewOut(
                active_policy=_policy_to_out(active_pol)
                if active_pol is not None
                else None,
                policy_history=[_policy_to_out(p) for p in history],
                pending_proposals=[_proposal_to_out(p) for p in proposals],
                legal_holds=[
                    LegalHoldOut(
                        hold_id=str(h["hold_id"]),
                        scope=dict(h["scope"]),
                        placed_by=str(h["placed_by"]),
                        placed_at=h["placed_at"],
                        lifted_at=h.get("lifted_at"),
                    )
                    for h in holds
                ],
                clocks=[_clock_to_out(c) for c in clocks],
                can_manage_policy=bool(caps["can_manage_policy"]),
                can_manage_holds=bool(caps["can_manage_holds"]),
                can_manage_person_holds=bool(caps["can_manage_person_holds"]),
            )
            if clocks_after is not None:
                served.clocks_page = (
                    ClocksPageOut(readable=False, total=None, before=None, next_after=None, kept=None)
                    if page is None
                    else ClocksPageOut(
                        readable=True,
                        total=page["total"],
                        before=page["before"],
                        next_after=page["next_after"],
                        kept=_clock_to_out(page["kept"]) if page["kept"] is not None else None,
                    )
                )
            with conn.cursor() as cur:
                access.seal(
                    cur,
                    "GET /api/console/retention",
                    tenant_id=tenant_id,
                    seat=clean_operator,
                    served=served,
                )
    return served


@router.post("/policies/proposals", response_model=ProposalOut)
def create_policy_proposal(
    operator: WitnessedOperator = Depends(_require_retention_policy_seat),
    _strict_json: None = Depends(json_strict.require_strict_json),
    body: PolicyProposalCreateIn = Depends(_strict_json_body(PolicyProposalCreateIn)),
) -> ProposalOut:
    tenant_id, clean_operator = _require_campus_operator(operator)
    with _conn() as conn:
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    _set_w63_session_gucs(
                        cur, tenant_id=tenant_id, operator=clean_operator
                    )
                res = retention.propose_retention_policy(
                    conn,
                    tenant_id=tenant_id,
                    policy_ref=body.policy_ref,
                    retention_seconds=body.retention_seconds,
                    proposed_by=clean_operator.handle,
                    reason=body.reason,
                    data_class=body.data_class,
                    ttl_seconds=body.ttl_seconds,
                )
        except Exception as exc:
            raise _translate_retention_error(exc) from None
    return _proposal_to_out(res)


@router.post("/policies/proposals/{proposal_id}/co-sign", response_model=ProposalCoSignOut)
def co_sign_policy_proposal(
    proposal_id: str,
    operator: WitnessedOperator = Depends(_require_retention_policy_seat),
    _strict_json: None = Depends(json_strict.require_strict_json),
    body: PolicyProposalCoSignIn = Depends(_strict_json_body(PolicyProposalCoSignIn)),
) -> ProposalCoSignOut:
    tenant_id, clean_operator = _require_campus_operator(operator)
    clean_proposal_id = _parse_canonical_uuid_param(proposal_id, field="proposal_id")
    with _conn() as conn:
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    _set_w63_session_gucs(
                        cur, tenant_id=tenant_id, operator=clean_operator
                    )
                res = retention.co_sign_retention_policy(
                    conn,
                    tenant_id=tenant_id,
                    proposal_id=clean_proposal_id,
                    expected_commitment=body.expected_commitment,
                    co_signed_by=clean_operator.handle,
                    reason=body.reason,
                )
        except Exception as exc:
            raise _translate_retention_error(exc) from None
    return ProposalCoSignOut(
        proposal=_proposal_to_out(res["proposal"]),
        policy=_policy_to_out(res["policy"]),
    )


@router.post("/policies/proposals/{proposal_id}/refuse", response_model=ProposalOut)
def refuse_policy_proposal(
    proposal_id: str,
    operator: WitnessedOperator = Depends(_require_retention_policy_seat),
    _strict_json: None = Depends(json_strict.require_strict_json),
    body: ReasonIn = Depends(_strict_json_body(ReasonIn)),
) -> ProposalOut:
    tenant_id, clean_operator = _require_campus_operator(operator)
    clean_proposal_id = _parse_canonical_uuid_param(proposal_id, field="proposal_id")
    with _conn() as conn:
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    _set_w63_session_gucs(
                        cur, tenant_id=tenant_id, operator=clean_operator
                    )
                res = retention.refuse_retention_policy_proposal(
                    conn,
                    tenant_id=tenant_id,
                    proposal_id=clean_proposal_id,
                    refused_by=clean_operator.handle,
                    reason=body.reason,
                )
        except Exception as exc:
            raise _translate_retention_error(exc) from None
    return _proposal_to_out(res)


@router.post("/policies/proposals/{proposal_id}/revoke", response_model=ProposalOut)
def revoke_policy_proposal(
    proposal_id: str,
    operator: WitnessedOperator = Depends(_require_retention_policy_seat),
    _strict_json: None = Depends(json_strict.require_strict_json),
    body: ReasonIn = Depends(_strict_json_body(ReasonIn)),
) -> ProposalOut:
    tenant_id, clean_operator = _require_campus_operator(operator)
    clean_proposal_id = _parse_canonical_uuid_param(proposal_id, field="proposal_id")
    with _conn() as conn:
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    _set_w63_session_gucs(
                        cur, tenant_id=tenant_id, operator=clean_operator
                    )
                res = retention.revoke_retention_policy_proposal(
                    conn,
                    tenant_id=tenant_id,
                    proposal_id=clean_proposal_id,
                    revoked_by=clean_operator.handle,
                    reason=body.reason,
                )
        except Exception as exc:
            raise _translate_retention_error(exc) from None
    return _proposal_to_out(res)


def _scope_model_to_dict(scope: LegalHoldScopeIn) -> dict[str, str]:
    if isinstance(scope, TenantScopeIn):
        return {"kind": "tenant"}
    if isinstance(scope, CardScopeIn):
        return {"kind": "card", "card_id": str(scope.card_id)}
    if isinstance(scope, ReportScopeIn):
        return {"kind": "report", "report_id": str(scope.report_id)}
    return {"kind": "person", "person_ref": scope.person_ref}


@router.post("/legal-holds", response_model=LegalHoldOut)
def create_legal_hold(
    operator: WitnessedOperator = Depends(_require_retention_hold_seat),
    _strict_json: None = Depends(json_strict.require_strict_json),
    body: LegalHoldCreateIn = Depends(_strict_json_body(LegalHoldCreateIn)),
) -> LegalHoldOut:
    tenant_id, clean_operator = _require_campus_operator(operator)
    scope_dict = _scope_model_to_dict(body.scope)
    with _conn() as conn:
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    _set_w63_session_gucs(
                        cur, tenant_id=tenant_id, operator=clean_operator
                    )
                res = retention.place_legal_hold(
                    conn,
                    tenant_id=tenant_id,
                    scope=scope_dict,
                    placed_by=clean_operator.handle,
                    reason=body.reason,
                    shield_only_person_holds=True,
                )
        except Exception as exc:
            raise _translate_retention_error(exc) from None
    out_scope = dict(res["scope"])
    if out_scope.get("kind") == "person":
        out_scope = {"kind": "person", "person_ref_redacted": True}
    return LegalHoldOut(
        hold_id=str(res["hold_id"]),
        scope=out_scope,
        placed_by=str(res["placed_by"]),
        placed_at=res["placed_at"],
        lifted_at=None,
    )


@router.post("/legal-holds/{hold_id}/lift", response_model=LegalHoldLiftOut)
def lift_legal_hold_route(
    hold_id: str,
    operator: WitnessedOperator = Depends(_require_retention_hold_seat),
    _strict_json: None = Depends(json_strict.require_strict_json),
    body: ReasonIn = Depends(_strict_json_body(ReasonIn)),
) -> LegalHoldLiftOut:
    tenant_id, clean_operator = _require_campus_operator(operator)
    clean_hold_id = _parse_canonical_uuid_param(hold_id, field="hold_id")
    with _conn() as conn:
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    _set_w63_session_gucs(
                        cur, tenant_id=tenant_id, operator=clean_operator
                    )
                res = retention.lift_legal_hold(
                    conn,
                    tenant_id=tenant_id,
                    hold_id=clean_hold_id,
                    lifted_by=clean_operator.handle,
                    reason=body.reason,
                    shield_only_person_holds=True,
                )
        except Exception as exc:
            raise _translate_retention_error(exc) from None
    return LegalHoldLiftOut(
        hold_id=str(res["hold_id"]),
        lifted_by=str(res["lifted_by"]),
        lifted_at=res["lifted_at"],
    )


@router.post("/clocks/{clock_id}/pause", response_model=RetentionPauseOut)
def pause_clock_route(
    clock_id: str,
    operator: WitnessedOperator = Depends(_require_retention_hold_seat),
    _strict_json: None = Depends(json_strict.require_strict_json),
    body: ClockPauseIn = Depends(_strict_json_body(ClockPauseIn)),
) -> RetentionPauseOut:
    tenant_id, clean_operator = _require_campus_operator(operator)
    clean_clock_id = _parse_canonical_uuid_param(clock_id, field="clock_id")
    with _conn() as conn:
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    _set_w63_session_gucs(
                        cur, tenant_id=tenant_id, operator=clean_operator
                    )
                res = retention.pause_retention_clock(
                    conn,
                    tenant_id=tenant_id,
                    clock_id=clean_clock_id,
                    cause=body.cause,
                    paused_by=clean_operator.handle,
                    reason=body.reason,
                )
        except Exception as exc:
            raise _translate_retention_error(exc) from None
    return RetentionPauseOut(
        pause_id=str(res["pause_id"]),
        clock_id=str(res["clock_id"]),
        cause=str(res["cause"]),
        paused_at=res["paused_at"],
        state=str(res["state"]),
    )


@router.post("/clocks/{clock_id}/resume", response_model=RetentionClockResumeOut)
def resume_clock_route(
    clock_id: str,
    operator: WitnessedOperator = Depends(_require_retention_hold_seat),
    _strict_json: None = Depends(json_strict.require_strict_json),
    body: ClockResumeIn = Depends(_strict_json_body(ClockResumeIn)),
) -> RetentionClockResumeOut:
    tenant_id, clean_operator = _require_campus_operator(operator)
    clean_clock_id = _parse_canonical_uuid_param(clock_id, field="clock_id")
    with _conn() as conn:
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    _set_w63_session_gucs(
                        cur, tenant_id=tenant_id, operator=clean_operator
                    )
                res = retention.resume_retention_clock(
                    conn,
                    tenant_id=tenant_id,
                    clock_id=clean_clock_id,
                    resumed_by=clean_operator.handle,
                    reason=body.reason,
                    pause_id=str(body.pause_id) if body.pause_id is not None else None,
                )
        except Exception as exc:
            raise _translate_retention_error(exc) from None
    return RetentionClockResumeOut(
        clock_id=str(res["clock_id"]),
        resumed_pause_ids=list(res["resumed_pause_ids"]),
        state=str(res["state"]),
        effective_expires_at=res["effective_expires_at"],
    )
