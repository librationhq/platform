# The typed API edge (D-081.1: FastAPI — the pydantic models ARE the
# boundary; OpenAPI/JSON-Schema emission feeds the D-003 generated-TS seam).
# ONE runtime: this app will also serve the Vite surface's static assets
# (D-008) when the surface pass lands its build output.
#
# §5.0's laws at this edge, pass-2 scope: the typed Report enters whole;
# the tripwire verdict RETURNS to the surface so the deflection can render
# (redirect is a state, not an exit — understanding continues);
# `redirect.deflection_sealed` is staged only when the surface CONFIRMS the
# deflection rendered (a seal for an unshown surface would be a false
# event). Auth is Phase-1 local (no SSO — §6 non-goals); the member
# identity ref arrives from the local session layer when it lands — until
# then the API accepts a SELF-ASSERTED reporter_ref and records the tier
# it can actually witness — `unverified` — because §5.0's "a tier is
# provenance, never a verdict" requires that provenance to be TRUE.
import asyncio
import contextvars
import html
import json
import logging
import os
import pathlib
import re
import uuid
from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone
from http import HTTPStatus
from pathlib import Path
from typing import Annotated, Literal, NamedTuple
from unittest.mock import Base as _MockBase
from urllib.parse import parse_qs
from urllib.request import parse_http_list

import psycopg
from fastapi import Depends, FastAPI, HTTPException, Path as PathParam, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    JSONResponse,
    PlainTextResponse,
    Response,
)
from fastapi.staticfiles import StaticFiles
from pydantic import (AliasChoices, BaseModel, ConfigDict, Field,
                      ValidationError, field_validator, model_serializer,
                      model_validator)
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.routing import Match, Mount

from packages.spine import access, appeal, ride_back
from packages.spine import consent_commands
from packages.spine.api import (
    body_limit, json_strict, receipt_door, session, webhook_auth)
from packages.spine.console.queue import (
    NEXT_PAGE_STATEMENT_TIMEOUT, EvidenceRow, QueuePage, next_page_cursor,
    read_evidence, read_queue)
from packages.spine.intake import carrier_idempotency
from packages.spine.intake.damper import submit_report
from packages.spine.intake.intake import engages
from packages.spine.intake.tripwire import (
    spanish_cry_hit, spanish_entry_hit, tripwire_hit)
from packages.spine.notify.dispatch import EpochStale
from packages.spine.notify.send import (BrokenSeal, ForeignSeal, LegacySeal,
                                        MalformedSeal,
                                        read_email_stop_token, record_dlr,
                                        record_endpoint_suppression,
                                        stop_email_by_link,
                                        verified_signed_words)
from packages.spine.pii import non_fictional_pii
from packages.spine.reasons import (
    has_visible_character,
    is_visible_single_line,
    require_canonical_uuid,
)
from packages.spine.tenancy import assert_session_tenant, session_tenant
from packages.spine.understand.health_store import (
    DbProviderHealth, health_provider)

_MAX_VALIDATION_ERRORS = 20
_MAX_VALIDATION_MSG_LEN = 320
_MAX_VALIDATION_META_LEN = 128
_CODEC_ERROR_RE = re.compile(r"can't (?:encode|decode|translate)", re.IGNORECASE)
_TYPE_DIR = type.__dir__
_UNSET = object()
_TX_IDLE = psycopg.pq.TransactionStatus.IDLE
_TX_ACTIVE = psycopg.pq.TransactionStatus.ACTIVE
_TX_INTRANS = psycopg.pq.TransactionStatus.INTRANS
_TX_INERROR = psycopg.pq.TransactionStatus.INERROR
_TX_UNKNOWN = psycopg.pq.TransactionStatus.UNKNOWN
_BORROWED_HEALTH_CONN: contextvars.ContextVar[object | None] = (
    contextvars.ContextVar("_api_borrowed_health_conn", default=None)
)

app = FastAPI(title="Libration spine", version="0.1.0")


def _require_canonical_uuid(value: object, *, field: str) -> str:
    """Validate `value` as a canonical PostgreSQL UUID (`str` or initialized
    `uuid.UUID`), converting uninitialized/forged `object.__new__(uuid.UUID)`
    and non-`str` values into fail-closed `ValueError` without invoking
    untrusted `__repr__` (#3286, #3457, #3482)."""
    if type(value) is uuid.UUID:
        try:
            raw_int = value.int
        except AttributeError:
            raise ValueError(f"{field} must be a valid UUID") from None
        if type(raw_int) is not int or not (0 <= raw_int < (1 << 128)):
            raise ValueError(f"{field} must be a valid UUID")
        return str(uuid.UUID(int=raw_int))
    if type(value) is not str:
        raise ValueError(f"{field} must be a valid UUID")
    try:
        return require_canonical_uuid(value, field=field)
    except ValueError:
        raise ValueError(f"{field} must be a valid UUID") from None


def _env_tenant_id() -> str:
    """Read and canonicalize `SPINE_TENANT_ID` as an exact primitive `str`
    UUID before any SQL, GUC, or HMAC framing (#3286, #3457)."""
    return _require_canonical_uuid(
        os.environ["SPINE_TENANT_ID"], field="SPINE_TENANT_ID"
    )


def _is_mock_obj(obj: object) -> bool:
    """True only for genuine `unittest.mock.Base` instances via C-level
    `type(obj)`, never consulting untrusted `@property __class__` (#3626)."""
    return issubclass(type(obj), _MockBase)


def _tx_status_label(tx_status: object) -> str:
    """Identity-only `TransactionStatus` label (never invokes `==`, `.name`, or `repr()`)."""
    if tx_status is _TX_IDLE:
        return "IDLE"
    if tx_status is _TX_INTRANS:
        return "INTRANS"
    if tx_status is _TX_INERROR:
        return "INERROR"
    if tx_status is _TX_ACTIVE:
        return "ACTIVE"
    if tx_status is _TX_UNKNOWN:
        return "UNKNOWN"
    return "invalid"


def _get_closed(obj: object) -> object:
    return obj.closed  # type: ignore[attr-defined]


def _get_broken(obj: object) -> object:
    return obj.broken  # type: ignore[attr-defined]


def _get_info(obj: object) -> object:
    return obj.info  # type: ignore[attr-defined]


def _get_transaction_status(obj: object) -> object:
    return obj.transaction_status  # type: ignore[attr-defined]


def _get_autocommit(obj: object) -> object:
    return obj.autocommit  # type: ignore[attr-defined]


def _read_attr_literal(
    obj: object,
    reader,
    attr_name: str,
    default: object,
) -> object:
    """Read a literal attribute via `reader(obj)`, distinguishing genuinely
    absent attributes (returning `default`) from `@property`/descriptor/slot/
    custom attribute-lookup-raised `AttributeError`s (which re-raise
    to fail closed with `RuntimeError`) while tolerating `Mock(spec=...)`."""
    try:
        return reader(obj)
    except AttributeError as exc:
        type_names = _TYPE_DIR(type(obj))
        if attr_name in type_names or (
            not _is_mock_obj(obj)
            and (
                "__getattr__" in type_names
                or (
                    exc.__traceback__ is not None
                    and exc.__traceback__.tb_next is not None
                    and exc.__traceback__.tb_next.tb_next is not None
                )
            )
        ):
            raise
        return default


def _check_conn_flag(
    conn: object,
    reader,
    attr: str,
    *,
    action: str,
    allow_mock: bool,
) -> None:
    """Single-read connection flag check refusing any non-`False` value
    (except mock-leaf children when `conn` itself is a `unittest.mock.Base`)."""
    try:
        val = _read_attr_literal(conn, reader, attr, _UNSET)
    except Exception:  # noqa: BLE001 — hostile property/descriptor/slot on connection
        raise RuntimeError(
            f"{action} refused: connection {attr} state is unavailable"
        ) from None
    if val is _UNSET or val is False:
        return
    if allow_mock and _is_mock_obj(val):
        return
    if val is True:
        raise RuntimeError(f"{action} refused: connection is {attr}")
    raise RuntimeError(f"{action} refused: connection has invalid {attr} state")


def _tx_status(
    conn: object,
    *,
    action: str = "database operation",
    require_info: bool = True,
) -> psycopg.pq.TransactionStatus | None:
    """Validate connection readiness (`closed`/`broken`) and inspect
    `conn.info.transaction_status` in a single read per attribute (#3626).

    Requires exact `type(tx_status) is psycopg.pq.TransactionStatus` with
    identity (`IDLE` or `INTRANS` only); fails closed with `RuntimeError` on
    `conn is None`, truthy/non-`False` `closed`/`broken`, `info is None`,
    missing `transaction_status`, `INERROR`/`ACTIVE`/`UNKNOWN`, or forged /
    non-enum values (`int`, `float`, `Decimal`, `HostileEq`, subclasses).
    When `require_info=False`, tolerates minimal offline test doubles lacking
    `.info`/`.autocommit` and `unittest.mock.Base` leaf mocks only."""
    if conn is None:
        raise RuntimeError(f"{action} refused: database connection is unavailable")
    is_mock = _is_mock_obj(conn)
    _check_conn_flag(conn, _get_closed, "closed", action=action, allow_mock=is_mock)
    _check_conn_flag(conn, _get_broken, "broken", action=action, allow_mock=is_mock)
    try:
        info = _read_attr_literal(conn, _get_info, "info", _UNSET)
    except Exception:  # noqa: BLE001 — hostile property/descriptor/slot on connection
        raise RuntimeError(f"{action} refused: connection info is unavailable") from None
    if info is _UNSET:
        if require_info:
            raise RuntimeError(f"{action} refused: connection info is unavailable")
        try:
            autocommit = _read_attr_literal(conn, _get_autocommit, "autocommit", _UNSET)
        except Exception:  # noqa: BLE001 — hostile property/descriptor/slot on connection
            raise RuntimeError(
                f"{action} refused: connection autocommit state is unavailable"
            ) from None
        if autocommit is not _UNSET and not (is_mock and _is_mock_obj(autocommit)):
            raise RuntimeError(f"{action} refused: connection info is unavailable")
        return None
    if info is None:
        raise RuntimeError(f"{action} refused: connection info is unavailable")
    try:
        tx_status = _read_attr_literal(
            info, _get_transaction_status, "transaction_status", _UNSET
        )
    except Exception:  # noqa: BLE001 — hostile property/descriptor/slot on info
        raise RuntimeError(
            f"{action} refused: connection transaction_status is unavailable"
        ) from None
    if is_mock and _is_mock_obj(info) and _is_mock_obj(tx_status):
        return None
    if type(tx_status) is psycopg.pq.TransactionStatus:
        if tx_status is _TX_IDLE or tx_status is _TX_INTRANS:
            return tx_status
    raise RuntimeError(
        f"{action} refused: connection transaction_status is "
        f"{_tx_status_label(tx_status)} (expected IDLE or INTRANS)"
    )


_TENANCY_VIOLATION_PREFIXES = (
    "this session's `app.tenant_id` is not a readable tenant id (",
    "this session has no tenant context (`app.tenant_id` unset).",
    "the session carries no tenant context (`app.tenant_id` unset)",
)


def _transient_db_cause(exc: BaseException) -> psycopg.Error | None:
    """Return the underlying `psycopg.Error` when `assert_session_tenant()`
    wrapped a transient DB outage/timeout (anything other than a malformed
    `app.tenant_id` UUID `InvalidTextRepresentation`), else `None`."""
    cause = exc.__cause__
    if (
        isinstance(cause, psycopg.Error)
        and not isinstance(cause, psycopg.errors.InvalidTextRepresentation)
    ):
        return cause
    return None


def _is_tenancy_violation(exc: BaseException) -> bool:
    """Return True when `exc` is a fail-closed tenancy violation raised by
    `packages.spine.tenancy` (`assert_session_tenant` or `session_tenant`)
    rather than a domain validation `ValueError` or wrapped transient DB
    outage (issue #2622).

    Matches exact prefixes from `tenancy.py` so attacker-controlled strings
    quoted inside domain errors (such as an unknown `provider_ref`) can never
    forge a tenancy violation."""
    if not isinstance(exc, ValueError):
        return False
    if _transient_db_cause(exc) is not None:
        return False
    msg = str(exc)
    if msg.startswith(_TENANCY_VIOLATION_PREFIXES):
        return True
    return (
        msg.startswith("the session's tenant is ")
        and "where row-level security binds" in msg
    )


class Refusal(BaseModel):
    """A fixed refusal's whole body: one sentence, no piece of the input."""
    detail: str


async def _webhook_auth_override(request: Request) -> JSONResponse | None:
    """Enforce provider webhook signature verification before body-parse or
    validation refusals on `/webhooks/sms/inbound` and `/webhooks/email/events`."""
    endpoint = request.scope.get("endpoint")
    if endpoint is not sms_inbound and endpoint is not email_events:
        return None
    try:
        if endpoint is sms_inbound:
            await webhook_auth.verify_sms_webhook(request)
        else:
            await webhook_auth.verify_email_webhook(request)
    except HTTPException as auth_exc:
        return JSONResponse(
            status_code=auth_exc.status_code,
            content={"detail": auth_exc.detail},
        )
    return None


def _safe_validation_msg(error: object) -> str:
    """Return a validator's message only for exact `ValueError` failures with
    bounded, visible single-line, non-codec text; replace any non-dict entry,
    `ValueError` subclass (e.g. `UnicodeEncodeError`), non-dict `ctx`, codec
    diagnostic, oversized string, control/invisible text, or lone UTF-16
    surrogate with `'Invalid input.'` (#3630)."""
    if type(error) is not dict:
        return "Invalid input."
    err_type = error.get("type")
    if type(err_type) is not str or err_type != "value_error":
        return "Invalid input."
    ctx = error.get("ctx")
    if ctx is not None:
        if type(ctx) is not dict:
            return "Invalid input."
        if "error" in ctx:
            err_obj = ctx["error"]
            if type(err_obj) is not ValueError:
                return "Invalid input."
    msg = error.get("msg")
    if type(msg) is not str or not msg or len(msg) > _MAX_VALIDATION_MSG_LEN:
        return "Invalid input."
    # `is_visible_single_line` also rejects lone UTF-16 surrogates (`\ud800-\udfff`).
    if not is_visible_single_line(msg):
        return "Invalid input."
    if _CODEC_ERROR_RE.search(msg) is not None:
        return "Invalid input."
    return msg


def _safe_validation_entry(error: object) -> dict[str, object]:
    """Sanitize one validation error entry into JSON-safe `{type, loc, msg}`
    without echoing untrusted keys, surrogates, or non-JSON values (#3630)."""
    if type(error) is not dict:
        return {"type": "value_error", "loc": [], "msg": "Invalid input."}
    raw_type = error.get("type")
    safe_type = (
        raw_type
        if (
            type(raw_type) is str
            and len(raw_type) <= _MAX_VALIDATION_META_LEN
            and is_visible_single_line(raw_type)
        )
        else "value_error"
    )
    raw_loc = error.get("loc")
    safe_loc: list[object] = []
    if (type(raw_loc) is list or type(raw_loc) is tuple) and len(raw_loc) > 0:
        first = raw_loc[0]
        if type(first) is int:
            if -(1 << 63) <= first < (1 << 63):
                safe_loc = [first]
        elif (
            type(first) is str
            and len(first) <= _MAX_VALIDATION_META_LEN
            and is_visible_single_line(first)
        ):
            safe_loc = [first]
    return {
        "type": safe_type,
        "loc": safe_loc,
        "msg": _safe_validation_msg(error),
    }


@app.exception_handler(RequestValidationError)
async def validation_refused(request: Request, exc: RequestValidationError):
    """Every validation refusal, on every route, gives back nothing the caller
    sent (U2f). FastAPI's default echoed `input` and `ctx` on every route
    (door 4449 A4), and an input UTF-8 cannot encode made that echo a 500
    (door 4455 A5).

    U2b's and U2e's routes keep their fixed sentences. They are matched by
    the routed endpoint, not the raw path, which a root_path or a mount
    prefixes (doors 4447 A6, 4455 A1).

    Every other route keeps FastAPI's list, because readers need its shape:
    the console's `post()` helpers read a list `detail` as "no sentence",
    the OpenAPI document declares the list, and `test_console_dispatch`
    reads one of our validators' sentences out of it. Every field is still
    ours: `type` is a constant error name, `loc` keeps only its source
    (the rest can be a key the caller chose), and `msg` is our own
    validator's sentence or a fixed one (a pydantic message can quote the
    input; `uuid_parsing` names the character it failed on).
    """
    auth_refusal = await _webhook_auth_override(request)
    if auth_refusal is not None:
        return auth_refusal
    endpoint = request.scope.get("endpoint")
    if endpoint is create_report:
        return JSONResponse(status_code=422, content={"detail": "Invalid report input."})
    if endpoint is sms_inbound:
        # U2e (door 4447 advisory 7): a 400 — the fault is in the caller's
        # input, and a 5xx would say it was ours.
        return JSONResponse(status_code=400, content={"detail": "Invalid inbound message."})
    errors = exc.errors()
    total = len(errors)
    detail = [
        _safe_validation_entry(e)
        for e in errors[:_MAX_VALIDATION_ERRORS]
    ]
    content: dict[str, object] = {"detail": detail}
    if total > _MAX_VALIDATION_ERRORS:
        content["truncated"] = True
        content["total_errors"] = total
    return JSONResponse(status_code=422, content=content)


def _prefers_html(request: Request, default_media: str) -> bool:
    """Require an explicit HTML range and honour the quality of each offered type."""
    weights: dict[tuple[str, str | None], float] = {}
    for header in request.headers.getlist("accept"):
        for item in parse_http_list(header):
            media, *parameters = (part.strip(" \t").lower() for part in item.split(";"))
            quality = 1.0
            charset = None
            seen = set()
            for parameter in parameters:
                if not parameter:
                    continue
                name, _, value = parameter.partition("=")
                if name in seen:
                    break
                seen.add(name)
                if name == "q" and re.fullmatch(r"0(?:\.[0-9]{0,3})?|1(?:\.0{0,3})?", value):
                    quality = float(value)
                elif name == "charset" and value in ("utf-8", '"utf-8"'):
                    charset = "utf-8"
                else:
                    break  # Unsupported parameter or malformed weight.
            else:
                key = (media, charset)
                weights[key] = max(weights.get(key, 0), quality)

    def quality_for(media: str) -> float:
        for pattern in (media, media.split("/")[0] + "/*", "*/*"):
            if media.startswith("text/") and (pattern, "utf-8") in weights:
                return weights[pattern, "utf-8"]
            if (pattern, None) in weights:
                return weights[pattern, None]
        return 0

    html = quality_for("text/html")
    explicit = ("text/html", None) in weights or ("text/html", "utf-8") in weights
    return explicit and html > 0 and html >= quality_for(default_media)


def _app_root_path(request: Request) -> str:
    root = request.scope.get("root_path")
    if type(root) is str:
        cleaned = str.rstrip(root, "/")
        if cleaned:
            target = request.scope.get("app")
            endpoint = request.scope.get("endpoint")
            if (
                target is not None
                and endpoint is not None
                and request.scope.get("route") is None
            ):
                for route in getattr(target, "routes", ()):
                    if not isinstance(route, Mount) or route.app is not endpoint:
                        continue
                    mount_path = getattr(route, "path", None)
                    if type(mount_path) is str:
                        mount_clean = str.rstrip(mount_path, "/")
                        if mount_clean:
                            if cleaned == mount_clean:
                                return ""
                            mount_suffix = "/" + str.lstrip(mount_clean, "/")
                            if cleaned.endswith(mount_suffix):
                                return cleaned[: -len(mount_suffix)]
            return cleaned
    app_root = request.scope.get("app_root_path")
    if type(app_root) is str:
        cleaned = str.rstrip(app_root, "/")
        if cleaned:
            return cleaned
    return ""


def _mounted_console_index(target: FastAPI) -> Path | None:
    for route in target.routes:
        index = getattr(getattr(route, "endpoint", None), "_console_index", None)
        if index is not None:
            return index
    return None


def _wants_member_error_page(request: Request, default_media: str) -> bool:
    path = request.scope["path"]
    root = _app_root_path(request)
    if root and (path == root or path.startswith(f"{root}/")):
        path = path[len(root):]
    segment = next((piece.casefold() for piece in path.split("/") if piece), "")
    if segment in (*_MACHINE_PREFIXES, "console"):
        return False
    return _prefers_html(request, default_media)


def _report_form_available(request: Request) -> bool:
    # The bundled router and asset URLs are configured for the origin root.
    index = _mounted_console_index(request.app)
    return not _app_root_path(request) and index is not None and index.is_file()


def _head_response(request: Request, response: Response) -> Response:
    if request.method != "HEAD":
        return response
    head = Response(b"", status_code=response.status_code)
    head.raw_headers = list(response.raw_headers)
    return head


def _merge_page_headers(extra: dict[str, str] | None) -> dict[str, str]:
    merged = dict(_PAGE_HEADERS)
    if not extra:
        return merged
    reserved = {k.lower() for k in _PAGE_HEADERS}
    for key, value in extra.items():
        if key.lower() not in reserved:
            merged[key] = value
    return merged


@app.exception_handler(StarletteHTTPException)
async def browser_http_error(request: Request, exc: StarletteHTTPException):
    if exc.status_code == HTTPStatus.BAD_REQUEST:
        auth_refusal = await _webhook_auth_override(request)
        if auth_refusal is not None:
            return _head_response(request, auth_refusal)
    # Issue #2262 / #3456: `console_spa` is a GET/HEAD `/{spa_path:path}`
    # catch-all registered last so real routes match first and the route census
    # keeps seeing one stock APIRoute. When no earlier route matched and a
    # non-GET/HEAD request falls through to `console_spa`, Starlette records
    # Match.PARTIAL and raises 405 + `Allow: GET, HEAD` before `console_spa`
    # runs. Turn that catch-all-only partial match back into a plain 404 (no
    # `Allow` header) so machine misses stay flat JSON 404 and browser misses
    # stay 404.
    if (exc.status_code == HTTPStatus.METHOD_NOT_ALLOWED
            and exc.detail == HTTPStatus.METHOD_NOT_ALLOWED.phrase
            and getattr(request.scope.get("endpoint"), "_console_index", None) is not None):
        exc = StarletteHTTPException(status_code=404)
    headlines = {
        HTTPStatus.NOT_FOUND: "That page does not exist",
        HTTPStatus.METHOD_NOT_ALLOWED: "This page does not support that action",
    }
    if (exc.status_code in headlines and exc.detail == HTTPStatus(exc.status_code).phrase
            and _wants_member_error_page(request, "application/json")):
        return _head_response(
            request,
            HTMLResponse(
                receipt_door.browser_error_page(
                    headlines[exc.status_code],
                    report_form=_report_form_available(request),
                ),
                status_code=exc.status_code,
                headers=_merge_page_headers(exc.headers),
            ),
        )
    form_headlines = {
        400: "That form could not be read",
        415: "That form format is not supported",
        422: "That form could not be accepted",
    }
    endpoint = request.scope.get("endpoint")
    if (exc.status_code in form_headlines
            and (endpoint is report_contest or endpoint is _ask_file or endpoint is _ask_report)
            and _wants_member_error_page(request, "application/json")):
        return _head_response(
            request,
            HTMLResponse(
                receipt_door.browser_error_page(
                    form_headlines[exc.status_code],
                    report_form=_report_form_available(request),
                ),
                status_code=exc.status_code,
                headers=_merge_page_headers(exc.headers),
            ),
        )
    return _head_response(request, await http_exception_handler(request, exc))


@app.exception_handler(Exception)
async def browser_server_error(request: Request, _exc: Exception):
    if _wants_member_error_page(request, "text/plain"):
        answer = HTMLResponse(
            receipt_door.browser_error_page(
                "Something went wrong here",
                unavailable=True,
                report_form=_report_form_available(request),
            ),
            status_code=500,
            headers=_PAGE_HEADERS,
        )
    else:
        answer = PlainTextResponse(HTTPStatus.INTERNAL_SERVER_ERROR.phrase, status_code=500)
    # The framework raises the error again once this is sent, and the server then
    # closes the connection. Unsaid, the next request on it is lost.
    answer.headers["connection"] = "close"
    return _head_response(request, answer)


def _openapi() -> dict:
    """The SMS webhook declares its 400 on its decorator, but FastAPI still
    generates a 422 for a route with a body unless the route declares one,
    and this route never answers 422 (doors 4447 A5, 4455 A4)."""
    doc = FastAPI.openapi(app)
    doc["paths"]["/webhooks/sms/inbound"]["post"]["responses"].pop("422", None)
    return doc


app.openapi = _openapi

# PILOT ARC A — the operator console's read edge lives in its OWN module, so
# every console route from here on costs this shared file nothing. Imported
# late (after `app`) purely for readability; `console_api` does not import
# this module, so there is no cycle either way.
from packages.spine.api import console_api as _console_api  # noqa: E402
from packages.spine.api.console_api import router as console_router  # noqa: E402

app.include_router(console_router)
from packages.spine.api.operator_commands import router as operator_commands_router  # noqa: E402
app.include_router(operator_commands_router)

# THE HUMAN'S SEAT — the operator session seam + the acting-plane guard, in its
# OWN module for the same reason the console read edge is: this shared file
# stays one include line per arc, not one hunk per route. `session` does not
# import this module, so no cycle. Its guard, `require_operator`, gates the
# ACTING plane and, since ruling 213 (2026-10-01; landed 2026-11-24, #534),
# every console READ as well: ~~"every READ above stays the declared T0
# posture"~~ is retired. The queue and evidence reads below carry it on their
# decorators.
from packages.spine.api.session import router as session_router  # noqa: E402

app.include_router(session_router)
from packages.spine.api.oncall_roster import router as oncall_roster_router  # noqa: E402
app.include_router(oncall_roster_router)
from packages.spine.api.oncall_roster import pages_router as oncall_pages_router  # noqa: E402
app.include_router(oncall_pages_router)
# The console build's files need no thread that a request waiting for the database
# can hold. Innermost: every other middleware sees the request first.
from packages.spine.api.page_files import PageFile, PageFiles, in_own_thread  # noqa: E402
app.add_middleware(PageFiles)
# Issue #528: anyone can ask a named human (`/ask`, before the console's
# catch-all), and the shield seats' read and acts on what was asked.
from packages.spine.api.ask_door import (  # noqa: E402
    ask_file as _ask_file,
    ask_report as _ask_report,
    router as ask_router,
)
app.include_router(ask_router)
# The built scripts and styles under /assets go out compressed. No other answer is
# touched. Innermost: the two below see every request.
from packages.spine.api.asset_delivery import AssetDelivery  # noqa: E402
app.add_middleware(AssetDelivery)
# Issue #2579: streaming request-body byte caps on every HTTP door BEFORE
# body buffering (256 KiB general cap; 16 KiB on the 3 emergency-handoff
# routes). Registered before `DoorPolicy` so `DoorPolicy` stays outermost and
# stamps its six security headers onto `/ask` 413/400 responses too.
app.add_middleware(body_limit.RequestBodyLimitMiddleware)
# (round two, #948, item E1) the door's six headers on EVERY response under
# `/ask`, those the framework answers too, and no trailing-slash redirect
# (its `Location` would carry her link)
from packages.spine.api.ask_door import DoorPolicy  # noqa: E402
app.add_middleware(DoorPolicy)
from packages.spine.api.record_requests_api import router as record_requests_router  # noqa: E402,E501
app.include_router(record_requests_router)
from packages.spine.api.retention_api import router as retention_router  # noqa: E402
app.include_router(retention_router)

# This route IS the member web channel — the channel is the server's own
# fact, never the client's claim.
MEMBER_WEB_CHANNEL = "member_web"


def _server_provenance() -> dict[str, str]:
    """§5.0's provenance{source, chain, time} — the server's own facts.

    `source` is this route, `chain` is direct (the member typed it here;
    a relay channel's adapter records its own chain server-side), and
    `time` is the received moment. None of it is the client's to assert.
    """
    return {"source": MEMBER_WEB_CHANNEL, "chain": "direct",
            "time": datetime.now(timezone.utc).isoformat()}


def _witnessed_tier() -> str:
    """The tier the SERVER can witness for this reporter.

    Phase-1 local: no session layer exists yet (§6's non-goals put SSO
    in Phase 2), so the honest answer is `unverified` — the reporter_ref
    is a self-asserted contact and the tier says exactly that. §5.0:
    "unverified reports still enter, as low-reliability signals." When
    the local session layer lands, an authenticated session raises this
    to `authenticated_member` and the caller≡reporter binding docket
    closes with it.
    """
    return "unverified"


def _dsn() -> str:
    return os.environ["SPINE_DATABASE_URL"]


@contextmanager
def _conn():
    conn = psycopg.connect(_dsn(), autocommit=True)
    try:
        yield conn
    finally:
        try:
            conn.close()
        except psycopg.Error as exc:
            logging.getLogger(__name__).warning(
                "api: connection close failed (%s)", type(exc).__name__)


def _safety_line_elevated() -> bool:
    """§5.1a(iv): whether the standing 911 line is to be ELEVATED — true
    under an OPEN provider breaker, because a degraded understanding
    pipeline cannot be trusted to triage, so every reporter should see the
    crisis line prominently even if the tripwire missed their phrasing.
    The SMS webhook acts on it: when it is true, the reply text
    `sms_inbound` returns leads with the emergency redirect (returned, not
    sent: nothing in this repo can reach a phone yet, `notify/sms.py`).
    Current-state correction, 2026-09-28 (G-A14-f): ReportPage now reads
    the posture route on mount and keeps guidance prominent unless that
    read explicitly returns false. The earlier "not built" description
    applied before this change. It does not consume the report response's
    `safety_line_elevated` field. Read from the DURABLE breaker
    (piece 1) — a GLOBAL table this owner connection may read directly, no
    tenant scope.

    **FAIL TOWARD OPEN (the piece-1 door's rule):** ANY error reading the
    breaker ELEVATES. A person in crisis must never miss the crisis line on
    OUR uncertainty; a spurious interstitial costs a moment, a missed one can
    cost a life. `is_open` itself fails loud (piece 1), so this catches that
    and turns it into the safe answer, never a silent "closed".
    """
    try:
        # The key is stated, not defaulted: reader and writer share the ONE
        # symbol (the piece-2 door's P1 — drift kills the signal silently),
        # and since D-094 the symbol is a CALL — `health_provider(conn)`,
        # the ROUTED provider, the same key `worker.durable_health` writes
        # under. Both the route read and the breaker read share ONE connection
        # (issue #3287: zero nested `psycopg.connect` while holding conn #1).
        # When an enclosing handler (e.g. `_sms_intake_on_conn`) borrows its
        # already-open connection via `_BORROWED_HEALTH_CONN`, reuse that
        # connection inside its own savepoint so no secondary connection opens
        # while holding transaction or advisory locks.
        borrowed = _BORROWED_HEALTH_CONN.get()
        cm = nullcontext(borrowed) if borrowed is not None else _conn()
        with cm as conn:
            @contextmanager
            def _borrow_conn():
                yield conn

            with conn.transaction():
                opened = DbProviderHealth(
                    _borrow_conn,
                    provider=health_provider(conn),
                ).is_open
            return opened if type(opened) is bool else True
    except Exception:  # noqa: BLE001 — uncertainty elevates, never hides
        return True


class AppealIn(BaseModel):
    """An appeal through the report door (ruling 252): ANCHORED by ~~the
    `report_id` her receipt gave her~~ her receipt — MB-1's, the one
    capability her report has, which names the report and proves it (round
    5b; the founder's batch, the addendum to item 38) — or UN-ANCHORED —
    canon's standing question, `uncovered_claim{description, where, when}`
    — naming nothing, the description being the report body's
    `content_text`."""

    model_config = ConfigDict(extra="forbid")
    # door 5011's B1: the anchor is PROVED, never a self-asserted ref. Any
    # string here: one this campus's key did not sign is refused with the
    # receipt door's own bytes, never by its shape (`receipt_door.read`).
    receipt: str | None = Field(default=None, max_length=512)
    where: str | None = Field(default=None, min_length=1, max_length=500)
    when: str | None = Field(default=None, min_length=1, max_length=200)

    @field_validator('receipt', 'where', 'when')
    @classmethod
    def storable_text(cls, value: str | None) -> str | None:
        return session.storable_text(value)

    @model_validator(mode="after")
    def one_kind(self):
        if self.receipt is not None and (self.where or self.when):
            raise ValueError("an anchored appeal names its report only")
        return self


class ReportIn(BaseModel):
    """The member web channel's body — the TRUST BOUNDARY.

    `source_channel` and `verification_tier` are NOT accepted from the
    client and a body that asserts either is refused outright: the route
    IS the channel, and the tier is only what the server can witness.
    The slice-close redundancy pass proved the old shape let an
    anonymous caller seal `tier: operator` into the INSERT-only chain —
    §5.0's "a tier is provenance, never a verdict" requires the
    provenance to be TRUE.
    """

    model_config = ConfigDict(extra="forbid")
    # A self-asserted contact so a named human can reach back. Its
    # trustworthiness is stated by the tier, never assumed. Bounded
    # (door F3): an unbounded ref sealed 200KB straight past the
    # content cap.
    reporter_ref: str | None = Field(default=None, max_length=320)
    content_text: str = Field(min_length=1, max_length=20_000)
    occurred_at: datetime | None = None
    # NOTE: `provenance` is deliberately ABSENT — door F2. Cure 1 stopped
    # the client asserting tier and channel; provenance{source, chain}
    # was the same class one field over, and it was being SEALED. What
    # this channel's provenance is, the server knows and the client does
    # not get to claim.

    # ruling 252: the same door says "this is wrong" (`appeal.py`).
    appeal: AppealIn | None = None

    @field_validator('content_text', 'reporter_ref')
    @classmethod
    def storable_text(cls, value: str | None) -> str | None:
        # The rule itself moved to `session.storable_text` (U2g), where the
        # sign-in and console models can reach it too.
        return session.storable_text(value)

    @model_validator(mode="after")
    def an_appeal_carries_who_asks(self):
        # canon: an appeal carries identity, which a report need not.
        # ANCHORED, the identity is the receipt's holder, proved by ~~its
        # token~~ the receipt itself, so a body that also names someone is
        # refused by its shape before any read (door 5011's B1); UN-ANCHORED,
        # it is the one this door has (`appeal.py`'s first ceiling).
        if self.appeal is None:
            return self
        if self.appeal.receipt is not None:
            if self.reporter_ref is not None:
                raise ValueError("an anchored appeal names nobody")
        elif not has_visible_character(self.reporter_ref):
            raise ValueError("an appeal carries the identity that asks it")
        return self


SMS_CHANNEL = "member_sms"

#: §5.1a(i): every intake surface renders a standing 911/campus-safety
#: line, ALWAYS, before any classification. The SMS reply IS this
#: surface's screen, so the line rides every reply this webhook returns.
SMS_SAFETY_LINE = ("If this is an emergency, call 911 or campus safety "
                   "now.")

#: §5.1a(ii)'s redirect, leading the reply when the tripwire fires — the
#: SMS cannot render an interstitial, so the reply's FIRST words are it.
SMS_EMERGENCY_REDIRECT = (
    "If this is an emergency, call 911 or campus safety now — do not "
    "wait for this channel. Your report was still received.")

#: Ruling 348's bilingual DRAFT, added beneath the English above when a text
#: trips a Spanish-tagged tripwire entry. Rendered only on a fictional campus
#: (rulings 323 and 339, as 348 names them) and marked `NOT_SEATED`: the
#: founder's to seat. LA-1's variant lookup (#522) takes them over.
SMS_ES_REDIRECT = ("Si es una emergencia, llame ahora al 911 o a la seguridad "
                   "del campus; no espere a este canal.")
SMS_ES_RECEIVED = "Recibimos su reporte."
SMS_ES_QUEUED = ("Recibimos su reporte y está en espera; todavía no se ha "
                 "procesado.")

#: The anti-oracle STOP confirmation: ONE text whether the number matched
#: a member or not. A confirmation that varies is a member-directory
#: lookup for anyone holding a phone.
#: The safety line LEADS every reply — a person who texts HELP in
#: distress must not read the crisis line after a consent menu. And the
#: consent replies are CONDITIONAL: "if this number is registered" is
#: true whether or not the number matched a member, so it neither lies
#: about a state change that did not happen (an unnormalized number
#: writes nothing) nor becomes a directory oracle. The emergency carve-out
#: is disclosed, because a person who opts out of texts should know the
#: evacuation alert can still reach them.
SMS_STOP_REPLY = (SMS_SAFETY_LINE + " If this number is registered for "
                  "campus notices, it is now opted out of routine texts; "
                  "reply START to opt back in. Emergency alerts may still "
                  "be sent.")
SMS_START_REPLY = (SMS_SAFETY_LINE + " If this number is registered for "
                   "campus notices, it is now opted in; reply STOP to opt "
                   "out of routine texts.")
SMS_HELP_REPLY = (SMS_SAFETY_LINE + " Campus notices: reply STOP to opt "
                  "out, START to opt in. To report a campus issue, "
                  "describe it in a message.")
#: DRAFT, NOT SEATED: the founder's sentence to seat (rulings 211 and 201).
#: It renders only on a fictional campus, followed by the DRAFT mark
#: (`receipt_door.NOT_SEATED`); on any other campus STOP ALL falls back to
#: seated SMS STOP (`SMS_STOP_REPLY`), recording the SMS opt-out without
#: touching email or filing a report (issue 532, #2322).
SMS_STOP_ALL_DRAFT = ("If this number is registered for campus notices, "
                      "routine notices to you are now stopped by text and "
                      "by email. Emergency alerts may still be sent. Reply "
                      "START to turn routine texts back on.")
SMS_STOP_ALL_REPLY = (f"{SMS_SAFETY_LINE} {SMS_STOP_ALL_DRAFT} "
                      f"{receipt_door.NOT_SEATED}")
# §5.1a's affirmative control, SMS-native: canon requires every intake
# surface carry an always-present route to the safety-desk handoff
# "regardless of keywords or model state" (SEC-4: keyword lists are
# evadable). An SMS cannot render a persistent button, so a reserved
# word is its equivalent — and it ALSO enters intake (below), because a
# person naming an emergency is a report, not only a redirect. Since
# ruling 127 (2026-09-30) the word is judged by `intake.engages` (a text
# made only of EMERGENCY/911/URGENT/SOS, or with 911 or SOS standing apart
# in it), and intake HOLDS it as it holds a tripwire text.
# (2026-10-31: the same rule now also holds a text made only of HELP; the
# carrier keyword keeps the HELP reply below, after intake, with
# its `emergency_redirect` set from the same answer.)


class SmsInboundIn(BaseModel):
    """The inbound webhook's body — fake-Twilio shape (From/Body), typed.

    Signature verification (`webhook_auth.verify_sms_webhook`) enforces
    `X-Twilio-Signature` and/or `X-Libration-Signature` whenever
    `SPINE_SMS_WEBHOOK_SECRET` or `SPINE_WEBHOOK_REQUIRE_SIGNATURE` is set,
    failing closed before validation or any DB touch. Unconfigured local
    sandbox runs stay open so existing fixtures work without credentials.
    The STOP reply remains an anti-oracle, a match never raises the TIER,
    and nothing here sends — the reply is RETURNED text.

    Optional `carrier_message_id` (also accepted under Twilio's `MessageSid`
    or snake_case `message_sid`, #486) scopes provider retry deduplication
    per `(tenant_id, channel, carrier_message_id)` within the retention
    window. Omitting it preserves existing id-less behavior.
    """

    model_config = ConfigDict(extra="forbid")
    from_number: str = Field(min_length=5, max_length=32)
    body: str = Field(min_length=1, max_length=20_000)
    carrier_message_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=carrier_idempotency.MAX_CARRIER_MESSAGE_ID_LEN,
        validation_alias=AliasChoices(
            "carrier_message_id", "MessageSid", "message_sid"
        ),
    )

    @field_validator('from_number', 'body')
    @classmethod
    def storable_text(cls, value: str) -> str:
        # U2b's text rule, one source: a NUL or a lone surrogate is refused
        # here, before `_conn()` opens, whatever bounds the fields carry.
        return ReportIn.storable_text(value)

    @field_validator('carrier_message_id')
    @classmethod
    def valid_carrier_message_id(cls, value: str | None) -> str | None:
        if value is None:
            return None
        ReportIn.storable_text(value)
        return carrier_idempotency.validate_carrier_message_id(value)


class SmsInboundOut(BaseModel):
    reply: str
    disposition: Literal["admitted", "queued", "consent", "help"]
    emergency_redirect: bool = False


#: The ESP's OWN event vocabulary → the ratified word `record_dlr` takes.
#: SES names these in `eventType`; the translation lives HERE for the same
#: reason `SmsInboundIn` carries Twilio's `From`/`Body` — the PROVIDER's
#: shape is the route's business, and the library speaks the record's
#: vocabulary only. `Complaint` is carried through as its OWN word and is
#: never folded into `bounce`: since founder ruling 7 (2026-08-11) it
#: suppresses the endpoint and fails the row, and the two facts are
#: different things about a person — mapping one onto the other here
#: would erase which one happened before the record ever saw it.
ESP_EVENTS = {"delivery": "delivered", "bounce": "failed",
              "complaint": "complaint"}


class EmailEventIn(BaseModel):
    """An ESP delivery-event callback — SES-shaped, typed, minimal.

    Signature verification (`webhook_auth.verify_email_webhook`) enforces
    `X-Libration-Signature` (HMAC-SHA256 over raw body bytes) whenever
    `SPINE_EMAIL_WEBHOOK_SECRET` or `SPINE_WEBHOOK_REQUIRE_SIGNATURE` is set,
    failing closed before validation or any DB touch. Unconfigured local
    sandbox runs stay open so existing fixtures work without credentials.
    The response remains an anti-oracle and a repeat changes nothing.

    **THE FULL SNS ENVELOPE IS NOT PARSED HERE, AND THAT IS NOT
    PRETENDING.** SES posts a nested JSON document (a Message string
    inside an SNS wrapper); unpacking it belongs with the real adapter at
    the gate. This is the two facts the record needs — WHICH send, and
    WHAT the provider said — with `extra="forbid"` so a bigger body is
    refused rather than half-read.
    """

    model_config = ConfigDict(extra="forbid")
    provider_ref: str = Field(min_length=1, max_length=256)
    event: str = Field(min_length=1, max_length=64)

    @field_validator('provider_ref', 'event')
    @classmethod
    def storable_text(cls, value: str) -> str:
        # U2b's text rule, one source (U2f): a NUL in `provider_ref` opened a
        # connection and answered 500 (psycopg refuses a NUL), and one in
        # `event` came back quoted in the unknown-word refusal below.
        return ReportIn.storable_text(value)


class EmailEventOut(BaseModel):
    #: ONE value, and the type says so: this endpoint's answer may not
    #: vary with whether the ref was known, because a varying answer is a
    #: directory of every send we have ever made, readable by anyone who
    #: can POST. The record's own refusals are LOUD — in the log and in
    #: `record_dlr`'s raised sentence — just never to the caller.
    disposition: Literal["accepted"]


class ReportOut(BaseModel):
    # "queued" is the honest word when §5.0's damper defers intake under
    # flood: the submission is ON THE RECORD and will land, but it is
    # NOT yet a card — and the surface must not tell the member it is.
    disposition: Literal["admitted", "queued", "appealed"]
    card_id: str | None = None
    report_id: str | None = None
    # ruling 252: an appeal's own id (the receipt of an un-anchored one) and
    # the words her receipt now shows, under the DRAFT mark.
    appeal_id: str | None = None
    words: str | None = None
    # the DRAFT mark rides the appeal's words on the reply too (door 5011's
    # A2), as it does on the read
    mark: str | None = None
    # The surface renders the §5.8 deflection on true; the seal is staged
    # at that render, not here.
    emergency_redirect: bool
    # §5.1a(iii): the provider breaker was open (or unreadable) at submit,
    # re-stated so a surface could keep the 911 line ELEVATED even if the
    # form loaded before the outage. The web surface does not read it:
    # `web/src/ReportPage.tsx`'s `Result` type omits the field (G-A14-f
    # owes the elevation, through the posture route).
    safety_line_elevated: bool = False
    # Her key to that one report's status (ruling 144; `receipt_door`),
    # minted only on a fictional campus; None when queued or not minted.
    # On an opened un-anchored appeal's reply: that appeal's own receipt
    # (ruling 252; the appeals' round 5b).
    receipt: str | None = None
    # Purpose-specific capability, returned only to the submitting page.
    # Calm reports need it too if a later contest renders a deflection.
    render_token: str | None = None
    # Issue 1063 (DD-009), on the JSON contest door only: the emergency her
    # contest was born on, or folded into, when her own card could not be
    # held; her page confirms the render on THAT report (ruling 160: the
    # server never seals on this answer). Absent otherwise, and then left
    # out of the JSON, so every other reply is byte for byte as before.
    emergency_report: "EmergencyReportOut | None" = None

    @model_serializer(mode="wrap")
    def _absent_is_left_out(self, handler):
        # no return annotation: the OpenAPI document keeps the fields
        data = handler(self)
        if self.emergency_report is None:
            data.pop("emergency_report", None)
        return data


class EmergencyReportOut(BaseModel):
    """The born emergency, as her page needs it to confirm the deflection it
    showed her: its report and a render capability for that report, as the
    report door mints one. Nothing else of the born card: no card id, no
    receipt."""
    report_id: str
    render_token: str | None


ReportOut.model_rebuild()


# Same audited HMAC framing as receipts, a different purpose. A status-link
# holder cannot derive this MAC. See DEFLECTION_CAPABILITY.md for its limits.
_RENDER_DOMAIN = b"libration.deflection-render\x00"


class DeflectionSealIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    render_token: str = Field(min_length=43, max_length=43, repr=False)


class DeflectionSealOut(BaseModel):
    sealed: bool
    already_sealed: bool = False


class SafetyPostureOut(BaseModel):
    # True → a surface reading this is to elevate the standing 911 line to
    # a prominent interstitial (§5.1a(iii)); none reads it yet (the route's
    # own docstring; G-A14-f). Independent of a report's own emergency
    # phrasing: this is the whole understanding pipeline degraded, not one
    # message.
    elevate_safety_line: bool


@app.post("/api/reports/{report_id}/deflection-rendered",
          response_model=DeflectionSealOut)
def deflection_rendered(
    report_id: uuid.UUID,
    body: DeflectionSealIn | None = None,
    _strict_json: None = Depends(json_strict.require_strict_json),
) -> DeflectionSealOut:
    """Only the submitting page's purpose-specific capability may confirm.

    An ID or status receipt is not authority, including on retries. Possession
    proves neither human perception nor acknowledgment.
    """
    tenant_id = _env_tenant_id()
    report_id_str = require_canonical_uuid(report_id, field="report_id")
    if (body is None or receipt_door.read(body.render_token, tenant_id,
                                        domain=_RENDER_DOMAIN) != report_id_str):
        raise HTTPException(404, "unknown report")
    return _seal_deflection(tenant_id, report_id_str)


def _seal_deflection(tenant_id: str, report_id: uuid.UUID | str) -> DeflectionSealOut:
    """The surface confirms the §5.8 deflection RENDERED to the reporter —
    only then does `redirect.deflection_sealed` stage (a seal for an
    unshown surface would be a false event). One seal per card, held
    UNDER CONTENTION: the card row is locked FOR UPDATE for the
    check-then-insert (the leg-3 door reproduced the unlocked race and
    its duplicate landing in the INSERT-only chain). Refused 409 when
    the card carries no live deflection. Only reports created by member_web
    intake are compatible. Callers must first establish either the public
    callback's render capability or the receipt page's admitted emergency
    contest. This private function is not a public route."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    report_id_str = require_canonical_uuid(report_id, field="report_id")
    with _conn() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant_id,))
                try:
                    assert_session_tenant(cur, tenant_id)
                except ValueError as exc:
                    if (
                        isinstance(exc.__cause__, psycopg.Error)
                        and not isinstance(
                            exc.__cause__,
                            psycopg.errors.InvalidTextRepresentation,
                        )
                    ):
                        raise exc.__cause__ from None
                    raise
                cur.execute(
                    "SELECT r.card_id, c.overlay, r.source_channel "
                    "FROM spine.reports r "
                    "JOIN spine.cards c ON c.tenant_id = r.tenant_id "
                    "AND c.card_id = r.card_id "
                    "WHERE r.tenant_id = %s AND r.report_id = %s "
                    "FOR UPDATE OF c",
                    (tenant_id, report_id_str))
                row = cur.fetchone()
                if row is None:
                    raise HTTPException(404, "unknown report")
                card_id, overlay, source_channel = row
                if source_channel != MEMBER_WEB_CHANNEL:
                    raise HTTPException(
                        409, "This endpoint cannot confirm a web deflection "
                             "for this report.")
                # `contact_attempted` is STILL the live §5.8 hold (M5a,
                # ruling ④): a re-confirmed render after the advance
                # below must answer already_sealed, never a false 409 —
                # the deflection genuinely rendered, twice.
                if overlay not in ("engaged", "contact_attempted"):
                    raise HTTPException(
                        409, "no live deflection on this card — sealing "
                             "it would be a false event")
                import json
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'redirect.deflection_sealed'",
                    (tenant_id, card_id))
                already = cur.fetchone()[0] > 0
                if not already:
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, "
                        "card_id, literal, payload, created_at) VALUES "
                        "(%s, %s, 'redirect.deflection_sealed', %s, "
                        "clock_timestamp())",
                        (tenant_id, card_id, json.dumps({
                            "surface": "member_web",
                            "report_ref": report_id_str,
                            "_actor": {"type": "system_job",
                                       "ref": "member_web_surface"}})))
                # ── RULING ④'s MACHINE HALF (M5a): the confirmed render
                # IS the contact attempt — the surface genuinely showed
                # the person the 911 guidance, and the machine records
                # exactly what it did, nothing more. The CAS is the
                # dedup (engaged → contact_attempted fires exactly once
                # per engagement; seal and advance commit in ONE
                # transaction, so no crash can split them — the window
                # the already-sealed path actually heals is the DEPLOY
                # boundary: a card sealed before M5a sits at `engaged`
                # and advances the next time the surface re-confirms;
                # there is no backfill, said plainly). The card stays
                # under a LIVE hold either way — only a named human's
                # handoff-confirmed (triage/release.py) releases it.
                #
                # NARROWED FROM §5.8's OWN SRC, disclosed (the M5a
                # door's #5): the statespec's contact_attempted text
                # says "retrying on the seeded cadence/ladder — the
                # wait is a named floor-4 clock member." M5a ships ONE
                # attempt (ruling ④'s "Auto-attempt" re-scopes the
                # count) and NO floor-4 clock for a card parked at
                # contact_attempted — the retry cadence and the clock
                # member are OWED, docketed in the M5a banner. And the
                # per-card deflection_sealed dedup above would deny a
                # SECOND engagement its own seal if a reengage performer
                # ever lands (REFINEMENT maps overlay_reengage →
                # redirect.deflection_sealed; "each engagement seals its
                # own deflection") — no such performer exists today;
                # that day, this dedup must become per-engagement.
                cur.execute(
                    "UPDATE spine.cards SET overlay = 'contact_attempted' "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND overlay = 'engaged'",
                    (tenant_id, card_id))
                if cur.rowcount == 1:
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, "
                        "card_id, literal, payload, created_at) VALUES "
                        "(%s, %s, 'redirect.contact_attempted', %s, "
                        "clock_timestamp())",
                        (tenant_id, card_id, json.dumps({
                            "surface": "member_web",
                            "report_ref": report_id_str,
                            "_actor": {"type": "system_job",
                                       "ref": "member_web_surface"}})))
                if already:
                    return DeflectionSealOut(sealed=True,
                                             already_sealed=True)
    return DeflectionSealOut(sealed=True)


def _served_receipt_page(html: str, *, route: str, tenant_id: str,
                         subjects: dict, status_code: int = 200,
                         conn=None) -> HTMLResponse:
    """Account for the status actually served, separately from the form result.
    `conn` is the page's connection when its read is over and it is still
    open: the access record takes it instead of opening one (`seal_page`)."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    page = HTMLResponse(html, status_code=status_code, headers=dict(_PAGE_HEADERS))
    access.seal_page(route, tenant_id=tenant_id, subjects=subjects, conn=conn)
    return page


@app.get("/r/{receipt}", response_class=HTMLResponse, include_in_schema=False)
def report_read(receipt: str) -> HTMLResponse:
    """THE RECEIPT'S DOOR — the reporter's read (ruling 144): her receipt
    opens that one report's status and nothing else, on any device, any day,
    to whoever holds the link. It replaces the read keyed by her report id
    (J-1.outsider, ruling 117), which the open queue served to anyone; that
    read's one telling — back in triage — is now the `returned` row of her
    status (`worker.py::_verdict_errors` seals it).

    A receipt THIS campus's key did not sign is refused before any
    connection opens; a signed one over no report here, or on a campus that
    is not fictional, gets the same bytes after asking. A database that
    cannot answer gets the outage page, and its log line names neither the
    receipt nor the report. A successful status or appeal page stages one
    card-free `access.member_view` (E10.2). The page stays available if
    that write fails. Out of the OpenAPI document:
    a person's page, not the typed API, and its parameter can never 422.
    The words and what the page never shows: `api/receipt_door.py`."""
    tenant_id = _env_tenant_id()
    refused = HTMLResponse(receipt_door.refused_page(), status_code=404,
                           headers=dict(_PAGE_HEADERS))
    report_id = receipt_door.read(receipt, tenant_id)
    # ruling 252 (the appeals' round 5b): an un-anchored appeal's own
    # receipt opens that appeal's page here too — no new surface
    appeal_id = None if report_id else receipt_door.read(
        receipt, tenant_id, receipt_door.APPEAL_DOMAIN)
    if report_id is None and appeal_id is None:
        return refused
    try:
        with _conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant_id,))
            # Her page is made first; its access record then takes the
            # connection her answer came on. No page, no record.
            page = None
            if report_id is not None:
                st = receipt_door.status(conn, tenant_id, report_id)
                if st is not None:
                    page = _served_receipt_page(
                        receipt_door.render(st), route="GET /r/{receipt}",
                        tenant_id=tenant_id, subjects={"report": [report_id]},
                        conn=conn)
            else:
                said = receipt_door.appeal_said(conn, tenant_id, appeal_id)
                if said is not None:
                    page = _served_receipt_page(
                        receipt_door.render_appeal(said),
                        route="GET /r/{receipt}", tenant_id=tenant_id,
                        subjects={"appeal": [appeal_id]}, conn=conn)
    except psycopg.Error as exc:
        logging.getLogger(__name__).warning(
            "receipt door: the status read failed (%s)", type(exc).__name__)
        return HTMLResponse(receipt_door.unavailable_page(), status_code=503,
                            headers=dict(_PAGE_HEADERS))
    return refused if page is None else page


def _is_form_urlencoded_utf8(headers) -> bool:
    values = headers.getlist("content-type")
    if len(values) != 1:
        return False
    raw = values[0]
    if type(raw) is not str or not raw.isascii():
        return False
    if any((ord(c) < 0x20 and c != "\t") or ord(c) == 0x7F for c in raw):
        return False
    parts = raw.split(";")
    media = str.strip(parts[0], " \t").lower()
    if media != "application/x-www-form-urlencoded":
        return False
    if len(parts) == 1:
        return True
    if len(parts) != 2:
        return False
    param = str.strip(parts[1], " \t")
    if not param:
        return False
    name, sep, val = param.partition("=")
    if not sep:
        return False
    if name.lower() != "charset":
        return False
    return val.lower() in ("utf-8", '"utf-8"')


@app.post("/r/{receipt}", response_class=HTMLResponse, include_in_schema=False)
async def report_contest(receipt: str, request: Request) -> HTMLResponse:
    """HER LINK MAY FILE ONE — the founder's ruling 261 of 2026-10-13
    (exchange/RULINGS_2026-10-13.md:11, "Yes to both"): the receipt proves
    the contest, and her link may file one. Her
    receipt page's form posts here, url-encoded (`why`); the receipt proves
    the contest exactly as the report door's JSON contest does
    (`appeal.submit_appeal`), so it is in her name. The answer is MB-1's page
    shapes only: her page again, the contest leading; the receipt door's
    refusal byte for byte (a receipt no key signed is refused before any
    connection opens; one over no report here, or on a campus that is not
    fictional, after asking); or the outage page. Words the report door
    would refuse (`ReportIn`) leave her page unchanged with status 422.
    Her contest is not filed. Serving her existing status records its read.
    Out of the OpenAPI document, as the read is.

    **An emergency** (round 8; doors 5063 and 5064, B1): when the contest's
    words trip the wire, the answer is the §5.8 deflection page
    (`receipt_door.deflection_page`), never her status page. When the
    contest engaged her card, the route seals that render exactly as the
    member page's callback does (`deflection_rendered`: one
    `redirect.deflection_sealed`, the card to `contact_attempted`, then pass
    1). When it is queued, the page says it waits in line and nothing is
    sealed. "Redirect is a state, not an exit" (ARCHITECTURE.md:258).
    A database fault on the seal's own connection still answers the
    deflection page: the appeal stays filed, nothing is sealed, and the
    card stays `engaged`, unsealed. That is the state of a member page
    whose render never confirmed (ruling 246's lane), which J6's unlanded
    pass 1c closes (door 5063's round-7 A1). A database fault before
    `status` completes answers 503 with `deflection_unavailable_page()`
    when the contest words tripped the wire (#1712: 911 guidance plus
    `UNAVAILABLE`, never claiming the contest was saved) and MB-1's
    `unavailable_page()` otherwise.
    (2026-11-30, issue 1063: where her card could not be held, the seal is
    made on the emergency card her contest was born on, and a refused seal
    is said at ERROR, never passed silently.)"""
    # `req`, not `request`: test_notice_templates.OnlyReader matches source text
    req = request
    if not _is_form_urlencoded_utf8(req.headers):
        raise HTTPException(
            status_code=415,
            detail="Content-Type must be application/x-www-form-urlencoded.",
            headers=dict(_PAGE_HEADERS),
        )
    raw_body = await req.body()
    try:
        decoded = raw_body.decode("utf-8", "strict")
        fields = parse_qs(
            decoded,
            keep_blank_values=True,
            encoding="utf-8",
            errors="strict",
        )
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Invalid form encoding.",
            headers=dict(_PAGE_HEADERS),
        ) from None
    why_values = fields.get("why")
    if why_values is not None and len(why_values) > 1:
        raise HTTPException(
            status_code=422,
            detail="Invalid report input.",
            headers=dict(_PAGE_HEADERS),
        )
    why = why_values[0] if why_values else ""
    return await run_in_threadpool(_contest_from_page, receipt, why)


def _contest_from_page(receipt: str, why: str) -> HTMLResponse:
    tenant_id = _env_tenant_id()
    refused = HTMLResponse(receipt_door.refused_page(), status_code=404,
                           headers=dict(_PAGE_HEADERS))
    report_id = receipt_door.read(receipt, tenant_id)
    if report_id is None:
        return refused
    # Normalize browser form CRLF (and lone CR) to LF before length validation
    # so `<textarea maxlength=20000>` agrees with `ReportIn.content_text`.
    why = why.replace("\r\n", "\n").replace("\r", "\n")
    # Compute emergency deflection BEFORE validation or DB access so neither a
    # 422 refusal nor a 503 database outage can drop the 911 deflection page.
    hit = tripwire_hit(why)
    try:
        body = ReportIn(content_text=why, appeal=AppealIn(receipt=receipt))
    except (ValidationError, ValueError):
        body = None
    out = None
    st = None
    status_read = False
    try:
        with _conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant_id,))
            if body is not None:
                try:
                    out = appeal.submit_appeal(
                        conn, tenant_id=tenant_id, by=None,
                        words=body.content_text,
                        provenance=_server_provenance(), receipt=receipt)
                except appeal.NotYours:
                    return refused
                except ValueError as exc:   # the damper's `_validate`
                    db_err = _transient_db_cause(exc)
                    if db_err is not None:
                        raise db_err from None
                    if _is_tenancy_violation(exc):
                        raise
                    body = None
            st = receipt_door.status(conn, tenant_id, report_id)
            status_read = True
    except psycopg.Error as exc:
        if not status_read:
            logging.getLogger(__name__).warning(
                "receipt door: the contest failed (%s)", type(exc).__name__)
            page = (receipt_door.deflection_unavailable_page()
                    if hit else receipt_door.unavailable_page())
            return HTMLResponse(page, status_code=503,
                                headers=dict(_PAGE_HEADERS))
        logging.getLogger(__name__).warning(
            "receipt door: connection cleanup failed after contest (%s)",
            type(exc).__name__)
    if st is None:
        return refused
    if hit:
        if out is None:
            return HTMLResponse(
                receipt_door.deflection_refused_page(why),
                status_code=422, headers=dict(_PAGE_HEADERS))
        queued = out["disposition"] == "queued"
        page = receipt_door.deflection_page(queued=queued)
        if not queued:
            # the member page's own seal, at this render (§5.8). It records
            # that the deflection was SENT, not that she saw it (doors 5063
            # and 5064, round-7 A2; door 5063's round-8 A1)
            # (2026-11-30, issue 1063: on the card that holds her emergency:
            # her own, or, where hers could not be held, the emergency card
            # her contest was born on, `appeal._born_emergency`)
            born = out.get("emergency")
            sealed_on = born["report_id"] if born else report_id
            try:
                _seal_deflection(tenant_id, uuid.UUID(sealed_on))
            except HTTPException as exc:
                # ~~pass   # nothing live to seal (a closed card): never
                # false~~ (issue 1063): a closed card's emergency is born
                # held now, so a refusal here is never passed silently. The
                # seal stays unwritten (a false one is never written), she
                # is still told 911, and it is said at ERROR, by status and
                # card only, never her words or her receipt; her appeal,
                # its hit sealed, leads the appeals read for its holder.
                logging.getLogger(__name__).error(
                    "receipt door: the seal was refused (%s) on card %s",
                    exc.status_code, born["card_id"] if born else st.card_id)
            except psycopg.Error as exc:
                # the seal's own database failed (door 5063's round-7 A1): a
                # dropped seal never costs her the guidance; logged, by class
                # and card only, as the contest's catch above is (door
                # 5064's round-8 A1) — never her words or her receipt
                # (issue 1063, A-2: ~~`st.card_id`~~ the card whose seal
                # failed: the born emergency card, where there is one)
                logging.getLogger(__name__).warning(
                    "receipt door: the seal failed (%s) on card %s",
                    type(exc).__name__, born["card_id"] if born else st.card_id)
        return HTMLResponse(page, headers=dict(_PAGE_HEADERS))
    queued = out is not None and out["disposition"] == "queued"
    return _served_receipt_page(
        receipt_door.render(st, queued=queued), route="POST /r/{receipt}",
        tenant_id=tenant_id, subjects={"report": [report_id]},
        status_code=200 if out is not None else 422)


def _verified_console_operator(
    operator: session.WitnessedOperator,
) -> tuple[str, session.WitnessedOperator]:
    """Enforce exact `WitnessedOperator` identity, snapshot all five primitive
    `str` fields once, validate operator handle (`access._HANDLE`) and visible
    single-line identity fields, and verify canonical equality between
    `operator.tenant_id` and `SPINE_TENANT_ID` before any DB read or access
    seal (issues #3284, #3628)."""
    if type(operator) is not session.WitnessedOperator:
        raise HTTPException(
            status_code=403,
            detail="operator session is not valid for this campus",
        )
    try:
        raw_extra = operator.model_extra
        raw_private = operator.__pydantic_private__
        raw_private_attrs = operator.__private_attributes__
        raw_operator_id = operator.operator_id
        raw_tenant_id = operator.tenant_id
        raw_handle = operator.handle
        raw_display_name = operator.display_name
        raw_campus = operator.campus
    except Exception:  # noqa: BLE001 — hollow/partial/corrupted WitnessedOperator
        raise HTTPException(
            status_code=403,
            detail="operator session is not valid for this campus",
        ) from None
    if (
        raw_extra is not None
        or raw_private is not None
        or raw_private_attrs is not session.WitnessedOperator.__private_attributes__
    ):
        raise HTTPException(
            status_code=403,
            detail="operator session is not valid for this campus",
        )
    if (
        type(raw_operator_id) is not str
        or type(raw_tenant_id) is not str
        or type(raw_handle) is not str
        or type(raw_display_name) is not str
        or type(raw_campus) is not str
    ):
        raise HTTPException(
            status_code=403,
            detail="operator session is not valid for this campus",
        )
    if (
        access._HANDLE.fullmatch(raw_handle) is None
        or "email" in non_fictional_pii(raw_handle)
        or not is_visible_single_line(raw_display_name)
        or not is_visible_single_line(raw_campus)
    ):
        raise HTTPException(
            status_code=403,
            detail="operator session is not valid for this campus",
        )
    try:
        op_tenant = require_canonical_uuid(
            raw_tenant_id, field="operator.tenant_id"
        )
        op_id = require_canonical_uuid(
            raw_operator_id, field="operator.operator_id"
        )
    except ValueError:
        raise HTTPException(
            status_code=403,
            detail="operator session is not valid for this campus",
        ) from None
    env_tenant = _env_tenant_id()
    if op_tenant != env_tenant:
        raise HTTPException(
            status_code=403,
            detail="operator session does not match this campus",
        )
    seat = session.WitnessedOperator(
        operator_id=op_id,
        handle=raw_handle,
        display_name=raw_display_name,
        tenant_id=op_tenant,
        campus=raw_campus,
    )
    return op_tenant, seat


def _require_non_shield_console_operator(
    operator: session.WitnessedOperator = Depends(session.require_operator),
) -> session.WitnessedOperator:
    """Ruling 140 pre-validation shield-seat exclusion for app-level
    operational console reads (`/api/console/queue`,
    `/api/console/cards/{card_id}/evidence`): validates campus seat integrity
    via `_verified_console_operator` before opening any database connection,
    then refuses `shield_officer` and `shield_backup` with HTTP 403
    `shield_seat`."""
    tenant_id, seat = _verified_console_operator(operator)
    with _console_api._shield_conn() as conn:
        _console_api._forbid_shield_seat(conn, tenant_id, seat)
    return seat


def _next_cards(conn, tenant_id: str, after) -> QueuePage:
    """The page after a card. The time limit holds for the rest of this
    connection, which serves one request: the read and its access record."""
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('statement_timeout', %s, false)",
                    (NEXT_PAGE_STATEMENT_TIMEOUT,))
    try:
        return read_queue(conn, tenant_id=tenant_id, after=after)
    except psycopg.errors.QueryCanceled:
        raise HTTPException(
            status_code=503, detail="the queue took too long to read") from None


@app.get(
    "/api/console/queue",
    response_model=QueuePage,
    dependencies=[Depends(_require_non_shield_console_operator)],
)
def console_queue(
    after_rank: int | None = None,
    after_created_at: datetime | None = None,
    after_card_id: uuid.UUID | None = None,
    operator: session.WitnessedOperator = Depends(session.require_operator),
) -> QueuePage:
    """The operator's queue — this system's FIRST read path.

    The three `after_*` values are the last card of the page the caller has
    (`intake_rank`, `card_created_at`, `card_id`) and ask for the cards that
    follow it. Each page served is one sealed access record of its own.

    **BEHIND `require_operator`** since ruling 213 (2026-10-01, landed
    2026-11-24, #534): it serves a member's own words (`content_text`), and
    every console read now answers a witnessed seat of this campus or
    nobody.

    Every endpoint before this one was a write. Reading is where the
    reporter shield stops being an invariant of the store and becomes an
    invariant of a projection, so the shield lives one layer below this
    function: `read_queue` runs under `spine_console_reader`, and that role
    can reach EXACTLY THREE VIEWS — `console.queue`,
    `console.intake_backlog`, `console.card_evidence` — and no base table
    at all. A hand that widens this endpoint does not leak a reporter — it
    gets a permission error.

    **RETIRED WORDING, NAMED** (corrected 2026-08-21, the re-door's R-2):
    this said the role *"holds column-level SELECT that does not include
    `reporter_ref` … (migration 0015)"*. 0015 did grant that; **0017
    revoked it** (`REVOKE ALL ON spine.reports FROM spine_console_reader`,
    0017:70-71) and gave the named-column grants to the view's DEFINER,
    `spine_console_owner`, instead — so the true law is wider than the
    retired sentence and cites a different migration. `console/queue.py`'s
    header carries the measurement.
    """
    tenant_id, seat = _verified_console_operator(operator)
    try:
        after = next_page_cursor(after_rank, after_created_at, after_card_id)
    except ValueError:
        raise HTTPException(
            status_code=422, detail="that is not a place in the queue") from None
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            _console_api._forbid_shield_seat_on_cursor(cur, tenant_id, seat)
        served = (read_queue(conn, tenant_id=tenant_id) if after is None
                  else _next_cards(conn, tenant_id, after))
        # E10.2: sealed after `read_queue`'s own transaction has ended (its
        # reduced role cannot write staging), before the page leaves, with the
        # witnessed operator from `require_operator` (#534/#920, D7).
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            access.seal(cur, "GET /api/console/queue", tenant_id=tenant_id,
                        seat=seat, served=served)
        return served


@app.get(
    "/api/console/cards/{card_id}/evidence",
    response_model=list[EvidenceRow],
    dependencies=[Depends(_require_non_shield_console_operator)],
)
def console_card_evidence(
    card_id: uuid.UUID,
    operator: session.WitnessedOperator = Depends(session.require_operator),
) -> list[EvidenceRow]:
    """WHY the system concluded what it did, for one card.

    **The evidence existed for a whole piece with nothing able to read
    it.** `console.card_evidence` landed with no caller but its own
    tests and the apply harness — so the goal's "evidence-bearing" was
    true of the database and not of the console. A door's leaky-qual
    finding on that view was therefore latent rather than reachable;
    this endpoint is what makes the cure load-bearing instead of
    pre-emptive, and it lands only now that the belt is barriered.

    A SEPARATE read from the queue, deliberately: opening one card is a
    different act from scanning a page, and `QueueRow` gains nothing.

    This endpoint decides NOTHING about what may be seen. The shield
    resolves inside the view at read time (X-2) — including for content
    the member has since erased — and `read_evidence` only carries the
    tenant context and the reduced role.

    **BEHIND `require_operator`, LIKE ITS SIBLING** (ruling 213,
    2026-10-01: *"Every console route requires a witnessed operator
    session"*; landed 2026-11-24, #534). ~~"Like its sibling, it is
    UNAUTHENTICATED (Q-13): §6 declares Phase-1-local auth a non-goal, and
    that is a declared posture, not an oversight."~~ — retired with the
    posture it described. The gate decides WHO may ask; the view still
    decides what is withheld from them.
    """
    tenant_id, seat = _verified_console_operator(operator)
    card_id_str = require_canonical_uuid(card_id, field="card_id")
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            _console_api._forbid_shield_seat_on_cursor(cur, tenant_id, seat)
        served = read_evidence(conn, tenant_id=tenant_id,
                               card_id=card_id_str)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            access.seal(cur, "GET /api/console/cards/{card_id}/evidence",
                        tenant_id=tenant_id, seat=seat,
                        subjects={"card": [card_id_str]})
        return served


def _safety_line_elevated_on(conn: psycopg.Connection) -> bool:
    """Read the durable provider breaker on the caller's existing connection
    without opening any secondary DB connection. Runs inside a savepoint so
    a read error never aborts an open caller transaction; fails toward open."""
    try:
        with conn.transaction():
            provider = health_provider(conn)
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT opened_at IS NOT NULL FROM spine.provider_health "
                    "WHERE provider = %s",
                    (provider,))
                row = cur.fetchone()
        if row is None:
            return False
        val = row[0]
        return val if type(val) is bool else True
    except Exception:  # noqa: BLE001 — uncertainty elevates, never hides
        return True


class _OrdinaryWebOutcome(NamedTuple):
    response: ReportOut
    # The queue's internal locator lets a caller bind its own record in the
    # same transaction. Only the response crosses the public API boundary.
    overflow_id: str | None = None


@app.post("/api/reports", response_model=ReportOut, responses={
    422: {"model": Refusal, "description": "Invalid report input."}})
def create_report(
    body: ReportIn,
    _strict_json: None = Depends(json_strict.require_strict_json),
) -> ReportOut:
    if body.appeal is not None:
        return _appeal(body)
    tenant_id = _env_tenant_id()
    with _conn() as conn:
        outcome = _receive_ordinary_web_report(
            conn, tenant_id=tenant_id,
            content_text=body.content_text, reporter_ref=body.reporter_ref,
            occurred_at=body.occurred_at, safety_line_elevated=False,
            campus_unnamed=True)
        # §5.1a(iii): read the durable breaker only here, after the admission
        # transaction has committed, so it never holds up the intake
        # transaction or the channel's lock. It is asked on the connection
        # her report came in on: a second one would only make her wait. It
        # has a second for that, or a silent line would hold her answer.
        token = _BORROWED_HEALTH_CONN.set(conn)
        try:
            with access.answers_in_time(conn):
                elevated = _safety_line_elevated()
        finally:
            _BORROWED_HEALTH_CONN.reset(token)
        lost = getattr(conn, "closed", False) is True
    if elevated and lost:
        # The connection ended after her report was saved, or fell silent
        # and was closed, so that answer says nothing about the breaker. Ask
        # again on a new one.
        elevated = _safety_line_elevated()
    return outcome.response.model_copy(
        update={"safety_line_elevated": elevated})


def _receive_ordinary_web_report(
        conn: psycopg.Connection, *, content_text: str, reporter_ref: str | None,
        occurred_at: datetime | None, tenant_id: str | None = None,
        safety_line_elevated: bool | None = None,
        campus_unnamed: bool = False) -> _OrdinaryWebOutcome:
    """Admit validated ordinary web input on the caller's connection.

    A caller recording a reporting attempt can wrap this call and its record in
    one database transaction (`with conn.transaction():`). Passing an
    `autocommit=True` IDLE connection commits one self-contained transaction;
    passing an `autocommit=False` IDLE connection is refused so writes are
    never left silently uncommitted. The public report route also handles
    appeals.

    `campus_unnamed` is for a caller that has just opened the connection: no
    campus is named on it yet, so it is named here without asking first which
    one is. It is proved after that, as on every other path.
    """
    resolved_tenant = _require_canonical_uuid(
        os.environ["SPINE_TENANT_ID"] if tenant_id is None else tenant_id,
        field="tenant_id",
    )
    tx_status = _tx_status(
        conn, action="_receive_ordinary_web_report", require_info=True
    )
    in_tx = tx_status is _TX_INTRANS
    is_mock_conn = _is_mock_obj(conn)
    try:
        autocommit = _read_attr_literal(conn, _get_autocommit, "autocommit", _UNSET)
    except Exception:  # noqa: BLE001 — hostile property/descriptor/slot on connection
        raise RuntimeError(
            "_receive_ordinary_web_report refused: connection autocommit state is unavailable"
        ) from None
    if not in_tx:
        if autocommit is not True and not (
            tx_status is None and is_mock_conn and _is_mock_obj(autocommit)
        ):
            raise ValueError(
                "_receive_ordinary_web_report requires an active transaction "
                "(with conn.transaction():) or an autocommit=True connection; "
                "refusing an autocommit=False IDLE connection so admission "
                "writes are never left silently uncommitted"
            )
    elif autocommit is not _UNSET and type(autocommit) is not bool:
        if not (is_mock_conn and _is_mock_obj(autocommit)):
            raise RuntimeError(
                "_receive_ordinary_web_report refused: connection has invalid autocommit state"
            )

    def _run() -> _OrdinaryWebOutcome:
        # Read the session tenant through the single tenancy guard inside a
        # savepoint so a malformed GUC never aborts the caller's transaction.
        unset = campus_unnamed
        try:
            if not unset:
                with conn.transaction():
                    with conn.cursor() as cur:
                        session_tenant(cur)
        except ValueError as exc:
            if "no tenant context" in str(exc):
                unset = True
            else:
                raise
        except Exception:
            # Malformed GUC rolled back by the savepoint; delegate below so
            # assert_session_tenant fails closed with its typed ValueError
            # without clobbering the caller's GUC.
            pass
        if unset:
            with conn.cursor() as cur:
                # Transaction-local GUC only (is_local=true): never leaks at
                # session scope after commit or rollback.
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (resolved_tenant,))
        with conn.transaction():
            with conn.cursor() as cur:
                assert_session_tenant(cur, resolved_tenant)
        out = submit_report(
            conn, tenant_id=resolved_tenant,
            source_channel=MEMBER_WEB_CHANNEL,
            reporter_ref=reporter_ref,
            verification_tier=_witnessed_tier(),
            content_text=content_text,
            occurred_at=occurred_at,
            provenance=_server_provenance())
        # §5.1a(iii): when no pre-computed posture was supplied, read the
        # durable breaker on the caller's own connection inside a savepoint so
        # no secondary DB connection opens while holding the caller's tx lock.
        elevated = (_safety_line_elevated_on(conn)
                    if safety_line_elevated is None
                    else safety_line_elevated)
        if out["disposition"] == "overflowed":
            # The §5.1a floor does NOT wait on the queue: an emergency
            # phrasing still gets the deflection immediately, because the
            # deflection is guidance to a person, not a record of work.
            response = ReportOut(disposition="queued",
                                 emergency_redirect=tripwire_hit(content_text),
                                 safety_line_elevated=elevated)
            return _OrdinaryWebOutcome(response, overflow_id=out["overflow_id"])
        with conn.cursor() as cur:
            # census R7: the overlay drives the member-facing
            # emergency_redirect — scoped to the campus that took the report.
            # The campus's flag rides the same statement: only a fictional
            # campus is handed a receipt (ruling 144; SR-5).
            cur.execute("SELECT c.overlay, t.synthetic FROM spine.cards c "
                        "JOIN spine.tenants t ON t.tenant_id = c.tenant_id "
                        "WHERE c.tenant_id = %s AND c.card_id = %s",
                        (resolved_tenant, out["card_id"]))
            overlay, synthetic = cur.fetchone()
        receipt = None
        if synthetic:
            try:
                receipt = receipt_door.token(resolved_tenant, out["report_id"])
            except Exception:  # noqa: BLE001 — the report is saved; never a 500
                logging.getLogger(__name__).warning(
                    "receipt door: a receipt could not be minted")
        render_token = None
        try:
            render_token = receipt_door.token(resolved_tenant, out["report_id"],
                                              domain=_RENDER_DOMAIN)
        except Exception:  # noqa: BLE001 — saved report and guidance still return
            logging.getLogger(__name__).warning(
                "deflection: a render capability could not be minted")
        response = ReportOut(disposition="admitted", card_id=out["card_id"],
                             report_id=out["report_id"],
                             emergency_redirect=(overlay == "engaged"),
                             safety_line_elevated=elevated, receipt=receipt,
                             render_token=render_token)
        return _OrdinaryWebOutcome(response)

    if in_tx:
        return _run()
    with conn.transaction():
        return _run()


def _appeal(body: ReportIn) -> ReportOut:
    """Ruling 252: "this is wrong", through this door (`appeal.py`). An
    anchor not proved by ~~its receipt's token — none, a wrong one, or a
    report that does not exist — is the receipt's own 404~~ her receipt —
    none this campus's key signed, or one over no report on a fictional
    campus — is the receipt's own door's refusal (`GET /r/{receipt}`'s
    page, status and headers), one byte-for-byte answer (door 5011's B1;
    round 5b). The 911 guidance rides an emergency phrasing
    (§5.1a: guidance never waits) ~~; an appeal engages no overlay, so
    nothing is held and no deflection is sealed~~ — door 5011's B4: the
    appeal's card is held as a report's is, and the hit is sealed
    (`appeal.py`).

    (Issue 1063, second change; DD-009: where her contest's emergency was
    born on, or folded into, a new card because her own could not be held,
    the reply names that card's report and a render capability for it,
    `emergency_report`, which her page confirms through `POST
    /api/reports/{id}/deflection-rendered` as it confirms an emergency
    report's. Nothing is sealed here (ruling 160): a page that never
    confirms is paged by pass 1c's clock, as before.)"""
    tenant_id = _env_tenant_id()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        try:
            out = appeal.submit_appeal(
                conn, tenant_id=tenant_id, by=body.reporter_ref,
                words=body.content_text, provenance=_server_provenance(),
                receipt=body.appeal.receipt,
                where=body.appeal.where, when=body.appeal.when)
        except appeal.NotYours:
            return HTMLResponse(receipt_door.refused_page(), status_code=404,
                                headers=dict(_PAGE_HEADERS))
        except ValueError as exc:
            db_err = _transient_db_cause(exc)
            if db_err is not None:
                raise db_err from None
            if _is_tenancy_violation(exc):
                raise
            # the damper's `_validate` (door 5050's B1): the route's one
            # fixed refusal, nothing written and nothing echoed. (The REPORT
            # branch maps the same `ValueError` to a 500, nothing written —
            # on main and here alike, measured by door 5064's A12; not this
            # unit's regression, and not changed by it.)
            return JSONResponse(status_code=422,
                                content={"detail": "Invalid report input."})
        # ruling 252 (round 5b): an UN-ANCHORED appeal's own receipt, on a
        # fictional campus as MB-1's are (SR-5), only when it OPENED — a
        # collapse into an open appeal hands out none, so no one who names
        # the same self-asserted ref ever holds another's receipt ("We
        # cannot give it to you again", MB-1's words). Anchored: her
        # report's receipt already opens her contest.
        # Round 6 (door 5063's A2; the hand's reading of SR-5): no drafted
        # member words leave the system for a campus that is not fictional,
        # so there the reply carries the disposition, its ids and the 911
        # flags, and no `words`, `mark` or receipt. (Anchored, the campus is
        # fictional already: `_proved` refuses any other.)
        receipt, fictional = None, True
        if out["disposition"] == "appealed" and out["report_id"] is None:
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                cur.execute("SELECT synthetic FROM spine.tenants "
                            "WHERE tenant_id = %s", (tenant_id,))
                row = cur.fetchone()
                fictional = bool(row is not None and row[0] is True)
            if fictional and not out["collapsed"]:
                receipt = receipt_door.token(
                    tenant_id, out["appeal_id"], receipt_door.APPEAL_DOMAIN)
    if out["disposition"] == "queued":
        # past the web door's cap, as a report: received, not yet a card —
        # and, as a queued report has no report id, no appeal id: the
        # overflow row is not a receipt (door 5063's A4; `submit_appeal`)
        return ReportOut(disposition="queued",
                         emergency_redirect=tripwire_hit(body.content_text),
                         safety_line_elevated=_safety_line_elevated())
    held = out["held_by"]
    return ReportOut(
        disposition="appealed", card_id=out["card_id"],
        report_id=out["report_id"], appeal_id=out["appeal_id"],
        words=(appeal.HELD if held else appeal.UNHELD) if fictional else None,
        mark=ride_back.DRAFT_MARK if fictional else None, receipt=receipt,
        emergency_redirect=tripwire_hit(body.content_text),
        safety_line_elevated=_safety_line_elevated(),
        emergency_report=_born_report(tenant_id, out.get("emergency")))


def _born_report(tenant_id: str, born: dict | None) -> EmergencyReportOut | None:
    """Issue 1063: the born emergency her page confirms, or None. Its render
    capability is minted as the report door mints one; a mint that fails
    leaves it None (her reply and its 911 flag still return, and her page
    confirms nothing), logged as the report door logs it."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    if not born:
        return None
    born_report_id = require_canonical_uuid(born["report_id"], field="report_id")
    render_token = None
    try:
        render_token = receipt_door.token(tenant_id, born_report_id,
                                          domain=_RENDER_DOMAIN)
    except Exception:  # noqa: BLE001 — her appeal is saved; never a 500
        logging.getLogger(__name__).warning(
            "deflection: a render capability could not be minted")
    return EmergencyReportOut(report_id=born_report_id,
                              render_token=render_token)


# §5.6/§5.9's notice lifecycle (the CHECK in `0003_cards_and_tuple.sql`),
# split the way a READER OF THIS PAGE needs it rather than the way the
# schema lists it. `test_the_page_map_COVERS_the_whole_ratified_lifecycle`
# holds these two sets to exactly 0003's list, so "a state we forgot" is a
# build failure and not a person's problem.
#
# **NEITHER DEFAULT IS SAFE, WHICH IS WHY THERE ARE THREE OUTCOMES.**
# Treating an unknown state as LIVE shows a closed notice as in effect —
# the defect this page was cured of. Treating it as OVER tells someone a
# live gas-leak notice has been resolved, which is worse. So an unmapped
# state claims NEITHER: the page says the status could not be determined,
# makes no validity claim, and counts nothing.
LIVE_STATES = frozenset({"draft", "pending_approval", "approved",
                         "dispatching", "notice_active"})

# The post-dispatch endings can reach a page-holder after activation, or
# after expiry while a row was already sending. Each ends the notice for a
# reason the reader is owed; "expired" is not a synonym for "resolved".
#
# The DRAFT-SIDE terminals are here too, and they say something different
# ON PURPOSE. §5.9 (B-4) makes `withdrawn` and `rejected` alike reachable
# only from draft/pending_approval (D-081 widened reject to match the
# signature; both were always B-4's DRAFT-side terminals) — both
# strictly BEFORE approval — while a `page_token` exists only on a
# delivery row, which `run_send` creates only AFTER approval. So a reader
# cannot lawfully be on this page for either one. The first version of this
# map told that reader "nothing was sent on its authority", which is
# FALSE IN THE ONLY CIRCUMSTANCE WHERE THE SENTENCE CAN EVER RENDER: they
# are holding the message. An anomaly is told to the person it happened to.
OVER_STATES = {
    "notice_resolved": "This notice has been resolved.",
    "expired": "This notice has expired.",
    "withdrawn": "This notice was withdrawn before it was ever approved, "
                 "and a message should not have gone out for it.",
    "rejected": "This notice was not approved, and a message should not "
                "have gone out for it.",
}
# A dispatch can now expire before activation while an already-sending row
# still returns a receipt. Reuse the existing accurate clock-ending words;
# this maps a known terminal without authoring new member-facing copy.
OVER_STATES["dispatch_expired"] = OVER_STATES["expired"]
UNKNOWN_STATE = ("The status of this notice could not be determined, so "
                 "this page does not say whether it is still in effect.")
#: The endings whose words stay on the page under their banner (#833): what
#: she was told does not vanish when the notice ends. `withdrawn` and
#: `rejected` are not here: their banners say a message should not have gone
#: out, and the page does not carry on a message nobody should have sent; an
#: unknown state is not here either, because its words would read as current.
#: `dispatch_expired` (#483) is here: the notice was approved and sent, and
#: the clock a human set ended it, as it ends `expired`, whose banner it
#: carries; she holds the message, and what it said stays under that banner.
SHOWN_WHEN_OVER = frozenset({"notice_resolved", "expired", "dispatch_expired"})

#: THE HAND'S DRAFTS FOR THE NOTICE PAGE (#833; ruling 201: a sentence false
#: on main is corrected to a true draft by its owning unit without waiting).
#: Each renders only on a fictional campus, beside ruling 69's mark, through
#: the receipt door's own mechanism (`receipt_door._drafted`, `NOT_SEATED`);
#: on any other campus it does not render at all. His to seat, strike or
#: amend (#639). They retire "The notice's own content is not published here
#: yet.", which no state serves any more.
NOTICE_DRAFTS = {
    #: names the quotation for a screen reader (the quotation's
    #: `aria-labelledby`), and for anyone who meets it on the page itself.
    "label": "The words of this notice:",
    #: a correction names this notice (`corrects_notice_id`).
    "corrected": "This notice was corrected. Its words are not shown here.",
    #: a seal that does not hold, a re-pointed or legacy approval, no
    #: approval, a failed read; and the withdrawn, rejected and unknown
    #: states.
    "cannot": "This notice's words cannot be shown here.",
    #: beneath a correction's own words: the record holds no signed words
    #: for what changed (#537, #859).
    "what_changed": "What changed is not shown on this page.",
}


def _sms_keyword(text: str) -> str:
    """Single-word ASCII SMS consent/help keyword, aligned with
    `consent_commands.is_stop_all` (`type(text) is str`,
    `consent_commands.SEP` whitespace, and ASCII-only letters so Unicode
    `.upper()` never folds U+017F/U+0131 into STOP/START/YES/INFO;
    issues #2578, #3454)."""
    if type(text) is not str:
        return ""
    stripped = str.strip(text, consent_commands.SEP)
    if not stripped or not stripped.isascii() or not stripped.isalpha():
        return ""
    return stripped.upper()


def _sms_intake_on_conn(
    conn,
    *,
    tenant_id: str,
    body: SmsInboundIn,
    keyword: str,
) -> SmsInboundOut:
    """Run the damped SMS intake path (HELP or report) on an open connection
    whose `app.tenant_id` is already set."""
    with conn.cursor() as cur:
        # the structural lint's own law, and it caught this line's
        # first version: a set computed from a tenant-scoped table
        # without asserting the session tenant reads EMPTY under an
        # unset GUC, and "no match" would be silently false.
        assert_session_tenant(cur, tenant_id)
        # the phone-match FACT — provenance, never a tier. EXISTS
        # only: the report carries no member_ref, because the match
        # is a claim about the ENDPOINT and minimization says the
        # minimum that makes it true.
        cur.execute(
            "SELECT EXISTS(SELECT 1 FROM spine.member_contacts "
            "WHERE tenant_id = %s AND channel = 'sms' AND "
            "endpoint = %s AND superseded_at IS NULL)",
            (tenant_id, body.from_number))
        matched = cur.fetchone()[0]
        # ponytail: function-local because RP-1 may edit only this
        # handler; stream L may hoist it to the import block at re-cut.
        from packages.spine import reply_thread
        threads = reply_thread.thread(cur, tenant_id=tenant_id,
                                      endpoint=body.from_number,
                                      channel="sms")
    out = submit_report(
        conn, tenant_id=tenant_id,
        source_channel=SMS_CHANNEL,
        reporter_ref=body.from_number,
        verification_tier=_witnessed_tier(),
        content_text=body.body,
        occurred_at=None,
        provenance={**_server_provenance(),
                    "source": SMS_CHANNEL,
                    # a relay channel records its OWN chain: this
                    # message came carrier→Twilio→webhook, and sealing
                    # it 'direct' (the typed-web-form word) on the one
                    # channel where sender identity is unverified would
                    # be a false provenance.
                    "chain": "relay",
                    "endpoint_matched": bool(matched),
                    **reply_thread.provenance(threads, channel="sms"),
                    **({"sms_keyword": "HELP"}
                       if keyword == "HELP" else {})})
    spanish = False
    # #1068 (DD-012): a held text with a Spanish cry as its own word
    # gets the same Spanish DRAFT as a Spanish danger word.
    if spanish_entry_hit(body.body) or spanish_cry_hit(body.body):
        try:
            with conn.transaction(), conn.cursor() as cur:
                spanish = ride_back._fictional(cur, tenant_id)
        except psycopg.Error as exc:
            logging.getLogger(__name__).warning(
                "sms: the campus flag could not be read (%s); the reply "
                "stays English", type(exc).__name__)
    disposition = ("admitted" if out["disposition"] == "admitted"
                   else "queued")
    if keyword == "HELP":
        # Only return after durable intake, and never call queued intent
        # an admitted card. Storage failures propagate as for any report.
        # (2026-10-31) its flag is the hold's own answer, as below: a bare
        # HELP is held, so the reply says the message named an emergency.
        return SmsInboundOut(reply=SMS_HELP_REPLY, disposition=disposition,
                             emergency_redirect=engages(body.body,
                                                        SMS_CHANNEL))
    token = _BORROWED_HEALTH_CONN.set(conn)
    try:
        elevated = _safety_line_elevated()
    finally:
        _BORROWED_HEALTH_CONN.reset(token)
    received = ("Your report was received."
                if disposition == "admitted" else
                "Your report was received and is queued — not yet "
                "processed.")
    # The REDIRECT (a tripwire hit or a reserved word — a fact about the
    # message) is distinct from the BREAKER being open (a fact about the
    # system). Either puts the safety line first; only the message-level
    # facts set `emergency_redirect`, which the surface reads as "this
    # message named an emergency", never "our breaker tripped".
    redirect = engages(body.body, SMS_CHANNEL)
    if redirect or elevated:
        reply = SMS_EMERGENCY_REDIRECT + " " + received
    else:
        reply = received + " " + SMS_SAFETY_LINE
    if redirect and spanish:
        reply += ("\n" + SMS_ES_REDIRECT + " "
                  + (SMS_ES_RECEIVED if disposition == "admitted"
                     else SMS_ES_QUEUED) + " " + receipt_door.NOT_SEATED)
    return SmsInboundOut(reply=reply, disposition=disposition,
                         emergency_redirect=bool(redirect))


def _execute_sms_inbound_on_conn(
    conn,
    *,
    tenant_id: str,
    body: SmsInboundIn,
    keyword: str,
) -> SmsInboundOut:
    """Execute one inbound SMS delivery (consent, INFO, HELP, or report)
    inside the caller's open transaction on `conn` (#486)."""
    if (consent_commands.is_stop_all(body.body)
            and not engages(body.body, SMS_CHANNEL)):
        if _sms_stop_all_on_conn(conn, tenant_id, body.from_number):
            return SmsInboundOut(reply=SMS_STOP_ALL_REPLY,
                                 disposition="consent")
        _sms_consent_on_conn(conn, tenant_id, body.from_number, opted_out=True)
        return SmsInboundOut(reply=SMS_STOP_REPLY, disposition="consent")
    if keyword in ("STOP", "STOPALL", "UNSUBSCRIBE", "CANCEL", "END",
                   "QUIT"):
        _sms_consent_on_conn(conn, tenant_id, body.from_number, opted_out=True)
        return SmsInboundOut(reply=SMS_STOP_REPLY, disposition="consent")
    if keyword in ("START", "UNSTOP", "YES"):
        _sms_consent_on_conn(conn, tenant_id, body.from_number,
                             opted_out=False)
        return SmsInboundOut(reply=SMS_START_REPLY, disposition="consent")
    if keyword == "INFO":
        return SmsInboundOut(reply=SMS_HELP_REPLY, disposition="help")
    return _sms_intake_on_conn(conn, tenant_id=tenant_id, body=body,
                               keyword=keyword)


@app.post("/webhooks/sms/inbound", response_model=SmsInboundOut, responses={
    400: {"model": Refusal, "description": "Invalid inbound message."}})
def sms_inbound(
    body: SmsInboundIn,
    _verified: None = Depends(webhook_auth.verify_sms_webhook),
    _strict_json: None = Depends(json_strict.require_strict_json),
) -> SmsInboundOut:
    """D4 — the inbound half of the founder's channel pivot. A member
    texts the campus number; the message walks THE SAME damped intake
    path as the web form — same tripwire, same damper, same sealed
    literals — with the §5.1a safety line on every reply. A text made of
    reserved words alone, or with 911 or SOS standing apart, is HELD
    as a tripwire text is (ruling 127): ~~`intake.engages` is the one answer
    the hold, the lane and this reply's redirect all read~~ the hold, the
    lane and this reply's redirect all read one pair of verdicts,
    `intake._verdicts` — `intake_report` directly for the hold, the rest
    through `intake.engages`. (Corrected 2026-10-01 by maker 4759, door
    4784's B1: the struck words were false of `ef3c77bd`, where
    `intake_report` computed the pair itself.)

    **THE TIER IS `unverified`, DELIBERATELY.** The ratified vocabulary
    (canon + 0004's CHECK) has no `phone_matched`, and inventing one is
    the D6-P0 class on the intake side. The phone-match is recorded as
    PROVENANCE (`endpoint_matched`) — "a tier is provenance, never a
    verdict" — and Q-36 asks the founder whether a ratified word should
    exist. A spoofable From header could not honestly claim more.

    **STOP/START run FIRST (TCPA; canon: "opt-out honored ≤10
    business days by automation" — this automation honors it in
    seconds).** STOP supersedes the live contact row THEN inserts the
    opted-out row — the one-live index refuses the other order. The
    consent replies are anti-oracles: one text, matched or not.

    INFO remains reply-only. HELP takes the damped intake path and
    retains its keyword in provenance for human intake; the HELP reply
    follows durable admission or queueing (ruling 19).
    (2026-10-31: a text whose every word is HELP is also HELD, laned and
    paged as a bare reserved word is; the HELP keyword still gets the HELP
    reply, byte for byte, and its `emergency_redirect` reads `engages`.)

    **CARRIER MESSAGE IDEMPOTENCY (#486, DD-050).** When a delivery carries
    `carrier_message_id` (`MessageSid` / `message_sid`), concurrent retries
    serialize per `(tenant_id, member_sms, carrier_message_id)` and a repeat
    within the retention window returns the exact recorded outcome without a
    second report, consent act, reply side effect, or follow-up. Per DD-050,
    replay lookup and write each run under their own savepoint so a replay
    table failure degrades to id-less delivery and never costs a texter her
    report, her STOP, or her emergency page.

    Nothing here SENDS: the reply is returned text; the outbound seam
    carries it at the wire gate.

    **A BODY THAT FAILS VALIDATION NEVER REACHES THIS FUNCTION (U2e; U2f).**
    The handler at the top of this file answers the fixed 400
    `{"detail": "Invalid inbound message."}` for every validation refusal
    on this route: a NUL or a lone surrogate in `from_number` or `body`, a
    missing or extra field, malformed JSON, or a missing or non-JSON content
    type. A body that does not decode as UTF-8 at all (a bare 0xFF byte)
    is refused earlier, by FastAPI's own constant 400, `{"detail": "There
    was an error parsing the body"}`. (Door 4455 A2/A8: this paragraph first
    named only the NUL and the surrogate.) Either way the input is neither
    echoed nor logged, no connection is opened, no row is written and no
    reply is returned. So a malformed message that carried a STOP is NOT recorded —
    and this route is the only place a texted STOP is recorded. Nothing in
    this repository witnesses the provider's own opt-out handling either:
    there is no provider adapter yet (`notify/sms.py`: the real Twilio
    adapter lands at the wire gate). That is a gap, named, not closed.
    """
    tenant_id = _env_tenant_id()
    keyword = _sms_keyword(body.body)

    if body.carrier_message_id is not None:
        with _conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant_id,))
            with conn.transaction():
                recorded, store_ok = (
                    carrier_idempotency.lookup_recorded_outcome(
                        conn,
                        tenant_id=tenant_id,
                        channel=SMS_CHANNEL,
                        carrier_message_id=body.carrier_message_id,
                    )
                )
                if recorded is not None:
                    return SmsInboundOut(
                        reply=recorded.reply,
                        disposition=recorded.disposition,
                        emergency_redirect=recorded.emergency_redirect,
                    )
                result = _execute_sms_inbound_on_conn(
                    conn,
                    tenant_id=tenant_id,
                    body=body,
                    keyword=keyword,
                )
                if store_ok:
                    carrier_idempotency.record_delivery_outcome(
                        conn,
                        tenant_id=tenant_id,
                        channel=SMS_CHANNEL,
                        carrier_message_id=body.carrier_message_id,
                        outcome=carrier_idempotency.RecordedOutcome(
                            status_code=200,
                            disposition=result.disposition,
                            reply=result.reply,
                            emergency_redirect=result.emergency_redirect,
                        ),
                    )
                return result

    # Id-less delivery path: unchanged so existing callers and fixtures work
    # identically with zero extra DB touches.
    # STOP ALL (issue 532, #2322): never when the tripwire or a reserved word
    # engages the text. On a fictional campus (`synthetic = true`), STOP ALL
    # stops routine SMS and email with the unseated DRAFT reply; on a
    # non-fictional campus (`synthetic = false`), Ruling 201 withholds the
    # unseated DRAFT and cross-channel stop, so fall back to seated SMS STOP
    # (`_sms_consent` + `SMS_STOP_REPLY`) rather than filing a report.
    if (consent_commands.is_stop_all(body.body)
            and not engages(body.body, SMS_CHANNEL)):
        if _sms_stop_all(tenant_id, body.from_number):
            return SmsInboundOut(reply=SMS_STOP_ALL_REPLY,
                                 disposition="consent")
        _sms_consent(tenant_id, body.from_number, opted_out=True)
        return SmsInboundOut(reply=SMS_STOP_REPLY, disposition="consent")
    if keyword in ("STOP", "STOPALL", "UNSUBSCRIBE", "CANCEL", "END",
                   "QUIT"):
        _sms_consent(tenant_id, body.from_number, opted_out=True)
        return SmsInboundOut(reply=SMS_STOP_REPLY, disposition="consent")
    if keyword in ("START", "UNSTOP", "YES"):
        _sms_consent(tenant_id, body.from_number, opted_out=False)
        return SmsInboundOut(reply=SMS_START_REPLY, disposition="consent")
    if keyword == "INFO":
        return SmsInboundOut(reply=SMS_HELP_REPLY, disposition="help")
    # Ruling 19: HELP replies AND files a card for human intake. Its raw
    # body remains visible in the normal queue; provenance marks the
    # keyword explicitly, including while the damper holds it in overflow.
    # A reserved emergency word does NOT short-circuit — it falls through
    # to intake so the report is recorded (a bare "911" is a person, not
    # only a redirect; "no report is ever silently lost"); intake holds it
    # (ruling 127), and the reply leads with the redirect below.
    # (2026-10-31: a bare HELP is now held too, so its card files in the
    # emergency lane, not the normal one; the keyword mark still rides
    # provenance, and the HELP reply is still the one returned for it.)

    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        return _sms_intake_on_conn(conn, tenant_id=tenant_id, body=body,
                                   keyword=keyword)


@app.post("/webhooks/email/events", response_model=EmailEventOut)
def email_events(
    body: EmailEventIn,
    _verified: None = Depends(webhook_auth.verify_email_webhook),
    _strict_json: None = Depends(json_strict.require_strict_json),
) -> EmailEventOut:
    """THE ESP's HALF OF THE EMAIL LADDER — where an email row earns the
    rung its own recipient's mail server grants it.

    §5.6a (ARCHITECTURE.md:799) splits two facts that vendor dashboards
    blur: our ESP ACCEPTING a message (`dispatched`) and the RECIPIENT's
    MX answering SMTP 250 (`gateway_accepted`, and *"bounces demote"*).
    The first happens in the adapter call `run_send` makes; the second —
    and every bounce — arrives here, minutes or hours later, and until
    this door existed the second fact could not be recorded at all. The
    mapping itself is `record_dlr`'s (`notify/send.py`), which reads the
    CHANNEL off the row; this route only translates the provider's own
    event names into the record's ratified words.

    **SIGNATURE-VERIFIED WHEN CONFIGURED** — see `EmailEventIn` and
    `webhook_auth.verify_email_webhook`. Whenever `SPINE_EMAIL_WEBHOOK_SECRET`
    or `SPINE_WEBHOOK_REQUIRE_SIGNATURE` is set, this route fails closed before
    validation or any DB touch (`403` on missing/invalid `X-Libration-Signature`,
    `503` on misconfiguration); unconfigured local sandbox runs stay open for
    existing fixtures, while full SES/SNS envelope unpacking and certificate
    verification remains WIRE_GATE_CHECKLIST **2c**. Three consequences, all
    deliberate:

      * **NO ENUMERATION ORACLE.** An event about a ref this record has
        never seen answers byte-for-byte like one it knows. The refusal
        is real — it is raised, and logged — but it is never spoken to
        the caller, because a differing answer would let anyone with a
        socket walk the id space and learn which sends exist. Same law as
        the notice page's flat 404.
      * **A RETRY CHANGES NOTHING.** ESPs redeliver; `record_dlr` returns
        without a write when the row is already where the answer would
        put it, so no retry storm can grow the row's history or the
        chain.
      * **AN UNREADABLE EVENT IS LOUD, AND WORD-KEYED.** The refusal
        below happens BEFORE any lookup, so refusing cannot leak a ref's
        existence either — the caller already knows the word it sent.

    The status code is what an ESP acts on: 200 stops its retries, 422
    does not. So a refusal retrying can never resolve (a word this record
    does not know) says 422 and shows up in the operator's own ESP
    console as a failed delivery — a VISIBLE gap. A ref we cannot match
    says 200: retrying will not make it matchable, and the anti-oracle
    forbids saying more.

    **THE COMPLAINT USED TO BE THE SECOND 422, AND SINCE FOUNDER RULING 7
    (2026-08-11) IT IS AN ORDINARY 200.** It was refused by name while
    there was no ruling for it — the honest posture then, a silent drop
    the day it was answered. Now it lands where the ruling puts it: the
    endpoint suppressed in `channel_suppressions` and the row `failed`.
    """
    tenant_id = _env_tenant_id()
    normalized_event = str.strip(body.event, " \t")
    status = (
        ESP_EVENTS.get(normalized_event.lower())
        if normalized_event.isascii()
        else None
    )
    if status is None:
        raise HTTPException(
            422, "unknown ESP event — this record knows only "
                 f"{', '.join(ESP_EVENTS)}, and refuses to guess what a "
                 "provider meant about a person's message")
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        try:
            # the door's own channel (#512): an SMS row's receipt posted
            # here finds no row, refused in the record and answered 200
            record_dlr(conn, tenant_id=tenant_id,
                       provider_ref=body.provider_ref, status=status,
                       channel="email")
        except (ValueError, EpochStale) as exc:
            db_err = _transient_db_cause(exc)
            if db_err is not None:
                raise db_err from None
            if _is_tenancy_violation(exc):
                raise
            # EpochStale rides here since the email-ladder door's F1:
            # two CONCURRENT retries both read the row, one loses the
            # CAS inside record_dlr, and a 500 for that would be an
            # enumeration oracle — only a REAL ref can lose a race.
            # **BUT A LOST RACE IS NOT AUTOMATICALLY THE SAME FACT AS
            # THE IDENTITY-RETURN, AND THIS COMMENT USED TO SAY IT WAS
            # (the re-door's F1-half).** Two DIFFERENT provider events —
            # a Delivery and a Bounce — race too, and answering the
            # losing bounce 200 stops the ESP's retries and destroys it.
            # The resolution belongs to the RECORD, so `record_dlr` now
            # re-decides a lost CAS against what the winner wrote; what
            # reaches here is the bounded-retry EXHAUSTION backstop
            # (pathological contention), and its sentence says plainly
            # that the answer did not land.
            # THE ANTI-ORACLE'S PRICE, PAID HERE AND NOWHERE ELSE: an
            # unmatched ref, or a row whose state has no lawful move for
            # this answer, is refused in the record and INVISIBLE to the
            # caller. It is not invisible to us — the reason is logged in
            # full, which is the only place an operator can learn that a
            # provider is answering about sends we do not have.
            logging.getLogger(__name__).warning(
                "email webhook: %s event refused — %s", status, exc)
    return EmailEventOut(disposition="accepted")


def _sms_consent_on_conn(
    conn, tenant_id: str, endpoint: str, *, opted_out: bool
) -> None:
    """Record a member's SMS consent act inside a transaction or savepoint on
    `conn`."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                    (tenant_id,))
        assert_session_tenant(cur, tenant_id)
        # IDEMPOTENT: supersede-then-insert ONLY the live rows
        # whose consent actually changes. member_contacts is
        # append-only and undeletable (0069/0070), so a repeated STOP
        # that re-superseded and re-inserted an identical row would
        # grow an unbounded, unremovable churn from an unauthenticated
        # port. `opted_out IS DISTINCT FROM %s` writes the member's
        # act exactly once until it changes.
        cur.execute(
            "UPDATE spine.member_contacts SET superseded_at = now() "
            "WHERE tenant_id = %s AND channel = 'sms' AND "
            "endpoint = %s AND superseded_at IS NULL "
            "AND opted_out IS DISTINCT FROM %s "
            "RETURNING member_ref, endpoint",
            (tenant_id, endpoint, opted_out))
        live = cur.fetchall()
        # the source names the member's OWN act — stop or start, told
        # apart, because a row reading opted_out=false with source
        # 'member_sms_stop' would say a stop produced a consent.
        src = "member_sms_stop" if opted_out else "member_sms_start"
        for member_ref, ep in live:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, "
                "member_ref, channel, endpoint, source, as_of, "
                "mirrored_at, opted_out) VALUES (%s,%s,'sms',%s,"
                "%s,now(),now(),%s)",
                (tenant_id, member_ref, ep, src, opted_out))
        # THE ENDPOINT'S OWN OPT-OUT (Q-37) — recorded whether or not a
        # member matched, in the SAME transaction as the member belief.
        # This is the number an UNMATCHED STOP had nowhere to go: a
        # later roster sync must still find that this endpoint said
        # STOP. The write idiom — supersede-then-insert, ONLY on a
        # change, so a repeated STOP from an unauthenticated port
        # cannot grow unbounded undeletable churn (the lesson
        # member_contacts learned above) — now lives in
        # `notify/send.py`, because founder ruling 7 gave the ESP
        # complaint the same store and two hands spelling one law is
        # how the two drift apart.
        record_endpoint_suppression(
            cur, tenant_id=tenant_id, channel="sms", endpoint=endpoint,
            suppressed=opted_out,
            # the source names the ENDPOINT's own act, stop from
            # start, for the same reason the member row above does.
            source="sms_stop" if opted_out else "sms_start")


def _sms_consent(tenant_id: str, endpoint: str, *, opted_out: bool) -> None:
    """The member's own consent act, recorded on the contact mirror.

    SUPERSEDE-THEN-INSERT, per matched member row: the one-live index
    (`contacts_one_live_per_member_channel`) refuses the reversed order,
    which is witnessed both ways. The new row's `source` says the belief
    came from the member's own SMS — the mirror records who told us, and
    here the source is the person themself.

    **Q-37 CHANGED WHAT AN UNMATCHED NUMBER DOES.** It still writes nothing
    to the member MIRROR (there is no member row to supersede) — but it
    DOES now record the endpoint's own opt-out in `channel_suppressions`
    (below), matched or not. That is the fix: the STOP a later roster sync
    must still see, on the one table that can hold it before we know whose
    number it is. The caller's reply is identical either way — the
    anti-oracle.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _conn() as conn:
        _sms_consent_on_conn(conn, tenant_id, endpoint, opted_out=opted_out)


def _sms_stop_all_on_conn(conn, tenant_id: str, endpoint: str) -> bool:
    """Record STOP ALL inside a transaction or savepoint on `conn`."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                    (tenant_id,))
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT synthetic FROM spine.tenants WHERE "
                    "tenant_id = %s", (tenant_id,))
        row = cur.fetchone()
        if row is None or row[0] is not True:
            return False
        consent_commands.stop_all(cur, tenant_id, endpoint)
    return True


def _sms_stop_all(tenant_id: str, endpoint: str) -> bool:
    """STOP ALL's one transaction (issue 532): the campus's `synthetic` flag
    is read, and on a fictional campus `consent_commands.stop_all` writes
    the act. False, with nothing written, anywhere else: its reply is an
    unseated DRAFT, which cannot render there (ruling 201), so `sms_inbound`
    falls back to seated SMS STOP (`_sms_consent` + `SMS_STOP_REPLY`, #2322)."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _conn() as conn:
        return _sms_stop_all_on_conn(conn, tenant_id, endpoint)


#: Strict canonical lowercase hyphenated UUID grammar enforced at the HTTP
#: boundary for `/n/{token}` and `/n/{token}/{word}` (#2788) so FastAPI never
#: coerces UPPERCASE, mixed-case, compact 32-hex, `{braced}`, or `urn:uuid:`
#: spellings into a valid capability token before `ride_back._canonical_page_token`.
_CANONICAL_UUID_PATTERN = (
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
)
_CanonicalPageToken = Annotated[str, PathParam(pattern=_CANONICAL_UUID_PATTERN)]


@app.get("/n/{token}", response_class=HTMLResponse)
def notice_page(token: _CanonicalPageToken) -> HTMLResponse:
    """THE NOTICE PAGE — the honest end of an SMS, and the ONLY place a
    recipient meets what a named human approved.

    **WHAT THE FETCH IS, AND IS NOT — canon ruled this, not me.** §5.6a's
    per-channel evidence table says of SMS: confirmed-read is *"never —
    link-tap proxy only, bot-filtered, branded short domain"* (email:
    "never claimed"). So this endpoint records the fetch as a FIRST-PARTY
    PROXY FACT on the delivery row (`first_fetched_at`, `fetch_count`) and
    performs NO state move: nothing here can make a row say
    `confirmed_read`, and the schema would refuse it anyway. A tap is not
    a read — a handset or carrier PREFETCH fetches links with no human
    present, and a forwarded link is fetched by someone who is not the
    recipient. The record says only what it knows, in the columns' own
    names: this token was fetched, N times, first at T.

    **THESE COLUMNS ARE STILL NOT REACH, AND THE PREFETCH FILTER IS NOW
    BUILT.** Canon's phrase has three parts; this endpoint now lands two.
    iOS Messages and Google Messages fetch link previews ON RECEIPT,
    before a human touches the screen, so the founder RULED a suppression
    window (Q-28, 2026-08-07: 10 seconds) and `_record_fetch` below
    implements it — a fetch inside the window of the accept is not
    counted. **THIS PARAGRAPH SAID "BOT-FILTERING IS NOT BUILT" LONG
    AFTER IT WAS**, which is the more dangerous direction for stale prose
    to point: a reader who trusts it discounts a number that is now
    partly filtered, and the next hand builds the filter twice. What the
    window does NOT do is make `fetch_count` reach — a forwarded link is
    fetched by someone who is not the recipient, and a prefetcher slower
    than the window still counts. The ANCHOR the window measures from
    was itself docketed as defective (it read a state that MOVES) and
    0089 cured it: the window now measures from `accepted_at`, the
    accept moment itself, on every channel. The branded
    short domain remains a founder/config act at the wire gate.
    Docketed, not implied.

    **NOT SEALED INTO THE PROOF CHAIN, AND THE REASON IS NAMED:** 0002's
    ratified `delivery.*` vocabulary has no literal for a page-fetch
    (`state_changed` would be a lie — nothing moved; `suppressed_shadow`
    is zero-send mode). Inventing one would be fabricating vocabulary, so
    the fact lives on the row and Q-27 asks the founder to ratify a word.
    The day he does, the fetch joins the chain.

    **THE TOKEN IS A CAPABILITY** — unguessable (122 bits), minted once per
    delivery row, frozen by the schema. An unknown token is a flat 404: no
    enumeration oracle, no "this notice exists but is not yours". **IT DOES
    NOT EXPIRE, AND IT CANNOT BE ROTATED** — a leaked token has no cure
    today short of a migration (Q-29). That is stated here rather than
    implied, because 0073's own header claimed a lifetime this token has
    never had; 0074 records the correction.

    **AN EXPIRED NOTICE STILL RENDERS**, saying so with its date — a notice
    that silently vanishes is a rewrite of what the institution told
    someone, and §5.6's expiry is a fact to state, not a trapdoor. What
    DOES stop at expiry is the COUNTING: a notice that is over cannot
    accrue more evidence about a person, and an unthrottled counter on a
    shareable URL is otherwise a permanent surface for driving a named
    person's number anywhere at all.

    The page carries the §5.6 TRIAD (owner · approval · expiry) and NOT
    ONE THING ABOUT ANY OTHER PERSON — the shield extends here: an SMS
    URL is inherently shareable, so the page must be safe in a stranger's
    hands.

    **AND, SINCE #833 (NP-1), THE NOTICE'S OWN WORDS** — the bytes the
    named human signed and the wire sent before this link, after the wire's
    own three checks (`send.verified_signed_words`), first after the heading
    and any ending banner; nothing else of the approval's artifact (its
    sample, trace and counts are the audience, never shown). Where they
    cannot be shown — a correction names this notice, the seal does not
    hold, the state is withdrawn, rejected or unknown — the page says so in
    a draft on a fictional campus and in nothing on any other
    (`NOTICE_DRAFTS`).
    """
    canonical_token = ride_back._canonical_page_token(token)
    if canonical_token is None:
        raise HTTPException(404, "no such notice page")
    tenant_id = _env_tenant_id()
    # ONE connection for the read and the record. This is the only endpoint
    # in this file that is mass-concurrent by construction — every
    # recipient of a fan-out, plus every handset's preview fetcher, within
    # seconds of dispatch. Two connect/close pairs per view would double
    # the burst against max_connections at exactly the moment the page
    # exists for.
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            cur.execute(
                "SELECT d.delivery_id, n.owner_ref, n.expiry, n.state, "
                "       a.approver_ref, a.approved_at, n.card_id "
                "FROM spine.delivery_projections d "
                "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
                "  AND n.notice_id = d.notice_id "
                "LEFT JOIN spine.approvals a "
                "  ON a.tenant_id = n.tenant_id "
                "  AND a.approval_id = n.approval_id "
                "  AND a.card_id = n.card_id "
                "  AND NOT (a.artifact ? 'ride_back') "
                "  AND n.state IN ('draft', 'pending_approval', 'approved', "
                "    'dispatching', 'notice_active', 'notice_resolved', "
                "    'expired', 'dispatch_expired') "
                "WHERE d.tenant_id = %s AND d.page_token = %s",
                (tenant_id, canonical_token))
            row = cur.fetchone()
        if row is None:
            # THE RIDE-BACK ASK'S PAGE (2026-09-30; the founder's rulings
            # 134–137; plan v3 §1.6, the errata's §1.5d): a token that is
            # no delivery's may be an ask's. It renders when `receivable`
            # holds, read without locks, and writes nothing.
            # While the card's protect track is reopened, an emergency
            # overlay is engaged or its audience has changed, this page
            # offers three answers and its POST refuses one of them. A No
            # and "I can't tell from here" are taken; a Yes is refused with
            # the unknown token's bytes and the ask is left as it is. That
            # state lasts as long as the card stays in it, and never past
            # the ask's ratified window (72 hours from the send), after
            # which the ask lapses and the page refuses every answer. It is
            # left so because the alternative is a page whose buttons
            # differ by state: a surface for the founder's member design
            # round (ruling 147), not this unit.
            asked = ride_back.page(conn, tenant_id=tenant_id,
                                   token=canonical_token)
            if asked is not None:
                return HTMLResponse(asked, headers=dict(_PAGE_HEADERS))
            # No oracle: an unknown token and a token for another tenant
            # look identical from outside.
            raise HTTPException(404, "no such notice page")
        (delivery_id, owner_ref, expiry, notice_state,
         approver_ref, approved_at, card_id) = row
        # **A NOTICE ENDS TWO WAYS, AND THE CLOCK IS THE RARER ONE.** The
        # first version of this read only the expiry. When expiry is NULL,
        # `run_send` sets it to seven days after the send clock. A notice
        # with that default could be RESOLVED with six days left on its
        # clock. A resident forwarding the link would have been
        # shown "This notice is valid until <six days out>" with no banner
        # — the institution's own page asserting a closed notice is live —
        # while every stranger's tap kept counting against that one named
        # resident. §5.6's lifecycle (0003) has four over-states and the
        # page must read them, not infer from a timestamp.
        if notice_state in LIVE_STATES:
            over_by_state = None
        else:
            # An unmapped state resolves to the honest-uncertainty text,
            # never to a guess in either direction.
            over_by_state = OVER_STATES.get(notice_state, UNKNOWN_STATE)
        expired_by_clock = (expiry is not None
                            and expiry < datetime.now(timezone.utc))
        over = over_by_state is not None or expired_by_clock
        # #833: what the notice SAID, read only now that the row is found —
        # the miss above runs exactly what it ran before (no oracle moves).
        said = _notice_words(conn, tenant_id, delivery_id, notice_state,
                             approver_ref is not None)
        # `withdrawn`, `rejected`, and unknown states have `(approver_ref,
        # approved_at)` nulled by the SQL approvals-join `AND n.state IN (...)`
        # predicate above (keeping FLOOR-TEST `test_member_words_python.py`
        # green while enforcing #3484 on PostgreSQL).
        approval_withheld = (
            approver_ref is not None
            and (notice_state in LIVE_STATES or notice_state in SHOWN_WHEN_OVER)
            and (
                not said.seal_verified
                or said.withheld not in (None, "corrected")
            )
        )
        counted = False
        if not over:
            # **THE RECORD NEVER COSTS THE READER THE PAGE.** Everything
            # this person needs was already read above; what follows is the
            # institution's bookkeeping. A read-only standby, a failover, a
            # full volume, or a statement timeout under the open-burst must
            # not turn an emergency notice into a 500. Same rule as
            # `_safety_line_elevated` — our uncertainty is ours to carry.
            try:
                counted = _record_fetch(conn, tenant_id, delivery_id,
                                        card_id)
            # NAMED RESIDUAL, not an oversight: this catch is broad on
            # purpose (the page outranks the count, always), which means a
            # PERMANENT failure here — our own bug, not an outage — is
            # invisible outside this log line. Nothing alerts on it. The
            # honest read is that `fetch_count` can silently stop moving;
            # since Q-28 already forbids treating it as reach, nothing
            # depends on it today, and the day something does, it needs a
            # health signal before it needs a consumer.
            except Exception as exc:  # noqa: BLE001 — the page outranks the count
                if _is_tenancy_violation(exc):
                    raise
                logging.getLogger(__name__).exception(
                    "notice page: the fetch record failed for delivery %s; "
                    "the page was served anyway", delivery_id)
    return HTMLResponse(
        _notice_html(owner_ref, expiry, approver_ref, approved_at,
                     over_by_state, expired_by_clock, counted, said=said,
                     approval_withheld=approval_withheld),
        # The capability rides in the URL path, so the day anyone adds an
        # outbound link it would walk out in the Referer; since #833 the
        # page carries a notice's words, so it also refuses framing, is not
        # indexed, and runs nothing (`_NOTICE_PAGE_HEADERS`).
        headers=dict(_NOTICE_PAGE_HEADERS))


class _Said:
    """What the notice page may show of what the notice said (#833): the
    signed `words`, or why not (`withheld`: `corrected` or `cannot`), whether
    the campus is fictional (the drafts render only there), whether the
    notice is a correction, and the staged corrections that name it (their
    `staging_id`s, for #537: a staged row has no event id until the fold,
    and the chain records no link back to it)."""
    __slots__ = ("words", "withheld", "fictional", "correction",
                 "corrections", "seal_verified")

    def __init__(self, words=None, withheld=None, fictional=False,
                 correction=False, corrections=(), seal_verified=None):
        self.words, self.withheld = words, withheld
        self.fictional, self.correction = fictional, correction
        self.corrections = tuple(corrections)
        self.seal_verified = (
            (words is not None) if seal_verified is None else bool(seal_verified)
        )


#: The read that decides what the page shows, by the delivery row already
#: found. The corrections that name this notice come from `event_staging`,
#: which keeps every staged row whether it was then folded or quarantined
#: (`store/fold.py` marks it `folded` and never deletes it; 0131 refuses a
#: DELETE), through its card-literal index (0013). The test is guarded: a
#: payload that is not an object answers NULL, never an error, and the
#: comparison is text, so a malformed row names nothing.
_NOTICE_WORDS = (
    "SELECT n.notice_id::text, n.harm_correction, a.artifact, "
    "       a.rendering_hash, n.template_release, n.template_id, "
    "       n.template_slots, n.instruction, "
    "       ARRAY(SELECT s.staging_id::text FROM spine.event_staging s "
    "             WHERE s.tenant_id = n.tenant_id "
    "               AND s.literal = 'correction.issued' "
    "               AND s.card_id = n.card_id "
    "               AND CASE WHEN jsonb_typeof(s.payload) = 'object' "
    "                   THEN s.payload->>'corrects_notice_id' END "
    "                   = n.notice_id::text "
    "             ORDER BY s.created_at, s.staging_id) "
    "FROM spine.delivery_projections d "
    "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
    "  AND n.notice_id = d.notice_id "
    "LEFT JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
    "  AND a.approval_id = n.approval_id "
    "  AND a.card_id = n.card_id "
    "  AND NOT (a.artifact ? 'ride_back') "
    "  AND n.state IN ('draft', 'pending_approval', 'approved', "
    "    'dispatching', 'notice_active', 'notice_resolved', "
    "    'expired', 'dispatch_expired') "
    "WHERE d.tenant_id = %s AND d.delivery_id = %s")

#: The class each refusal is logged under, read from its type (never from
#: its sentence).
_WITHHELD_CLASS = {LegacySeal: "legacy", BrokenSeal: "seal",
                   ForeignSeal: "belt", MalformedSeal: "malformed"}


def _notice_words(conn, tenant_id: str, delivery_id, notice_state,
                  approved: bool) -> _Said:
    """What the page may show of the notice's words. Fails closed with
    `ValueError` when `tenant_id`/`delivery_id` are not canonical PostgreSQL
    UUIDs (`#3286`) or when the session's `app.tenant_id` does not match
    `tenant_id` (`assert_session_tenant`), and with `RuntimeError` when `conn`
    enters in `TransactionStatus.INERROR` (`#3283`). Runs inside
    `conn.transaction()` with nested savepoints so `autocommit=False, IDLE`
    never leaks `INTRANS` and a `spine.tenants` read error never cascades
    `INERROR` into `_NOTICE_WORDS`. For all other read or seal failures the
    page outranks the read (`notice_page`'s own rule for the fetch record),
    so a failure withholds the words and says so, and the failure is logged
    by class and notice id, with no value and no person."""
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    delivery_id = _require_canonical_uuid(delivery_id, field="delivery_id")
    _tx_status(conn, action="_notice_words", require_info=False)
    log = logging.getLogger(__name__)
    result: _Said | None = None
    try:
        with conn.transaction():
            try:
                with conn.transaction(), conn.cursor() as cur:
                    assert_session_tenant(cur, tenant_id)
            except ValueError as exc:
                if (
                    isinstance(exc.__cause__, psycopg.Error)
                    and not isinstance(
                        exc.__cause__,
                        psycopg.errors.InvalidTextRepresentation,
                    )
                ):
                    log.error("notice page: the words of notice %s were withheld "
                              "(read)", f"(of delivery {delivery_id})")
                    result = _Said(withheld="cannot", fictional=False)
                    return result
                raise
            except psycopg.Error:
                log.error("notice page: the words of notice %s were withheld "
                          "(read)", f"(of delivery {delivery_id})")
                result = _Said(withheld="cannot", fictional=False)
                return result
            try:
                with conn.transaction(), conn.cursor() as cur:
                    cur.execute("SELECT synthetic FROM spine.tenants WHERE "
                                "tenant_id = %s", (tenant_id,))
                    row = cur.fetchone()
                fictional = row is not None and row[0] is True
            except Exception as exc:  # noqa: BLE001 — no flag read: no draft renders
                # The TYPE only, never a traceback or the exception's text: a
                # database error's text can quote a statement or a value (#870's
                # round one), and this line names the class and the delivery alone.
                log.error("notice page: the campus's fictional flag could not be "
                          "read for delivery %s (%s)", delivery_id,
                          type(exc).__name__)
                fictional = False
            if notice_state not in LIVE_STATES and \
                    notice_state not in SHOWN_WHEN_OVER:
                result = _Said(withheld="cannot", fictional=fictional)
                return result
            notice_id = None
            try:
                with conn.transaction(), conn.cursor() as cur:
                    cur.execute(_NOTICE_WORDS, (tenant_id, delivery_id))
                    row = cur.fetchone()
                if row is None:
                    log.error("notice page: the words of notice %s were withheld "
                              "(missing)", f"(of delivery {delivery_id})")
                    result = _Said(withheld="cannot", fictional=fictional)
                    return result
                (notice_id, correction, artifact, rendering_hash,
                 *own, corrections) = row
                if corrections:
                    seal_verified = False
                    if approved and artifact is not None:
                        try:
                            verified_signed_words(
                                notice_id, artifact, rendering_hash, own
                            )
                            seal_verified = True
                        except Exception as exc:  # noqa: BLE001 — the page outranks the read
                            cls = next(
                                (c for t, c in _WITHHELD_CLASS.items()
                                 if isinstance(exc, t)),
                                "read",
                            )
                            log.error(
                                "notice page: the words of notice %s were "
                                "withheld (%s)",
                                notice_id or f"(of delivery {delivery_id})",
                                cls,
                            )
                    result = _Said(
                        withheld="corrected",
                        fictional=fictional,
                        correction=correction,
                        corrections=corrections,
                        seal_verified=seal_verified,
                    )
                    return result
                if not approved or artifact is None:
                    log.error("notice page: the words of notice %s were withheld "
                              "(no_approval)", notice_id)
                    result = _Said(withheld="cannot", fictional=fictional,
                                   correction=correction)
                    return result
                words = verified_signed_words(notice_id, artifact, rendering_hash,
                                              own)
            except Exception as exc:  # noqa: BLE001 — the page outranks the read
                cls = next((c for t, c in _WITHHELD_CLASS.items()
                            if isinstance(exc, t)), "read")
                log.error("notice page: the words of notice %s were withheld (%s)",
                          notice_id or f"(of delivery {delivery_id})", cls)
                result = _Said(withheld="cannot", fictional=fictional)
                return result
            result = _Said(words=words, fictional=fictional, correction=correction)
            return result
    except psycopg.Error:
        if result is not None:
            return result
        log.error("notice page: the words of notice %s were withheld "
                  "(read)", f"(of delivery {delivery_id})")
        return _Said(withheld="cannot", fictional=False)


def _record_fetch(conn, tenant_id: str, delivery_id, card_id) -> bool:
    """Record that this token was FETCHED — the honest ceiling of what a
    link tap can prove, and a seam the caller is expected to survive.
    Returns whether a fetch was COUNTED (False = suppressed as prefetch).

    Deliberately does NOT touch `updated_at`. That column is the MOVER's
    clock and the sole input to `mark_ambiguous`'s sweep window
    (`notify/send.py`): a delivery stranded in `sending` by a crash is
    swept into `outcome_ambiguous` only once `updated_at` goes quiet. A
    public unauthenticated GET writing it would let a handset's repeated
    link-preview fetches hold a genuinely-unknown delivery out of the sweep
    forever — the reconciliation clock would never start for the one person
    whose outcome nobody knows.

    **THE PREFETCH WINDOW (Q-28, ruled 2026-08-07: 10 seconds).** iOS and
    Android fetch link previews ON RECEIPT, with no human present, so a
    fetch inside the first seconds of the accept is expected for
    essentially every delivery and must not fill the record. The anchor is
    `accepted_at` (0089) — the moment this row reached its OWN channel's
    accept rung, stamped by `_move` at that move and fill-once at the
    schema. There is NO state predicate, and that is the point: an anchor
    that never moves needs no state to tell it when it is valid. The
    seconds come from the ratified policy row; a MISSING row counts
    everything, and so does a NULL anchor (a row that never recorded an
    accept, including every row minted before 0089) — suppression is the
    added feature, so its absence fails toward the plain fact.

    **THE ANCHOR USED TO MOVE, AND BOTH DIRECTIONS WERE MEASURED (0089's
    header carries the full docket).** It read `state = 'gateway_accepted'
    AND updated_at > now() - N`: a carrier DLR two seconds after the
    accept moved the row off that state and ENDED the founder's ten
    seconds on the provider's clock; §5.6a's email accept rung is
    `dispatched`, a word the predicate never named, so every fetch on an
    email token counted; and when the MX finally answered, `updated_at`
    moved to the WEBHOOK's arrival and the window RE-OPENED hours late,
    silently dropping a real human tap. Overcount then undercount, one
    moving anchor. Email is where it mattered most — Gmail's image proxy,
    Outlook SafeLinks and corporate scanners fetch links with no human
    anywhere near them — and the cure covers it without naming a channel.
    What the window still does NOT do is make `fetch_count` reach: a
    forwarded link is fetched by someone who is not the recipient, and a
    prefetcher slower than the window still counts.

    **THE FIRST COUNTED FETCH SEALS `delivery.page_fetched` (Q-27,
    ratified 2026-08-07)** with the ruled band — delivery_id, fetch_count,
    first_fetched_at, and NOTHING about the requester: no user-agent, no
    IP, no geo. First-counted-only, because a per-fetch seal would hand
    any stranger holding the URL an unbounded chain-append primitive, and
    the row already carries the running count.

    The first fetch is a moment; later fetches are counted. `COALESCE`
    re-evaluates against the updated row after the lock releases, so a
    concurrent second fetch sees the first's value and re-dates nothing,
    and no increment is lost — and `RETURNING` tells THIS caller whether
    it was the one that filled the moment.

    **NO WAIT FOR A ROW HERE IS LONG.** Each wait for a locked row in this
    transaction ends after 250 ms: the page is served, and this one look
    is not counted. (A lock on the whole table, as a migration takes, comes
    before the limit is set and is waited for as ever.)
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    delivery_id = _require_canonical_uuid(delivery_id, field="delivery_id")
    card_id = _require_canonical_uuid(card_id, field="card_id")
    # §5.7: the domain mutation and its proof-event staging commit in ONE
    # transaction — two autocommit statements left a counted fetch the
    # chain never learned, and made "was not added" false after the count
    # committed (the door's P2-5, the fourth way the sentence could lie).
    with conn.transaction(), conn.cursor() as cur:
        try:
            assert_session_tenant(cur, tenant_id)
        except ValueError as exc:
            db_err = _transient_db_cause(exc)
            if db_err is not None:
                raise db_err from None
            raise
        # Acquire the row lock BEFORE reading `clock_timestamp()` so both
        # Q-28 prefetch suppression and `first_fetched_at` observe a single
        # post-lock instant rather than frozen pre-lock `now()` (#3128), and
        # prove `delivery_id` belongs to `card_id` with a live `page_token`
        # before incrementing or staging `delivery.page_fetched` (#3482).
        cur.execute(
            "SELECT 1 FROM spine.delivery_projections d "
            "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
            "  AND n.notice_id = d.notice_id AND n.card_id = %s "
            "WHERE d.tenant_id = %s AND d.delivery_id = %s "
            "  AND d.page_token IS NOT NULL "
            # This transaction's limit, in the statement that needs it first:
            # a row is locked only after its WHERE has been read.
            "  AND set_config('lock_timeout', '250ms', true) IS NOT NULL "
            "FOR UPDATE OF d",
            (card_id, tenant_id, delivery_id))
        if cur.fetchone() is None:
            return False
        cur.execute(
            "WITH ts AS MATERIALIZED (SELECT clock_timestamp() AS now_ts) "
            "UPDATE spine.delivery_projections d SET "
            "first_fetched_at = COALESCE(d.first_fetched_at, ts.now_ts), "
            "fetch_count = d.fetch_count + 1 "
            "FROM ts "
            "WHERE d.tenant_id = %s AND d.delivery_id = %s "
            "AND d.page_token IS NOT NULL "
            # THE ANCHOR, NULL-SAFE AND STATELESS (0089). Written as
            # `IS NULL OR <=` rather than `NOT (> ...)` because a NULL
            # anchor makes the negated form NULL — which no row matches —
            # and every pre-0089 row would have had its fetches silently
            # dropped by three-valued logic. The absence of an accept
            # counts the fetch, like the absence of the policy row does.
            "AND (d.accepted_at IS NULL OR d.accepted_at <= "
            "  ts.now_ts - make_interval(secs => COALESCE((SELECT "
            "    (p.value->>'seconds')::numeric FROM spine.send_policy p "
            "    WHERE p.policy_key = 'page_fetch_suppression'), 0))) "
            "RETURNING d.fetch_count, d.first_fetched_at",
            (tenant_id, delivery_id))
        counted = cur.fetchone()
        if counted is None:
            return False
        fetch_count, first_at = counted
        if fetch_count == 1:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload, created_at) VALUES (%s, %s, "
                "'delivery.page_fetched', %s, clock_timestamp())",
                (tenant_id, card_id, json.dumps({
                    "delivery_id": str(delivery_id),
                    "fetch_count": fetch_count,
                    "first_fetched_at": first_at.isoformat(),
                    "_actor": {"type": "system_job",
                               "ref": "api.notice_page"}})))
        return True


def _notice_html(owner_ref, expiry, approver_ref, approved_at,
                 over_by_state, expired_by_clock: bool,
                 counted: bool, *, said: "_Said | None" = None,
                 approval_withheld: bool = False) -> str:
    """The honest pilot page. **The DESIGNED page is the founder's design
    loop** (the PULSE surface); this is server-rendered, dependency-free,
    and says only what the record supports."""
    def esc(v):
        return (str(v).replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;"))
    # A notice ends two ways and they are not the same fact. Its STATE
    # ending it (resolved, withdrawn, rejected, expired) is what actually
    # happened; its CLOCK running out is a different thing, and a notice
    # closed early still carries a future expiry (`run_send` stamps one on
    # every dispatch). Say which, never blend them.
    said = said or _Said(withheld="cannot")
    # The banner's second clause is true only where the words ARE shown
    # (#833): beside a withheld page it would say the record is shown when
    # none of it is, so there the banner keeps its first sentence alone.
    kept = (" It is shown so the record of what you were told does not "
            "vanish." if said.words is not None else "")
    if over_by_state == UNKNOWN_STATE:
        # No ending to report and none invented — the "shown so the record
        # does not vanish" line below would imply an ending happened.
        banner = f"<p><strong>{esc(over_by_state)}</strong></p>"
    elif over_by_state is not None:
        banner = f"<p><strong>{esc(over_by_state)}</strong>{kept}</p>"
    elif expired_by_clock:
        banner = ("<p><strong>This notice has expired</strong> — it expired "
                  f"on {esc(expiry)}.{kept}</p>")
    else:
        banner = ""
    if approval_withheld:
        # An approval that could not be read or verified is neither shown
        # nor denied.
        approval = ""
    elif approver_ref:
        approval = (f"<p>Approved by {esc(approver_ref)} on "
                    f"{esc(approved_at)}.</p>")
    else:
        approval = ("<p>This page's notice carries no recorded approval, "
                    "which should not happen; nothing was sent on its "
                    "authority.</p>")
    # `expiry` is nullable on `spine.notices` (the NOT-NULL law is a CHECK
    # that binds only at `notice_active`), and "valid until None" is an
    # affirmative claim of validity with a Python sentinel where the date
    # goes. Say the true thing instead.
    if expiry is None:
        validity = "No expiry was recorded for this notice."
    elif over_by_state is not None:
        # A terminal state's recorded expiry is a fact, never a validity
        # window that outlived the notice. For dispatch_expired the clock
        # also caused the ending; the banner above says that plainly.
        validity = f"Its recorded expiry was {esc(expiry)}."
    elif expired_by_clock:
        validity = f"This notice was valid until {esc(expiry)}."
    else:
        validity = f"This notice is valid until {esc(expiry)}."
    return (
        "<!doctype html><html lang=en><meta charset=utf-8>"
        "<meta name=viewport content='width=device-width,initial-scale=1'>"
        "<title>Campus notice</title>"
        "<body style='font:1rem/1.5 system-ui;margin:2rem auto;"
        "padding:0 1rem;max-width:34rem'><main>"
        "<h1>Campus notice</h1>"
        f"{banner}"
        # #833: the words, first after the heading and any ending banner —
        # or, where they cannot be shown, a true sentence in their place.
        f"{_said_html(said)}"
        f"<p>Owner: {esc(owner_ref)}.</p>"
        f"{approval}"
        f"<p>{validity}</p>"
        # The fetch is filed against this delivery, so the person it is
        # filed against gets told.
        #
        # THREE WAYS THIS SENTENCE COULD HAVE BECOME A LIE, all closed:
        # (1) counting stops once the notice is OVER, so a page claiming to
        #     count when it does not would tell the reader something is
        #     recorded that is not — the tense follows the behaviour;
        # (2) the record can also fail (the try/except above) — and the
        #     first version of this cure followed the behaviour on the
        #     EXPIRY axis while still claiming a count on the FAILURE axis
        #     the same commit created. `counted` is the actual outcome, not
        #     the intent;
        # (3) "no network address is recorded" is TRUE of this notice's
        #     delivery record and FALSE of any real deployment, whose web
        #     server access log keeps the client IP by default. The claim
        #     is therefore scoped to the record we control and makes no
        #     promise about the ones we do not. Overclaiming privacy is
        #     still overclaiming.
        + ("<p>Opening this page was counted as a page fetch on this "
           "notice's delivery record. A fetch is not a claim that anyone "
           "read it."
           if counted else
           "<p>Opening this page was not added to this notice's delivery "
           "record.")
        + " Nothing about your device or location is added to that "
        "record.</p>"
        "<p>If this is an emergency, call 911.</p>"
        "</main></body></html>")


def _said_html(said: "_Said") -> str:
    """The words, or the true sentence in their place (#833).

    The words are the signed bytes, escaped once (`html.escape`, quotes
    too), as TEXT in one paragraph inside their own quotation: markup in a
    typed line is shown, never run; an address is text, never a link (a
    lookalike address must not borrow this page). The block keeps the
    bytes' spaces, wraps a word too long for a small phone, and clips what
    would paint outside it (a stack of combining marks); its default inline
    margins are reset so the words keep the width a 320-pixel phone has.

    The drafts (`NOTICE_DRAFTS`) render only on a fictional campus, each
    beside ruling 69's mark, through the receipt door's own markup
    (`receipt_door._drafted`); on any other campus nothing renders in their
    place. The label names the quotation for a screen reader, its mark
    outside the name (the receipt door's contest list, `_contest_list`)."""
    if said.words is None:
        if not said.fictional:
            return ""
        draft = (
            NOTICE_DRAFTS.get(said.withheld, NOTICE_DRAFTS["cannot"])
            if type(said.withheld) is str
            else NOTICE_DRAFTS["cannot"]
        )
        return receipt_door._drafted(draft)
    label, named = "", ""
    if said.fictional:
        label = (f"<p><span id=words>{html.escape(NOTICE_DRAFTS['label'])}"
                 f"</span> <small>{receipt_door.NOT_SEATED}</small></p>")
        named = " aria-labelledby=words"
    words = (f"{label}<blockquote{named} style='margin:1rem 0;"
             "overflow:hidden'><p style='margin:0;white-space:pre-wrap;"
             f"overflow-wrap:anywhere'>{html.escape(said.words, quote=True)}"
             "</p></blockquote>")
    if said.correction and said.fictional:
        words += receipt_door._drafted(NOTICE_DRAFTS["what_changed"])
    return words


#: The notice page's three headers, which the ride-back ask's page and its
#: answer keep: the capability rides in the URL path.
_PAGE_HEADERS = {"Referrer-Policy": "no-referrer",
                 "X-Content-Type-Options": "nosniff",
                 "Cache-Control": "no-store"}
#: The notice page's own headers since #833 (its 200 responses only; the
#: 404 and the ride-back page are unchanged): the three above, plus a policy
#: under which the page runs nothing and loads nothing (its only styles are
#: inline attributes), a refusal to be framed (a framing page could set a
#: forged "newer instruction" beside her genuine notice), and no indexing (a
#: forwarded link posted in public must not make the words searchable).
_NOTICE_PAGE_HEADERS = {
    **_PAGE_HEADERS,
    "Content-Security-Policy": ("default-src 'none'; style-src "
                                "'unsafe-inline'; base-uri 'none'; "
                                "form-action 'none'; frame-ancestors 'none'"),
    "X-Frame-Options": "DENY",
    "X-Robots-Tag": "noindex, nofollow, noarchive"}


#: Seconds before each try of an answer. Only a Yes that met the web door
#: saving a report is tried more than once.
_RIDE_BACK_PAUSES = (0, 0.1, 0.2, 0.4, 0.6, 0.7)


def _ride_back_try(token: str, word: str) -> bool | None:
    tenant_id = _env_tenant_id()
    with _conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
        return ride_back.answer(conn, tenant_id=tenant_id, token=token,
                                word=word)


@app.post("/n/{token}/{word}", response_class=HTMLResponse)
async def ride_back_answer(token: _CanonicalPageToken, word: str) -> HTMLResponse:
    """THE REPORTER'S ANSWER to the ride-back ask (2026-09-30; the
    founder's rulings 134–137; plan v3 §1.5d as the errata's revision 2
    replaces it): `yes`, `no` or `unsure`, by the page's three buttons.
    No session: the per-ask token is the capability, and
    `ride_back.answer` holds the law — the word checked before any read,
    an unlocked filtered first read so a dead token takes no lock, then the
    card and ask locks and the re-check.

    While the card's protect track is reopened, an emergency overlay is
    engaged or its audience has changed, this page offers three answers and
    its POST refuses one of them. A No and "I can't tell from here" are
    taken; a Yes is refused with the unknown token's bytes and the ask is
    left as it is. That state lasts as long as the card stays in it, and
    never past the ask's ratified window (72 hours from the send), after
    which the ask lapses and the page refuses every answer. It is left so
    because the alternative is a page whose buttons differ by state: a
    surface for the founder's member design round (ruling 147), not this
    unit.

    **EVERY REFUSAL IS THE UNKNOWN TOKEN'S RESPONSE, BYTE FOR BYTE** — a
    bad word, a spent, expired, forged or other campus's token, a card that
    moved: no refusal tells a holder of a link which of those it is. (A
    token that is not a canonical lowercase hyphenated UUID is FastAPI's
    validation 422, as on the page's GET.)

    A Yes that meets the web door saving a report is tried again for about
    two seconds before it is refused. Only a link whose page the GET still
    shows can wait, so the wait says no more about a link than the GET."""
    if word not in ride_back.BUTTONS:
        raise HTTPException(404, "no such notice page")
    canonical_token = ride_back._canonical_page_token(token)
    if canonical_token is None:
        raise HTTPException(404, "no such notice page")
    for pause in _RIDE_BACK_PAUSES:
        # Waits here, not in the try: every other door needs the threads and
        # the database connections.
        await asyncio.sleep(pause)
        taken = await run_in_threadpool(_ride_back_try, canonical_token, word)
        if taken is not None:
            break
    if not taken:
        raise HTTPException(404, "no such notice page")
    return HTMLResponse(ride_back.thanks(), headers=dict(_PAGE_HEADERS))


#: THE EMAIL OPT-OUT's ONE REFUSAL (ruling 116) — the same sentence for a
#: forged link, a used one, another campus's, a text message's row, an
#: address already stopped, and the loser of two racing POSTs. A refusal that
#: varied would tell whoever holds a link which of those it is; the notice
#: page's flat 404 is the precedent. Its last clause is the key ceiling
#: (`send.py::_stop_key`; door 4612's A1): a GENUINE link is refused when the
#: key checking it is not the one that signed it — a rotation, or the key
#: unset in either runtime — and without that clause no clause would be true.
EMAIL_STOP_REFUSED = ("This link stops nothing: it is not one this campus "
                      "sent, it was already used, email to this address is "
                      "already stopped, or this campus now checks links with "
                      "a different key than the one that signed it.")


def _email_stop(token: str, *, record: bool) -> None:
    """Refuse flat, or (with `record`) stop email for the link's address —
    `notify/send.py::stop_email_by_link` holds the law. The signature is
    checked before any connection opens."""
    tenant_id = _env_tenant_id()
    delivery_id = read_email_stop_token(token, tenant_id)
    if delivery_id is None:
        raise HTTPException(404, EMAIL_STOP_REFUSED)
    try:
        with _conn() as conn:
            with conn.transaction(), conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (tenant_id,))
                assert_session_tenant(cur, tenant_id)
                if not stop_email_by_link(cur, tenant_id=tenant_id,
                                          delivery_id=delivery_id,
                                          record=record):
                    raise HTTPException(404, EMAIL_STOP_REFUSED)
    except psycopg.errors.UniqueViolation:
        # Two POSTs of one link (a double-submit) both passed the check; the
        # one-live index refused this one's insert, its transaction rolled
        # back, and the other's stop stands — so this link WAS just used
        # (door 4612's A1, its D8/E2).
        raise HTTPException(404, EMAIL_STOP_REFUSED) from None


def _email_stop_html(title: str, *lines: str, button: bool) -> HTMLResponse:
    """The opt-out's page, the notice page's shape: server-rendered, no
    script, no address and no person on it (a forwarded email forwards the
    link), and the capability kept out of any Referer."""
    escaped_title = html.escape(str(title), quote=True)
    return HTMLResponse(
        "<!doctype html><html lang=en><meta charset=utf-8>"
        "<meta name=viewport content='width=device-width,initial-scale=1'>"
        f"<title>{escaped_title}</title>"
        "<body style='font:16px/1.5 system-ui;margin:2rem auto;max-width:34rem'>"
        f"<h1>{escaped_title}</h1>"
        + "".join(
            f"<p>{html.escape(str(line), quote=True)}</p>" for line in lines
        )
        + ("<form method=post><button type=submit>Stop routine email"
           "</button></form>" if button else "")
        + "<p>If this is an emergency, call 911.</p></body></html>",
        headers={"Referrer-Policy": "no-referrer",
                 "X-Content-Type-Options": "nosniff",
                 "Cache-Control": "no-store"})


@app.get("/stop-email/{token}", response_class=HTMLResponse)
def email_stop_confirm(token: str) -> HTMLResponse:
    """RULING 116's LINK, OPENED — AND OPENING IT STOPS NOTHING. The token
    is the authority (no session: the member has none); a forged or used
    one is refused flat (`EMAIL_STOP_REFUSED`).

    **WHY A GET WRITES NOTHING.** Mail scanners — Gmail's proxy, Outlook
    SafeLinks, a campus gateway — fetch every link in a message with no human
    near it (`_record_fetch` names them). A GET that stopped email would let
    a scanner stop it for the member on arrival and spend the link before
    they ever saw it. So this page says what the button does, and the POST
    beside it does it; the POST takes no body, so a mail client's RFC 8058
    one-click POST lands the same act the day the ESP adapter sends a
    `List-Unsubscribe` header (wire gate 2c; not built)."""
    _email_stop(token, record=False)
    return _email_stop_html(
        "Stop routine email",
        "This stops routine campus notices by email to the address this "
        "link was sent to. Emergency alerts may still be sent to it. Text "
        "messages are not affected.",
        "Opening this page changed nothing. Only the button below stops the "
        "email.",
        button=True)


@app.post("/stop-email/{token}", response_class=HTMLResponse)
def email_stop_record(token: str) -> HTMLResponse:
    """RULING 116's ACT: email to the link's address stops, and nothing
    else does — `notify/send.py::stop_email_by_link` writes the one email
    suppression, the SMS STOP's store and idiom (Q-37). Routine and elevated
    email is withheld from the next mint and drive; the Q-38 band still
    reaches the address. A used or forged link is refused flat."""
    _email_stop(token, record=True)
    return _email_stop_html(
        "Routine email stopped",
        "Routine email to this address is stopped. Emergency alerts may "
        "still be sent to it.",
        "Text messages are not affected: to stop routine texts, reply STOP "
        "to a campus text.",
        "Nothing here can turn routine email back on yet.",
        button=False)


@app.get("/api/intake/safety-posture", response_model=SafetyPostureOut)
def intake_safety_posture() -> SafetyPostureOut:
    """§5.1a(iv): the intake surface reads this ON LOAD. True when the
    provider breaker is open or unreadable (fail toward open).

    Current-state correction, 2026-09-28 (G-A14-f): the earlier docstring
    said no surface read this route. ReportPage now reads it on mount,
    keeping emergency guidance prominent before typing and throughout an
    unknown posture; only an explicit false reduces to the standing line.
    This is a display posture, not a diagnosis of an individual report.
    """
    return SafetyPostureOut(elevate_safety_line=_safety_line_elevated())


# ── the health seam · the PUBLIC half (DEPLOY_RUNBOOK §III.4) ───────────────
class LivenessOut(BaseModel):
    """The WHOLE public body, and its smallness is the point.

    The guard on it is not this class — `extra="forbid"` governs what may be
    parsed IN, and nothing parses this model in. The guard is
    `test_health_seam.py`, which asserts this body **byte-for-byte as a
    dict**: a field added here to be helpful (a beat age, a db flag, a
    version string) turns that witness RED before it can reach a stranger.
    """

    model_config = ConfigDict(extra="forbid")
    #: One word, and it is the only word this route can honestly say. A
    #: `Literal` rather than a `str` so a later hand cannot quietly widen it
    #: to `degraded` / `unhealthy` — those are verdicts about things this
    #: route does not measure, listed by name in `healthz`'s docstring.
    status: Literal["up"]


@app.get("/healthz", response_model=LivenessOut)
def healthz() -> LivenessOut:
    """**IS THIS PROCESS UP.** Public, unauthenticated, no session, no
    internals — the founder's ruling (2026-08-14): *"Public `/healthz`
    answers only 'this process is up' (200/503, no internals) — enough for
    the load balancer, nothing for a stranger."*

    **WHAT IT HONESTLY MEASURES.** That a connection was accepted, a request
    crossed the ASGI stack, and this process composed an answer. That is a
    real measurement and not a tautology: it catches a dead process, a
    wedged event loop, and a container that boots but never serves — the
    three failures the checker in front of this port can actually act on
    (restart it, drain it).

    **WHAT IT DOES NOT MEASURE — READ THIS BEFORE TRUSTING A 200.** Not the
    database. Not whether the heartbeat worker is alive, or when it last
    beat. Not the provider breaker. Not whether the mind is configured. Not
    the send fence, the queue, the last inch, or whether one card has moved
    all week. **A green `/healthz` is fully compatible with a campus whose
    database is gone and whose worker has been dead for days.** It is not a
    NOC and must never be quoted as one; the honest picture lives one route
    over at `GET /api/console/health`, behind an operator session, where a
    named human can act on it.

    **THERE IS NO IN-PROCESS 503 BRANCH, DELIBERATELY — and his words said
    "200/503", so the deviation is stated here rather than hidden.** A
    process that can run this function IS up, so no condition this route
    could observe would let it answer 503 while still answering at all. The
    503-shaped signal a checker really gets when this process is NOT up is
    the ABSENCE of an answer — connection refused, or the checker's own
    timeout — delivered by the socket rather than by this handler. Buying a
    503 branch would mean probing the database from here, and that trades
    the ruling for a worse failure: a database blip would then pull every
    healthy process out of rotation at once, taking down `/n/{token}` (the
    member's notice page, E15.3's dying phone) and the two webhook routes
    along with it, and leaving nothing running to serve when the database
    came back. A liveness check that amplifies an outage is not honesty.
    **If he wants the 503, the shape he is choosing is that cascade** — say
    so, and it is a one-line change here.
    """
    return LivenessOut(status="up")


# ── D-008's single production runtime: this process serves the console ──────
#
# D-008, verbatim: *"**Vite 8 SPA (React 19 + TanStack Router 1.x) served as
# static assets by the platform**, all data through the typed API (single
# production runtime …)"*. This is that mount, and it is the LAST thing this
# module does, which is the whole of the guarantee below.
#
#: `packages/spine/api/app.py` → parents[3] is the repo root — the same walk
#: every test in `packages/spine/tests` makes to put the root on `sys.path`.
CONSOLE_DIST = pathlib.Path(__file__).resolve().parents[3] / "web" / "dist"

#: **THE PREFIXES THE SPA FALLBACK MUST NEVER ANSWER FOR.** Measured, not
#: assumed: with a catch-all registered and no guard, `GET /api/nope` or
#: `GET /healthz/` returns **200 with the HTML shell** — so a client or health
#: checker reading `res.ok` reads a misspelled or retired endpoint as SUCCESS
#: and then parses `<!doctype html>` as JSON. These prefixes are the
#: machine-to-machine and framework surfaces (the typed API; Twilio's and SNS's
#: webhooks; static assets; FastAPI's docs/redoc/openapi.json; and `/healthz`
#: liveness), aligned with `_wants_member_error_page` (#3749) so a miss on any
#: of them stays a flat JSON 404. Exact earlier routes (`/healthz`, `/docs`,
#: `/redoc`, `/openapi.json`, `/assets/...`) match before `console_spa` by
#: registration order, while `/console` stays a client-routed SPA path here
#: (and is excluded only from member 911 error pages in
#: `_wants_member_error_page`).
#:
#: **`/n/` IS DELIBERATELY NOT IN THIS LIST, and that is not an oversight.**
#: `GET /n/{token}` is a real registered route, so it is never shadowed (see
#: below); the only paths that reach here are MALFORMED notice links — `/n/`,
#: `/n/a/b` — and those are read by a frightened person on a phone, not by a
#: machine. Handing them the SPA shell means they land on the router's
#: `Stranded` page, which carries the standing 911 line (§5.1a leg (i)) and a
#: way back. Handing them a bare JSON 404 would be correct and useless.
_MACHINE_PREFIXES = (
    "api",
    "webhooks",
    "assets",
    "docs",
    "redoc",
    "openapi.json",
    "healthz",
)


def _prior_partial_methods(
    routes, scope, current_route, stop_endpoint
) -> tuple[object | None, list[str]]:
    """Collect allowed HTTP methods from routes registered ahead of
    `console_spa` that partially matched `scope` (`Match.PARTIAL`), so a
    `HEAD` request to an existing non-`HEAD` route returns 405 + `Allow`
    instead of falling through to the SPA catch-all (#3456)."""
    first_endpoint = None
    allowed: list[str] = []
    for route in routes:
        if route is current_route or getattr(route, "endpoint", None) is stop_endpoint:
            break
        candidates = (
            route.effective_route_contexts()
            if callable(getattr(route, "effective_route_contexts", None))
            else (route,)
        )
        for candidate in candidates:
            if (
                candidate is current_route
                or getattr(candidate, "endpoint", None) is stop_endpoint
            ):
                return first_endpoint, allowed
            match, child_scope = candidate.matches(scope)
            if match != Match.PARTIAL:
                continue
            target_route = getattr(candidate, "starlette_route", None) or candidate
            methods = getattr(target_route, "methods", None) or getattr(
                candidate, "methods", None
            )
            if not methods:
                continue
            if first_endpoint is None:
                first_endpoint = child_scope.get("endpoint") or getattr(
                    target_route, "endpoint", None
                )
            ordered = (
                sorted(methods) if isinstance(methods, (set, frozenset)) else methods
            )
            for method in ordered:
                if method not in allowed:
                    allowed.append(method)
    return first_endpoint, allowed


def mount_console(target: FastAPI, dist: pathlib.Path) -> None:
    """Serve `web/dist` from this process: the hashed assets, then the SPA
    shell for every client-routed path.

    **THE ROUTE-ORDERING GUARANTEE, AND WHY IT IS ORDER AND NOT CLEVERNESS.**
    Starlette matches `app.routes` IN REGISTRATION ORDER and returns on the
    first FULL match, so a catch-all registered LAST can shadow nothing that
    was registered before it. Every API route, every webhook, and
    `GET /n/{token}` is registered above — by `include_router` at the top of
    this module and by the `@app.get`/`@app.post` decorators through it — and
    the single call to this function is the last statement in the file.
    **That ordering is the entire mechanism: called at the top of this
    module instead, this same mount would swallow the whole API.**
    `test_health_seam.py` holds both halves — that the real routes still
    answer with the mount in place, and, by inverting the order on this very
    app, that inverting it really does break them. An assertion whose
    sabotage cannot fire is decoration.

    **IT TAKES `dist` AS AN ARGUMENT RATHER THAN READING THE MODULE
    CONSTANT** so a witness can point it at a fixture and exercise the REAL
    app's real ordering. A mount that could only ever be tested against a
    developer's own build output is a mount that CI (where `web/dist` is
    git-ignored and absent) never exercises at all.
    """
    # `check_dir=False`: `StaticFiles` raises at CONSTRUCTION on a missing
    # directory, and this module is imported by every API test and both
    # workers. A build that shipped no `assets/` must 404 its assets, never
    # take the whole process down at import.
    index = dist / "index.html"
    target.mount("/assets",
                 StaticFiles(directory=dist / "assets", check_dir=False),
                 name="console-assets")

    @target.api_route(
        "/{spa_path:path}",
        methods=["GET", "HEAD"],
        include_in_schema=False,
    )
    async def console_spa(spa_path: str, request: Request) -> FileResponse:
        """The SPA shell for a client-routed path — `/console`,
        `/emergency-help`, and deep links like `/console/cards/{id}` that
        TanStack Router resolves in the browser. Typed into the address bar
        or reloaded, those paths reach THIS server, which has no route for
        them; without this they 404 and the console is unreachable by link.

        `include_in_schema=False` — a catch-all in the OpenAPI document
        would describe every path in the world as an endpoint, and D-003's
        generated-TS seam reads that document.
        """
        # #3456: Because `console_spa` accepts HEAD, Starlette dispatches
        # `HEAD` on earlier routes that do not declare `HEAD` (e.g. `@app.get`
        # / `@app.post`) here as `Match.FULL` instead of stopping at their
        # `Match.PARTIAL`. Scan earlier routes first and restore 405 + `Allow`.
        if request.method == "HEAD":
            first_endpoint, allowed = _prior_partial_methods(
                request.app.routes,
                request.scope,
                request.scope.get("route"),
                console_spa,
            )
            if allowed:
                request.scope["endpoint"] = first_endpoint
                raise HTTPException(
                    status_code=405,
                    headers={"Allow": ", ".join(allowed)},
                )
        # `{spa_path:path}` arrives WITHOUT its leading slash, so the first
        # NON-EMPTY segment is the whole test — and it is `==`-then-prefix
        # rather than `startswith("api/")` so bare `/api` is refused too.
        # NORMALIZED, because the raw split was bypassable and the bypass
        # was DRIVEN live (A1, the 5f073fb1 retro-door; measured 2026-08-20):
        # `//api/...` made the first segment EMPTY and `/API/...` beat a
        # case-sensitive compare — three literals reached the SPA shell with
        # the operator gate never consulted. Empty segments drop; the first
        # real segment casefolds. The witness drives all six shapes.
        segments = [seg for seg in spa_path.split("/") if seg]
        if segments and segments[0].casefold() in _MACHINE_PREFIXES:
            raise HTTPException(status_code=404)
        seen = await in_own_thread(lambda: index.is_file() and index.stat())
        if not seen:
            # No build shipped. 404 is the honest answer; an empty page or a
            # placeholder would be this process pretending to have a console.
            raise HTTPException(status_code=404)
        return PageFile(index, stat_result=seen)

    console_spa._console_index = index
    rebuild = False
    if target.exception_handlers.get(StarletteHTTPException) in (None, http_exception_handler):
        target.exception_handlers[StarletteHTTPException] = browser_http_error
        rebuild = True
    if target.exception_handlers.get(Exception) is None and target.exception_handlers.get(500) is None:
        target.exception_handlers[Exception] = browser_server_error
        rebuild = True
    if rebuild and target.middleware_stack is not None:
        target.middleware_stack = None


# **THE LAST STATEMENT IN THIS MODULE, BY LAW OF THE PARAGRAPH ABOVE.** Adding
# a route below this line silently moves it behind the catch-all, where it can
# never be reached.
if CONSOLE_DIST.is_dir():
    mount_console(app, CONSOLE_DIST)
else:
    # NOT a warning and not a failure: the API, the webhooks and the member's
    # notice page are complete without the console build, and the workers
    # import this module too. It is said out loud because a process silently
    # serving no console is exactly the confusion a deploy needs named.
    logging.getLogger(__name__).info(
        "console build absent at %s — serving the API only (no SPA, no "
        "static assets). `npm run build` in web/, or a deploy image that "
        "ships web/dist, is what puts it there.", CONSOLE_DIST)
