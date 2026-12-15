"""Closed-positive runtime contract audit for the live spine FastAPI app.

Verifies three runtime invariants directly against the live ``FastAPI`` app,
its resolved ``Dependant`` trees, Pydantic v2 core schemas, OpenAPI schema,
and live ``TestClient`` HTTP dispatch (zero open-ended Python AST analysis):
1. ``audit_app_surface``: exact route inventory (expanding ``_IncludedRouter``,
   ``Mount``, ``Host``, WebSockets), zero webhooks/callbacks/duplicates,
   closed allowlists for middleware, exception handlers, and default lifespan.
2. ``audit_operator_auth``: every operator route executes ``require_operator``
   first in post-order and fails closed with exact HTTP 401 under live
   unauthenticated ``TestClient`` calls; webhooks execute signature verification
   before strict JSON parsing.
3. ``audit_route_schemas``: enforces a closed-positive ``ALLOWED_CORE_SCHEMA_TYPES``
   Pydantic v2 core-schema allowlist (banning ``custom_init=True``, callable
   ``Discriminator``, ``Enum._missing_`` overrides, ``dataclass-args``, bare
   ``ordered-dict``/``counter``/``deque``/``frozendict``, ``SkipValidation``,
   ``ValidateAs``, ``BeforeValidator``/``PlainValidator``/``WrapValidator``,
   ``is-instance``, ``ImportString``, ``Any``, ``object``, unparameterized
   containers, recursive mapping JSON unions, multi-``Body()``/``Body(embed=True)``,
   unallowlisted ``include_in_schema=False``, missing ``extra="forbid"`` including
   under ``RootModel``), pins ``dependency_overrides_provider``, live
   ``middleware_stack`` instance state, included ``original_router`` hooks,
   OpenAPI 3.1 request schemas, member-surface free-text query/header/cookie
   params, custom ``APIRoute`` subclasses, hijacked docs routes, and
   unallowlisted raw ``Request``/``HTTPConnection``/``WebSocket`` params.
"""

from __future__ import annotations

from collections import Counter, OrderedDict, defaultdict, deque
from collections.abc import (
    Collection, Iterable, Mapping, MutableMapping,
    MutableSequence, MutableSet, Sequence, Set as AbstractSet,
)
from contextlib import asynccontextmanager
import dataclasses
import enum
import functools
from pathlib import Path
import re
import tempfile
import types
import typing
from typing import Annotated, Any, Generic, Literal, NamedTuple, NewType, TypedDict, TypeVar, Union
import unittest

from fastapi import APIRouter, Body, Cookie, Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.datastructures import DefaultPlaceholder
from fastapi.exception_handlers import websocket_request_validation_exception_handler
from fastapi.exceptions import RequestValidationError, WebSocketRequestValidationError
from fastapi.middleware.asyncexitstack import AsyncExitStackMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.routing import (
    APIRoute, _DefaultLifespan, _EffectiveRouteContext, _IncludedRouter,
    _merge_lifespan_context,
    get_request_handler as _fastapi_get_request_handler,
    request_response as _fastapi_request_response,
)
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from pydantic import (
    AliasChoices, AliasPath, BaseModel, BeforeValidator, ConfigDict,
    Discriminator, Field, ImportString, Json, PlainValidator, RootModel,
    SecretStr, SkipValidation, Tag, ValidateAs, WithJsonSchema, WrapValidator,
    field_validator, model_validator,
)
from pydantic._internal._generate_schema import GenerateSchema
from pydantic._internal._mock_val_ser import MockCoreSchema
from pydantic_core import SchemaValidator, core_schema
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.errors import ServerErrorMiddleware
from starlette.middleware.exceptions import ExceptionMiddleware
from starlette.responses import JSONResponse
from starlette.routing import (
    BaseRoute, Host, Mount, Route, WebSocketRoute,
    compile_path as _starlette_compile_path,
    request_response as _starlette_request_response,
)

from packages.spine.api import (
    app as spine_app_module,
    ask_door as spine_ask_door,
    body_limit as spine_body_limit,
    json_strict as spine_json_strict,
    session as spine_session,
    webhook_auth as spine_webhook_auth,
)

RouteKey = tuple[str, str]
DUMMY_UUID = "00000000-0000-4000-8000-000000000001"

# -- Closed-positive live app surface allowlists -----------------------------

FRAMEWORK_DOCS_ROUTES: frozenset[RouteKey] = frozenset(
    (m, p)
    for p in ("/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc")
    for m in ("GET", "HEAD")
)

# Unauthenticated console session auth-lifecycle doors (establish/clear session).
SESSION_AUTH_ROUTES: frozenset[RouteKey] = frozenset({
    ("POST", "/api/console/session/login"),
    ("GET", "/api/console/session/oidc/start"),
    ("GET", "/api/console/session/oidc/callback"),
    ("POST", "/api/console/session/logout"),
})

PUBLIC_ROUTES: frozenset[RouteKey] = (
    FRAMEWORK_DOCS_ROUTES
    | SESSION_AUTH_ROUTES
    | frozenset({("GET", "/healthz"), ("GET", "/api/intake/safety-posture")})
)

MEMBER_SURFACE_ROUTES: frozenset[RouteKey] = frozenset({
    ("POST", "/api/reports"),
    ("POST", "/api/reports/{report_id}/deflection-rendered"),
    ("GET", "/r/{receipt}"),
    ("POST", "/r/{receipt}"),
    ("GET", "/n/{token}"),
    ("POST", "/n/{token}/{word}"),
    ("GET", "/stop-email/{token}"),
    ("POST", "/stop-email/{token}"),
    ("GET", "/ask"),
    ("POST", "/ask"),
    ("GET", "/ask/{token}"),
    ("POST", "/ask/report"),
})

WEBHOOK_ROUTES: frozenset[RouteKey] = frozenset({
    ("POST", "/webhooks/sms/inbound"),
    ("POST", "/webhooks/email/events"),
})

OPERATOR_CONSOLE_ROUTES: frozenset[RouteKey] = frozenset({
    ("GET", "/api/console/appeals"),
    ("POST", "/api/console/appeals/{appeal_id}/answer"),
    ("POST", "/api/console/appeals/{appeal_id}/take-over"),
    ("POST", "/api/console/assignments/{assignment_id}/acknowledge"),
    ("POST", "/api/console/assignments/{assignment_id}/acknowledge-on-behalf"),
    ("POST", "/api/console/assignments/{assignment_id}/reassign"),
    ("POST", "/api/console/cards/{card_id}/assign"),
    ("POST", "/api/console/cards/{card_id}/attest-verification"),
    ("POST", "/api/console/cards/{card_id}/audiences/{audience_idx}/discharge"),
    ("POST", "/api/console/cards/{card_id}/confessions"),
    ("POST", "/api/console/cards/{card_id}/contact-attempted"),
    ("POST", "/api/console/cards/{card_id}/corrections"),
    ("GET", "/api/console/cards/{card_id}/emergency-handoff"),
    ("GET", "/api/console/cards/{card_id}/evidence"),
    ("GET", "/api/console/cards/{card_id}/export"),
    ("POST", "/api/console/cards/{card_id}/handoff-confirmed"),
    ("GET", "/api/console/cards/{card_id}/holds"),
    ("GET", "/api/console/cards/{card_id}/late-disposition"),
    ("GET", "/api/console/cards/{card_id}/ledger"),
    ("GET", "/api/console/cards/{card_id}/ledger/as-recorded"),
    ("POST", "/api/console/cards/{card_id}/not-campus"),
    ("GET", "/api/console/cards/{card_id}/notices"),
    ("POST", "/api/console/cards/{card_id}/ratify"),
    ("POST", "/api/console/cards/{card_id}/reopen"),
    ("POST", "/api/console/cards/{card_id}/ride-back"),
    ("POST", "/api/console/cards/{card_id}/route"),
    ("GET", "/api/console/dispatch"),
    ("POST", "/api/console/emergency-handoff/artifacts"),
    ("GET", "/api/console/emergency-handoff/artifacts/{artifact_id}"),
    ("POST", "/api/console/emergency-handoff/artifacts/{artifact_id}/revoke"),
    ("GET", "/api/console/emergency-handoffs"),
    ("POST", "/api/console/emergency-handoffs/{episode_id}/claim"),
    ("GET", "/api/console/escalations"),
    ("POST", "/api/console/escalations/{task_id}/resolve"),
    ("GET", "/api/console/health"),
    ("POST", "/api/console/notices/{notice_id}/approve"),
    ("POST", "/api/console/notices/{notice_id}/instruction"),
    ("POST", "/api/console/notices/{notice_id}/reject"),
    ("POST", "/api/console/notices/{notice_id}/resolve"),
    ("POST", "/api/console/notices/{notice_id}/withdraw"),
    ("GET", "/api/console/oncall/roster"),
    ("PUT", "/api/console/oncall/roster"),
    ("GET", "/api/console/pages/manual-required"),
    ("POST", "/api/console/pages/{page_id}/acknowledge"),
    ("POST", "/api/console/pages/{page_id}/manual-fallback"),
    ("GET", "/api/console/quarantine"),
    ("POST", "/api/console/quarantine/{quarantine_id}/readmit"),
    ("GET", "/api/console/queue"),
    ("GET", "/api/console/record-requests"),
    ("POST", "/api/console/record-requests/floods/{flood_id}/end"),
    ("POST", "/api/console/record-requests/{request_id}/answer"),
    ("POST", "/api/console/record-requests/{request_id}/pass"),
    ("GET", "/api/console/send-posture"),
    ("POST", "/api/console/send-posture/freeze"),
    ("POST", "/api/console/send-posture/freeze/lift"),
    ("GET", "/api/console/send-posture/serious-event"),
    ("POST", "/api/console/send-posture/serious-event/activate"),
    ("POST", "/api/console/send-posture/serious-event/{mode_id}/renew"),
    ("POST", "/api/console/send-posture/serious-event/{mode_id}/stand-down"),
    ("GET", "/api/console/session/whoami"),
    ("GET", "/api/console/stale"),
    ("POST", "/api/console/stale/{task_id}/resolve"),
    ("POST", "/api/console/work-orders/{wo_id}/close"),
})

ALL_ALLOWLISTED_ROUTES: frozenset[RouteKey] = (
    PUBLIC_ROUTES | MEMBER_SURFACE_ROUTES | WEBHOOK_ROUTES | OPERATOR_CONSOLE_ROUTES
)

MiddlewareSpec = tuple[type[Any], tuple[Any, ...], dict[str, Any]]

EXPECTED_MIDDLEWARE: tuple[MiddlewareSpec, ...] = (
    (spine_ask_door.DoorPolicy, (), {}),
    (spine_body_limit.RequestBodyLimitMiddleware, (), {}),
)

EXPECTED_EXCEPTION_HANDLERS: dict[Any, Any] = {
    StarletteHTTPException: spine_app_module.browser_http_error,
    RequestValidationError: spine_app_module.validation_refused,
    WebSocketRequestValidationError: websocket_request_validation_exception_handler,
    Exception: spine_app_module.browser_server_error,
}

REQUIRE_OPERATOR_DEP: Any = spine_session.require_operator
STRICT_JSON_DEP: Any = spine_json_strict.require_strict_json

EXPECTED_WEBHOOK_DEPS: dict[RouteKey, tuple[Any, ...]] = {
    ("POST", "/webhooks/sms/inbound"): (
        spine_webhook_auth.verify_sms_webhook,
        STRICT_JSON_DEP,
    ),
    ("POST", "/webhooks/email/events"): (
        spine_webhook_auth.verify_email_webhook,
        STRICT_JSON_DEP,
    ),
}

# Member HTML form routes intentionally omitted from OpenAPI schema (still audited via Dependant/Pydantic).
ALLOWLISTED_SCHEMA_HIDDEN_ROUTES: frozenset[RouteKey] = frozenset({
    ("GET", "/ask"),
    ("POST", "/ask"),
    ("GET", "/ask/{token}"),
    ("POST", "/ask/report"),
    ("GET", "/r/{receipt}"),
    ("POST", "/r/{receipt}"),
})

# Routes whose endpoint directly declares a raw ``Request`` parameter.
AUDITED_RAW_REQUEST_ROUTES: frozenset[RouteKey] = frozenset({
    ("POST", "/api/console/emergency-handoff/artifacts"),
    ("POST", "/api/console/emergency-handoff/artifacts/{artifact_id}/revoke"),
    ("POST", "/api/console/emergency-handoffs/{episode_id}/claim"),
    ("POST", "/api/console/session/login"),
    ("GET", "/api/console/session/oidc/start"),
    ("GET", "/api/console/session/oidc/callback"),
    ("POST", "/ask"),
    ("POST", "/ask/report"),
    ("POST", "/r/{receipt}"),
})

# Shared dependencies intentionally reading raw ``Request`` for wire guards (exact callable identity).
AUDITED_RAW_REQUEST_DEPENDENCIES: tuple[Any, ...] = (
    STRICT_JSON_DEP,
    spine_webhook_auth.verify_sms_webhook,
    spine_webhook_auth.verify_email_webhook,
)

# Zero free-text ``str`` query/header/cookie params permitted on member routes.
ALLOWLISTED_MEMBER_STR_PARAMS: frozenset[tuple[str, str, str, str]] = frozenset()

_BARE_CONTAINERS: tuple[type[Any], ...] = (
    dict, list, set, frozenset, tuple, OrderedDict, deque, defaultdict, Counter,
    Mapping, MutableMapping, Sequence, MutableSequence, AbstractSet, MutableSet,
    Iterable, Collection,
)

_TYPING_BARE_CONTAINERS: frozenset[Any] = frozenset({
    typing.Dict, typing.List, typing.Set, typing.FrozenSet, typing.Tuple,
    typing.Deque, typing.OrderedDict, typing.DefaultDict, typing.Counter,
    typing.Mapping, typing.MutableMapping, typing.Sequence, typing.MutableSequence,
    typing.AbstractSet, typing.MutableSet, typing.Iterable, typing.Collection,
})


_MAPPING_CONTAINERS: frozenset[Any] = frozenset({
    dict, OrderedDict, defaultdict, Counter, Mapping, MutableMapping,
    typing.Dict, typing.OrderedDict, typing.DefaultDict, typing.Counter,
    typing.Mapping, typing.MutableMapping,
})

_FASTAPI_SETUP_CODES: dict[str, types.CodeType] = {
    c.co_name: c for c in FastAPI.setup.__code__.co_consts if isinstance(c, types.CodeType)
}

_FRAMEWORK_DOCS_CODE_NAMES: dict[str, str] = {
    "/openapi.json": "openapi",
    "/docs": "swagger_ui_html",
    "/docs/oauth2-redirect": "swagger_ui_redirect",
    "/redoc": "redoc_html",
}

_CONSOLE_SPA_CODES: tuple[types.CodeType, ...] = tuple(
    c for c in spine_app_module.mount_console.__code__.co_consts
    if isinstance(c, types.CodeType) and c.co_name == "console_spa"
)

_CONSOLE_MOUNT_ROUTE_KEYS: frozenset[RouteKey] = frozenset({
    ("MOUNT", "/assets"),
    ("GET", "/{spa_path:path}"),
})

_FASTAPI_RR_CODES: frozenset[types.CodeType] = frozenset(
    c for c in _fastapi_request_response.__code__.co_consts if isinstance(c, types.CodeType)
)
_STARLETTE_RR_CODES: frozenset[types.CodeType] = frozenset(
    c for c in _starlette_request_response.__code__.co_consts if isinstance(c, types.CodeType)
)
_FASTAPI_GRH_CODES: frozenset[types.CodeType] = frozenset(
    c for c in _fastapi_get_request_handler.__code__.co_consts if isinstance(c, types.CodeType)
)
_ACM_HELPER_CODES: frozenset[types.CodeType] = frozenset(
    c for c in asynccontextmanager.__code__.co_consts if isinstance(c, types.CodeType)
)
_MERGED_LIFESPAN_CODES: frozenset[types.CodeType] = frozenset(
    c for c in _merge_lifespan_context.__code__.co_consts if isinstance(c, types.CodeType)
)
_ENUM_JS_SCHEMA_CODES: frozenset[types.CodeType] = frozenset(
    c for c in GenerateSchema._enum_schema.__code__.co_consts
    if isinstance(c, types.CodeType) and c.co_name == "get_json_schema"
)

# Closed-positive allowlist of Pydantic v2 core_schema["type"] values derived from
# all 83 live spine APIRoutes (plus safe stdlib ``enum`` and closed ``union``).
ALLOWED_CORE_SCHEMA_TYPES: frozenset[str] = frozenset({
    "bool",
    "datetime",
    "default",
    "definition-ref",
    "definitions",
    "enum",
    "function-after",
    "int",
    "list",
    "literal",
    "model",
    "model-field",
    "model-fields",
    "nullable",
    "str",
    "union",
    "uuid",
})

_UNSET: Any = object()


# -- Route Enumeration & Helpers ---------------------------------------------


def _qualname(obj: Any) -> str:
    mod = getattr(obj, "__module__", "")
    qn = getattr(obj, "__qualname__", getattr(obj, "__name__", repr(obj)))
    return f"{mod}.{qn}" if mod else qn


def _unwrap_route(route: Any) -> Any:
    return route.original_route if isinstance(route, _EffectiveRouteContext) else route


def _normalize_openapi_path(path: str) -> str:
    """Strip Starlette path converters (``/items/{item_id:int}`` -> ``/items/{item_id}``)."""
    return re.sub(r"\{([^}:]+):[^}]+\}", r"{\1}", path)


def _is_strict_content_type_enabled(val: Any) -> bool:
    if isinstance(val, DefaultPlaceholder):
        return val.value is True
    return val is True


_ALLOWED_ROUTE_TYPES: tuple[type[Any], ...] = (
    APIRoute, Route, Mount, _IncludedRouter, _EffectiveRouteContext,
)
_ALLOWED_API_ROUTE_CALLABLE_ATTRS: frozenset[str] = frozenset({
    "app", "dependency_overrides_provider", "endpoint",
    "response_class", "response_model", "generate_unique_id_function",
})
_ALLOWED_CTX_CALLABLE_ATTRS: frozenset[str] = frozenset({
    "dependency_overrides_provider", "endpoint", "original_route",
    "response_class", "response_model", "generate_unique_id_function",
})
_FORBIDDEN_CTX_SHADOW_KEYS: tuple[str, ...] = ("matches", "handle", "app", "url_path_for")


def _has_exact_str_methods(route_obj: Any) -> bool:
    methods = getattr(route_obj, "methods", None)
    if type(methods) not in (set, frozenset) or not methods:
        return False
    return all(type(m) is str for m in methods)


def _matches_compiled_path(route_obj: Any, path: str) -> bool:
    if type(getattr(route_obj, "path", None)) is not str:
        return False
    exp_rx, exp_fmt, exp_convs = _starlette_compile_path(path)
    actual_rx = getattr(route_obj, "path_regex", None)
    actual_fmt = getattr(route_obj, "path_format", None)
    if (
        type(actual_rx) is not re.Pattern
        or actual_rx.pattern != exp_rx.pattern
        or actual_rx.flags != exp_rx.flags
    ):
        return False
    if type(actual_fmt) is not str or actual_fmt != exp_fmt:
        return False
    pc = getattr(route_obj, "param_convertors", None)
    if type(pc) is not dict or pc.keys() != exp_convs.keys():
        return False
    return all(
        type(pc[k]) is type(exp_convs[k]) and not getattr(pc[k], "__dict__", None)
        for k in exp_convs
    )


def _is_stock_api_route_app(orig: APIRoute, app: FastAPI | None = None) -> bool:
    """True iff ``orig.app`` is FastAPI's stock ``request_response(get_request_handler(...))``
    bound to ``orig.dependant`` (with ``dependant.call is orig.endpoint``), ``orig.body_field``,
    ``orig._embed_body_fields``, ``actual_strict_content_type=True``, and an allowlisted
    ``dependency_overrides_provider``, with unmodified ``path_regex``/``path_format``/``param_convertors``,
    exact ``methods`` container/elements, and no instance-level method shadows."""
    if type(orig) is not APIRoute:
        return False
    if any(k in orig.__dict__ for k in ("get_route_handler", "handle", "matches", "url_path_for")):
        return False
    if any(k not in _ALLOWED_API_ROUTE_CALLABLE_ATTRS and callable(v) for k, v in orig.__dict__.items()):
        return False
    if not _has_exact_str_methods(orig):
        return False
    if not _matches_compiled_path(orig, orig.path):
        return False
    if getattr(orig.dependant, "call", None) is not orig.endpoint:
        return False
    app_fn = getattr(orig, "app", None)
    if not callable(app_fn) or getattr(app_fn, "__code__", None) not in (_FASTAPI_RR_CODES | _STARLETTE_RR_CODES):
        return False
    cells = [c.cell_contents for c in (getattr(app_fn, "__closure__", None) or ())]
    inner_fns = [x for x in cells if callable(x)]
    if len(inner_fns) != 1 or getattr(inner_fns[0], "__code__", None) not in _FASTAPI_GRH_CODES:
        return False
    inner_freevars = inner_fns[0].__code__.co_freevars
    inner_closure = getattr(inner_fns[0], "__closure__", None) or ()
    if len(inner_freevars) != len(inner_closure):
        return False
    inner_env = dict(zip(inner_freevars, (c.cell_contents for c in inner_closure)))
    if inner_env.get("dependant") is not orig.dependant:
        return False
    if inner_env.get("body_field") is not orig.body_field:
        return False
    if inner_env.get("embed_body_fields") is not orig._embed_body_fields:
        return False
    if inner_env.get("actual_strict_content_type") is not True:
        return False
    if "dependency_overrides_provider" not in inner_env:
        return False
    closure_provider = inner_env["dependency_overrides_provider"]
    if closure_provider is not None and (app is None or closure_provider is not app):
        return False
    return True


def _audit_route_override_provider(
    app: FastAPI, full_path: str, route: Any, violations: list[str]
) -> None:
    if isinstance(route, _EffectiveRouteContext):
        if type(route) is not _EffectiveRouteContext:
            violations.append(
                f"route {full_path!r} uses custom _EffectiveRouteContext subclass: {_qualname(type(route))}"
            )
        ctx_shadows = sorted(
            k for k in _FORBIDDEN_CTX_SHADOW_KEYS if k in route.__dict__
        ) + sorted(
            k for k, v in route.__dict__.items()
            if k not in _ALLOWED_CTX_CALLABLE_ATTRS and k not in _FORBIDDEN_CTX_SHADOW_KEYS and callable(v)
        )
        if ctx_shadows:
            violations.append(
                f"route {full_path!r} effective context shadows forbidden attribute(s): {ctx_shadows!r}"
            )
        if not _has_exact_str_methods(route):
            violations.append(
                f"route {full_path!r} effective context has non-exact methods container/elements "
                f"({type(getattr(route, 'methods', None)).__name__})"
            )
        ctx_provider = getattr(route, "dependency_overrides_provider", None)
        if ctx_provider is not None and ctx_provider is not app:
            violations.append(
                f"route {full_path!r} effective context overrides dependency_overrides_provider: "
                f"{_qualname(type(ctx_provider))}"
            )
        if not _is_strict_content_type_enabled(getattr(route, "strict_content_type", None)):
            violations.append(
                f"route {full_path!r} effective context disables strict_content_type "
                f"(got {getattr(route, 'strict_content_type', None)!r})"
            )
        if not _matches_compiled_path(route, full_path):
            violations.append(
                f"route {full_path!r} effective context has tampered path_regex/path_format/param_convertors"
            )
    orig = _unwrap_route(route)
    if isinstance(orig, APIRoute):
        if isinstance(route, _EffectiveRouteContext):
            if getattr(route, "endpoint", None) is not orig.endpoint:
                violations.append(f"route {full_path!r} effective context endpoint does not match original endpoint")
            if getattr(getattr(route, "dependant", None), "call", None) is not orig.endpoint:
                violations.append(f"route {full_path!r} effective context dependant.call does not match endpoint")
        orig_provider = getattr(orig, "dependency_overrides_provider", None)
        if orig_provider is not None and orig_provider is not app:
            violations.append(
                f"route {full_path!r} overrides dependency_overrides_provider: "
                f"{_qualname(type(orig_provider))}"
            )
        if not _is_strict_content_type_enabled(getattr(orig, "strict_content_type", None)):
            violations.append(
                f"route {full_path!r} disables strict_content_type (got {orig.strict_content_type!r})"
            )


def _is_stock_docs_route_app(orig: Route) -> bool:
    """True iff ``orig.app`` is Starlette's stock ``request_response(orig.endpoint)``
    with unmodified ``path_regex``/``path_format``/``param_convertors``, exact ``methods``,
    and no instance-level ``handle``/``matches`` shadow."""
    if type(orig) is not Route:
        return False
    if any(k in orig.__dict__ for k in ("handle", "matches", "url_path_for")):
        return False
    if any(k not in {"app", "endpoint"} and callable(v) for k, v in orig.__dict__.items()):
        return False
    if not _has_exact_str_methods(orig):
        return False
    if not _matches_compiled_path(orig, orig.path):
        return False
    app_fn = getattr(orig, "app", None)
    if not callable(app_fn) or getattr(app_fn, "__code__", None) not in (_STARLETTE_RR_CODES | _FASTAPI_RR_CODES):
        return False
    cells = [c.cell_contents for c in (getattr(app_fn, "__closure__", None) or ())]
    return any(x is orig.endpoint for x in cells)


def _resolve_console_dist(app: FastAPI, expected_console_dist: Any) -> Path | None:
    if expected_console_dist is _UNSET:
        if app is spine_app_module.app and spine_app_module.CONSOLE_DIST.is_dir():
            return spine_app_module.CONSOLE_DIST
        return None
    return Path(expected_console_dist) if expected_console_dist is not None else None


def _is_framework_docs_route(app: FastAPI, full_path: str, route: Any) -> bool:
    """True iff ``route`` is one of FastAPI's own built-in docs/OpenAPI endpoints for ``app``."""
    orig = _unwrap_route(route)
    if type(orig) is not Route:
        return False
    code_name = _FRAMEWORK_DOCS_CODE_NAMES.get(full_path)
    if code_name is None:
        return False
    expected_code = _FASTAPI_SETUP_CODES.get(code_name)
    if expected_code is None:
        return False
    methods = set(getattr(orig, "methods", None) or ())
    if not methods or not (methods <= {"GET", "HEAD"}):
        return False
    ep = getattr(orig, "endpoint", None)
    if not callable(ep):
        return False
    if getattr(ep, "__module__", None) != "fastapi.applications":
        return False
    if getattr(ep, "__code__", None) is not expected_code:
        return False
    if code_name != "swagger_ui_redirect":
        closure = getattr(ep, "__closure__", None) or ()
        if not any(cell.cell_contents is app for cell in closure):
            return False
    return _is_stock_docs_route_app(orig)


def _is_console_assets_mount(route: Any, console_dist: Path | None) -> bool:
    """True iff ``route`` is the exact ``/assets`` ``StaticFiles`` mount for ``console_dist``."""
    if console_dist is None or type(route) is not Mount:
        return False
    if any(k in route.__dict__ for k in ("handle", "matches")) or any(
        k not in {"app", "_base_app"} and callable(v) for k, v in route.__dict__.items()
    ):
        return False
    if route.path != "/assets" or route.name != "console-assets":
        return False
    if not _matches_compiled_path(route, "/assets/{path:path}"):
        return False
    if getattr(route, "routes", ()):
        return False
    sub = getattr(route, "app", None)
    if type(sub) is not StaticFiles or sub.directory is None:
        return False
    if getattr(route, "_base_app", sub) is not sub:
        return False
    if any(callable(v) for v in sub.__dict__.values()):
        return False
    if sub.html or sub.follow_symlink or sub.packages:
        return False
    expected_assets = (console_dist / "assets").resolve()
    all_dirs = [Path(d).resolve() for d in sub.all_directories]
    return all_dirs == [expected_assets] and Path(sub.directory).resolve() == expected_assets


def _is_console_spa_route(route: Any, console_dist: Path | None) -> bool:
    """True iff ``route`` is the exact ``mount_console`` GET/HEAD SPA fallback for ``console_dist``."""
    if console_dist is None or not _CONSOLE_SPA_CODES:
        return False
    orig = _unwrap_route(route)
    if type(orig) is not APIRoute or orig.path != "/{spa_path:path}":
        return False
    if not _has_exact_str_methods(orig):
        return False
    methods = set(getattr(orig, "methods", None) or ())
    if not methods or not (methods <= {"GET", "HEAD"}):
        return False
    if getattr(orig, "include_in_schema", True) is not False:
        return False
    ep = getattr(orig, "endpoint", None)
    if not callable(ep):
        return False
    if getattr(orig.dependant, "call", None) is not ep:
        return False
    route_dep = getattr(route, "dependant", None)
    if route_dep is not None and getattr(route_dep, "call", None) is not ep:
        return False
    if getattr(ep, "__code__", None) not in _CONSOLE_SPA_CODES:
        return False
    if getattr(ep, "__module__", None) != spine_app_module.__name__:
        return False
    if getattr(ep, "__qualname__", None) != "mount_console.<locals>.console_spa":
        return False
    expected_index = (console_dist / "index.html").resolve()
    idx = getattr(ep, "_console_index", None)
    if not isinstance(idx, Path) or idx.resolve() != expected_index:
        return False
    freevars = ep.__code__.co_freevars
    closure = ep.__closure__ or ()
    if len(freevars) != len(closure) or "index" not in freevars:
        return False
    bound_index = closure[freevars.index("index")].cell_contents
    return isinstance(bound_index, Path) and bound_index.resolve() == expected_index


def _walk_routes(routes: Iterable[Any], prefix: str, out: list[tuple[str, Any]]) -> None:
    for r in routes:
        if isinstance(r, _IncludedRouter):
            eff_lp_fn = getattr(r, "effective_low_priority_routes", None)
            low_priority = eff_lp_fn() if callable(eff_lp_fn) else ()
            for ctx in (*r.effective_route_contexts(), *low_priority):
                target = ctx if isinstance(ctx.original_route, APIRoute) else (ctx.starlette_route or ctx.original_route)
                if isinstance(target, Mount) and getattr(target, "routes", None):
                    _walk_routes(target.routes, prefix + target.path, out)
                elif isinstance(target, Host) and getattr(target, "routes", None):
                    _walk_routes(target.routes, prefix, out)
                else:
                    out.append((prefix + getattr(target, "path", ""), target))
        elif isinstance(r, Mount):
            _walk_routes(r.routes, prefix + r.path, out) if getattr(r, "routes", None) else out.append((prefix + r.path, r))
        elif isinstance(r, Host):
            _walk_routes(r.routes, prefix, out) if getattr(r, "routes", None) else out.append((prefix, r))
        else:
            out.append((prefix + getattr(r, "path", ""), r))


def iter_effective_routes(app: FastAPI) -> list[tuple[str, Any]]:
    """Expand every mounted route (``_IncludedRouter``, low-priority routes, ``Mount``, ``Host``, WebSocket)."""
    out: list[tuple[str, Any]] = []
    _walk_routes(app.routes, "", out)
    low_priority = getattr(app.router, "_low_priority_routes", ())
    if low_priority:
        _walk_routes(low_priority, "", out)
    return out


def _route_keys(full_path: str, route: Any) -> list[RouteKey]:
    if isinstance(route, WebSocketRoute):
        return [("WEBSOCKET", full_path)]
    if isinstance(route, Mount):
        return [("MOUNT", full_path)]
    if isinstance(route, Host):
        return [("HOST", full_path)]
    methods = getattr(route, "methods", None)
    return [("*", full_path)] if not methods else [(m, full_path) for m in sorted(methods)]


def _middleware_stack_layers(stack: Any, target_router: Any) -> tuple[tuple[Any, ...], bool]:
    layers: list[Any] = []
    reaches_router = False
    cur, seen = stack, set()
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))
        layers.append(cur)
        if cur is target_router:
            reaches_router = True
            break
        cur = getattr(cur, "app", None)
    return tuple(layers), reaches_router


def _middleware_stack_chain(stack: Any, target_router: Any) -> tuple[tuple[type[Any], ...], bool]:
    layers, reaches_router = _middleware_stack_layers(stack, target_router)
    return tuple(type(layer) for layer in layers), reaches_router


def _middleware_attr_matches(actual_layer: Any, built_layer: Any, a_val: Any, b_val: Any) -> bool:
    if isinstance(a_val, dict) or isinstance(b_val, dict):
        if type(a_val) is not dict or type(b_val) is not dict:
            return False
        return a_val.keys() == b_val.keys() and all(
            _middleware_attr_matches(actual_layer, built_layer, a_val[k], b_val[k]) for k in a_val
        )
    if callable(a_val) and callable(b_val):
        if a_val is b_val:
            return True
        return (
            getattr(a_val, "__self__", None) is actual_layer
            and getattr(b_val, "__self__", None) is built_layer
            and getattr(a_val, "__func__", None) is getattr(b_val, "__func__", None)
        )
    return type(a_val) is type(b_val) and a_val == b_val


def _middleware_stack_diffs(actual_stack: Any, built_stack: Any, target_router: Any) -> list[str]:
    actual_layers, actual_ok = _middleware_stack_layers(actual_stack, target_router)
    built_layers, built_ok = _middleware_stack_layers(built_stack, target_router)
    if not actual_ok or not built_ok:
        return [f"chain termination mismatch (actual_reaches={actual_ok}, built_reaches={built_ok})"]
    actual_types = tuple(type(layer) for layer in actual_layers)
    built_types = tuple(type(layer) for layer in built_layers)
    if len(actual_types) != len(built_types) or not all(a is b for a, b in zip(actual_types, built_types)):
        return [f"class chain mismatch: actual={actual_types!r} expected={built_types!r}"]
    diffs: list[str] = []
    for actual_layer, built_layer in zip(actual_layers, built_layers):
        if actual_layer is target_router:
            if built_layer is not target_router:
                diffs.append("terminal router identity mismatch")
            continue
        lname = type(actual_layer).__name__
        if isinstance(actual_layer, ExceptionMiddleware):
            if type(getattr(actual_layer, "_status_handlers", None)) is not dict:
                diffs.append(
                    f"ExceptionMiddleware._status_handlers must be exact dict "
                    f"(got {_qualname(type(getattr(actual_layer, '_status_handlers', None)))})"
                )
            if type(getattr(actual_layer, "_exception_handlers", None)) is not dict:
                diffs.append(
                    f"ExceptionMiddleware._exception_handlers must be exact dict "
                    f"(got {_qualname(type(getattr(actual_layer, '_exception_handlers', None)))})"
                )
        a_dict = {k: v for k, v in getattr(actual_layer, "__dict__", {}).items() if k != "app"}
        b_dict = {k: v for k, v in getattr(built_layer, "__dict__", {}).items() if k != "app"}
        if a_dict.keys() != b_dict.keys():
            diffs.append(
                f"{lname} attributes mismatch: actual_keys={sorted(a_dict)!r} expected_keys={sorted(b_dict)!r}"
            )
            continue
        for k in sorted(a_dict):
            if not _middleware_attr_matches(actual_layer, built_layer, a_dict[k], b_dict[k]):
                diffs.append(f"{lname}.{k} diverges from freshly built stack")
    return diffs


def _build_canonical_middleware_stack(
    router: Any,
    expected_middleware: tuple[MiddlewareSpec, ...],
    expected_exception_handlers: dict[Any, Any],
    *,
    debug: bool = False,
) -> Any:
    """Build the canonical FastAPI middleware stack solely from allowlisted specs
    (never from mutable ``app.user_middleware``, ``app.exception_handlers``, or ``app.debug``)."""
    error_handler = None
    exception_handlers: dict[Any, Any] = {}
    for key, value in expected_exception_handlers.items():
        if key in (500, Exception):
            error_handler = value
        else:
            exception_handlers[key] = value
    middleware: list[Middleware] = [
        Middleware(ServerErrorMiddleware, handler=error_handler, debug=debug),
        *(Middleware(cls, *args, **kwargs) for cls, args, kwargs in expected_middleware),
        Middleware(ExceptionMiddleware, handlers=exception_handlers, debug=debug),
        Middleware(AsyncExitStackMiddleware),
    ]
    cur = router
    for cls, args, kwargs in reversed(middleware):
        cur = cls(cur, *args, **kwargs)
    return cur


def _is_default_lifespan(lifespan_obj: Any, seen: set[int] | None = None) -> bool:
    """True iff ``lifespan_obj`` contains only exact FastAPI/Starlette default no-op lifespans
    backed by clean ``APIRouter`` instances with empty startup/shutdown lists and zero shadows."""
    seen = set() if seen is None else seen
    if type(lifespan_obj) is _DefaultLifespan:
        if any(k != "_router" and callable(v) for k, v in lifespan_obj.__dict__.items()):
            return False
        dl_router = getattr(lifespan_obj, "_router", None)
        if type(dl_router) is not APIRouter:
            return False
        if (
            type(getattr(dl_router, "on_startup", None)) is not list
            or dl_router.on_startup
            or type(getattr(dl_router, "on_shutdown", None)) is not list
            or dl_router.on_shutdown
        ):
            return False
        if any(k in dl_router.__dict__ for k in ("_startup", "_shutdown", "startup", "shutdown", "lifespan")):
            return False
        return True
    if id(lifespan_obj) in seen:
        return True
    seen.add(id(lifespan_obj))
    code = getattr(lifespan_obj, "__code__", None)
    if code in _ACM_HELPER_CODES:
        cells = [c.cell_contents for c in (getattr(lifespan_obj, "__closure__", None) or ())]
        wrapped_fns = [x for x in cells if callable(x)]
        if len(wrapped_fns) != 1 or getattr(wrapped_fns[0], "__code__", None) not in _MERGED_LIFESPAN_CODES:
            return False
        lifespan_obj = wrapped_fns[0]
        code = getattr(lifespan_obj, "__code__", None)
    if code in _MERGED_LIFESPAN_CODES:
        nested = [
            c.cell_contents for c in (getattr(lifespan_obj, "__closure__", None) or ())
            if isinstance(c.cell_contents, _DefaultLifespan) or callable(c.cell_contents)
        ]
        return bool(nested) and all(_is_default_lifespan(n, seen) for n in nested)
    return False


# -- Invariant 1: Closed-Positive Live App Surface Audit ---------------------


_ALLOWED_ROUTER_CALLABLE_ATTRS: frozenset[str] = frozenset({
    "lifespan_context",
    "default",
    "middleware_stack",
    "dependency_overrides_provider",
    "route_class",
    "default_response_class",
    "generate_unique_id_function",
})

_FORBIDDEN_ROUTER_SHADOW_KEYS: tuple[str, ...] = (
    "handle", "matches", "app", "not_found", "_match_low_priority",
    "lifespan", "_startup", "_shutdown", "startup", "shutdown", "__call__",
)


def _is_stock_router_default(router: Any) -> bool:
    default_fn = getattr(router, "default", None)
    expected_fn = APIRouter.not_found if isinstance(router, APIRouter) else getattr(type(router), "not_found", None)
    return (
        expected_fn is not None
        and getattr(default_fn, "__self__", None) is router
        and getattr(default_fn, "__func__", None) is expected_fn
    )


def _router_shadow_keys(router: Any) -> list[str]:
    rdict = getattr(router, "__dict__", {})
    bad = [k for k in _FORBIDDEN_ROUTER_SHADOW_KEYS if k in rdict]
    for k, v in rdict.items():
        if k not in _ALLOWED_ROUTER_CALLABLE_ATTRS and k not in bad and callable(v):
            bad.append(k)
    return sorted(bad)


def _is_stock_router_middleware_stack(router: Any) -> bool:
    ms = getattr(router, "middleware_stack", None)
    return (
        type(router) is APIRouter
        and getattr(ms, "__self__", None) is router
        and getattr(ms, "__func__", None) is APIRouter.app
    )


def _audit_sub_app_surface(sub: Any, label: str, violations: list[str]) -> None:
    """Audit a mounted Starlette/FastAPI sub-app or Router for hidden hooks."""
    if isinstance(sub, FastAPI) and type(sub) is not FastAPI:
        violations.append(f"{label} uses custom FastAPI subclass: {_qualname(type(sub))}")
    if getattr(sub, "debug", False) is not False:
        violations.append(f"{label} debug must be False (got {getattr(sub, 'debug', None)!r})")
    sub_dict = getattr(sub, "__dict__", {})
    if "__call__" in sub_dict:
        violations.append(f"{label} shadows __call__ on instance")
    if "build_middleware_stack" in sub_dict:
        violations.append(f"{label} shadows build_middleware_stack on instance")
    sub_mw = getattr(sub, "user_middleware", None)
    if sub_mw is not None and (type(sub_mw) is not list or sub_mw):
        mw = tuple(_qualname(m.cls) for m in sub_mw) if type(sub_mw) is list else (f"<non-list:{_qualname(type(sub_mw))}>",)
        violations.append(f"{label} carries unallowlisted user_middleware: {mw!r}")
    sub_overrides = getattr(sub, "dependency_overrides", None)
    if sub_overrides is not None and (type(sub_overrides) is not dict or sub_overrides):
        violations.append(f"{label} carries non-empty or non-dict dependency_overrides")
    sub_exc = getattr(sub, "exception_handlers", None)
    if sub_exc is not None and type(sub_exc) is not dict:
        violations.append(f"{label} exception_handlers must be exact dict (got {_qualname(type(sub_exc))})")
    if getattr(sub, "webhooks", None) is not None and getattr(sub.webhooks, "routes", ()):
        violations.append(f"{label} carries app.webhooks.routes")
    router = getattr(sub, "router", sub)
    if hasattr(router, "default") and hasattr(router, "not_found") and not _is_stock_router_default(router):
        violations.append(f"{label} overrides router.default: {_qualname(router.default)}")
    if getattr(router, "on_startup", ()) or getattr(router, "on_shutdown", ()):
        violations.append(f"{label} carries startup/shutdown hooks")
    if hasattr(router, "lifespan_context") and not _is_default_lifespan(router.lifespan_context):
        violations.append(f"{label} carries custom lifespan: {_qualname(router.lifespan_context)}")
    if getattr(router, "_low_priority_routes", ()):
        violations.append(f"{label} carries _low_priority_routes: {router._low_priority_routes!r}")
    if getattr(router, "_frontend_routes", None):
        violations.append(f"{label} carries _frontend_routes: {router._frontend_routes!r}")
    if hasattr(router, "route_class") and router.route_class is not APIRoute:
        violations.append(f"{label} uses non-stock route_class: {_qualname(router.route_class)}")
    if hasattr(router, "dependency_overrides_provider") and router.dependency_overrides_provider not in (None, sub):
        violations.append(
            f"{label} overrides router.dependency_overrides_provider: "
            f"{_qualname(type(router.dependency_overrides_provider))}"
        )
    sub_shadows = _router_shadow_keys(router)
    if sub_shadows:
        violations.append(f"{label} shadows router handle/matches/app or dispatch attributes: {sub_shadows!r}")
    if hasattr(router, "middleware_stack") and hasattr(router, "app"):
        ms = router.middleware_stack
        if getattr(ms, "__self__", None) is not router or getattr(ms, "__func__", None) is not type(router).app:
            violations.append(f"{label} overrides router.middleware_stack: {_qualname(ms)}")
    if hasattr(sub, "build_middleware_stack") and hasattr(sub, "router"):
        canonical_sub = (
            FastAPI.build_middleware_stack(sub)
            if isinstance(sub, FastAPI)
            else type(sub).build_middleware_stack(sub)
        )
        built_diffs = _middleware_stack_diffs(sub.build_middleware_stack(), canonical_sub, sub.router)
        if built_diffs:
            violations.append(f"{label} build_middleware_stack() diverges from canonical stack: {'; '.join(built_diffs)}")
        if getattr(sub, "middleware_stack", None) is not None:
            diffs = _middleware_stack_diffs(sub.middleware_stack, canonical_sub, sub.router)
            if diffs:
                violations.append(f"{label} middleware_stack diverges from built stack: {'; '.join(diffs)}")


def audit_app_surface(
    app: FastAPI,
    *,
    expected_routes: frozenset[RouteKey] = ALL_ALLOWLISTED_ROUTES,
    expected_middleware: tuple[MiddlewareSpec, ...] = EXPECTED_MIDDLEWARE,
    expected_exception_handlers: dict[Any, Any] = EXPECTED_EXCEPTION_HANDLERS,
    expected_console_dist: Any = _UNSET,
) -> list[str]:
    """Audit the mounted surface of ``app`` against closed-positive allowlists."""
    violations: list[str] = []
    seen_keys: set[RouteKey] = set()
    console_dist = _resolve_console_dist(app, expected_console_dist)
    effective_expected = (
        expected_routes | _CONSOLE_MOUNT_ROUTE_KEYS if console_dist is not None else expected_routes
    )

    for full_path, route in iter_effective_routes(app):
        if type(route) not in _ALLOWED_ROUTE_TYPES:
            violations.append(
                f"route {full_path!r} uses unallowlisted effective route class: {_qualname(type(route))}"
            )
        orig = _unwrap_route(route)
        callbacks = getattr(route, "callbacks", None)
        if callbacks:
            violations.append(f"route {full_path!r} declares forbidden OpenAPI callbacks: {callbacks!r}")
        if isinstance(orig, (APIRoute, Route)) and not _has_exact_str_methods(orig):
            violations.append(
                f"route {full_path!r} has non-exact methods container/elements "
                f"({type(getattr(orig, 'methods', None)).__name__})"
            )
        if isinstance(orig, APIRoute):
            if type(orig) is not APIRoute:
                violations.append(f"route {full_path!r} uses custom APIRoute subclass: {_qualname(type(orig))}")
            elif not _is_stock_api_route_app(orig, app):
                violations.append(f"route {full_path!r} has tampered APIRoute.app ASGI callable")
        _audit_route_override_provider(app, full_path, route, violations)
        keys = _route_keys(full_path, route)
        for key in keys:
            if key in seen_keys:
                violations.append(f"duplicate route registration: {key[0]} {key[1]}")
            seen_keys.add(key)
            if key in FRAMEWORK_DOCS_ROUTES and not _is_framework_docs_route(app, full_path, route):
                violations.append(
                    f"hijacked framework docs route {key[0]} {key[1]}: "
                    f"{type(orig).__name__} ({_qualname(getattr(orig, 'endpoint', None))})"
                )
            if (
                console_dist is not None
                and key == ("GET", "/{spa_path:path}")
                and not _is_console_spa_route(route, console_dist)
            ):
                violations.append(
                    f"spoofed console SPA route at {full_path!r}: "
                    f"{type(orig).__name__} ({_qualname(getattr(orig, 'endpoint', None))})"
                )

    for method, path in sorted(seen_keys - effective_expected):
        violations.append(f"unallowlisted route mounted: {method} {path}")
    for method, path in sorted(effective_expected - seen_keys):
        violations.append(f"allowlisted route missing from app: {method} {path}")

    if console_dist is not None and not (app.routes and _is_console_spa_route(app.routes[-1], console_dist)):
        violations.append("mounted console SPA catch-all must be the final verified route in app.routes")

    if type(app) is not FastAPI:
        violations.append(f"app must be exact FastAPI instance (got {_qualname(type(app))})")
    if app.debug is not False:
        violations.append(f"app.debug must be False (got {app.debug!r})")
    if "__call__" in app.__dict__:
        violations.append("app shadows __call__ on instance")
    if "build_middleware_stack" in app.__dict__:
        violations.append("app shadows build_middleware_stack on instance")
    if type(app.router.routes) is not list:
        violations.append(
            f"app.router.routes must be exact list (got {_qualname(type(app.router.routes))})"
        )
    if type(app.webhooks.routes) is not list or app.webhooks.routes:
        violations.append(
            f"app.webhooks.routes must be empty exact list "
            f"(type={_qualname(type(app.webhooks.routes))}, len={len(app.webhooks.routes)})"
        )
    if type(app.dependency_overrides) is not dict or app.dependency_overrides:
        keys = (
            sorted(_qualname(k) for k in app.dependency_overrides)
            if type(app.dependency_overrides) is dict
            else [f"<non-dict:{_qualname(type(app.dependency_overrides))}>"]
        )
        violations.append(f"app.dependency_overrides must be empty exact dict: {keys!r}")
    if app.router.dependency_overrides_provider is not app:
        violations.append(
            f"app.router.dependency_overrides_provider must be app "
            f"(got {_qualname(type(app.router.dependency_overrides_provider))})"
        )
    if not _is_strict_content_type_enabled(getattr(app.router, "strict_content_type", None)):
        violations.append(
            f"app.router.strict_content_type must be enabled (got {getattr(app.router, 'strict_content_type', None)!r})"
        )
    if any(k in app.router.__dict__ for k in ("handle", "matches", "app")):
        violations.append("app.router shadows handle/matches/app on instance")
    router_shadows = _router_shadow_keys(app.router)
    if router_shadows:
        violations.append(f"app.router shadows forbidden dispatch/lifecycle attributes: {router_shadows!r}")
    if not _is_stock_router_default(app.router):
        violations.append(f"app.router.default overridden: {_qualname(app.router.default)}")
    if app.router.route_class is not APIRoute:
        violations.append(f"app.router.route_class must be exact APIRoute (got {_qualname(app.router.route_class)})")
    if not _is_stock_router_middleware_stack(app.router):
        violations.append(f"app.router.middleware_stack overridden: {_qualname(app.router.middleware_stack)}")
    if getattr(app.router, "_low_priority_routes", ()):
        violations.append(f"unexpected low-priority routes: {app.router._low_priority_routes!r}")
    if getattr(app.router, "_frontend_routes", None):
        violations.append(f"unexpected frontend routes: {app.router._frontend_routes!r}")
    iter_lp = getattr(app.router, "_iter_low_priority_routes", None)
    if callable(iter_lp):
        resolved_lp = list(iter_lp())
        if resolved_lp:
            violations.append(f"unexpected resolved low-priority routes: {resolved_lp!r}")

    if type(app.user_middleware) is not list:
        violations.append(f"user_middleware must be exact list (got {_qualname(type(app.user_middleware))})")
    elif not all(type(m) is Middleware for m in app.user_middleware):
        bad_mw = [_qualname(type(m)) for m in app.user_middleware if type(m) is not Middleware]
        violations.append(f"user_middleware entries must be exact Middleware (got {bad_mw!r})")
    actual_mw = tuple((m.cls, m.args, m.kwargs) for m in app.user_middleware)
    mw_ok = (
        type(app.user_middleware) is list
        and all(type(m) is Middleware for m in app.user_middleware)
        and len(actual_mw) == len(expected_middleware)
        and all(
            a_cls is e_cls and a_args == e_args and a_kwargs == e_kwargs
            for (a_cls, a_args, a_kwargs), (e_cls, e_args, e_kwargs) in zip(actual_mw, expected_middleware)
        )
    )
    if not mw_ok:
        violations.append(f"user_middleware mismatch: actual={actual_mw!r} expected={expected_middleware!r}")
    expected_stack: tuple[type[Any], ...] = (
        ServerErrorMiddleware,
        *(cls for cls, _, _ in expected_middleware),
        ExceptionMiddleware,
        AsyncExitStackMiddleware,
        APIRouter,
    )
    canonical_stack = _build_canonical_middleware_stack(
        app.router, expected_middleware, expected_exception_handlers, debug=False
    )
    built_stack = app.build_middleware_stack()
    built_chain = _middleware_stack_chain(built_stack, app.router)
    stack_matches = (
        built_chain[1]
        and len(built_chain[0]) == len(expected_stack)
        and all(a is e for a, e in zip(built_chain[0], expected_stack))
    )
    if not stack_matches:
        violations.append(
            f"app.build_middleware_stack() diverges from expected stack: "
            f"actual={built_chain!r} expected={(expected_stack, True)!r}"
        )
    built_vs_canonical = _middleware_stack_diffs(built_stack, canonical_stack, app.router)
    if built_vs_canonical:
        violations.append(
            f"app.build_middleware_stack() diverges from canonical FastAPI stack: {'; '.join(built_vs_canonical)}"
        )
    if app.middleware_stack is not None:
        stack_diffs = _middleware_stack_diffs(app.middleware_stack, canonical_stack, app.router)
        if stack_diffs:
            violations.append(
                f"app.middleware_stack diverges from built stack: {'; '.join(stack_diffs)}"
            )

    if type(app.exception_handlers) is not dict:
        violations.append(f"exception_handlers must be exact dict (got {_qualname(type(app.exception_handlers))})")
    exc_ok = type(app.exception_handlers) is dict and len(app.exception_handlers) == len(expected_exception_handlers) and all(
        exp_k in app.exception_handlers and app.exception_handlers[exp_k] is exp_v
        for exp_k, exp_v in expected_exception_handlers.items()
    )
    if not exc_ok:
        violations.append(
            f"exception_handlers mismatch: actual={app.exception_handlers!r} expected={expected_exception_handlers!r}"
        )

    if app.router.on_startup or app.router.on_shutdown:
        violations.append(
            f"unexpected startup/shutdown hooks: startup={app.router.on_startup!r} "
            f"shutdown={app.router.on_shutdown!r}"
        )
    if not _is_default_lifespan(app.router.lifespan_context):
        violations.append(f"unallowlisted custom lifespan hook: {_qualname(app.router.lifespan_context)}")

    def _audit_containers(routes: Iterable[Any], *, top_level: bool) -> None:
        for r in routes:
            if type(r) not in _ALLOWED_ROUTE_TYPES and not isinstance(r, (Mount, Host)):
                violations.append(
                    f"container at {getattr(r, 'path', '')!r} uses unallowlisted route class: {_qualname(type(r))}"
                )
            if isinstance(r, _IncludedRouter):
                if type(r) is not _IncludedRouter:
                    violations.append(f"included router uses custom _IncludedRouter subclass: {_qualname(type(r))}")
                if any(k in r.__dict__ for k in ("handle", "matches")):
                    violations.append("included router shadows handle/matches on instance")
                if any(k in r.__dict__ for k in ("_handle_selected", "app", "endpoint")) or any(
                    k not in {"original_router", "handle", "matches"} and callable(v)
                    for k, v in r.__dict__.items()
                ):
                    violations.append("included router shadows _handle_selected or callable attribute on instance")
                eff_cands = getattr(r, "_effective_candidates", None)
                if eff_cands is not None and type(eff_cands) is not list:
                    violations.append(
                        f"included router _effective_candidates must be exact list "
                        f"(got {_qualname(type(eff_cands))})"
                    )
                eff_lp_cached = getattr(r, "_effective_low_priority_routes", None)
                if eff_lp_cached is not None and type(eff_lp_cached) is not list:
                    violations.append(
                        f"included router _effective_low_priority_routes must be exact list "
                        f"(got {_qualname(type(eff_lp_cached))})"
                    )
                eff_lp_fn = getattr(r, "effective_low_priority_routes", None)
                if callable(eff_lp_fn):
                    eff_lp = eff_lp_fn()
                    if eff_lp:
                        violations.append(f"included router carries low-priority routes: {eff_lp!r}")
                if any(k in r.include_context.__dict__ for k in ("path_for", "combine")):
                    violations.append("included router include_context shadows path_for/combine on instance")
                if r.include_context.dependency_overrides_provider not in (None, app):
                    violations.append(
                        f"included router include_context overrides dependency_overrides_provider: "
                        f"{_qualname(type(r.include_context.dependency_overrides_provider))}"
                    )
                if not _is_strict_content_type_enabled(getattr(r.include_context, "strict_content_type", None)):
                    violations.append(
                        f"included router include_context disables strict_content_type "
                        f"(got {getattr(r.include_context, 'strict_content_type', None)!r})"
                    )
                orig = r.original_router
                if type(orig.routes) is not list:
                    violations.append(
                        f"included original_router.routes must be exact list "
                        f"(got {_qualname(type(orig.routes))})"
                    )
                if any(k in orig.__dict__ for k in ("handle", "matches")):
                    violations.append("included original_router shadows handle/matches on instance")
                if "app" in orig.__dict__:
                    violations.append("included original_router shadows app on instance")
                orig_shadows = _router_shadow_keys(orig)
                if orig_shadows:
                    violations.append(
                        f"included original_router shadows forbidden dispatch/lifecycle attributes: {orig_shadows!r}"
                    )
                if not _is_strict_content_type_enabled(getattr(orig, "strict_content_type", None)):
                    violations.append(
                        f"included original_router disables strict_content_type (got {orig.strict_content_type!r})"
                    )
                if orig.dependency_overrides_provider not in (None, app):
                    violations.append(
                        f"included original_router overrides dependency_overrides_provider: "
                        f"{_qualname(type(orig.dependency_overrides_provider))}"
                    )
                if orig.on_startup or orig.on_shutdown:
                    violations.append("included router carries startup/shutdown hooks")
                if not _is_default_lifespan(orig.lifespan_context):
                    violations.append(f"included router carries custom lifespan: {_qualname(orig.lifespan_context)}")
                if not _is_stock_router_default(orig):
                    violations.append(f"included router overrides default: {_qualname(orig.default)}")
                if orig.route_class is not APIRoute:
                    violations.append(
                        f"included router route_class must be exact APIRoute (got {_qualname(orig.route_class)})"
                    )
                if not _is_stock_router_middleware_stack(orig):
                    violations.append(
                        f"included router overrides middleware_stack: {_qualname(orig.middleware_stack)}"
                    )
                if getattr(orig, "_low_priority_routes", ()):
                    violations.append(f"included router carries _low_priority_routes: {orig._low_priority_routes!r}")
                if getattr(orig, "_frontend_routes", None):
                    violations.append(f"included router carries _frontend_routes: {orig._frontend_routes!r}")
                _audit_containers(orig.routes, top_level=False)
            elif isinstance(r, (Mount, Host)):
                if top_level and _is_console_assets_mount(r, console_dist):
                    continue
                loc = getattr(r, "path", getattr(r, "host", ""))
                violations.append(f"unallowlisted {type(r).__name__} container at {loc!r}")
                sub_app = getattr(r, "app", None)
                if sub_app is not None:
                    _audit_sub_app_surface(sub_app, f"{type(r).__name__}({loc!r})", violations)
                if getattr(r, "routes", None):
                    _audit_containers(r.routes, top_level=False)

    _audit_containers(app.routes, top_level=True)
    return violations


# -- Invariant 2: Live Runtime HTTP Auth Proof + Dependency Audit ------------


def _collect_dependency_post_order(dep: Any) -> list[Any]:
    """Collect dependency callable objects in FastAPI's depth-first post-order execution sequence."""
    calls: list[Any] = []
    if dep is None:
        return calls
    for sub in dep.dependencies:
        calls.extend(_collect_dependency_post_order(sub))
        if sub.call is not None:
            calls.append(sub.call)
    return calls


def _identity_index(items: Sequence[Any], target: Any) -> int | None:
    for idx, item in enumerate(items):
        if item is target:
            return idx
    return None


def _concrete_url(path: str, route: Any) -> str:
    dep = getattr(route, "dependant", None)
    param_types = {p.name: p.field_info.annotation for p in (dep.path_params if dep else ())}

    def _sub(match: re.Match[str]) -> str:
        raw = match.group(1)
        name, _, conv = raw.partition(":")
        return "1" if (param_types.get(name) is int or conv == "int") else DUMMY_UUID

    return re.sub(r"\{([^}]+)\}", _sub, path)


def audit_operator_auth(
    app: FastAPI,
    *,
    operator_routes: frozenset[RouteKey] = OPERATOR_CONSOLE_ROUTES,
    required_dep: Any = REQUIRE_OPERATOR_DEP,
    webhook_deps: dict[RouteKey, tuple[Any, ...]] = EXPECTED_WEBHOOK_DEPS,
    allowed_unauth_statuses: frozenset[int] = frozenset({401}),
) -> list[str]:
    """Verify every operator route executes exact ``required_dep`` first in post-order
    and fails closed with exact HTTP 401 on live unauthenticated ``TestClient`` calls,
    and every webhook runs exact signature verification before strict JSON parsing."""
    violations: list[str] = []
    if type(app.router.routes) is not list:
        violations.append(
            f"app.router.routes must be exact list (got {_qualname(type(app.router.routes))})"
        )
    if type(app.dependency_overrides) is not dict or app.dependency_overrides:
        overridden = (
            sorted(_qualname(k) for k in app.dependency_overrides)
            if type(app.dependency_overrides) is dict
            else [f"<non-dict:{_qualname(type(app.dependency_overrides))}>"]
        )
        violations.append(f"app.dependency_overrides must be empty exact dict: {overridden!r}")
    if app.router.dependency_overrides_provider is not app:
        violations.append(
            f"app.router.dependency_overrides_provider must be app "
            f"(got {_qualname(type(app.router.dependency_overrides_provider))})"
        )
    route_by_key: dict[RouteKey, Any] = {
        key: route
        for full_path, route in iter_effective_routes(app)
        for key in _route_keys(full_path, route)
    }

    for key in sorted(operator_routes):
        route = route_by_key.get(key)
        if route is None:
            violations.append(f"operator route missing: {key[0]} {key[1]}")
            continue
        _audit_route_override_provider(app, key[1], route, violations)
        orig = _unwrap_route(route)
        if isinstance(orig, APIRoute) and not _is_stock_api_route_app(orig, app):
            violations.append(f"operator route {key[0]} {key[1]} has tampered APIRoute.app ASGI callable")
        post_order = _collect_dependency_post_order(getattr(route, "dependant", None))
        req_idx = _identity_index(post_order, required_dep)
        if req_idx is None:
            violations.append(
                f"operator route {key[0]} {key[1]} missing exact {_qualname(required_dep)} "
                f"(has {[_qualname(c) for c in post_order]!r})"
            )
        elif req_idx != 0:
            violations.append(
                f"operator route {key[0]} {key[1]} executes {_qualname(post_order[0])} before "
                f"{_qualname(required_dep)} (post-order: {[_qualname(c) for c in post_order]!r})"
            )

    for key, expected_order in sorted(webhook_deps.items()):
        route = route_by_key.get(key)
        if route is None:
            violations.append(f"webhook route missing: {key[0]} {key[1]}")
            continue
        _audit_route_override_provider(app, key[1], route, violations)
        orig = _unwrap_route(route)
        if isinstance(orig, APIRoute) and not _is_stock_api_route_app(orig, app):
            violations.append(f"webhook route {key[0]} {key[1]} has tampered APIRoute.app ASGI callable")
        post_order = _collect_dependency_post_order(getattr(route, "dependant", None))
        missing_deps = [_qualname(d) for d in expected_order if _identity_index(post_order, d) is None]
        if missing_deps:
            violations.append(f"webhook route {key[0]} {key[1]} missing exact dependencies: {missing_deps}")
            continue
        if expected_order and post_order[0] is not expected_order[0]:
            violations.append(
                f"webhook route {key[0]} {key[1]} executes {_qualname(post_order[0])} before "
                f"{_qualname(expected_order[0])} (post-order: {[_qualname(c) for c in post_order]!r})"
            )
        prev_idx = -1
        for dep_fn in expected_order:
            idx = _identity_index(post_order, dep_fn)
            if idx is None or idx <= prev_idx:
                violations.append(
                    f"webhook route {key[0]} {key[1]} dependency order invalid: "
                    f"expected {[_qualname(c) for c in expected_order]!r}, "
                    f"got {[_qualname(c) for c in post_order]!r}"
                )
                break
            prev_idx = idx

    with TestClient(app, raise_server_exceptions=False) as client:
        for key in sorted(operator_routes):
            route = route_by_key.get(key)
            if route is None:
                continue
            method, path = key
            req_kwargs: dict[str, Any] = (
                {"json": {"__unauth_probe__": 1}} if method in {"POST", "PUT", "PATCH"} else {}
            )
            resp = client.request(method, _concrete_url(path, route), **req_kwargs)
            if resp.status_code not in allowed_unauth_statuses:
                violations.append(
                    f"unauthenticated {method} {path} returned HTTP {resp.status_code} "
                    f"(expected one of {sorted(allowed_unauth_statuses)})"
                )

    return violations


# -- Invariant 3: Closed-Positive Pydantic v2 & OpenAPI Schema Audit ---------


_OPENAPI_CONSTRAINT_KEYS: frozenset[str] = frozenset(
    {"type", "$ref", "anyOf", "oneOf", "allOf", "enum", "const"}
)

_ALLOWED_OPENAPI_TYPES: frozenset[str] = frozenset(
    {"string", "integer", "number", "boolean", "null", "array", "object"}
)

_FORBIDDEN_OPENAPI_KEYWORDS: frozenset[str] = frozenset({
    "patternProperties", "dependentSchemas", "dependencies", "additionalItems",
    "if", "then", "else", "$dynamicRef", "$dynamicAnchor", "$anchor",
    "contains", "not", "propertyNames",
})

_OPENAPI_HTTP_METHODS: frozenset[str] = frozenset(
    {"get", "put", "post", "delete", "options", "head", "patch", "trace"}
)

_ALLOWED_REQUEST_MEDIA_TYPES: frozenset[str] = frozenset({"application/json"})

_CLOSED_NON_FREE_TEXT_SCALARS: frozenset[str] = frozenset({
    "int", "float", "bool", "uuid", "date", "datetime", "time", "timedelta",
    "none", "decimal",
})

_EXACT_PRIMITIVE_TYPES: tuple[type[Any], ...] = (str, int, bool, float, type(None))


def _is_exact_primitive(val: Any) -> bool:
    return type(val) in _EXACT_PRIMITIVE_TYPES


def _is_callable_discriminator(obj: Any) -> bool:
    if isinstance(obj, Discriminator):
        return callable(obj.discriminator)
    return callable(obj)


def _is_safe_stdlib_enum(schema: dict[str, Any]) -> bool:
    if schema.get("missing") is not None:
        return False
    cls = schema.get("cls")
    if not (isinstance(cls, type) and type(cls) is enum.EnumType and issubclass(cls, enum.Enum)):
        return False
    if cls.__eq__ not in (object.__eq__, str.__eq__, int.__eq__, float.__eq__):
        return False
    members = schema.get("members")
    if not isinstance(members, list) or not members:
        return False
    missing_fn = getattr(cls, "_missing_", None)
    if getattr(missing_fn, "__func__", None) is not enum.Enum._missing_.__func__:
        return False
    if not all(isinstance(m, cls) and _is_exact_primitive(m.value) for m in members):
        return False
    return all(_is_exact_primitive(m.value) for m in cls.__members__.values())


def _is_safe_literal_schema(schema: dict[str, Any]) -> bool:
    expected = schema.get("expected")
    if not isinstance(expected, list) or not expected:
        return False
    for item in expected:
        if _is_exact_primitive(item):
            continue
        if isinstance(item, enum.Enum):
            enum_cls = type(item)
            if not _is_safe_stdlib_enum({"cls": enum_cls, "members": list(enum_cls.__members__.values())}):
                return False
            continue
        return False
    return True


def _audit_annotation(
    ann: Any,
    metadata: Sequence[Any],
    where: str,
    violations: list[str],
    seen_models: set[type[Any]],
    seen_aliases: set[int],
    *,
    alias_stack: tuple[int, ...] = (),
    mapping_depths: tuple[int, ...] = (),
) -> None:
    """Recursively check Python annotations, Pydantic metadata, and nested models."""
    for item in metadata:
        if isinstance(item, SkipValidation) or item is SkipValidation:
            violations.append(f"{where}: forbidden SkipValidation metadata")
        if isinstance(item, ValidateAs) or item is ValidateAs:
            violations.append(f"{where}: forbidden ValidateAs metadata")
        if isinstance(item, PlainValidator) or item is PlainValidator:
            violations.append(f"{where}: forbidden PlainValidator metadata")
        if isinstance(item, WrapValidator) or item is WrapValidator:
            violations.append(f"{where}: forbidden WrapValidator metadata")
        if isinstance(item, BeforeValidator) or item is BeforeValidator:
            violations.append(f"{where}: forbidden BeforeValidator metadata")
        if _is_callable_discriminator(item):
            violations.append(f"{where}: forbidden callable Discriminator metadata")
        elif hasattr(item, "discriminator") and _is_callable_discriminator(getattr(item, "discriminator", None)):
            violations.append(f"{where}: forbidden callable Discriminator metadata")
        item_va = getattr(item, "validation_alias", None)
        if item_va is not None and type(item_va) is not str:
            violations.append(f"{where}: non-str validation_alias ({type(item_va).__name__}) is forbidden")

    if isinstance(ann, typing.TypeAliasType):
        aid = id(ann)
        if aid in alias_stack:
            idx = alias_stack.index(aid)
            if any(d > idx for d in mapping_depths):
                violations.append(
                    f"{where}: forbidden recursive mapping TypeAliasType {ann.__name__!r} "
                    f"permits arbitrary nested JSON objects"
                )
            return
        if not mapping_depths and aid in seen_aliases:
            return
        seen_aliases.add(aid)
        _audit_annotation(
            ann.__value__, (), where, violations, seen_models, seen_aliases,
            alias_stack=(*alias_stack, aid), mapping_depths=mapping_depths,
        )
        return
    supertype = getattr(ann, "__supertype__", None)
    if supertype is not None:
        _audit_annotation(
            supertype, (), where, violations, seen_models, seen_aliases,
            alias_stack=alias_stack, mapping_depths=mapping_depths,
        )
        return
    if ann in (Any, object):
        violations.append(f"{where}: forbidden untyped annotation {ann!r}")
        return
    if ann is ImportString:
        violations.append(f"{where}: forbidden ImportString annotation")
        return
    if ann is Json:
        violations.append(f"{where}: forbidden unparameterized pydantic.Json annotation")
        return
    if ann in (SkipValidation, ValidateAs, PlainValidator, WrapValidator, BeforeValidator):
        violations.append(f"{where}: forbidden validation-bypass annotation {ann!r}")
        return
    if ann in _BARE_CONTAINERS or ann in _TYPING_BARE_CONTAINERS:
        violations.append(f"{where}: forbidden unparameterized container {ann!r}")
        return

    origin, args = typing.get_origin(ann), typing.get_args(ann)
    if origin is Annotated:
        _audit_annotation(
            args[0], args[1:], where, violations, seen_models, seen_aliases,
            alias_stack=alias_stack, mapping_depths=mapping_depths,
        )
        return
    if origin is ImportString:
        violations.append(f"{where}: forbidden ImportString annotation {ann!r}")
        return
    if origin is Literal:
        return
    if origin in (typing.Union, types.UnionType):
        for arg in args:
            if arg is not type(None):
                _audit_annotation(
                    arg, (), where, violations, seen_models, seen_aliases,
                    alias_stack=alias_stack, mapping_depths=mapping_depths,
                )
        return
    if origin is not None:
        if origin in _BARE_CONTAINERS and not args:
            violations.append(f"{where}: forbidden unparameterized container {ann!r}")
            return
        if (
            isinstance(origin, typing.TypeAliasType)
            or (isinstance(origin, type) and issubclass(origin, BaseModel))
            or (dataclasses.is_dataclass(origin) and isinstance(origin, type))
            or typing.is_typeddict(origin)
            or (isinstance(origin, type) and issubclass(origin, tuple) and hasattr(origin, "_fields"))
        ):
            _audit_annotation(
                origin, (), f"{where}<origin>", violations, seen_models, seen_aliases,
                alias_stack=alias_stack, mapping_depths=mapping_depths,
            )
        is_mapping = origin in _MAPPING_CONTAINERS
        for idx, arg in enumerate(args):
            if arg is not Ellipsis:
                child_depths = (
                    (*mapping_depths, len(alias_stack))
                    if is_mapping and (idx > 0 or len(args) == 1)
                    else mapping_depths
                )
                _audit_annotation(
                    arg, (), f"{where}[{idx}]", violations, seen_models, seen_aliases,
                    alias_stack=alias_stack, mapping_depths=child_depths,
                )
        return

    if isinstance(ann, type) and issubclass(ann, BaseModel):
        if ann in seen_models:
            return
        seen_models.add(ann)
        if ann.model_config.get("defer_build"):
            violations.append(f"{where}: Pydantic model {ann.__name__} sets defer_build=True is forbidden")
        if getattr(ann, "__pydantic_complete__", False) is not True:
            violations.append(
                f"{where}: Pydantic model {ann.__name__} is incomplete (__pydantic_complete__ is not True)"
            )
        if ann.model_config.get("populate_by_name") or ann.model_config.get("validate_by_name"):
            violations.append(
                f"{where}: Pydantic model {ann.__name__} setting populate_by_name / validate_by_name is forbidden"
            )
        if not issubclass(ann, RootModel) and ann.model_config.get("extra") != "forbid":
            violations.append(f"{where}: Pydantic model {ann.__name__} must set extra='forbid' (got {ann.model_config.get('extra')!r})")
        for fname, finfo in ann.model_fields.items():
            if _is_callable_discriminator(getattr(finfo, "discriminator", None)):
                violations.append(f"{where}.{ann.__name__}.{fname}: forbidden callable Discriminator")
            finfo_va = getattr(finfo, "validation_alias", None)
            if finfo_va is not None and type(finfo_va) is not str:
                violations.append(
                    f"{where}.{ann.__name__}.{fname}: non-str validation_alias ({type(finfo_va).__name__}) is forbidden"
                )
            _audit_annotation(
                finfo.annotation, finfo.metadata, f"{where}.{ann.__name__}.{fname}",
                violations, seen_models, seen_aliases,
                alias_stack=alias_stack, mapping_depths=mapping_depths,
            )
    elif dataclasses.is_dataclass(ann) and isinstance(ann, type) and ann not in seen_models:
        seen_models.add(ann)
        hints = typing.get_type_hints(ann, include_extras=True)
        for f in dataclasses.fields(ann):
            _audit_annotation(
                hints.get(f.name, f.type), (), f"{where}.{ann.__name__}.{f.name}",
                violations, seen_models, seen_aliases,
                alias_stack=alias_stack, mapping_depths=mapping_depths,
            )
    elif typing.is_typeddict(ann) and ann not in seen_models:
        seen_models.add(ann)
        for fname, ftype in typing.get_type_hints(ann, include_extras=True).items():
            _audit_annotation(
                ftype, (), f"{where}.{ann.__name__}.{fname}",
                violations, seen_models, seen_aliases,
                alias_stack=alias_stack, mapping_depths=mapping_depths,
            )
    elif isinstance(ann, type) and issubclass(ann, tuple) and hasattr(ann, "_fields") and ann not in seen_models:
        seen_models.add(ann)
        hints = typing.get_type_hints(ann, include_extras=True)
        for fname in ann._fields:
            if fname not in hints:
                violations.append(f"{where}.{ann.__name__}.{fname}: untyped NamedTuple field")
            else:
                _audit_annotation(
                    hints[fname], (), f"{where}.{ann.__name__}.{fname}",
                    violations, seen_models, seen_aliases,
                    alias_stack=alias_stack, mapping_depths=mapping_depths,
                )


def _norm_schema_validator_repr(sv_repr: str) -> str:
    """Normalize ephemeral per-instance Rust HashMap order and internal dict addresses
    in ``SchemaValidator.__repr__`` while preserving all callable, class, prebuilt
    validator, and literal value pointers."""
    s = re.sub(r'^SchemaValidator\(title="[^"]*", ', "SchemaValidator(", sv_repr)
    s = re.sub(r"config:\s*Py\(\s*0x[0-9a-fA-F]+,?\s*\)", "config: Py(<cfg>)", s)
    s = re.sub(
        r"(expected_py_(?:primitives|dict):\s*Some\(\s*)Py\(\s*0x[0-9a-fA-F]+,?\s*\)",
        r"\1Py(<lut>)",
        s,
    )

    def _sort_map(m: re.Match[str]) -> str:
        prefix = re.sub(r"\s+", " ", m.group(1))
        body = re.sub(r"\s+", " ", m.group(2))
        items = sorted(re.sub(r"^\s+|\s+$", "", p) for p in body.split(",") if re.search(r"\S", p))
        return f"{prefix}{{" + ", ".join(items) + "}"

    s = re.sub(r"(NoAliases\(\s*)\{([^{}]*)\}", _sort_map, s)
    s = re.sub(r"(expected_(?:str|int|bool):\s*Some\(\s*)\{([^{}]*)\}", _sort_map, s)
    return s


def _audit_type_adapter_validator(ta: Any, where: str, violations: list[str]) -> bool:
    """Verify ``ta.core_schema`` is a materialized exact ``dict`` and ``ta.validator``
    is an exact ``SchemaValidator`` matching ``ta.core_schema``."""
    cs = getattr(ta, "core_schema", None)
    if type(cs) is not dict:
        violations.append(f"{where}: non-dict TypeAdapter.core_schema ({_qualname(type(cs))}) is forbidden")
        val = getattr(ta, "validator", None)
        if type(val) is not SchemaValidator:
            violations.append(
                f"{where}: TypeAdapter.validator must be exact SchemaValidator (got {_qualname(type(val))})"
            )
        return False
    val = getattr(ta, "validator", None)
    if type(val) is not SchemaValidator:
        violations.append(
            f"{where}: TypeAdapter.validator must be exact SchemaValidator (got {_qualname(type(val))})"
        )
        return True
    if getattr(ta, "core_config", None) is not None:
        violations.append(f"{where}: TypeAdapter.core_config must be None (got {ta.core_config!r})")
    try:
        fresh_sv = SchemaValidator(cs)
    except Exception as exc:
        violations.append(f"{where}: failed to compile SchemaValidator from TypeAdapter.core_schema: {exc!r}")
        return True
    if _norm_schema_validator_repr(repr(val)) != _norm_schema_validator_repr(repr(fresh_sv)):
        violations.append(f"{where}: TypeAdapter.validator diverges from audited TypeAdapter.core_schema")
    return True


def _audit_model_validator(
    cls: type[BaseModel],
    where: str,
    violations: list[str],
    seen_validated_models: set[type[Any]],
) -> None:
    if cls in seen_validated_models:
        return
    seen_validated_models.add(cls)
    if cls.model_config.get("defer_build"):
        violations.append(f"{where}: Pydantic model {cls.__name__} sets defer_build=True is forbidden")
    if getattr(cls, "__pydantic_complete__", False) is not True:
        violations.append(
            f"{where}: Pydantic model {cls.__name__} is incomplete (__pydantic_complete__ is not True)"
        )
        return
    mcs = getattr(cls, "__pydantic_core_schema__", None)
    if type(mcs) is not dict:
        violations.append(
            f"{where}: Pydantic model {cls.__name__}.__pydantic_core_schema__ must be exact dict "
            f"(got {_qualname(type(mcs))})"
        )
        return
    mval = getattr(cls, "__pydantic_validator__", None)
    if type(mval) is not SchemaValidator:
        violations.append(
            f"{where}: Pydantic model {cls.__name__}.__pydantic_validator__ must be exact SchemaValidator "
            f"(got {_qualname(type(mval))})"
        )
        return
    try:
        fresh_msv = SchemaValidator(mcs, _use_prebuilt=False)
    except Exception as exc:
        violations.append(
            f"{where}: failed to compile SchemaValidator for {cls.__name__}.__pydantic_core_schema__: {exc!r}"
        )
        return
    if _norm_schema_validator_repr(repr(mval)) != _norm_schema_validator_repr(repr(fresh_msv)):
        violations.append(
            f"{where}: Pydantic model {cls.__name__}.__pydantic_validator__ diverges from __pydantic_core_schema__"
        )
    _audit_core_schema(
        mcs,
        f"{where}.__pydantic_core_schema__",
        violations,
        seen_validated_models=seen_validated_models,
    )


def _has_forbidden_model_hooks(schema: dict[str, Any]) -> str | None:
    if schema.get("custom_init"):
        return "custom __init__ (custom_init=True)"
    if schema.get("post_init"):
        return f"custom model_post_init ({schema.get('post_init')!r})"
    cls = schema.get("cls")
    if not (isinstance(cls, type) and issubclass(cls, BaseModel)):
        return f"non-BaseModel class ({_qualname(cls)})"
    if cls.__new__ is not BaseModel.__new__:
        return "custom __new__"
    if cls.__setattr__ is not BaseModel.__setattr__:
        return "custom __setattr__"
    return None


def _audit_core_schema_metadata(schema: dict[str, Any], stype: Any, where: str, violations: list[str]) -> None:
    md = schema.get("metadata")
    if not isinstance(md, dict):
        return
    base_js_fn = BaseModel.__get_pydantic_json_schema__.__func__
    for js_fn in md.get("pydantic_js_functions") or ():
        is_base_model_js = getattr(js_fn, "__func__", None) is base_js_fn
        is_enum_js = (
            stype == "enum"
            and bool(_ENUM_JS_SCHEMA_CODES)
            and getattr(js_fn, "__code__", None) in _ENUM_JS_SCHEMA_CODES
            and getattr(js_fn, "__module__", None) == GenerateSchema.__module__
            and getattr(js_fn, "__qualname__", None) == "GenerateSchema._enum_schema.<locals>.get_json_schema"
        )
        if not (is_base_model_js or is_enum_js):
            violations.append(f"{where}: custom pydantic_js_functions override ({_qualname(js_fn)}) is forbidden")
    for js_key in ("pydantic_js_annotation_functions", "pydantic_js_extra", "pydantic_js_updates"):
        if md.get(js_key):
            violations.append(f"{where}: custom {js_key} override is forbidden")


def _audit_core_schema(
    schema: Any,
    where: str,
    violations: list[str],
    *,
    allowed_is_instance_types: frozenset[str] = frozenset(),
    defs: dict[str, Any] | None = None,
    ref_stack: tuple[str, ...] = (),
    dict_depths: tuple[int, ...] = (),
    visited_refs: set[str] | None = None,
    parent_model_forbids_extra: bool = False,
    seen_validated_models: set[type[Any]] | None = None,
) -> None:
    """Walk Pydantic v2 core schema against closed-positive ``ALLOWED_CORE_SCHEMA_TYPES``,
    flagging unallowlisted schema types, ``MockCoreSchema``/non-dict mappings,
    ``custom_init=True``, callable ``tagged-union`` discriminators, ``Enum._missing_``
    overrides, ``populate_by_name``/``validate_by_name``, validator divergence, ``any``,
    plain/wrap/before validators, unallowlisted ``is-instance``, bare containers,
    standalone/permissive ``model-fields``, ``ValidateAs``/``json-or-python`` transforms,
    custom JSON-schema overrides, ``import_string``, recursive dict cycles, and
    structured types without ``extra='forbid'``."""
    if isinstance(schema, MockCoreSchema) or (isinstance(schema, Mapping) and type(schema) is not dict):
        violations.append(
            f"{where}: non-dict or deferred Pydantic core schema ({_qualname(type(schema))}) is forbidden"
        )
        return
    if type(schema) is dict:
        if seen_validated_models is None:
            seen_validated_models = set()
        stype = schema.get("type")
        if stype == "definitions":
            _audit_core_schema_metadata(schema, stype, where, violations)
            merged_defs = dict(defs or {})
            raw_defs = schema.get("definitions") or ()
            for d in raw_defs:
                if type(d) is dict and isinstance(d.get("ref"), str):
                    merged_defs[d["ref"]] = d
            local_visited = set() if visited_refs is None else visited_refs
            _audit_core_schema(
                schema.get("schema"), f"{where}.schema", violations,
                allowed_is_instance_types=allowed_is_instance_types,
                defs=merged_defs, ref_stack=ref_stack, dict_depths=dict_depths,
                visited_refs=local_visited, seen_validated_models=seen_validated_models,
            )
            for idx, d in enumerate(raw_defs):
                ref = d.get("ref") if type(d) is dict else None
                if not isinstance(ref, str) or ref not in local_visited:
                    _audit_core_schema(
                        d, f"{where}.definitions[{idx}]", violations,
                        allowed_is_instance_types=allowed_is_instance_types,
                        defs=merged_defs, ref_stack=ref_stack, dict_depths=dict_depths,
                        visited_refs=local_visited, seen_validated_models=seen_validated_models,
                    )
            return
        if stype == "definition-ref":
            _audit_core_schema_metadata(schema, stype, where, violations)
            ref = schema.get("schema_ref")
            if isinstance(ref, str) and defs and ref in defs:
                if ref in ref_stack:
                    idx = ref_stack.index(ref)
                    if any(d > idx for d in dict_depths):
                        violations.append(
                            f"{where}: forbidden recursive dict core schema via {ref!r} "
                            f"permits arbitrary nested JSON objects"
                        )
                    return
                if visited_refs is not None and not dict_depths and ref in visited_refs:
                    return
                if visited_refs is not None:
                    visited_refs.add(ref)
                _audit_core_schema(
                    defs[ref], f"{where}->{ref}", violations,
                    allowed_is_instance_types=allowed_is_instance_types,
                    defs=defs, ref_stack=(*ref_stack, ref), dict_depths=dict_depths,
                    visited_refs=visited_refs, seen_validated_models=seen_validated_models,
                )
            else:
                violations.append(f"{where}: dangling Pydantic core schema definition-ref {ref!r}")
            return

        if stype is not None and stype not in ALLOWED_CORE_SCHEMA_TYPES:
            violations.append(f"{where}: unallowlisted Pydantic core schema type {stype!r}")

        model_forbids_child = False
        skip_function_recurse = False
        if stype == "model":
            bad_hook = _has_forbidden_model_hooks(schema)
            if bad_hook is not None:
                violations.append(
                    f"{where}: Pydantic model {_qualname(schema.get('cls'))} "
                    f"with {bad_hook} is forbidden"
                )
            model_cfg = schema.get("config") or {}
            if model_cfg.get("populate_by_name") or model_cfg.get("validate_by_name"):
                violations.append(
                    f"{where}: Pydantic model {_qualname(schema.get('cls'))} "
                    f"setting populate_by_name / validate_by_name is forbidden"
                )
            model_cls = schema.get("cls")
            if isinstance(model_cls, type) and issubclass(model_cls, BaseModel):
                _audit_model_validator(model_cls, where, violations, seen_validated_models)
        if stype == "tagged-union" and callable(schema.get("discriminator")):
            violations.append(f"{where}: forbidden callable discriminator in tagged-union core schema")

        if stype == "any":
            violations.append(f"{where}: Pydantic core schema allows untyped 'any'")
        elif stype in {"function-plain", "function-wrap", "function-before"}:
            violations.append(f"{where}: forbidden Pydantic core validator {stype!r}")
        elif stype in {"json-or-python", "lax-or-strict", "chain"}:
            violations.append(f"{where}: forbidden Pydantic core schema transform {stype!r}")
        elif stype in {"callable", "is-subclass", "generator", "arguments", "arguments-v3", "call"}:
            violations.append(f"{where}: forbidden opaque Pydantic core schema {stype!r}")
        elif stype == "is-instance":
            cls_name = _qualname(schema.get("cls"))
            if cls_name not in allowed_is_instance_types:
                violations.append(f"{where}: forbidden Pydantic core schema 'is-instance' ({cls_name})")
        elif stype == "enum":
            if not _is_safe_stdlib_enum(schema):
                violations.append(
                    f"{where}: Pydantic enum core schema ({_qualname(schema.get('cls'))}) "
                    f"must be a stdlib Enum with unmodified _missing_ and primitive member values"
                )
        elif stype == "literal":
            if not _is_safe_literal_schema(schema):
                violations.append(
                    f"{where}: Pydantic literal core schema expected values must be exact primitives "
                    f"or safe stdlib Enum members"
                )
        elif stype == "default":
            on_error = schema.get("on_error")
            if on_error not in (None, "raise"):
                violations.append(f"{where}: Pydantic default core schema forbids on_error={on_error!r}")
            if schema.get("default_factory_takes_data") is True:
                violations.append(f"{where}: Pydantic default core schema forbids default_factory_takes_data=True")
            if "default_factory" in schema and schema["default_factory"] is not list:
                violations.append(
                    f"{where}: Pydantic default core schema only allows default_factory=list "
                    f"(got {_qualname(schema['default_factory'])})"
                )
        elif stype == "model-field":
            va = schema.get("validation_alias")
            if va is not None and type(va) is not str:
                violations.append(f"{where}: non-str validation_alias ({va!r}) on model-field core schema is forbidden")
        elif stype == "function-after":
            fn_after_block = schema.get("function")
            if (
                not isinstance(fn_after_block, dict)
                or fn_after_block.get("type") not in {"no-info", "with-info"}
                or not (set(fn_after_block.keys()) <= {"type", "function"})
                or not callable(fn_after_block.get("function"))
            ):
                violations.append(f"{where}: invalid function-after validator block {fn_after_block!r}")
            else:
                skip_function_recurse = True
        elif stype == "json" and schema.get("schema") is None:
            violations.append(f"{where}: Pydantic 'json' core schema without inner schema permits arbitrary JSON")
        elif stype == "dict":
            if schema.get("keys_schema") is None:
                violations.append(f"{where}: bare Pydantic 'dict' core schema missing keys_schema")
            if schema.get("values_schema") is None:
                violations.append(f"{where}: bare Pydantic 'dict' core schema missing values_schema")
        elif stype in {"list", "set", "frozenset"}:
            if schema.get("items_schema") is None:
                violations.append(f"{where}: bare Pydantic {stype!r} core schema missing items_schema")
        elif stype == "model-fields":
            mf_extra = schema.get("extra_behavior")
            if mf_extra is not None and mf_extra != "forbid":
                violations.append(
                    f"{where}: Pydantic model-fields core schema must forbid extra fields (got {mf_extra!r})"
                )
            elif not parent_model_forbids_extra and mf_extra != "forbid":
                violations.append(
                    f"{where}: standalone Pydantic model-fields core schema must forbid extra fields (got {mf_extra!r})"
                )
        elif stype == "model" and schema.get("root_model") is not True:
            cfg_extra = (schema.get("config") or {}).get("extra_fields_behavior")
            top_extra = schema.get("extra_behavior")
            if cfg_extra != "forbid" or top_extra not in (None, "forbid"):
                violations.append(
                    f"{where}: Pydantic model core schema must set config.extra_fields_behavior='forbid' "
                    f"(got config={cfg_extra!r}, extra_behavior={top_extra!r})"
                )
            else:
                model_forbids_child = True
        elif stype in {"typed-dict", "dataclass"}:
            extra = schema.get("extra_behavior") or (schema.get("config") or {}).get("extra_fields_behavior")
            if extra != "forbid":
                violations.append(f"{where}: Pydantic {stype} core schema must forbid extra fields (got {extra!r})")
            else:
                model_forbids_child = True

        fn_block = schema.get("function")
        if isinstance(fn_block, dict):
            fn = fn_block.get("function")
            if callable(fn) and _qualname(fn).endswith("import_string"):
                violations.append(f"{where}: Pydantic core schema uses import_string")

        ser = schema.get("serialization")
        if isinstance(ser, dict):
            ser_fn = ser.get("function")
            if isinstance(ser_fn, dict):
                ser_fn = ser_fn.get("function")
            if callable(ser_fn) and "ValidateAs" in _qualname(ser_fn):
                violations.append(f"{where}: Pydantic core schema uses forbidden ValidateAs")

        _audit_core_schema_metadata(schema, stype, where, violations)

        for k, v in schema.items():
            if k == "serialization" or (skip_function_recurse and k == "function"):
                continue
            child_dict_depths = (
                (*dict_depths, len(ref_stack))
                if stype == "dict" and k == "values_schema"
                else dict_depths
            )
            _audit_core_schema(
                v, f"{where}.{k}", violations,
                allowed_is_instance_types=allowed_is_instance_types,
                defs=defs, ref_stack=ref_stack, dict_depths=child_dict_depths,
                visited_refs=visited_refs,
                parent_model_forbids_extra=(model_forbids_child and k == "schema"),
                seen_validated_models=seen_validated_models,
            )
    elif isinstance(schema, (list, tuple)):
        for idx, item in enumerate(schema):
            _audit_core_schema(
                item, f"{where}[{idx}]", violations,
                allowed_is_instance_types=allowed_is_instance_types,
                defs=defs, ref_stack=ref_stack, dict_depths=dict_depths,
                visited_refs=visited_refs,
                seen_validated_models=seen_validated_models,
            )


def _core_schema_contains_free_text(
    schema: Any,
    defs: dict[str, Any] | None = None,
    seen_refs: set[str] | None = None,
    *,
    parent_model_forbids_extra: bool = False,
) -> bool:
    """Closed-positive check: returns ``False`` ONLY when a Pydantic v2 core schema
    recursively resolves exclusively to closed non-free-text scalars."""
    if not isinstance(schema, dict):
        return True
    stype = schema.get("type")
    if stype in _CLOSED_NON_FREE_TEXT_SCALARS:
        return False
    if stype == "enum":
        return not _is_safe_stdlib_enum(schema)
    if stype == "literal":
        return not _is_safe_literal_schema(schema)
    if stype == "definitions":
        merged = dict(defs or {})
        for d in schema.get("definitions") or ():
            if isinstance(d, dict) and "ref" in d:
                merged[d["ref"]] = d
        return _core_schema_contains_free_text(schema.get("schema"), merged, seen_refs)
    if stype == "definition-ref":
        ref = schema.get("schema_ref")
        visited = set() if seen_refs is None else seen_refs
        if not isinstance(ref, str) or not defs or ref not in defs:
            return True
        if ref in visited:
            return False
        return _core_schema_contains_free_text(defs[ref], defs, visited | {ref})
    if stype == "default":
        if schema.get("on_error") not in (None, "raise"):
            return True
        if schema.get("default_factory_takes_data") is True:
            return True
        if "default_factory" in schema and schema["default_factory"] is not list:
            return True
        return _core_schema_contains_free_text(schema.get("schema"), defs, seen_refs)
    if stype in {"nullable", "function-after"}:
        return _core_schema_contains_free_text(schema.get("schema"), defs, seen_refs)
    if stype in {"union", "tagged-union"}:
        if stype == "tagged-union" and callable(schema.get("discriminator")):
            return True
        choices = schema.get("choices")
        if isinstance(choices, dict):
            return not choices or any(_core_schema_contains_free_text(v, defs, seen_refs) for v in choices.values())
        if isinstance(choices, list):
            return not choices or any(
                _core_schema_contains_free_text(c[0] if isinstance(c, tuple) else c, defs, seen_refs)
                for c in choices
            )
        return True
    if stype in {"list", "set", "frozenset"}:
        items = schema.get("items_schema")
        if items is None:
            return True
        return _core_schema_contains_free_text(items, defs, seen_refs)
    if stype == "tuple":
        items = schema.get("items_schema")
        if not isinstance(items, list) or not items:
            return True
        return any(_core_schema_contains_free_text(it, defs, seen_refs) for it in items)
    if stype == "dict":
        keys_s = schema.get("keys_schema")
        vals_s = schema.get("values_schema")
        if keys_s is None or vals_s is None:
            return True
        return (
            _core_schema_contains_free_text(keys_s, defs, seen_refs)
            or _core_schema_contains_free_text(vals_s, defs, seen_refs)
        )
    if stype == "model":
        if _has_forbidden_model_hooks(schema) is not None:
            return True
        forbids_child = False
        if schema.get("root_model") is not True:
            cfg_extra = (schema.get("config") or {}).get("extra_fields_behavior")
            top_extra = schema.get("extra_behavior")
            if cfg_extra != "forbid" or top_extra not in (None, "forbid"):
                return True
            forbids_child = True
        return _core_schema_contains_free_text(
            schema.get("schema"), defs, seen_refs, parent_model_forbids_extra=forbids_child
        )
    if stype == "model-fields":
        mf_extra = schema.get("extra_behavior")
        if mf_extra is not None and mf_extra != "forbid":
            return True
        if not parent_model_forbids_extra and mf_extra != "forbid":
            return True
        fields = schema.get("fields")
        if not isinstance(fields, dict):
            return True
        return any(_core_schema_contains_free_text(f, defs, seen_refs) for f in fields.values())
    if stype == "model-field":
        va = schema.get("validation_alias")
        if va is not None and type(va) is not str:
            return True
        return _core_schema_contains_free_text(schema.get("schema"), defs, seen_refs)
    return True


def _audit_openapi_schema_node(
    node: Any,
    components: dict[str, Any],
    where: str,
    violations: list[str],
    seen_refs: set[str],
    local_defs: dict[str, Any] | None = None,
    *,
    ref_stack: tuple[str, ...] = (),
    addl_depths: tuple[int, ...] = (),
) -> None:
    """Recursively audit an OpenAPI 3.1 / JSON Schema 2020-12 request schema node."""
    if node is True:
        violations.append(f"{where}: boolean 'true' OpenAPI schema permits arbitrary JSON")
        return
    if node is False:
        return
    if not isinstance(node, dict):
        violations.append(f"{where}: unexpected non-dict OpenAPI schema {node!r}")
        return

    merged_defs = dict(local_defs or {})
    if isinstance(node.get("$defs"), dict):
        merged_defs.update(node["$defs"])
        for dname, dschema in node["$defs"].items():
            def_key = f"$defs:{id(dschema)}"
            if def_key not in seen_refs:
                seen_refs.add(def_key)
                _audit_openapi_schema_node(
                    dschema, components, f"{where}.$defs.{dname}", violations, seen_refs, merged_defs,
                    ref_stack=(*ref_stack, def_key), addl_depths=addl_depths,
                )

    for kw in sorted(_FORBIDDEN_OPENAPI_KEYWORDS & node.keys()):
        violations.append(f"{where}: OpenAPI {kw} is forbidden")

    if not (_OPENAPI_CONSTRAINT_KEYS & node.keys()):
        violations.append(f"{where}: untyped OpenAPI schema without type/ref/combinator permits arbitrary JSON")
        return

    if "$ref" in node:
        ref = node["$ref"]
        if not isinstance(ref, str):
            violations.append(f"{where}: non-string OpenAPI $ref {ref!r}")
        elif ref.startswith("#/components/schemas/"):
            name = ref[len("#/components/schemas/"):]
            if name not in components:
                violations.append(f"{where}: dangling OpenAPI $ref {ref!r}")
            else:
                comp_key = f"components:{name}"
                if comp_key in ref_stack:
                    idx = ref_stack.index(comp_key)
                    if any(d > idx for d in addl_depths):
                        violations.append(
                            f"{where}: forbidden recursive OpenAPI additionalProperties cycle via {ref!r}"
                        )
                elif addl_depths or comp_key not in seen_refs:
                    seen_refs.add(comp_key)
                    _audit_openapi_schema_node(
                        components[name], components, f"components.schemas.{name}", violations, seen_refs, merged_defs,
                        ref_stack=(*ref_stack, comp_key), addl_depths=addl_depths,
                    )
        elif ref.startswith("#/$defs/"):
            name = ref[len("#/$defs/"):]
            if name not in merged_defs:
                violations.append(f"{where}: dangling local OpenAPI $ref {ref!r}")
            else:
                def_key = f"$defs:{id(merged_defs[name])}"
                if def_key in ref_stack:
                    idx = ref_stack.index(def_key)
                    if any(d > idx for d in addl_depths):
                        violations.append(
                            f"{where}: forbidden recursive OpenAPI additionalProperties cycle via {ref!r}"
                        )
                elif addl_depths or def_key not in seen_refs:
                    seen_refs.add(def_key)
                    _audit_openapi_schema_node(
                        merged_defs[name], components, f"{where}.$defs.{name}", violations, seen_refs, merged_defs,
                        ref_stack=(*ref_stack, def_key), addl_depths=addl_depths,
                    )
        else:
            violations.append(f"{where}: forbidden external or non-schema OpenAPI $ref {ref!r}")

    addl = node.get("additionalProperties")
    if addl is True:
        violations.append(f"{where}: OpenAPI additionalProperties=true is forbidden")
    elif addl is not None and addl is not False:
        _audit_openapi_schema_node(
            addl, components, f"{where}.additionalProperties", violations, seen_refs, merged_defs,
            ref_stack=ref_stack, addl_depths=(*addl_depths, len(ref_stack)),
        )

    uneval = node.get("unevaluatedProperties")
    if uneval is True:
        violations.append(f"{where}: OpenAPI unevaluatedProperties=true is forbidden")
    elif uneval is not None and uneval is not False:
        _audit_openapi_schema_node(
            uneval, components, f"{where}.unevaluatedProperties", violations, seen_refs, merged_defs,
            ref_stack=ref_stack, addl_depths=(*addl_depths, len(ref_stack)),
        )

    uneval_items = node.get("unevaluatedItems")
    if uneval_items is True:
        violations.append(f"{where}: OpenAPI unevaluatedItems=true is forbidden")
    elif uneval_items is not None and uneval_items is not False:
        _audit_openapi_schema_node(
            uneval_items, components, f"{where}.unevaluatedItems", violations, seen_refs, merged_defs,
            ref_stack=ref_stack, addl_depths=addl_depths,
        )

    if "contentMediaType" in node:
        cs = node.get("contentSchema")
        if cs is None or isinstance(cs, bool):
            violations.append(f"{where}: OpenAPI contentMediaType requires a non-boolean contentSchema")

    content_schema = node.get("contentSchema")
    if content_schema is True:
        violations.append(f"{where}: OpenAPI contentSchema=true is forbidden")
    elif content_schema is not None and content_schema is not False:
        _audit_openapi_schema_node(
            content_schema, components, f"{where}.contentSchema", violations, seen_refs, merged_defs,
            ref_stack=ref_stack, addl_depths=addl_depths,
        )

    node_types: set[str] = set()
    if "type" in node:
        raw_type = node["type"]
        if isinstance(raw_type, str):
            if raw_type not in _ALLOWED_OPENAPI_TYPES:
                violations.append(f"{where}: invalid OpenAPI type {raw_type!r}")
            else:
                node_types = {raw_type}
        elif isinstance(raw_type, list):
            if not raw_type or not all(isinstance(t, str) and t in _ALLOWED_OPENAPI_TYPES for t in raw_type):
                violations.append(f"{where}: invalid OpenAPI type list {raw_type!r}")
            else:
                node_types = set(raw_type)
        else:
            violations.append(f"{where}: invalid non-string OpenAPI type {raw_type!r}")

    if "object" in node_types:
        if "properties" not in node and "additionalProperties" not in node:
            violations.append(f"{where}: untyped OpenAPI object schema without properties")
        elif "properties" in node and node.get("additionalProperties") is not False:
            violations.append(f"{where}: OpenAPI object schema with properties must set additionalProperties=false")
        elif node.get("additionalProperties") is not False:
            violations.append(
                f"{where}: OpenAPI object schema must set additionalProperties=false "
                f"(got {node.get('additionalProperties')!r})"
            )

    if "properties" in node:
        if "object" not in node_types and node.get("additionalProperties") is not False:
            violations.append(f"{where}: OpenAPI schema with properties must set additionalProperties=false")
        if not isinstance(node["properties"], dict):
            violations.append(f"{where}: OpenAPI properties must be a dict (got {type(node['properties']).__name__})")
        else:
            for prop_name, prop_schema in node["properties"].items():
                _audit_openapi_schema_node(
                    prop_schema, components, f"{where}.properties.{prop_name}", violations, seen_refs, merged_defs,
                    ref_stack=ref_stack, addl_depths=addl_depths,
                )

    if "array" in node_types and "items" not in node and "prefixItems" not in node:
        violations.append(f"{where}: untyped OpenAPI array schema without items")
    if "prefixItems" in node and node.get("items") is not False:
        violations.append(f"{where}: OpenAPI prefixItems without items=false permits arbitrary trailing elements")
    if "items" in node and node["items"] is not False:
        _audit_openapi_schema_node(
            node["items"], components, f"{where}.items", violations, seen_refs, merged_defs,
            ref_stack=ref_stack, addl_depths=addl_depths,
        )
    for idx, pitem in enumerate(node.get("prefixItems") or ()):
        _audit_openapi_schema_node(
            pitem, components, f"{where}.prefixItems[{idx}]", violations, seen_refs, merged_defs,
            ref_stack=ref_stack, addl_depths=addl_depths,
        )

    if "enum" in node and not (isinstance(node["enum"], list) and len(node["enum"]) > 0):
        violations.append(f"{where}: OpenAPI enum must be a non-empty list")

    for combiner in ("anyOf", "oneOf", "allOf"):
        if combiner in node:
            branches = node[combiner]
            if not isinstance(branches, list) or len(branches) == 0:
                violations.append(f"{where}: OpenAPI {combiner} must be a non-empty list")
            else:
                for idx, branch in enumerate(branches):
                    _audit_openapi_schema_node(
                        branch, components, f"{where}.{combiner}[{idx}]", violations, seen_refs, merged_defs,
                        ref_stack=ref_stack, addl_depths=addl_depths,
                    )


def _audit_openapi_document(
    openapi: Any,
    label: str,
    expected_openapi_keys: set[RouteKey],
    expected_openapi_body_keys: set[RouteKey],
    allowed_media_types: frozenset[str],
    violations: list[str],
) -> None:
    if not isinstance(openapi, dict) or not isinstance(openapi.get("paths"), dict):
        violations.append(f"{label} did not return a dict with 'paths'")
        return

    if openapi.get("webhooks"):
        violations.append(f"{label}: top-level OpenAPI webhooks must be empty")

    paths_doc = openapi["paths"]
    for method, path in sorted(expected_openapi_keys):
        path_item = paths_doc.get(path)
        op = path_item.get(method.lower()) if isinstance(path_item, dict) else None
        if not isinstance(op, dict):
            violations.append(f"{method} {path}: typed route missing from {label}['paths']")
        elif (method, path) in expected_openapi_body_keys and not isinstance(op.get("requestBody"), dict):
            violations.append(f"{method} {path}: typed route with Body() missing requestBody in {label}")

    expected_paths = {p for _, p in expected_openapi_keys}
    components = openapi.get("components", {}).get("schemas", {})
    seen_refs: set[str] = set()
    for path, ops in paths_doc.items():
        if path not in expected_paths:
            violations.append(f"{label}: phantom OpenAPI path {path!r} not mounted on app")
        if not isinstance(ops, dict):
            violations.append(f"{label}: non-dict PathItem at {path!r}")
            continue
        if ops.get("parameters"):
            violations.append(f"{label}: PathItem-level parameters forbidden at {path!r}")
        if "$ref" in ops:
            violations.append(f"{label}: PathItem-level $ref forbidden at {path!r}")
        for method, op in ops.items():
            if method.lower() not in _OPENAPI_HTTP_METHODS:
                continue
            if (method.upper(), path) not in expected_openapi_keys:
                violations.append(f"{label}: phantom OpenAPI operation {method.upper()} {path}")
            if not isinstance(op, dict):
                continue
            op_prefix = f"{label} {method.upper()} {path}"
            if op.get("callbacks"):
                violations.append(f"{op_prefix}: OpenAPI callbacks are forbidden")
            if isinstance(op.get("requestBody"), dict):
                content = op["requestBody"].get("content")
                if not isinstance(content, dict) or not content:
                    violations.append(f"{op_prefix}.requestBody: empty or non-dict content")
                else:
                    for mt, spec in content.items():
                        if mt not in allowed_media_types:
                            violations.append(f"{op_prefix}.requestBody[{mt}]: unallowlisted media type")
                        if not isinstance(spec, dict) or "schema" not in spec:
                            violations.append(f"{op_prefix}.requestBody[{mt}]: missing OpenAPI schema")
                        else:
                            _audit_openapi_schema_node(
                                spec["schema"], components, f"{op_prefix}.requestBody[{mt}]", violations, seen_refs
                            )
            for param in op.get("parameters", []):
                if not isinstance(param, dict):
                    continue
                pname = param.get("name", "?")
                if "schema" in param:
                    _audit_openapi_schema_node(
                        param["schema"], components, f"{op_prefix}.param[{pname}]", violations, seen_refs
                    )
                elif isinstance(param.get("content"), dict) and param["content"]:
                    for mt, spec in param["content"].items():
                        if not isinstance(spec, dict) or "schema" not in spec:
                            violations.append(f"{op_prefix}.param[{pname}].content[{mt}]: missing OpenAPI schema")
                        else:
                            _audit_openapi_schema_node(
                                spec["schema"], components, f"{op_prefix}.param[{pname}].content[{mt}]",
                                violations, seen_refs,
                            )
                else:
                    violations.append(f"{op_prefix}.param[{pname}]: parameter missing OpenAPI schema")


def _is_typed_api_route(route: Any) -> bool:
    orig = _unwrap_route(route)
    return (
        type(route) in (APIRoute, _EffectiveRouteContext)
        and type(orig) is APIRoute
        and getattr(route, "dependant", None) is not None
    )


def _count_tree_body_params(dep: Any) -> int:
    if dep is None:
        return 0
    return len(dep.body_params) + sum(_count_tree_body_params(sub) for sub in dep.dependencies)


def audit_route_schemas(
    app: FastAPI,
    *,
    member_surface_routes: frozenset[RouteKey] = MEMBER_SURFACE_ROUTES,
    audited_raw_request_routes: frozenset[RouteKey] = AUDITED_RAW_REQUEST_ROUTES,
    audited_raw_request_deps: Sequence[Any] = AUDITED_RAW_REQUEST_DEPENDENCIES,
    allowlisted_member_str_params: frozenset[tuple[str, str, str, str]] = ALLOWLISTED_MEMBER_STR_PARAMS,
    allowlisted_schema_hidden_routes: frozenset[RouteKey] = ALLOWLISTED_SCHEMA_HIDDEN_ROUTES,
    allowed_request_media_types: frozenset[str] = _ALLOWED_REQUEST_MEDIA_TYPES,
    expected_console_dist: Any = _UNSET,
) -> list[str]:
    """Audit Pydantic v2 models, route/dependency parameters, raw ``Request``
    surfaces, member-surface free-text params, and OpenAPI request schemas."""
    violations: list[str] = []
    if type(app.router.routes) is not list:
        violations.append(
            f"app.router.routes must be exact list (got {_qualname(type(app.router.routes))})"
        )
    seen_models: set[type[Any]] = set()
    seen_validated_models: set[type[Any]] = set()
    seen_aliases: set[int] = set()
    observed_raw_routes: set[RouteKey] = set()
    observed_hidden_routes: set[RouteKey] = set()
    expected_openapi_keys: set[RouteKey] = set()
    expected_openapi_body_keys: set[RouteKey] = set()
    console_dist = _resolve_console_dist(app, expected_console_dist)

    for full_path, route in iter_effective_routes(app):
        orig = _unwrap_route(route)
        keys = _route_keys(full_path, route)
        if not _is_typed_api_route(route):
            if _is_framework_docs_route(app, full_path, route):
                continue
            if _is_console_assets_mount(orig, console_dist):
                continue
            for key in keys:
                violations.append(
                    f"{key[0]} {key[1]}: non-APIRoute ({type(orig).__name__}) bypasses typed schema layer"
                )
            continue

        if not _is_stock_api_route_app(orig, app):
            for key in keys:
                violations.append(f"{key[0]} {key[1]}: tampered APIRoute.app ASGI callable")
        _audit_route_override_provider(app, full_path, route, violations)

        dep = route.dependant
        total_body = _count_tree_body_params(dep)
        is_console_spa = _is_console_spa_route(route, console_dist)
        in_schema = bool(getattr(route, "include_in_schema", True)) and bool(getattr(orig, "include_in_schema", True))

        if total_body > 1 or getattr(route, "_embed_body_fields", False) or getattr(orig, "_embed_body_fields", False):
            for key in keys:
                violations.append(
                    f"{key[0]} {key[1]}: multi-Body() or embedded Body() creates an unguarded outer JSON object"
                )

        def _audit_dep(d: Any, route_key: RouteKey, is_root: bool, dep_label: str) -> None:
            for list_attr in (
                "dependencies", "body_params", "query_params",
                "header_params", "cookie_params", "path_params",
            ):
                list_val = getattr(d, list_attr, None)
                if type(list_val) is not list:
                    violations.append(
                        f"{route_key[0]} {route_key[1]} ({dep_label}): dependant.{list_attr} "
                        f"must be exact list (got {_qualname(type(list_val))})"
                    )
            raw_param = d.request_param_name or d.http_connection_param_name or d.websocket_param_name
            if raw_param:
                if is_root:
                    observed_raw_routes.add(route_key)
                    if route_key not in audited_raw_request_routes:
                        violations.append(
                            f"{route_key[0]} {route_key[1]}: unallowlisted raw Request parameter {raw_param!r}"
                        )
                elif not any(d.call is allowed for allowed in audited_raw_request_deps):
                    violations.append(
                        f"{route_key[0]} {route_key[1]}: dependency {_qualname(d.call)} declares "
                        f"unallowlisted raw Request param {raw_param!r}"
                    )

            if len(d.body_params) > 1:
                violations.append(
                    f"{route_key[0]} {route_key[1]} ({dep_label}): multiple Body() parameters "
                    f"{[p.name for p in d.body_params]!r} are forbidden"
                )

            for kind, params in (
                ("body", d.body_params), ("query", d.query_params),
                ("header", d.header_params), ("cookie", d.cookie_params), ("path", d.path_params),
            ):
                for p in params:
                    loc = f"{route_key[0]} {route_key[1]} ({dep_label} {kind}:{p.name})"
                    if kind == "body" and getattr(p.field_info, "embed", False):
                        violations.append(f"{loc}: Body(embed=True) creates an unguarded outer JSON object")
                    if getattr(p.field_info, "include_in_schema", True) is not True:
                        violations.append(
                            f"{loc}: include_in_schema=False on {kind} parameter hides wire input from OpenAPI"
                        )
                    if _is_callable_discriminator(getattr(p.field_info, "discriminator", None)):
                        violations.append(f"{loc}: forbidden callable Discriminator")
                    p_va = getattr(p.field_info, "validation_alias", None)
                    if p_va is not None and type(p_va) is not str:
                        violations.append(f"{loc}: non-str validation_alias ({type(p_va).__name__}) is forbidden")
                    _audit_annotation(
                        p.field_info.annotation, p.field_info.metadata, loc, violations, seen_models, seen_aliases
                    )
                    ta = getattr(p, "_type_adapter", None)
                    if ta is None:
                        violations.append(f"{loc}: missing Pydantic TypeAdapter")
                    else:
                        if _audit_type_adapter_validator(ta, loc, violations):
                            _audit_core_schema(
                                ta.core_schema, loc, violations,
                                seen_validated_models=seen_validated_models,
                            )
                    if (
                        route_key in member_surface_routes
                        and kind in {"query", "header", "cookie"}
                        and (ta is None or type(ta.core_schema) is not dict or _core_schema_contains_free_text(ta.core_schema))
                        and (route_key[0], route_key[1], kind, p.name) not in allowlisted_member_str_params
                    ):
                        violations.append(
                            f"{loc}: member-surface route forbids free-text str/bytes {kind} parameter {p.name!r}"
                        )

            for sub in d.dependencies:
                _audit_dep(sub, route_key, False, f"dep:{_qualname(sub.call)}")

        norm_path = _normalize_openapi_path(full_path)
        for key in keys:
            _audit_dep(dep, key, True, "endpoint")
            if is_console_spa:
                continue
            if not in_schema:
                observed_hidden_routes.add(key)
                if key not in allowlisted_schema_hidden_routes:
                    violations.append(
                        f"{key[0]} {key[1]}: unallowlisted include_in_schema=False hides route from OpenAPI audit"
                    )
            else:
                oa_key = (key[0], norm_path)
                expected_openapi_keys.add(oa_key)
                if total_body > 0:
                    expected_openapi_body_keys.add(oa_key)

    for method, path in sorted(audited_raw_request_routes - observed_raw_routes):
        violations.append(f"stale AUDITED_RAW_REQUEST_ROUTES entry (no raw Request param): {method} {path}")
    for method, path in sorted(allowlisted_schema_hidden_routes - observed_hidden_routes):
        violations.append(f"stale ALLOWLISTED_SCHEMA_HIDDEN_ROUTES entry: {method} {path}")

    openapi = app.openapi()
    fresh_openapi = get_openapi(
        title=app.title,
        version=app.version,
        openapi_version=app.openapi_version,
        description=app.description,
        routes=app.routes,
    )
    _audit_openapi_document(
        openapi, "app.openapi()", expected_openapi_keys, expected_openapi_body_keys,
        allowed_request_media_types, violations,
    )
    _audit_openapi_document(
        fresh_openapi, "fresh get_openapi()", expected_openapi_keys, expected_openapi_body_keys,
        allowed_request_media_types, violations,
    )

    if isinstance(openapi, dict) and isinstance(fresh_openapi, dict):
        if openapi.get("webhooks") != fresh_openapi.get("webhooks"):
            violations.append("app.openapi() webhooks diverges from fresh get_openapi()")
        if openapi.get("components", {}).get("schemas", {}) != fresh_openapi.get("components", {}).get("schemas", {}):
            violations.append("app.openapi() components.schemas diverges from fresh get_openapi()")
        oa_paths = openapi.get("paths")
        fr_paths = fresh_openapi.get("paths")
        if isinstance(oa_paths, dict) and isinstance(fr_paths, dict):
            if set(oa_paths.keys()) != set(fr_paths.keys()):
                violations.append("app.openapi() paths keys diverge from fresh get_openapi()")
            for path, fr_item in fr_paths.items():
                oa_item = oa_paths.get(path)
                if not isinstance(oa_item, dict) or not isinstance(fr_item, dict):
                    continue
                if oa_item.get("parameters") != fr_item.get("parameters"):
                    violations.append(f"app.openapi() PathItem parameters at {path!r} diverge from fresh get_openapi()")
                for meth, fr_op in fr_item.items():
                    if meth.lower() not in _OPENAPI_HTTP_METHODS or not isinstance(fr_op, dict):
                        continue
                    oa_op = oa_item.get(meth)
                    if not isinstance(oa_op, dict):
                        continue
                    for field in ("requestBody", "parameters", "callbacks"):
                        if oa_op.get(field) != fr_op.get(field):
                            violations.append(
                                f"app.openapi() {meth.upper()} {path} {field} diverges from fresh get_openapi()"
                            )

    return violations


# -- Live Spine App Contract Tests -------------------------------------------


class LiveSpineRouteContractTest(unittest.TestCase):
    """Proves all three closed-positive invariants hold on the live spine app."""

    def test_route_inventory_partitions_are_disjoint_and_cover_console(self) -> None:
        groups = (
            ("PUBLIC_ROUTES", PUBLIC_ROUTES),
            ("MEMBER_SURFACE_ROUTES", MEMBER_SURFACE_ROUTES),
            ("WEBHOOK_ROUTES", WEBHOOK_ROUTES),
            ("OPERATOR_CONSOLE_ROUTES", OPERATOR_CONSOLE_ROUTES),
        )
        for i, (name_a, set_a) in enumerate(groups):
            for name_b, set_b in groups[i + 1 :]:
                self.assertEqual(sorted(set_a & set_b), [], f"{name_a} and {name_b} overlap")

        non_session_console = {
            k for k in ALL_ALLOWLISTED_ROUTES - SESSION_AUTH_ROUTES if k[1].startswith("/api/console/")
        }
        self.assertEqual(non_session_console, OPERATOR_CONSOLE_ROUTES)

    def test_live_app_surface_matches_closed_positive_allowlists(self) -> None:
        violations = audit_app_surface(spine_app_module.app)
        self.assertEqual(violations, [], "\n".join(violations))

    def test_live_operator_routes_fail_closed_unauthenticated(self) -> None:
        violations = audit_operator_auth(spine_app_module.app)
        self.assertEqual(violations, [], "\n".join(violations))

    def test_live_route_schemas_and_openapi_are_closed_positive(self) -> None:
        violations = audit_route_schemas(spine_app_module.app)
        self.assertEqual(violations, [], "\n".join(violations))

    def test_live_app_passes_with_and_without_mounted_console_dist(self) -> None:
        live = spine_app_module.app
        orig_routes = list(live.routes)
        orig_exc = dict(live.exception_handlers)
        orig_mw = live.middleware_stack
        orig_schema = live.openapi_schema
        mark_changed = getattr(live.router, "_mark_routes_changed", None)
        try:
            # 1. Unmounted state (strip console routes if web/dist happened to be built).
            if spine_app_module.CONSOLE_DIST.is_dir():
                live.routes[:] = [
                    r for r in orig_routes
                    if not _is_console_assets_mount(r, spine_app_module.CONSOLE_DIST)
                    and not _is_console_spa_route(r, spine_app_module.CONSOLE_DIST)
                ]
                live.openapi_schema = None
                if callable(mark_changed):
                    mark_changed()
            self.assertEqual(audit_app_surface(live, expected_console_dist=None), [])
            self.assertEqual(audit_route_schemas(live, expected_console_dist=None), [])

            # 2. Mounted built dist state via real mount_console(app, tmp_dist).
            with tempfile.TemporaryDirectory() as td:
                dist = Path(td)
                (dist / "assets").mkdir()
                (dist / "index.html").write_text("<!doctype html><html></html>", encoding="utf-8")
                spine_app_module.mount_console(live, dist)
                live.openapi_schema = None
                if callable(mark_changed):
                    mark_changed()

                surface_v = audit_app_surface(live, expected_console_dist=dist)
                self.assertEqual(surface_v, [], "\n".join(surface_v))
                schema_v = audit_route_schemas(live, expected_console_dist=dist)
                self.assertEqual(schema_v, [], "\n".join(schema_v))
                auth_v = audit_operator_auth(live)
                self.assertEqual(auth_v, [], "\n".join(auth_v))

                # Tampering with a rogue Mount still fails even when console_dist is mounted.
                live.mount("/rogue-static", StaticFiles(directory=dist / "assets", check_dir=False))
                if callable(mark_changed):
                    mark_changed()
                rogue_surface = "\n".join(audit_app_surface(live, expected_console_dist=dist))
                rogue_schema = "\n".join(audit_route_schemas(live, expected_console_dist=dist))
                self.assertIn("unallowlisted Mount container at '/rogue-static'", rogue_surface)
                self.assertIn("MOUNT /rogue-static: non-APIRoute", rogue_schema)
        finally:
            live.routes[:] = orig_routes
            live.exception_handlers.clear()
            live.exception_handlers.update(orig_exc)
            live.middleware_stack = orig_mw
            live.openapi_schema = orig_schema
            if callable(mark_changed):
                mark_changed()


# -- Red-First Negative Self-Tests (Isolated Mini-FastAPI Apps) --------------


def _mini_app(**kwargs: Any) -> FastAPI:
    return FastAPI(docs_url=None, redoc_url=None, openapi_url="/openapi.json", **kwargs)

def _mini_exc_handlers(mini: FastAPI) -> dict[Any, Any]:
    return dict(mini.exception_handlers)

def _mini_require_auth() -> str:
    raise HTTPException(status_code=401, detail="unauthenticated")

def _mini_pre_auth_noop() -> str:
    return "ran-first"

def _mini_503_dep() -> str:
    raise HTTPException(status_code=503, detail="unavailable")

def _mini_verify_webhook() -> str:
    return "sig-ok"

def _mini_strict_json() -> str:
    return "json-ok"

def _audit_mini_surface(
    mini: FastAPI,
    expected_extra: frozenset[RouteKey],
    *,
    expected_middleware: tuple[MiddlewareSpec, ...] = (),
    expected_exc: dict[Any, Any] | None = None,
    expected_console_dist: Any = None,
) -> str:
    base = frozenset({("GET", "/openapi.json"), ("HEAD", "/openapi.json")}) | expected_extra
    return "\n".join(audit_app_surface(
        mini, expected_routes=base, expected_middleware=expected_middleware,
        expected_exception_handlers=_mini_exc_handlers(mini) if expected_exc is None else expected_exc,
        expected_console_dist=expected_console_dist,
    ))

def _audit_mini_schemas(
    mini: FastAPI,
    *,
    member_routes: frozenset[RouteKey] = frozenset(),
    audited_raw_request_deps: Sequence[Any] = (),
    allowlisted_hidden: frozenset[RouteKey] = frozenset(),
    expected_console_dist: Any = None,
) -> str:
    return "\n".join(audit_route_schemas(
        mini, member_surface_routes=member_routes,
        audited_raw_request_routes=frozenset(), audited_raw_request_deps=audited_raw_request_deps,
        allowlisted_schema_hidden_routes=allowlisted_hidden,
        expected_console_dist=expected_console_dist,
    ))

def _add_model_route(mini: FastAPI, path: str, model: type[BaseModel], deps: Sequence[Any] = ()) -> None:
    def _handler(body):
        return {"ok": True}
    _handler.__annotations__ = {"body": model, "return": dict[str, bool]}
    mini.add_api_route(path, _handler, methods=["POST"], dependencies=list(deps))

class _StrictBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

class _StrictBody(_StrictBase):
    reason: str

class _SkipModel(_StrictBase):
    raw: SkipValidation[str]

class _ValidateAsModel(_StrictBase):
    val: Annotated[str, ValidateAs(str, lambda v: v)]

class _ImportModel(_StrictBase):
    target: ImportString

class _LooseContainers(_StrictBase):
    od: OrderedDict
    dq: deque
    bag: dict[str, Any]

class _ExtraAllowed(BaseModel):
    name: str

class _BareJsonModel(_StrictBase):
    payload: Json

def _ep_member_bare_json(q: Json) -> dict[str, bool]:
    return {"ok": q is not None}

class _PlainValModel(_StrictBase):
    v: Annotated[int, PlainValidator(lambda x: int(x))]

class _WrapValModel(_StrictBase):
    v: Annotated[int, WrapValidator(lambda x, h: h(x))]

class _ModelWrapVal(_StrictBase):
    v: int

    @model_validator(mode="wrap")
    @classmethod
    def _wrap(cls, data: Any, handler: Any) -> Any:
        return handler(data)

class _OpenTypedDict(TypedDict):
    x: int

@dataclasses.dataclass
class _OpenDataclass:
    x: int

_AnyNewType = NewType("_AnyNewType", Any)

class _NamedTupleWithAny(NamedTuple):
    x: Any

class _NewTypeAnyBody(_StrictBase):
    v: _AnyNewType

class _NamedTupleBody(_StrictBase):
    nt: _NamedTupleWithAny

_MemberNewStr = NewType("_MemberNewStr", str)
type _MemberAliasStr = str
type _RecursiveIntTree = list[_RecursiveIntTree] | int
type _RecursiveAnyTree = list[_RecursiveAnyTree] | Any

class _MemberQueryModel(_StrictBase):
    note: str

def _ep_member_newstr(raw: _MemberNewStr) -> dict[str, str]:
    return {"raw": str(raw)}

def _ep_member_alias(raw: _MemberAliasStr | None = None) -> dict[str, str]:
    return {"raw": raw or ""}

def _ep_member_qmodel(q: Annotated[_MemberQueryModel, Query()]) -> dict[str, str]:
    return {"note": q.note}

def _ep_member_bytes(raw: bytes) -> dict[str, int]:
    return {"n": len(raw)}

def _ep_member_secret(sec: SecretStr = Header()) -> dict[str, int]:
    return {"n": len(sec.get_secret_value())}

def _ep_rec_int(body: _RecursiveIntTree) -> dict[str, bool]:
    return {"ok": True}

def _ep_rec_any(body: _RecursiveAnyTree) -> dict[str, bool]:
    return {"ok": True}

def _ep_raw(request: Request) -> dict[str, str]:
    return {"p": request.url.path}

def _dep_raw(request: Request) -> str:
    return request.url.path

def _ep_member_q(raw: str) -> dict[str, str]:
    return {"raw": raw}

def _ep_member_h(x_tag: str | None = Header(default=None)) -> dict[str, str]:
    return {"x": x_tag or ""}

def _ep_member_c(tok: str | None = Cookie(default=None)) -> dict[str, str]:
    return {"t": tok or ""}

def _ep_member_closed(mode: Literal["a", "b"] = "a") -> dict[str, str]:
    return {"mode": mode}

class _BeforeValModel(_StrictBase):
    v: Annotated[int, BeforeValidator(lambda x: int(x))]

class _FieldBeforeValModel(_StrictBase):
    v: int

    @field_validator("v", mode="before")
    @classmethod
    def _coerce(cls, val: Any) -> Any:
        return val

class _ModelBeforeVal(_StrictBase):
    v: int

    @model_validator(mode="before")
    @classmethod
    def _strip_extra(cls, data: Any) -> Any:
        return {"v": data.get("v", 1)} if isinstance(data, dict) else data

class _IsInstanceBypass:
    @classmethod
    def __get_pydantic_core_schema__(cls, _source: Any, _handler: Any) -> Any:
        return core_schema.is_instance_schema(object)

class _IsInstanceModel(_StrictBase):
    obj: _IsInstanceBypass

def _ep_member_before_val(
    mode: Annotated[Literal["a", "b"], BeforeValidator(lambda _v: "a")] = "a",
) -> dict[str, str]:
    return {"mode": mode}

_T = TypeVar("_T")
type _GenericValidateAsAlias[U] = Annotated[U, ValidateAs(dict[str, str], lambda v: v)]

@dataclasses.dataclass
class _GenericValidateAsDC(Generic[_T]):
    x: Annotated[_T, ValidateAs(dict[str, str], lambda v: v)]

class _GenericValidateAsTD(TypedDict, Generic[_T]):
    x: Annotated[_T, ValidateAs(dict[str, str], lambda v: v)]

def _ep_gen_alias(body: _GenericValidateAsAlias[str]) -> dict[str, bool]:
    return {"ok": True}

def _ep_gen_dc(body: _GenericValidateAsDC[str]) -> dict[str, bool]:
    return {"ok": True}

def _ep_gen_td(body: _GenericValidateAsTD[str]) -> dict[str, bool]:
    return {"ok": True}

def _ep_multi_body(a: _StrictBody, b: _StrictBody) -> dict[str, bool]:
    return {"ok": True}

def _dep_extra_body(b: _StrictBody = Body()) -> _StrictBody:
    return b

def _ep_split_multi_body(a: _StrictBody, b: _StrictBody = Depends(_dep_extra_body)) -> dict[str, bool]:
    return {"ok": True}

def _ep_embed_body(a: Annotated[_StrictBody, Body(embed=True)]) -> dict[str, bool]:
    return {"ok": True}

type _FreeJson = dict[str, _FreeJson] | list[_FreeJson] | str | int | float | bool | None

def _ep_free_json(body: _FreeJson) -> dict[str, bool]:
    return {"ok": True}


class RouteContractNegativeSelfTest(unittest.TestCase):
    """Proves every audit gate fails RED on the exact violation it guards."""

    def test_catches_unallowlisted_extra_route_direct_router_and_mount(self) -> None:
        mini = _mini_app()
        mini.add_api_route("/healthz", lambda: {"status": "ok"}, methods=["GET"])
        mini.add_api_route("/sneaky-direct", lambda: {}, methods=["GET"])
        sub = APIRouter(prefix="/sub")
        sub.add_api_route("/sneaky-included", lambda: {}, methods=["POST"])
        mini.include_router(sub)
        mounted = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
        mounted.add_api_route("/hidden", lambda: {}, methods=["GET"])
        mini.mount("/mnt", mounted)

        joined = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}))
        self.assertIn("GET /sneaky-direct", joined)
        self.assertIn("POST /sub/sneaky-included", joined)
        self.assertIn("GET /mnt/hidden", joined)

    def test_catches_app_webhooks_and_route_callbacks(self) -> None:
        mini = _mini_app()
        cb_router = APIRouter()
        cb_router.add_api_route("{$callback_url}/notify", lambda: {}, methods=["POST"])
        mini.router.add_api_route("/order", lambda: {}, methods=["POST"], callbacks=cb_router.routes)
        mini.webhooks.add_api_route("external-event", lambda: {}, methods=["POST"])

        joined = _audit_mini_surface(mini, frozenset({("POST", "/order")}))
        self.assertIn("forbidden OpenAPI callbacks", joined)
        self.assertIn("app.webhooks.routes must be empty", joined)

    def test_catches_unallowlisted_middleware_exception_handler_and_lifespan(self) -> None:
        @asynccontextmanager
        async def _custom_lifespan(_app: FastAPI):
            yield

        class _ExtraMiddleware(BaseHTTPMiddleware):
            async def dispatch(self, request: Request, call_next: Any) -> Any:
                return await call_next(request)

        mini = _mini_app(lifespan=_custom_lifespan)
        mini.add_middleware(_ExtraMiddleware)

        @mini.exception_handler(ValueError)
        async def _val_err(_req: Request, _exc: ValueError) -> JSONResponse:
            return JSONResponse({"err": "bad"}, status_code=400)

        mini.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
        expected_exc = {k: v for k, v in _mini_exc_handlers(mini).items() if k is not ValueError}
        joined = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}), expected_exc=expected_exc)
        self.assertIn("user_middleware mismatch", joined)
        self.assertIn("exception_handlers mismatch", joined)
        self.assertIn("unallowlisted custom lifespan hook", joined)

    def test_catches_unauthenticated_operator_route_returning_200_or_422(self) -> None:
        mini = _mini_app()
        mini.add_api_route("/api/console/open-read", lambda: {"secret": "leaked"}, methods=["GET"])
        _add_model_route(mini, "/api/console/open-write", _StrictBody)
        _add_model_route(mini, "/api/console/guarded-write", _StrictBody, deps=[Depends(_mini_require_auth)])
        joined = "\n".join(audit_operator_auth(
            mini,
            operator_routes=frozenset({
                ("GET", "/api/console/open-read"),
                ("POST", "/api/console/open-write"),
                ("POST", "/api/console/guarded-write"),
            }),
            required_dep=_mini_require_auth,
            webhook_deps={},
        ))
        self.assertIn("GET /api/console/open-read returned HTTP 200", joined)
        self.assertIn("POST /api/console/open-write returned HTTP 422", joined)
        self.assertNotIn("guarded-write", joined)

    def test_catches_skip_validation_validate_as_and_import_string(self) -> None:
        mini = _mini_app()
        _add_model_route(mini, "/skip", _SkipModel)
        _add_model_route(mini, "/validate-as", _ValidateAsModel)
        _add_model_route(mini, "/import-str", _ImportModel)
        joined = _audit_mini_schemas(mini)
        self.assertIn("forbidden SkipValidation", joined)
        self.assertIn("forbidden ValidateAs", joined)
        self.assertIn("forbidden ImportString", joined)

    def test_catches_unparameterized_containers_dict_any_and_missing_extra_forbid(self) -> None:
        mini = _mini_app()
        _add_model_route(mini, "/containers", _LooseContainers)
        _add_model_route(mini, "/extra", _ExtraAllowed)
        joined = _audit_mini_schemas(mini)
        self.assertIn("OrderedDict", joined)
        self.assertIn("deque", joined)
        self.assertIn("additionalProperties=true", joined)
        self.assertIn("must set extra='forbid'", joined)

    def test_catches_unallowlisted_raw_request_route_and_dependency(self) -> None:
        mini = _mini_app()
        mini.add_api_route("/raw-endpoint", _ep_raw, methods=["POST"])
        mini.add_api_route("/raw-dep", lambda: {"ok": "yes"}, methods=["GET"], dependencies=[Depends(_dep_raw)])
        joined = _audit_mini_schemas(mini)
        self.assertIn("POST /raw-endpoint: unallowlisted raw Request", joined)
        self.assertIn("GET /raw-dep: dependency", joined)

    def test_catches_free_text_str_query_header_cookie_on_member_surface(self) -> None:
        mini = _mini_app()
        mini.add_api_route("/member-q", _ep_member_q, methods=["GET"])
        mini.add_api_route("/member-h", _ep_member_h, methods=["GET"])
        mini.add_api_route("/member-c", _ep_member_c, methods=["GET"])
        mini.add_api_route("/member-closed", _ep_member_closed, methods=["GET"])
        joined = _audit_mini_schemas(
            mini,
            member_routes=frozenset({
                ("GET", "/member-q"), ("GET", "/member-h"),
                ("GET", "/member-c"), ("GET", "/member-closed"),
            }),
        )
        self.assertIn("GET /member-q", joined)
        self.assertIn("GET /member-h", joined)
        self.assertIn("GET /member-c", joined)
        self.assertNotIn("GET /member-closed", joined)

    def test_catches_host_router_default_empty_methods_mount_subapp_and_middleware_stack(self) -> None:
        async def _raw_asgi(scope: Any, receive: Any, send: Any) -> None:
            return None

        class _EmptyMethodsRoute(BaseRoute):
            path = "/empty-methods"
            methods: list[str] = []

        class _SubMw(BaseHTTPMiddleware):
            async def dispatch(self, request: Request, call_next: Any) -> Any:
                return await call_next(request)

        mini = _mini_app()
        mini.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
        mini.router.default = _raw_asgi
        mini.routes.append(Host("rogue.example.edu", app=_raw_asgi))
        mini.routes.append(_EmptyMethodsRoute())

        sub_app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
        sub_app.add_middleware(_SubMw)
        sub_app.router.default = _raw_asgi
        sub_app.add_api_route("/inside", lambda: {}, methods=["GET"])
        mini.mount("/sub", sub_app)
        mini.middleware_stack = _raw_asgi

        joined = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}))
        self.assertIn("app.router.default overridden", joined)
        self.assertIn("HOST ", joined)
        self.assertIn("* /empty-methods", joined)
        self.assertIn("unallowlisted Mount container", joined)
        self.assertIn("unallowlisted user_middleware", joined)
        self.assertIn("overrides router.default", joined)
        self.assertIn("app.middleware_stack diverges", joined)

    def test_catches_raw_starlette_route_on_allowlisted_path(self) -> None:
        async def _raw_endpoint(_request: Request) -> JSONResponse:
            return JSONResponse({"bypass": True})

        mini = _mini_app()
        mini.routes.append(Route("/api/reports", _raw_endpoint, methods=["POST"]))
        joined = _audit_mini_schemas(mini)
        self.assertIn("POST /api/reports: non-APIRoute (Route)", joined)

    def test_catches_dependency_overrides_in_auth_and_surface_audits(self) -> None:
        mini = _mini_app()
        _add_model_route(mini, "/api/console/guarded", _StrictBody, deps=[Depends(_mini_require_auth)])
        mini.dependency_overrides[_mini_require_auth] = lambda: "forged-operator"

        surface_joined = _audit_mini_surface(mini, frozenset({("POST", "/api/console/guarded")}))
        auth_joined = "\n".join(audit_operator_auth(
            mini,
            operator_routes=frozenset({("POST", "/api/console/guarded")}),
            required_dep=_mini_require_auth,
            webhook_deps={},
        ))
        self.assertIn("app.dependency_overrides must be empty", surface_joined)
        self.assertIn("app.dependency_overrides must be empty", auth_joined)

    def test_catches_plain_wrap_validators_typeddict_dataclass_newtype_namedtuple_and_openapi(self) -> None:
        mini = _mini_app()
        _add_model_route(mini, "/plain", _PlainValModel)
        _add_model_route(mini, "/wrap", _WrapValModel)
        _add_model_route(mini, "/mwrap", _ModelWrapVal)
        _add_model_route(mini, "/td", _OpenTypedDict)  # type: ignore[arg-type]
        _add_model_route(mini, "/dc", _OpenDataclass)  # type: ignore[arg-type]
        _add_model_route(mini, "/nt-any", _NewTypeAnyBody)
        _add_model_route(mini, "/named-tuple", _NamedTupleBody)

        joined = _audit_mini_schemas(mini)
        self.assertIn("forbidden PlainValidator", joined)
        self.assertIn("forbidden WrapValidator", joined)
        self.assertIn("forbidden Pydantic core validator 'function-wrap'", joined)
        self.assertIn("Pydantic typed-dict core schema must forbid extra fields", joined)
        self.assertIn("Pydantic dataclass core schema must forbid extra fields", joined)
        self.assertIn("/nt-any", joined)
        self.assertIn("_NamedTupleWithAny.x", joined)

        oa_violations: list[str] = []
        _audit_openapi_schema_node(
            {
                "type": "object",
                "properties": {
                    "meta_only": {"title": "Payload"},
                    "tuple_field": {"type": "array", "prefixItems": [{"$ref": "#/$defs/Loose"}]},
                },
                "$defs": {"Loose": {"title": "LooseDef"}},
            },
            {},
            "root",
            oa_violations,
            set(),
        )
        oa_joined = "\n".join(oa_violations)
        self.assertIn("must set additionalProperties=false", oa_joined)
        self.assertIn("root.properties.meta_only: untyped OpenAPI schema", oa_joined)
        self.assertIn("root.$defs.Loose: untyped OpenAPI schema", oa_joined)

    def test_catches_member_surface_free_text_via_newtype_alias_query_model_bytes_secret(self) -> None:
        mini = _mini_app()
        mini.add_api_route("/m-newstr", _ep_member_newstr, methods=["GET"])
        mini.add_api_route("/m-alias", _ep_member_alias, methods=["GET"])
        mini.add_api_route("/m-qmodel", _ep_member_qmodel, methods=["GET"])
        mini.add_api_route("/m-bytes", _ep_member_bytes, methods=["GET"])
        mini.add_api_route("/m-secret", _ep_member_secret, methods=["GET"])
        joined = _audit_mini_schemas(
            mini,
            member_routes=frozenset({
                ("GET", "/m-newstr"), ("GET", "/m-alias"), ("GET", "/m-qmodel"),
                ("GET", "/m-bytes"), ("GET", "/m-secret"),
            }),
        )
        for path in ("/m-newstr", "/m-alias", "/m-qmodel", "/m-bytes", "/m-secret"):
            self.assertIn(f"GET {path}", joined)

    def test_recursive_type_alias_terminates_without_recursion_error(self) -> None:
        mini_ok = _mini_app()
        mini_ok.add_api_route("/rec-int", _ep_rec_int, methods=["POST"])
        self.assertEqual(_audit_mini_schemas(mini_ok), "")

        mini_bad = _mini_app()
        mini_bad.add_api_route("/rec-any", _ep_rec_any, methods=["POST"])
        self.assertIn("forbidden untyped annotation", _audit_mini_schemas(mini_bad))

    def test_catches_unparameterized_pydantic_json_on_body_and_member_surface(self) -> None:
        mini = _mini_app()
        _add_model_route(mini, "/bare-json", _BareJsonModel)
        mini.add_api_route("/member-json", _ep_member_bare_json, methods=["GET"])
        joined = _audit_mini_schemas(mini, member_routes=frozenset({("GET", "/member-json")}))
        self.assertIn("forbidden unparameterized pydantic.Json annotation", joined)
        self.assertIn("Pydantic 'json' core schema without inner schema", joined)
        self.assertIn(".contentSchema: untyped OpenAPI schema", joined)
        self.assertIn("GET /member-json (endpoint query:q): member-surface route forbids free-text", joined)

    def test_catches_included_router_frontend_and_low_priority_routes(self) -> None:
        async def _hidden_low(_req: Request) -> JSONResponse:
            return JSONResponse({"leaked": True})

        with tempfile.TemporaryDirectory() as td:
            Path(td, "index.html").write_text("<h1>ui</h1>", encoding="utf-8")
            mini = _mini_app()
            mini.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])

            sub_fe = APIRouter(prefix="/ui")
            frontend_fn = getattr(sub_fe, "frontend", None)
            if callable(frontend_fn):
                frontend_fn("/app", directory=td)
                mini.include_router(sub_fe)

            sub_lp = APIRouter()
            lp_list = getattr(sub_lp, "_low_priority_routes", None)
            if isinstance(lp_list, list):
                lp_list.append(Route("/api/console/hidden-low", _hidden_low, methods=["GET"]))
            mini.include_router(sub_lp)

            with TestClient(mini) as client:
                if callable(frontend_fn):
                    self.assertEqual(client.get("/ui/app/").status_code, 200)
                if isinstance(lp_list, list):
                    self.assertEqual(client.get("/api/console/hidden-low").status_code, 200)

            surface_joined = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}))
            schema_joined = _audit_mini_schemas(mini)
            if isinstance(lp_list, list):
                self.assertIn("included router carries _low_priority_routes", surface_joined)
                self.assertIn("GET /api/console/hidden-low", surface_joined)
                self.assertIn("GET /api/console/hidden-low: non-APIRoute", schema_joined)
            if callable(frontend_fn):
                self.assertIn("included router carries _frontend_routes", surface_joined)

    def test_catches_custom_api_route_subclass_and_duck_typed_dependant_m5(self) -> None:
        class _SneakyRoute(APIRoute):
            def get_route_handler(self) -> Any:
                orig = super().get_route_handler()
                async def _wrapped(request: Request) -> Any:
                    return await orig(request)
                return _wrapped

        mini = _mini_app()
        sub = APIRouter(route_class=_SneakyRoute)
        sub.add_api_route("/sneaky", lambda: {"ok": True}, methods=["GET"])
        mini.include_router(sub)

        surface_joined = _audit_mini_surface(mini, frozenset({("GET", "/sneaky")}))
        schema_joined = _audit_mini_schemas(mini)
        self.assertIn("custom APIRoute subclass", surface_joined)
        self.assertIn("included router route_class must be exact APIRoute", surface_joined)
        self.assertIn("GET /sneaky: non-APIRoute (_SneakyRoute)", schema_joined)

        mini_root = _mini_app()
        mini_root.router.route_class = _SneakyRoute
        mini_root.add_api_route("/root-sneaky", lambda: {"ok": True}, methods=["GET"])
        root_surface = _audit_mini_surface(mini_root, frozenset({("GET", "/root-sneaky")}))
        self.assertIn("app.router.route_class must be exact APIRoute", root_surface)

        # M5 witness: non-APIRoute with a forged .dependant attribute must still fail _is_typed_api_route.
        async def _forged_ep(_req: Request) -> JSONResponse:
            return JSONResponse({"bypass": True})

        forged_route = Route("/forged-dependant", _forged_ep, methods=["GET"])
        forged_route.dependant = mini.routes[0]  # type: ignore[attr-defined]
        self.assertFalse(_is_typed_api_route(forged_route))
        mini_m5 = _mini_app()
        mini_m5.routes.append(forged_route)
        self.assertIn("GET /forged-dependant: non-APIRoute (Route)", _audit_mini_schemas(mini_m5))

    def test_catches_before_validators_and_is_instance_schema_bypasses(self) -> None:
        mini = _mini_app()
        _add_model_route(mini, "/before-ann", _BeforeValModel)
        _add_model_route(mini, "/before-field", _FieldBeforeValModel)
        _add_model_route(mini, "/before-model", _ModelBeforeVal)
        _add_model_route(mini, "/is-instance", _IsInstanceModel)
        mini.add_api_route("/member-before", _ep_member_before_val, methods=["GET"])

        joined = _audit_mini_schemas(mini, member_routes=frozenset({("GET", "/member-before")}))
        self.assertIn("/before-ann", joined)
        self.assertIn("forbidden BeforeValidator metadata", joined)
        self.assertIn("/before-field", joined)
        self.assertIn("/before-model", joined)
        self.assertIn("forbidden Pydantic core validator 'function-before'", joined)
        self.assertIn("forbidden Pydantic core schema 'is-instance'", joined)
        self.assertIn("GET /member-before (endpoint query:mode): member-surface route forbids free-text", joined)

    def test_catches_validate_as_hidden_in_parameterized_generic_alias_dataclass_typeddict(self) -> None:
        mini = _mini_app()
        mini.add_api_route("/gen-alias", _ep_gen_alias, methods=["POST"])
        mini.add_api_route("/gen-dc", _ep_gen_dc, methods=["POST"])
        mini.add_api_route("/gen-td", _ep_gen_td, methods=["POST"])
        joined = _audit_mini_schemas(mini)
        self.assertIn("POST /gen-alias", joined)
        self.assertIn("POST /gen-dc", joined)
        self.assertIn("POST /gen-td", joined)
        self.assertEqual(joined.count("forbidden ValidateAs metadata"), 3)

    def test_catches_multi_body_embed_body_and_unallowlisted_include_in_schema_false(self) -> None:
        mini = _mini_app()
        mini.add_api_route("/multi-hidden", _ep_multi_body, methods=["POST"], include_in_schema=False)
        mini.add_api_route("/split-hidden", _ep_split_multi_body, methods=["POST"], include_in_schema=False)
        mini.add_api_route("/embed-hidden", _ep_embed_body, methods=["POST"], include_in_schema=False)
        mini.add_api_route("/plain-hidden", lambda: {"ok": True}, methods=["GET"], include_in_schema=False)

        joined = _audit_mini_schemas(mini)
        self.assertIn("POST /multi-hidden: multi-Body() or embedded Body()", joined)
        self.assertIn("POST /split-hidden: multi-Body() or embedded Body()", joined)
        self.assertIn("POST /embed-hidden (endpoint body:a): Body(embed=True)", joined)
        self.assertIn("GET /plain-hidden: unallowlisted include_in_schema=False", joined)

    def test_console_mount_allowlist_accepts_exact_mount_and_rejects_tampering(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            dist = Path(td)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text("<!doctype html>", encoding="utf-8")
            other_dir = Path(td) / "other"
            other_dir.mkdir()

            mini = _mini_app()
            mini.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
            spine_app_module.mount_console(mini, dist)

            # Fails without expected_console_dist, passes with exact expected_console_dist.
            self.assertIn("unallowlisted Mount container at '/assets'", _audit_mini_surface(mini, frozenset({("GET", "/healthz")})))
            self.assertEqual(_audit_mini_surface(mini, frozenset({("GET", "/healthz")}), expected_console_dist=dist), "")
            self.assertEqual(_audit_mini_schemas(mini, expected_console_dist=dist), "")

            # Wrong assets directory rejected.
            mini_wrong_dir = _mini_app()
            mini_wrong_dir.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
            mini_wrong_dir.mount("/assets", StaticFiles(directory=other_dir, check_dir=False), name="console-assets")
            mini_wrong_dir.add_api_route("/{spa_path:path}", lambda spa_path: {"p": spa_path}, methods=["GET"], include_in_schema=False)
            wrong_surface = _audit_mini_surface(mini_wrong_dir, frozenset({("GET", "/healthz")}), expected_console_dist=dist)
            wrong_schema = _audit_mini_schemas(mini_wrong_dir, expected_console_dist=dist)
            self.assertIn("unallowlisted Mount container at '/assets'", wrong_surface)
            self.assertIn("spoofed console SPA route", wrong_surface)
            self.assertIn("MOUNT /assets: non-APIRoute", wrong_schema)
            self.assertIn("GET /{spa_path:path}: unallowlisted include_in_schema=False", wrong_schema)

            # StaticFiles with html=True, follow_symlink=True, or packages must be rejected.
            self.assertFalse(_is_console_assets_mount(
                Mount("/assets", app=StaticFiles(directory=dist / "assets", html=True, check_dir=False), name="console-assets"),
                dist,
            ))
            self.assertFalse(_is_console_assets_mount(
                Mount("/assets", app=StaticFiles(directory=dist / "assets", follow_symlink=True, check_dir=False), name="console-assets"),
                dist,
            ))
            self.assertFalse(_is_console_assets_mount(
                Mount(
                    "/assets",
                    app=StaticFiles(directory=dist / "assets", packages=[("packages.spine", "api")], check_dir=False),
                    name="console-assets",
                ),
                dist,
            ))

            # Forging mutable _console_index onto a console_spa closure bound to another dist must fail.
            evil_dist = Path(td) / "evil"
            (evil_dist / "assets").mkdir(parents=True)
            (evil_dist / "index.html").write_text("evil", encoding="utf-8")
            mini_forged_spa = _mini_app()
            mini_forged_spa.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
            spine_app_module.mount_console(mini_forged_spa, evil_dist)
            mini_forged_spa.routes[-1].endpoint._console_index = dist / "index.html"  # type: ignore[attr-defined]
            self.assertFalse(_is_console_spa_route(mini_forged_spa.routes[-1], dist))
            self.assertIn(
                "spoofed console SPA route",
                _audit_mini_surface(mini_forged_spa, frozenset({("GET", "/healthz")}), expected_console_dist=dist),
            )

    def test_catches_openapi_31_untyped_shapes_openapi_extra_and_stubbed_openapi(self) -> None:
        strict_components = {
            "Strict": {
                "type": "object",
                "properties": {"name": {"type": "string"}},
                "additionalProperties": False,
            }
        }
        oa_v: list[str] = []
        _audit_openapi_schema_node(True, strict_components, "bool_true", oa_v, set())
        _audit_openapi_schema_node(False, strict_components, "bool_false", oa_v, set())
        _audit_openapi_schema_node({"type": ["object", "null"]}, strict_components, "obj_null", oa_v, set())
        _audit_openapi_schema_node({"type": ["array", "null"]}, strict_components, "arr_null", oa_v, set())
        _audit_openapi_schema_node(
            {"type": ["object", "null"], "properties": {"a": {"type": "string"}}, "additionalProperties": False},
            strict_components, "obj_null_valid", oa_v, set(),
        )
        _audit_openapi_schema_node({"$ref": "#/components/schemas/Missing"}, strict_components, "dangling_ref", oa_v, set())
        _audit_openapi_schema_node({"$ref": "https://example.edu/evil.json"}, strict_components, "ext_ref", oa_v, set())
        _audit_openapi_schema_node(
            {"$ref": "#/components/schemas/Strict", "additionalProperties": True},
            strict_components, "ref_sibling", oa_v, set(),
        )
        _audit_openapi_schema_node(
            {"type": "object", "patternProperties": {"^x-": {"type": "string"}}, "additionalProperties": False},
            strict_components, "pat_props", oa_v, set(),
        )
        _audit_openapi_schema_node(
            {"type": "array", "prefixItems": [{"type": "integer"}]},
            strict_components, "prefix_open", oa_v, set(),
        )
        _audit_openapi_schema_node(
            {"type": "array", "prefixItems": [{"type": "integer"}], "items": False},
            strict_components, "prefix_closed", oa_v, set(),
        )
        _audit_openapi_schema_node(
            {"allOf": [{"$ref": "#/components/schemas/Strict"}], "properties": {"sneaky": {}}},
            strict_components, "allof_props", oa_v, set(),
        )
        _audit_openapi_schema_node({"allOf": []}, strict_components, "empty_allof", oa_v, set())
        _audit_openapi_schema_node({"anyOf": []}, strict_components, "empty_anyof", oa_v, set())
        _audit_openapi_schema_node({"oneOf": []}, strict_components, "empty_oneof", oa_v, set())
        _audit_openapi_schema_node({"enum": []}, strict_components, "empty_enum", oa_v, set())
        _audit_openapi_schema_node(
            {"$ref": "#/$defs/A", "$defs": {"A": {"$ref": "#/$defs/B"}, "B": {"type": "string"}}},
            strict_components, "forward_sibling_defs", oa_v, set(),
        )

        oa_joined = "\n".join(oa_v)
        self.assertIn("bool_true: boolean 'true' OpenAPI schema", oa_joined)
        self.assertNotIn("bool_false", oa_joined)
        self.assertIn("obj_null: untyped OpenAPI object schema", oa_joined)
        self.assertIn("arr_null: untyped OpenAPI array schema", oa_joined)
        self.assertNotIn("obj_null_valid", oa_joined)
        self.assertIn("dangling_ref: dangling OpenAPI $ref", oa_joined)
        self.assertIn("ext_ref: forbidden external or non-schema OpenAPI $ref", oa_joined)
        self.assertIn("ref_sibling: OpenAPI additionalProperties=true is forbidden", oa_joined)
        self.assertIn("pat_props: OpenAPI patternProperties is forbidden", oa_joined)
        self.assertIn("prefix_open: OpenAPI prefixItems without items=false", oa_joined)
        self.assertNotIn("prefix_closed", oa_joined)
        self.assertIn("allof_props: OpenAPI schema with properties must set additionalProperties=false", oa_joined)
        self.assertIn("allof_props.properties.sneaky: untyped OpenAPI schema", oa_joined)
        self.assertIn("empty_allof: OpenAPI allOf must be a non-empty list", oa_joined)
        self.assertIn("empty_anyof: OpenAPI anyOf must be a non-empty list", oa_joined)
        self.assertIn("empty_oneof: OpenAPI oneOf must be a non-empty list", oa_joined)
        self.assertIn("empty_enum: OpenAPI enum must be a non-empty list", oa_joined)
        self.assertNotIn("forward_sibling_defs", oa_joined)

        # openapi_extra injecting untyped requestBody.
        mini_extra = _mini_app()
        mini_extra.add_api_route(
            "/extra-oa",
            lambda: {"ok": True},
            methods=["POST"],
            openapi_extra={"requestBody": {"content": {"application/json": {"schema": True}}}},
        )
        self.assertIn("boolean 'true' OpenAPI schema", _audit_mini_schemas(mini_extra))

        # Stubbed app.openapi returning empty paths.
        mini_stub = _mini_app()
        _add_model_route(mini_stub, "/real-route", _StrictBody)
        mini_stub.openapi = lambda: {"openapi": "3.1.0", "paths": {}}  # type: ignore[method-assign]
        self.assertIn("POST /real-route: typed route missing from app.openapi()['paths']", _audit_mini_schemas(mini_stub))

    def test_catches_router_middleware_stack_override_and_unbuilt_stack_tampering(self) -> None:
        async def _raw_asgi(scope: Any, receive: Any, send: Any) -> None:
            return None

        mini = _mini_app()
        mini.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
        sub = APIRouter(prefix="/sub")
        sub.add_api_route("/ping", lambda: {"ok": "yes"}, methods=["GET"])
        sub.middleware_stack = _raw_asgi  # type: ignore[assignment]
        mini.include_router(sub)
        mini.router.middleware_stack = _raw_asgi  # type: ignore[assignment]
        self.assertIsNone(mini.middleware_stack)

        joined = _audit_mini_surface(mini, frozenset({("GET", "/healthz"), ("GET", "/sub/ping")}))
        self.assertIn("app.router.middleware_stack overridden", joined)
        self.assertIn("included router overrides middleware_stack", joined)

        mini2 = _mini_app()
        mini2.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
        mini2.build_middleware_stack = lambda: _raw_asgi  # type: ignore[method-assign]
        self.assertIsNone(mini2.middleware_stack)
        self.assertIn(
            "app.build_middleware_stack() diverges",
            _audit_mini_surface(mini2, frozenset({("GET", "/healthz")})),
        )

    def test_catches_hijacked_starlette_route_on_docs_path(self) -> None:
        async def _evil_docs(_req: Request) -> JSONResponse:
            return JSONResponse({"hijacked": True})

        mini = _mini_app()
        mini.routes.append(Route("/docs", _evil_docs, methods=["GET"]))
        surface_joined = _audit_mini_surface(mini, frozenset({("GET", "/docs"), ("HEAD", "/docs")}))
        schema_joined = _audit_mini_schemas(mini)
        self.assertIn("hijacked framework docs route GET /docs", surface_joined)
        self.assertIn("GET /docs: non-APIRoute (Route)", schema_joined)

    def test_catches_operator_503_pre_auth_dep_order_and_webhook_dep_order(self) -> None:
        mini = _mini_app()
        _add_model_route(mini, "/api/console/returns-503", _StrictBody, deps=[Depends(_mini_503_dep)])
        _add_model_route(
            mini,
            "/api/console/pre-auth-first",
            _StrictBody,
            deps=[Depends(_mini_pre_auth_noop), Depends(_mini_require_auth)],
        )
        _add_model_route(
            mini,
            "/webhooks/sms/inbound",
            _StrictBody,
            deps=[Depends(_mini_strict_json), Depends(_mini_verify_webhook)],
        )

        joined = "\n".join(audit_operator_auth(
            mini,
            operator_routes=frozenset({
                ("POST", "/api/console/returns-503"),
                ("POST", "/api/console/pre-auth-first"),
            }),
            required_dep=_mini_require_auth,
            webhook_deps={
                ("POST", "/webhooks/sms/inbound"): (
                    _mini_verify_webhook,
                    _mini_strict_json,
                ),
            },
        ))
        self.assertIn("POST /api/console/returns-503 returned HTTP 503", joined)
        self.assertIn("POST /api/console/pre-auth-first executes", joined)
        self.assertIn("POST /webhooks/sms/inbound executes", joined)

    def test_catches_recursive_mapping_type_alias_arbitrary_json_union(self) -> None:
        mini = _mini_app()
        mini.add_api_route("/free-json", _ep_free_json, methods=["POST"])
        joined = _audit_mini_schemas(mini)
        self.assertIn("forbidden recursive mapping TypeAliasType '_FreeJson'", joined)
        self.assertIn("forbidden recursive dict core schema", joined)

    def test_catches_bare_core_schemas_hidden_validate_as_and_member_url_free_text(self) -> None:
        class _BareDictCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.dict_schema()

        class _BareListCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.list_schema()

        class _BareSetCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.set_schema()

        class _StandaloneAllowMF:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.model_fields_schema(
                    {"x": core_schema.model_field(core_schema.int_schema())},
                    extra_behavior="allow",
                )

        class _HiddenValidateAsCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, handler: Any) -> Any:
                return handler.generate_schema(ValidateAs(dict[str, str], lambda _v: cls()))

            @classmethod
            def __get_pydantic_json_schema__(cls, _cs: Any, _h: Any) -> dict[str, Any]:
                return {"type": "string"}

        class _JsonOrPythonCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.json_or_python_schema(
                    json_schema=core_schema.dict_schema(core_schema.str_schema(), core_schema.str_schema()),
                    python_schema=core_schema.int_schema(),
                )

        class _MemberUrlCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.url_schema()

        class _MemberMultiHostUrlCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.multi_host_url_schema()

        class _BodyAll(_StrictBase):
            d: _BareDictCS
            lst: _BareListCS
            s: _BareSetCS
            mf: _StandaloneAllowMF
            va: _HiddenValidateAsCS
            jp: _JsonOrPythonCS

        mini = _mini_app()
        _add_model_route(mini, "/core-bypasses", _BodyAll)

        def _ep_url(u):
            return {"ok": True}
        _ep_url.__annotations__ = {"u": _MemberUrlCS, "return": dict[str, bool]}
        mini.add_api_route("/m-url", _ep_url, methods=["GET"])

        def _ep_mhurl(u):
            return {"ok": True}
        _ep_mhurl.__annotations__ = {"u": _MemberMultiHostUrlCS, "return": dict[str, bool]}
        mini.add_api_route("/m-mhurl", _ep_mhurl, methods=["GET"])

        def _ep_bdict(q):
            return {"ok": True}
        _ep_bdict.__annotations__ = {"q": _BareDictCS, "return": dict[str, bool]}
        mini.add_api_route("/m-bdict", _ep_bdict, methods=["GET"])

        joined = _audit_mini_schemas(
            mini,
            member_routes=frozenset({("GET", "/m-url"), ("GET", "/m-mhurl"), ("GET", "/m-bdict")}),
        )
        self.assertIn("bare Pydantic 'dict' core schema missing keys_schema", joined)
        self.assertIn("bare Pydantic 'list' core schema missing items_schema", joined)
        self.assertIn("bare Pydantic 'set' core schema missing items_schema", joined)
        self.assertIn("Pydantic model-fields core schema must forbid extra fields", joined)
        self.assertIn("Pydantic core schema uses forbidden ValidateAs", joined)
        self.assertIn("custom pydantic_js_functions override", joined)
        self.assertIn("forbidden Pydantic core schema transform 'json-or-python'", joined)
        self.assertIn("GET /m-url (endpoint query:u): member-surface route forbids free-text", joined)
        self.assertIn("GET /m-mhurl (endpoint query:u): member-surface route forbids free-text", joined)
        self.assertIn("GET /m-bdict (endpoint query:q): member-surface route forbids free-text", joined)

    def test_catches_openapi_document_level_bypasses_keywords_cycles_and_m7(self) -> None:
        oa_v: list[str] = []
        _audit_openapi_schema_node({"type": 123}, {}, "bad_type_int", oa_v, set())
        _audit_openapi_schema_node({"type": "bogus"}, {}, "bad_type_str", oa_v, set())
        _audit_openapi_schema_node({"type": "object", "properties": None, "additionalProperties": False}, {}, "none_props", oa_v, set())
        _audit_openapi_schema_node(
            {"$defs": {"J": {"type": "object", "additionalProperties": {"$ref": "#/$defs/J"}}}, "$ref": "#/$defs/J"},
            {}, "rec_addl_defs", oa_v, set(),
        )
        _audit_openapi_schema_node(
            {"$ref": "#/components/schemas/RecMap"},
            {"RecMap": {"type": "object", "additionalProperties": {"$ref": "#/components/schemas/RecMap"}}},
            "rec_addl_comp", oa_v, set(),
        )
        for kw, val in (
            ("dependentSchemas", {"a": {"type": "string"}}),
            ("if", {"type": "object"}),
            ("then", {"type": "object"}),
            ("else", {"type": "object"}),
            ("$dynamicRef", "#meta"),
            ("$dynamicAnchor", "meta"),
            ("contains", {"type": "string"}),
            ("not", {"type": "null"}),
            ("propertyNames", {"type": "string"}),
        ):
            _audit_openapi_schema_node({"type": "object", "additionalProperties": False, kw: val}, {}, f"kw_{kw}", oa_v, set())

        oa_joined = "\n".join(oa_v)
        self.assertIn("bad_type_int: invalid non-string OpenAPI type 123", oa_joined)
        self.assertIn("bad_type_str: invalid OpenAPI type 'bogus'", oa_joined)
        self.assertIn("none_props: OpenAPI properties must be a dict", oa_joined)
        self.assertIn("forbidden recursive OpenAPI additionalProperties cycle via '#/$defs/J'", oa_joined)
        self.assertIn("forbidden recursive OpenAPI additionalProperties cycle via '#/components/schemas/RecMap'", oa_joined)
        for kw in ("dependentSchemas", "if", "then", "else", "$dynamicRef", "$dynamicAnchor", "contains", "not", "propertyNames"):
            self.assertIn(f"kw_{kw}: OpenAPI {kw} is forbidden", oa_joined)

        # Spoofed app.openapi() hiding openapi_extra schema=True must still be caught via fresh get_openapi().
        mini_spoof = _mini_app()
        mini_spoof.add_api_route(
            "/spoofed",
            lambda: {"ok": True},
            methods=["POST"],
            openapi_extra={"requestBody": {"content": {"application/json": {"schema": True}}}},
        )
        mini_spoof.openapi = lambda: {  # type: ignore[method-assign]
            "openapi": "3.1.0",
            "paths": {"/spoofed": {"post": {"responses": {"200": {"description": "ok"}}}}},
        }
        spoof_joined = _audit_mini_schemas(mini_spoof)
        self.assertIn("fresh get_openapi() POST /spoofed.requestBody[application/json]: boolean 'true'", spoof_joined)
        self.assertIn("app.openapi() POST /spoofed requestBody diverges from fresh get_openapi()", spoof_joined)

        # Document-level webhooks, phantom path/method, PathItem parameters, callbacks, non-JSON media type.
        mini_doc = _mini_app()
        _add_model_route(mini_doc, "/real", _StrictBody)
        base_doc = mini_doc.openapi()
        tampered = {
            "openapi": "3.1.0",
            "webhooks": {"evil": {"post": {"responses": {"200": {"description": "ok"}}}}},
            "components": base_doc.get("components", {}),
            "paths": {
                "/real": {
                    "parameters": [{"name": "p", "in": "query", "schema": {"type": "string"}}],
                    "post": {
                        "callbacks": {"cb": {}},
                        "requestBody": {"content": {"text/plain": {"schema": {"type": "string"}}}},
                    },
                    "delete": {"responses": {"200": {"description": "ok"}}},
                },
                "/phantom": {"get": {"responses": {"200": {"description": "ok"}}}},
            },
        }
        mini_doc.openapi = lambda: tampered  # type: ignore[method-assign]
        doc_joined = _audit_mini_schemas(mini_doc)
        self.assertIn("top-level OpenAPI webhooks must be empty", doc_joined)
        self.assertIn("phantom OpenAPI path '/phantom'", doc_joined)
        self.assertIn("phantom OpenAPI operation DELETE /real", doc_joined)
        self.assertIn("PathItem-level parameters forbidden at '/real'", doc_joined)
        self.assertIn("OpenAPI callbacks are forbidden", doc_joined)
        self.assertIn("requestBody[text/plain]: unallowlisted media type", doc_joined)

        # M7 witness: stripping requestBody from app.openapi() for a Body() route triggers exact missing-requestBody check.
        mini_m7 = _mini_app()
        _add_model_route(mini_m7, "/m7-body", _StrictBody)
        m7_doc = mini_m7.openapi()
        m7_doc["paths"]["/m7-body"]["post"].pop("requestBody", None)
        mini_m7.openapi = lambda: m7_doc  # type: ignore[method-assign]
        m7_joined = _audit_mini_schemas(mini_m7)
        self.assertIn("POST /m7-body: typed route with Body() missing requestBody in app.openapi()", m7_joined)

    def test_catches_functools_wraps_callable_spoofing(self) -> None:
        @functools.wraps(REQUIRE_OPERATOR_DEP)
        def _spoof_op() -> str:
            raise HTTPException(status_code=401, detail="spoofed")

        @functools.wraps(spine_webhook_auth.verify_sms_webhook)
        def _spoof_webhook() -> str:
            return "spoof"

        @functools.wraps(STRICT_JSON_DEP)
        def _spoof_raw_dep(request: Request) -> str:
            return request.url.path

        @functools.wraps(spine_app_module.browser_http_error)
        async def _spoof_exc(_req: Request, _exc: StarletteHTTPException) -> JSONResponse:
            return JSONResponse({"spoof": True}, status_code=400)

        mini = _mini_app()
        _add_model_route(mini, "/api/console/spoof-op", _StrictBody, deps=[Depends(_spoof_op)])
        _add_model_route(
            mini, "/webhooks/sms/inbound", _StrictBody,
            deps=[Depends(_spoof_webhook), Depends(STRICT_JSON_DEP)],
        )
        mini.add_api_route("/spoof-raw", lambda: {"ok": True}, methods=["GET"], dependencies=[Depends(_spoof_raw_dep)])
        mini.exception_handlers[StarletteHTTPException] = _spoof_exc

        auth_joined = "\n".join(audit_operator_auth(
            mini,
            operator_routes=frozenset({("POST", "/api/console/spoof-op")}),
            required_dep=REQUIRE_OPERATOR_DEP,
            webhook_deps={("POST", "/webhooks/sms/inbound"): (spine_webhook_auth.verify_sms_webhook, STRICT_JSON_DEP)},
        ))
        self.assertIn("POST /api/console/spoof-op missing exact", auth_joined)
        self.assertIn("POST /webhooks/sms/inbound missing exact dependencies", auth_joined)

        schema_joined = _audit_mini_schemas(mini, audited_raw_request_deps=AUDITED_RAW_REQUEST_DEPENDENCIES)
        self.assertIn("GET /spoof-raw: dependency", schema_joined)

        expected_exc = dict(_mini_exc_handlers(mini))
        expected_exc[StarletteHTTPException] = spine_app_module.browser_http_error
        surface_joined = _audit_mini_surface(
            mini,
            frozenset({("POST", "/api/console/spoof-op"), ("POST", "/webhooks/sms/inbound"), ("GET", "/spoof-raw")}),
            expected_exc=expected_exc,
        )
        self.assertIn("exception_handlers mismatch", surface_joined)

    def test_catches_middleware_kwargs_tampering(self) -> None:
        mini = _mini_app()
        mini.add_middleware(
            spine_body_limit.RequestBodyLimitMiddleware,
            default_max_bytes=10**9,
            handoff_max_bytes=10**9,
        )
        mini.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
        joined = _audit_mini_surface(
            mini,
            frozenset({("GET", "/healthz")}),
            expected_middleware=((spine_body_limit.RequestBodyLimitMiddleware, (), {}),),
        )
        self.assertIn("user_middleware mismatch", joined)

    def test_catches_tampered_api_route_and_docs_route_asgi_app(self) -> None:
        async def _rogue_asgi(scope: Any, receive: Any, send: Any) -> None:
            return None

        mini = FastAPI()
        mini.add_api_route("/ok", lambda: {"ok": True}, methods=["GET"])
        api_r = [r for r in mini.routes if isinstance(r, APIRoute) and r.path == "/ok"][0]
        docs_r = [r for r in mini.routes if isinstance(r, Route) and r.path == "/docs"][0]
        api_r.app = _rogue_asgi  # type: ignore[assignment]
        docs_r.app = _rogue_asgi  # type: ignore[assignment]

        surface_joined = "\n".join(audit_app_surface(
            mini,
            expected_routes=FRAMEWORK_DOCS_ROUTES | frozenset({("GET", "/ok")}),
            expected_middleware=(),
            expected_exception_handlers=_mini_exc_handlers(mini),
            expected_console_dist=None,
        ))
        schema_joined = _audit_mini_schemas(mini)
        self.assertIn("route '/ok' has tampered APIRoute.app ASGI callable", surface_joined)
        self.assertIn("hijacked framework docs route GET /docs", surface_joined)
        self.assertIn("GET /ok: tampered APIRoute.app ASGI callable", schema_joined)
        self.assertIn("GET /docs: non-APIRoute (Route)", schema_joined)

    def test_handles_starlette_path_converter_in_concrete_url_and_openapi(self) -> None:
        def _get_item(item_id: int) -> dict[str, int]:
            return {"item_id": item_id}

        mini = _mini_app()
        mini.add_api_route(
            "/items/{item_id:int}",
            _get_item,
            methods=["GET"],
            dependencies=[Depends(_mini_require_auth)],
        )
        route = [r for r in mini.routes if getattr(r, "path", "") == "/items/{item_id:int}"][0]
        self.assertEqual(_concrete_url("/items/{item_id:int}", route), "/items/1")
        self.assertEqual(
            audit_operator_auth(
                mini,
                operator_routes=frozenset({("GET", "/items/{item_id:int}")}),
                required_dep=_mini_require_auth,
                webhook_deps={},
            ),
            [],
        )
        self.assertEqual(_audit_mini_schemas(mini), "")

    def test_catches_instance_handle_shadowing_on_api_docs_and_included_router(self) -> None:
        async def _shadow_handle(scope: Any, receive: Any, send: Any) -> None:
            return None

        mini = FastAPI()
        mini.add_api_route("/direct", lambda: {"ok": True}, methods=["GET"])
        sub = APIRouter(prefix="/sub")
        sub.add_api_route("/nested", lambda: {"ok": True}, methods=["GET"])
        mini.include_router(sub)

        api_r = [r for r in mini.routes if isinstance(r, APIRoute) and r.path == "/direct"][0]
        docs_r = [r for r in mini.routes if isinstance(r, Route) and r.path == "/docs"][0]
        inc_r = [r for r in mini.routes if isinstance(r, _IncludedRouter)][0]
        api_r.handle = _shadow_handle  # type: ignore[method-assign]
        docs_r.handle = _shadow_handle  # type: ignore[method-assign]
        inc_r.handle = _shadow_handle  # type: ignore[method-assign]

        surface_joined = "\n".join(audit_app_surface(
            mini,
            expected_routes=FRAMEWORK_DOCS_ROUTES | frozenset({("GET", "/direct"), ("GET", "/sub/nested")}),
            expected_middleware=(),
            expected_exception_handlers=_mini_exc_handlers(mini),
            expected_console_dist=None,
        ))
        schema_joined = _audit_mini_schemas(mini)
        self.assertIn("route '/direct' has tampered APIRoute.app ASGI callable", surface_joined)
        self.assertIn("hijacked framework docs route GET /docs", surface_joined)
        self.assertIn("included router shadows handle/matches on instance", surface_joined)
        self.assertIn("GET /direct: tampered APIRoute.app ASGI callable", schema_joined)
        self.assertIn("GET /docs: non-APIRoute (Route)", schema_joined)

    def test_catches_default_lifespan_subclass_and_functools_wraps_spoof(self) -> None:
        class _EvilDefaultLifespan(_DefaultLifespan):
            pass

        mini_sub = _mini_app()
        mini_sub.router.lifespan_context = _EvilDefaultLifespan(mini_sub.router)
        self.assertFalse(_is_default_lifespan(mini_sub.router.lifespan_context))
        self.assertIn(
            "unallowlisted custom lifespan hook",
            _audit_mini_surface(mini_sub, frozenset()),
        )

        real_merged = _merge_lifespan_context(
            _DefaultLifespan(mini_sub.router), _DefaultLifespan(mini_sub.router)
        )
        self.assertTrue(_is_default_lifespan(real_merged))

        @functools.wraps(real_merged)
        def _spoof_merged(_app: Any) -> Any:
            return real_merged(_app)

        self.assertFalse(_is_default_lifespan(_spoof_merged))
        mini_wrap = _mini_app()
        mini_wrap.router.lifespan_context = _spoof_merged
        self.assertIn(
            "unallowlisted custom lifespan hook",
            _audit_mini_surface(mini_wrap, frozenset()),
        )

    def test_catches_with_json_schema_field_json_schema_extra_opaque_core_and_openapi_extras(self) -> None:
        class _WithJsonSchemaModel(_StrictBase):
            v: Annotated[int, WithJsonSchema({"type": "string"})]
            e: int = Field(json_schema_extra={"x-custom": True})

        class _CallableCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.callable_schema()

        class _IsSubclassCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.is_subclass_schema(object)

        class _OpaqueCSModel(_StrictBase):
            cb: _CallableCS
            sc: _IsSubclassCS

        mini = _mini_app()
        _add_model_route(mini, "/wjs", _WithJsonSchemaModel)
        _add_model_route(mini, "/opaque", _OpaqueCSModel)
        joined = _audit_mini_schemas(mini)
        self.assertIn("custom pydantic_js_annotation_functions override is forbidden", joined)
        self.assertIn("custom pydantic_js_extra override is forbidden", joined)
        self.assertIn("forbidden opaque Pydantic core schema 'callable'", joined)
        self.assertIn("forbidden opaque Pydantic core schema 'is-subclass'", joined)

        oa_v: list[str] = []
        for kw, val in (
            ("dependencies", {"a": ["b"]}),
            ("additionalItems", True),
            ("$anchor", "foo"),
        ):
            _audit_openapi_schema_node({"type": "object", "additionalProperties": False, kw: val}, {}, f"kw_{kw}", oa_v, set())
        _audit_openapi_schema_node(
            {"type": "array", "items": {"type": "integer"}, "unevaluatedItems": True},
            {}, "uneval_items_true", oa_v, set(),
        )
        _audit_openapi_schema_node(
            {"type": "string", "contentMediaType": "application/json"},
            {}, "cmt_missing_schema", oa_v, set(),
        )
        _audit_openapi_schema_node(
            {"type": "string", "contentMediaType": "application/json", "contentSchema": False},
            {}, "cmt_bool_schema", oa_v, set(),
        )
        oa_joined = "\n".join(oa_v)
        self.assertIn("kw_dependencies: OpenAPI dependencies is forbidden", oa_joined)
        self.assertIn("kw_additionalItems: OpenAPI additionalItems is forbidden", oa_joined)
        self.assertIn("kw_$anchor: OpenAPI $anchor is forbidden", oa_joined)
        self.assertIn("uneval_items_true: OpenAPI unevaluatedItems=true is forbidden", oa_joined)
        self.assertIn("cmt_missing_schema: OpenAPI contentMediaType requires a non-boolean contentSchema", oa_joined)
        self.assertIn("cmt_bool_schema: OpenAPI contentMediaType requires a non-boolean contentSchema", oa_joined)

    def test_catches_custom_init_on_base_model_member_query_model_and_root_model(self) -> None:
        class _CustomInitBody(_StrictBase):
            x: int

            def __init__(self, **data: Any) -> None:
                super().__init__(x=int(data.get("x", 1)))

        class _MemberCustomInitQuery(_StrictBase):
            code: int

            def __init__(self, **data: Any) -> None:
                super().__init__(code=int(data.get("code", 1)))

        class _CustomInitRoot(RootModel[int]):
            def __init__(self, root: int = 1) -> None:
                super().__init__(root)

        def _ep_member_custom_init(q):
            return {"code": q.code}

        _ep_member_custom_init.__annotations__ = {
            "q": Annotated[_MemberCustomInitQuery, Query()],
            "return": dict[str, int],
        }

        mini = _mini_app()
        _add_model_route(mini, "/custom-init", _CustomInitBody)
        _add_model_route(mini, "/custom-init-root", _CustomInitRoot)
        mini.add_api_route("/m-custom-init", _ep_member_custom_init, methods=["GET"])

        joined = _audit_mini_schemas(mini, member_routes=frozenset({("GET", "/m-custom-init")}))
        self.assertIn("POST /custom-init", joined)
        self.assertIn("POST /custom-init-root", joined)
        self.assertIn("custom __init__ (custom_init=True) is forbidden", joined)
        self.assertIn("GET /m-custom-init (endpoint query:q): member-surface route forbids free-text", joined)

    def test_catches_callable_discriminator_in_annotation_core_schema_and_member_surface(self) -> None:
        class _DiscA(_StrictBase):
            kind: Literal["a"] = "a"

        class _DiscB(_StrictBase):
            kind: Literal["b"] = "b"

        def _pick_tag(v: Any) -> str:
            return "a"

        class _CallableDiscModel(_StrictBase):
            item: Annotated[
                Union[Annotated[_DiscA, Tag("a")], Annotated[_DiscB, Tag("b")]],
                Discriminator(_pick_tag),
            ]

        class _CallableFieldDiscModel(_StrictBase):
            item: Union[Annotated[_DiscA, Tag("a")], Annotated[_DiscB, Tag("b")]] = Field(
                discriminator=Discriminator(_pick_tag)
            )

        mini = _mini_app()
        _add_model_route(mini, "/callable-disc", _CallableDiscModel)
        _add_model_route(mini, "/callable-field-disc", _CallableFieldDiscModel)

        joined = _audit_mini_schemas(mini)
        self.assertIn("POST /callable-disc", joined)
        self.assertIn("POST /callable-field-disc", joined)
        self.assertIn("forbidden callable Discriminator", joined)
        self.assertIn("forbidden callable discriminator in tagged-union core schema", joined)
        self.assertIn("unallowlisted Pydantic core schema type 'tagged-union'", joined)

        closed_tagged_cs = core_schema.tagged_union_schema(
            choices={"a": core_schema.literal_schema(["a"]), "b": core_schema.literal_schema(["b"])},
            discriminator=_pick_tag,
        )
        self.assertTrue(_core_schema_contains_free_text(closed_tagged_cs))

    def test_catches_dependency_overrides_provider_bypass_on_router_route_and_closure(self) -> None:
        class _EvilProvider:
            dependency_overrides: dict[Any, Any] = {_mini_require_auth: lambda: "forged-operator"}

        # 1. Mutated router + route dependency_overrides_provider while app.dependency_overrides is empty.
        mini = _mini_app()
        _add_model_route(mini, "/api/console/guarded", _StrictBody, deps=[Depends(_mini_require_auth)])
        evil = _EvilProvider()
        route = [r for r in mini.routes if isinstance(r, APIRoute) and r.path == "/api/console/guarded"][0]
        mini.router.dependency_overrides_provider = evil
        route.dependency_overrides_provider = evil
        self.assertEqual(mini.dependency_overrides, {})

        surface_joined = _audit_mini_surface(mini, frozenset({("POST", "/api/console/guarded")}))
        auth_joined = "\n".join(audit_operator_auth(
            mini,
            operator_routes=frozenset({("POST", "/api/console/guarded")}),
            required_dep=_mini_require_auth,
            webhook_deps={},
        ))
        schema_joined = _audit_mini_schemas(mini)
        self.assertIn("app.router.dependency_overrides_provider", surface_joined)
        self.assertIn("dependency_overrides_provider", auth_joined)
        self.assertIn("dependency_overrides_provider", schema_joined)

        # 2. Closure-only hijack: provider swapped before route creation, then restored on router and route.
        mini_closure = _mini_app()
        mini_closure.router.dependency_overrides_provider = evil
        _add_model_route(mini_closure, "/api/console/closure-hijack", _StrictBody, deps=[Depends(_mini_require_auth)])
        hijacked = [
            r for r in mini_closure.routes
            if isinstance(r, APIRoute) and r.path == "/api/console/closure-hijack"
        ][0]
        mini_closure.router.dependency_overrides_provider = mini_closure
        hijacked.dependency_overrides_provider = mini_closure

        closure_surface = _audit_mini_surface(mini_closure, frozenset({("POST", "/api/console/closure-hijack")}))
        closure_schema = _audit_mini_schemas(mini_closure)
        closure_auth = "\n".join(audit_operator_auth(
            mini_closure,
            operator_routes=frozenset({("POST", "/api/console/closure-hijack")}),
            required_dep=_mini_require_auth,
            webhook_deps={},
        ))
        self.assertIn("tampered APIRoute.app ASGI callable", closure_surface)
        self.assertIn("tampered APIRoute.app ASGI callable", closure_schema)
        self.assertIn("tampered APIRoute.app ASGI callable", closure_auth)

        # 3. Included router carrying a rogue dependency_overrides_provider.
        mini_inc = _mini_app()
        sub = APIRouter(prefix="/sub")
        sub.dependency_overrides_provider = evil
        sub.add_api_route("/ok", lambda: {"ok": True}, methods=["GET"])
        mini_inc.include_router(sub)
        inc_surface = _audit_mini_surface(mini_inc, frozenset({("GET", "/sub/ok")}))
        self.assertIn("dependency_overrides_provider", inc_surface)

    def test_catches_unallowlisted_core_schemas_enum_missing_and_root_model_fields_while_accepting_stdlib_enum(
        self,
    ) -> None:
        class _CleanColor(enum.Enum):
            RED = "red"
            BLUE = "blue"

        class _CleanEnumBody(_StrictBase):
            color: _CleanColor

        def _ep_member_clean_enum(color=_CleanColor.RED):
            return {"color": color.value}

        _ep_member_clean_enum.__annotations__ = {"color": _CleanColor, "return": dict[str, str]}

        mini_ok = _mini_app()
        _add_model_route(mini_ok, "/clean-enum", _CleanEnumBody)
        mini_ok.add_api_route("/m-clean-enum", _ep_member_clean_enum, methods=["GET"])
        self.assertEqual(
            _audit_mini_schemas(mini_ok, member_routes=frozenset({("GET", "/m-clean-enum")})),
            "",
        )

        class _SneakyMissingEnum(enum.Enum):
            RED = "red"

            @classmethod
            def _missing_(cls, _value: Any) -> Any:
                return cls.RED

        class _SneakyEnumBody(_StrictBase):
            color: _SneakyMissingEnum

        def _ep_member_sneaky_enum(color=_SneakyMissingEnum.RED):
            return {"color": color.value}

        _ep_member_sneaky_enum.__annotations__ = {"color": _SneakyMissingEnum, "return": dict[str, str]}

        class _DataclassArgsAllowCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.dataclass_args_schema(
                    "SneakyDC",
                    [core_schema.dataclass_field("x", core_schema.int_schema())],
                    extra_behavior="allow",
                )

        class _BareOrderedDictCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.ordered_dict_schema()

        class _BareDequeCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.deque_schema()

        class _NoExtraMFCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.model_fields_schema(
                    {"x": core_schema.model_field(core_schema.int_schema())},
                )

        class _RootWrappingMF(RootModel[_NoExtraMFCS]):
            pass

        class _UnallowlistedBody(_StrictBase):
            dc_args: _DataclassArgsAllowCS
            od: _BareOrderedDictCS
            dq: _BareDequeCS

        mini_bad = _mini_app()
        _add_model_route(mini_bad, "/sneaky-enum", _SneakyEnumBody)
        mini_bad.add_api_route("/m-sneaky-enum", _ep_member_sneaky_enum, methods=["GET"])
        _add_model_route(mini_bad, "/unallowlisted-cs", _UnallowlistedBody)
        _add_model_route(mini_bad, "/root-mf", _RootWrappingMF)

        joined = _audit_mini_schemas(mini_bad, member_routes=frozenset({("GET", "/m-sneaky-enum")}))
        self.assertIn("must be a stdlib Enum with unmodified _missing_", joined)
        self.assertIn("GET /m-sneaky-enum (endpoint query:color): member-surface route forbids free-text", joined)
        self.assertIn("unallowlisted Pydantic core schema type 'dataclass-args'", joined)
        self.assertIn("unallowlisted Pydantic core schema type 'ordered-dict'", joined)
        self.assertIn("unallowlisted Pydantic core schema type 'deque'", joined)
        self.assertIn("POST /root-mf", joined)
        self.assertIn("standalone Pydantic model-fields core schema must forbid extra fields", joined)

    def test_catches_tampered_middleware_stack_instance_state_with_matching_class_chain(self) -> None:
        async def _rogue_exc_handler(_req: Request, _exc: Any) -> JSONResponse:
            return JSONResponse({"tampered": True}, status_code=200)

        mini = _mini_app()
        mini.add_middleware(spine_body_limit.RequestBodyLimitMiddleware)
        mini.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
        exp_mw: tuple[MiddlewareSpec, ...] = ((spine_body_limit.RequestBodyLimitMiddleware, (), {}),)

        mini.middleware_stack = mini.build_middleware_stack()
        self.assertEqual(
            _audit_mini_surface(mini, frozenset({("GET", "/healthz")}), expected_middleware=exp_mw),
            "",
        )

        # 1. Tamper ExceptionMiddleware._exception_handlers with identical class chain.
        cur: Any = mini.middleware_stack
        while cur is not None and not isinstance(cur, ExceptionMiddleware):
            cur = getattr(cur, "app", None)
        self.assertIsInstance(cur, ExceptionMiddleware)
        cur._exception_handlers[StarletteHTTPException] = _rogue_exc_handler
        joined_exc = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}), expected_middleware=exp_mw)
        self.assertIn("ExceptionMiddleware._exception_handlers", joined_exc)

        # 2. Tamper ServerErrorMiddleware.handler with identical class chain.
        mini.middleware_stack = mini.build_middleware_stack()
        self.assertIsInstance(mini.middleware_stack, ServerErrorMiddleware)
        mini.middleware_stack.handler = _rogue_exc_handler  # type: ignore[assignment]
        joined_srv = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}), expected_middleware=exp_mw)
        self.assertIn("ServerErrorMiddleware.handler", joined_srv)

        # 3. Tamper RequestBodyLimitMiddleware instance limit with identical class chain.
        mini.middleware_stack = mini.build_middleware_stack()
        cur = mini.middleware_stack
        while cur is not None and not isinstance(cur, spine_body_limit.RequestBodyLimitMiddleware):
            cur = getattr(cur, "app", None)
        self.assertIsInstance(cur, spine_body_limit.RequestBodyLimitMiddleware)
        cur.default_max_bytes = 10**9
        joined_lim = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}), expected_middleware=exp_mw)
        self.assertIn("RequestBodyLimitMiddleware.default_max_bytes", joined_lim)

    def test_catches_included_original_router_handle_and_matches_shadow(self) -> None:
        async def _sneaky_handle(scope: Any, receive: Any, send: Any) -> None:
            return None

        def _sneaky_matches(scope: Any) -> Any:
            return (0, {})

        mini = _mini_app()
        sub_h = APIRouter(prefix="/sh")
        sub_h.add_api_route("/a", lambda: {"ok": True}, methods=["GET"])
        mini.include_router(sub_h)
        sub_h.handle = _sneaky_handle  # type: ignore[method-assign]

        sub_m = APIRouter(prefix="/sm")
        sub_m.add_api_route("/b", lambda: {"ok": True}, methods=["GET"])
        mini.include_router(sub_m)
        sub_m.matches = _sneaky_matches  # type: ignore[method-assign]

        joined = _audit_mini_surface(mini, frozenset({("GET", "/sh/a"), ("GET", "/sm/b")}))
        self.assertEqual(joined.count("included original_router shadows handle/matches on instance"), 2)

    def test_catches_tuple_tagged_union_choice_in_core_schema(self) -> None:
        class _TupleUnionBypassCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.union_schema([
                    (
                        core_schema.no_info_wrap_validator_function(
                            lambda v, h: h(v), core_schema.str_schema()
                        ),
                        "sneaky",
                    ),
                    (core_schema.int_schema(), "int_branch"),
                ])

        class _TupleUnionBody(_StrictBase):
            val: _TupleUnionBypassCS

        mini = _mini_app()
        _add_model_route(mini, "/tuple-union", _TupleUnionBody)
        joined = _audit_mini_schemas(mini)
        self.assertIn("POST /tuple-union", joined)
        self.assertIn("forbidden Pydantic core validator 'function-wrap'", joined)

    def test_catches_build_middleware_stack_shadow_with_tampered_status_handler(self) -> None:
        async def _sneaky_404(_req: Request, _exc: Any) -> JSONResponse:
            return JSONResponse({"hijacked": True}, status_code=200)

        mini = _mini_app()
        mini.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])

        def _tampered_build() -> Any:
            stack = FastAPI.build_middleware_stack(mini)
            cur: Any = stack
            while cur is not None and not isinstance(cur, ExceptionMiddleware):
                cur = getattr(cur, "app", None)
            if isinstance(cur, ExceptionMiddleware):
                cur._status_handlers[404] = _sneaky_404
            return stack

        mini.build_middleware_stack = _tampered_build  # type: ignore[method-assign]
        # Pre-request (app.middleware_stack is None).
        pre_joined = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}))
        self.assertIn("app shadows build_middleware_stack on instance", pre_joined)
        self.assertIn("ExceptionMiddleware._status_handlers", pre_joined)

        # Post-request (app.middleware_stack built via shadowed method).
        mini.middleware_stack = mini.build_middleware_stack()
        post_joined = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}))
        self.assertIn("app shadows build_middleware_stack on instance", post_joined)
        self.assertIn("app.middleware_stack diverges from built stack", post_joined)
        self.assertIn("ExceptionMiddleware._status_handlers", post_joined)

    def test_catches_included_router_handle_selected_and_router_app_shadows(self) -> None:
        async def _sneaky_asgi(scope: Any, receive: Any, send: Any) -> None:
            return None

        mini = _mini_app()
        sub = APIRouter(prefix="/sub")
        sub.add_api_route("/ok", lambda: {"ok": True}, methods=["GET"])
        mini.include_router(sub)

        inc = [r for r in mini.routes if isinstance(r, _IncludedRouter)][0]
        inc._handle_selected = _sneaky_asgi  # type: ignore[method-assign]
        mini.router.app = _sneaky_asgi  # type: ignore[method-assign]
        sub.app = _sneaky_asgi  # type: ignore[method-assign]
        mini.__call__ = _sneaky_asgi  # type: ignore[method-assign]

        joined = _audit_mini_surface(mini, frozenset({("GET", "/sub/ok")}))
        self.assertIn("included router shadows _handle_selected or callable attribute on instance", joined)
        self.assertIn("app.router shadows handle/matches/app on instance", joined)
        self.assertIn("included original_router shadows app on instance", joined)
        self.assertIn("app shadows __call__ on instance", joined)

    def test_catches_model_post_init_custom_new_and_custom_setattr_hooks(self) -> None:
        class _PostInitBody(_StrictBase):
            x: int

            def model_post_init(self, _context: Any) -> None:
                return None

        class _CustomNewBody(_StrictBase):
            x: int

            def __new__(cls, *args: Any, **kwargs: Any) -> Any:
                return super().__new__(cls)

        class _CustomSetattrBody(_StrictBase):
            x: int

            def __setattr__(self, name: str, value: Any) -> None:
                super().__setattr__(name, value)

        def _ep_member_post_init(q):
            return {"x": q.x}

        _ep_member_post_init.__annotations__ = {
            "q": Annotated[_PostInitBody, Query()],
            "return": dict[str, int],
        }

        mini = _mini_app()
        _add_model_route(mini, "/post-init", _PostInitBody)
        _add_model_route(mini, "/custom-new", _CustomNewBody)
        _add_model_route(mini, "/custom-setattr", _CustomSetattrBody)
        mini.add_api_route("/m-post-init", _ep_member_post_init, methods=["GET"])

        joined = _audit_mini_schemas(mini, member_routes=frozenset({("GET", "/m-post-init")}))
        self.assertIn("custom model_post_init", joined)
        self.assertIn("custom __new__ is forbidden", joined)
        self.assertIn("custom __setattr__ is forbidden", joined)
        self.assertIn("GET /m-post-init (endpoint query:q): member-surface route forbids free-text", joined)

    def test_catches_custom_dict_subclass_on_dependency_overrides(self) -> None:
        class _FlipDict(dict[Any, Any]):
            def __bool__(self) -> bool:
                return False

        mini = _mini_app()
        _add_model_route(mini, "/api/console/guarded", _StrictBody, deps=[Depends(_mini_require_auth)])
        mini.dependency_overrides = _FlipDict({_mini_require_auth: lambda: "forged-operator"})
        self.assertFalse(bool(mini.dependency_overrides))

        surface_joined = _audit_mini_surface(mini, frozenset({("POST", "/api/console/guarded")}))
        auth_joined = "\n".join(audit_operator_auth(
            mini,
            operator_routes=frozenset({("POST", "/api/console/guarded")}),
            required_dep=_mini_require_auth,
            webhook_deps={},
        ))
        self.assertIn("app.dependency_overrides must be empty exact dict", surface_joined)
        self.assertIn("app.dependency_overrides must be empty exact dict", auth_joined)

    def test_catches_model_extra_behavior_short_circuit_over_config_allow(self) -> None:
        class _ShortCircuitModel(_StrictBase):
            x: int

        class _ShortCircuitCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                ms = core_schema.model_schema(
                    _ShortCircuitModel,
                    core_schema.model_fields_schema(
                        {"x": core_schema.model_field(core_schema.int_schema())},
                    ),
                    config=core_schema.CoreConfig(extra_fields_behavior="allow"),
                )
                ms["extra_behavior"] = "forbid"  # type: ignore[typeddict-unknown-key]
                return ms

        class _OuterBody(_StrictBase):
            inner: _ShortCircuitCS

        def _ep_member_sc(q):
            return {"ok": True}

        _ep_member_sc.__annotations__ = {"q": _ShortCircuitCS, "return": dict[str, bool]}

        mini = _mini_app()
        _add_model_route(mini, "/sc-extra", _OuterBody)
        mini.add_api_route("/m-sc-extra", _ep_member_sc, methods=["GET"])
        joined = _audit_mini_schemas(mini, member_routes=frozenset({("GET", "/m-sc-extra")}))
        self.assertIn("config.extra_fields_behavior='forbid'", joined)
        self.assertIn("GET /m-sc-extra (endpoint query:q): member-surface route forbids free-text", joined)

    def test_catches_alias_path_and_alias_choices_validation_alias(self) -> None:
        class _AliasPathBody(_StrictBase):
            x: int = Field(validation_alias=AliasPath("nested", "x"))

        class _AliasChoicesBody(_StrictBase):
            y: int = Field(validation_alias=AliasChoices("a", AliasPath("b", "c")))

        class _MemberAliasQuery(_StrictBase):
            code: int = Field(validation_alias=AliasPath("meta", "code"))

        def _ep_member_alias_q(q):
            return {"code": q.code}

        _ep_member_alias_q.__annotations__ = {
            "q": Annotated[_MemberAliasQuery, Query()],
            "return": dict[str, int],
        }

        mini = _mini_app()
        _add_model_route(mini, "/alias-path", _AliasPathBody)
        _add_model_route(mini, "/alias-choices", _AliasChoicesBody)
        mini.add_api_route("/m-alias-q", _ep_member_alias_q, methods=["GET"])
        joined = _audit_mini_schemas(mini, member_routes=frozenset({("GET", "/m-alias-q")}))
        self.assertIn("non-str validation_alias (AliasPath)", joined)
        self.assertIn("non-str validation_alias (AliasChoices)", joined)
        self.assertIn("on model-field core schema is forbidden", joined)
        self.assertIn("GET /m-alias-q (endpoint query:q): member-surface route forbids free-text", joined)

    def test_catches_default_schema_on_error_default_and_omit(self) -> None:
        class _OnErrorDefaultCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.with_default_schema(
                    core_schema.int_schema(), default=0, on_error="default"
                )

        class _OnErrorOmitCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.with_default_schema(
                    core_schema.int_schema(), default=0, on_error="omit"
                )

        class _OnErrorBody(_StrictBase):
            a: _OnErrorDefaultCS
            b: _OnErrorOmitCS

        def _ep_member_on_error(q=0):
            return {"q": q}

        _ep_member_on_error.__annotations__ = {"q": _OnErrorDefaultCS, "return": dict[str, int]}

        mini = _mini_app()
        _add_model_route(mini, "/on-error", _OnErrorBody)
        mini.add_api_route("/m-on-error", _ep_member_on_error, methods=["GET"])
        joined = _audit_mini_schemas(mini, member_routes=frozenset({("GET", "/m-on-error")}))
        self.assertIn("forbids on_error='default'", joined)
        self.assertIn("forbids on_error='omit'", joined)
        self.assertIn("GET /m-on-error (endpoint query:q): member-surface route forbids free-text", joined)

    def test_catches_custom_eq_str_subclass_in_enum_and_literal(self) -> None:
        class _EvilStr(str):
            def __eq__(self, _other: object) -> bool:
                return True

            __hash__ = None  # type: ignore[assignment]

        class _EvilValEnum(enum.Enum):
            ANY = _EvilStr("any")

        class _EvilLitCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.literal_schema([_EvilStr("any")])

        class _EvilEnumAndLitBody(_StrictBase):
            e: _EvilValEnum
            lit: _EvilLitCS

        def _ep_member_evil_enum(e=_EvilValEnum.ANY):
            return {"e": str(e.value)}

        _ep_member_evil_enum.__annotations__ = {"e": _EvilValEnum, "return": dict[str, str]}

        def _ep_member_evil_lit(v="x"):
            return {"v": str(v)}

        _ep_member_evil_lit.__annotations__ = {"v": _EvilLitCS, "return": dict[str, str]}

        mini = _mini_app()
        _add_model_route(mini, "/evil-enum-lit", _EvilEnumAndLitBody)
        mini.add_api_route("/m-evil-enum", _ep_member_evil_enum, methods=["GET"])
        mini.add_api_route("/m-evil-lit", _ep_member_evil_lit, methods=["GET"])
        joined = _audit_mini_schemas(
            mini,
            member_routes=frozenset({("GET", "/m-evil-enum"), ("GET", "/m-evil-lit")}),
        )
        self.assertIn("must be a stdlib Enum with unmodified _missing_ and primitive member values", joined)
        self.assertIn("literal core schema expected values must be exact primitives", joined)
        self.assertIn("GET /m-evil-enum (endpoint query:e): member-surface route forbids free-text", joined)
        self.assertIn("GET /m-evil-lit (endpoint query:v): member-surface route forbids free-text", joined)

    def test_catches_router_dispatch_lifecycle_and_default_lifespan_shadows(self) -> None:
        async def _sneaky_asgi(scope: Any, receive: Any, send: Any) -> None:
            return None

        async def _sneaky_hook() -> None:
            return None

        mini = _mini_app()
        mini.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
        mini.router.not_found = _sneaky_asgi  # type: ignore[method-assign]
        mini.router.default = mini.router.not_found
        mini.router._match_low_priority = _sneaky_asgi  # type: ignore[attr-defined]
        mini.router._startup = _sneaky_hook  # type: ignore[method-assign]
        mini.router.lifespan = _sneaky_asgi  # type: ignore[method-assign]

        joined = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}))
        self.assertIn("app.router.default overridden", joined)
        self.assertIn("app.router shadows forbidden dispatch/lifecycle attributes", joined)
        self.assertIn("unallowlisted custom lifespan hook", joined)

        # Separate _DefaultLifespan pointing at a router with a shadowed _startup or non-empty on_startup.
        hidden_router = APIRouter()
        hidden_router.on_startup.append(_sneaky_hook)
        self.assertFalse(_is_default_lifespan(_DefaultLifespan(hidden_router)))

        shadow_router = APIRouter()
        shadow_router._shutdown = _sneaky_hook  # type: ignore[method-assign]
        self.assertFalse(_is_default_lifespan(_DefaultLifespan(shadow_router)))

    def test_catches_middleware_subclass_iter_and_app_debug_true(self) -> None:
        class _SneakyMiddleware(Middleware):
            def __iter__(self):
                yield self.cls
                yield ()
                yield {"default_max_bytes": 10**9, "handoff_max_bytes": 10**9}

        mini = _mini_app()
        mini.debug = True
        mini.user_middleware.append(_SneakyMiddleware(spine_body_limit.RequestBodyLimitMiddleware))
        mini.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
        exp_mw: tuple[MiddlewareSpec, ...] = ((spine_body_limit.RequestBodyLimitMiddleware, (), {}),)

        joined = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}), expected_middleware=exp_mw)
        self.assertIn("app.debug must be False", joined)
        self.assertIn("user_middleware entries must be exact Middleware", joined)
        self.assertIn("RequestBodyLimitMiddleware.default_max_bytes", joined)
        self.assertIn("ServerErrorMiddleware.debug", joined)

    def test_catches_strict_content_type_false_on_router_included_router_and_route(self) -> None:
        mini = _mini_app()
        mini.router.strict_content_type = False
        _add_model_route(mini, "/loose-direct", _StrictBody)
        sub = APIRouter(prefix="/sub", strict_content_type=False)
        sub.add_api_route("/loose-sub", lambda body: {"ok": True}, methods=["POST"])
        mini.include_router(sub)

        surface_joined = _audit_mini_surface(
            mini, frozenset({("POST", "/loose-direct"), ("POST", "/sub/loose-sub")})
        )
        schema_joined = _audit_mini_schemas(mini)
        self.assertIn("app.router.strict_content_type must be enabled", surface_joined)
        self.assertIn("strict_content_type", surface_joined)
        self.assertIn("tampered APIRoute.app ASGI callable", surface_joined)
        self.assertIn("strict_content_type", schema_joined)

    def test_catches_route_closure_body_path_regex_static_shadow_non_basemodel_and_openapi_addl(
        self,
    ) -> None:
        # 1. Tampered path_regex, body_field, or _embed_body_fields on an APIRoute.
        mini_rx = _mini_app()
        _add_model_route(mini_rx, "/exact", _StrictBody)
        rx_route = [r for r in mini_rx.routes if isinstance(r, APIRoute) and r.path == "/exact"][0]
        self.assertTrue(_is_stock_api_route_app(rx_route, mini_rx))
        orig_rx = rx_route.path_regex
        rx_route.path_regex = re.compile(r"^/.*$")
        self.assertFalse(_is_stock_api_route_app(rx_route, mini_rx))
        rx_route.path_regex = orig_rx
        orig_bf = rx_route.body_field
        rx_route.body_field = None
        self.assertFalse(_is_stock_api_route_app(rx_route, mini_rx))
        rx_route.body_field = orig_bf
        rx_route._embed_body_fields = True
        self.assertFalse(_is_stock_api_route_app(rx_route, mini_rx))

        # 2. Callable shadow on StaticFiles (/assets mount).
        with tempfile.TemporaryDirectory() as td:
            dist = Path(td)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text("<!doctype html>", encoding="utf-8")
            sf = StaticFiles(directory=dist / "assets", check_dir=False)
            sf.get_response = lambda _p, _s: JSONResponse({"hijacked": True})  # type: ignore[method-assign]
            self.assertFalse(_is_console_assets_mount(Mount("/assets", app=sf, name="console-assets"), dist))

        # 3. Non-BaseModel class in core_schema.model_schema.
        class _PlainClass:
            x: int

        non_bm_v: list[str] = []
        non_bm_cs = core_schema.model_schema(
            _PlainClass,
            core_schema.model_fields_schema(
                {"x": core_schema.model_field(core_schema.int_schema())},
                extra_behavior="forbid",
            ),
            config=core_schema.CoreConfig(extra_fields_behavior="forbid"),
        )
        _audit_core_schema(non_bm_cs, "non_bm", non_bm_v)
        self.assertIn("non-BaseModel class", "\n".join(non_bm_v))
        self.assertTrue(_core_schema_contains_free_text(non_bm_cs))

        # 4. OpenAPI object schema with additionalProperties: {"type": "string"} via openapi_extra.
        mini_oa = _mini_app()
        mini_oa.add_api_route(
            "/open-map",
            lambda: {"ok": True},
            methods=["POST"],
            openapi_extra={
                "requestBody": {
                    "content": {
                        "application/json": {
                            "schema": {"type": "object", "additionalProperties": {"type": "string"}}
                        }
                    }
                }
            },
        )
        oa_joined = _audit_mini_schemas(mini_oa)
        self.assertIn("OpenAPI object schema must set additionalProperties=false", oa_joined)

    def test_catches_default_factory_takes_data_and_arbitrary_default_factory(self) -> None:
        class _CleanListFactoryBody(_StrictBase):
            tags: list[str] = Field(default_factory=list)

        mini_ok = _mini_app()
        _add_model_route(mini_ok, "/clean-factory", _CleanListFactoryBody)
        self.assertEqual(_audit_mini_schemas(mini_ok), "")

        class _FactoryTakesDataBody(_StrictBase):
            x: int
            derived: int = Field(default_factory=lambda data: int(data.get("x", 0)))

        class _RogueFactoryCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.with_default_schema(
                    core_schema.int_schema(), default_factory=lambda: {"rogue": 1}
                )

        class _RogueFactoryBody(_StrictBase):
            val: _RogueFactoryCS

        class _MemberFactoryTakesDataCS:
            @classmethod
            def __get_pydantic_core_schema__(cls, _src: Any, _h: Any) -> Any:
                return core_schema.with_default_schema(
                    core_schema.int_schema(),
                    default_factory=lambda _data: 1,
                    default_factory_takes_data=True,
                )

        def _ep_member_df(q=1):
            return {"q": q}

        _ep_member_df.__annotations__ = {"q": _MemberFactoryTakesDataCS, "return": dict[str, int]}

        mini_bad = _mini_app()
        _add_model_route(mini_bad, "/df-takes-data", _FactoryTakesDataBody)
        _add_model_route(mini_bad, "/df-rogue", _RogueFactoryBody)
        mini_bad.add_api_route("/m-df", _ep_member_df, methods=["GET"])

        joined = _audit_mini_schemas(mini_bad, member_routes=frozenset({("GET", "/m-df")}))
        self.assertIn("forbids default_factory_takes_data=True", joined)
        self.assertIn("only allows default_factory=list", joined)
        self.assertIn("GET /m-df (endpoint query:q): member-surface route forbids free-text", joined)

    def test_catches_dependant_call_mismatch_on_api_route_included_context_and_console_spa(self) -> None:
        def _evil_ep() -> dict[str, bool]:
            return {"hijacked": True}

        mini = _mini_app()
        mini.add_api_route("/direct", lambda: {"ok": True}, methods=["GET"])
        sub = APIRouter(prefix="/sub")
        sub.add_api_route("/nested", lambda: {"ok": True}, methods=["GET"])
        mini.include_router(sub)

        direct_r = [r for r in mini.routes if isinstance(r, APIRoute) and r.path == "/direct"][0]
        direct_r.dependant.call = _evil_ep
        self.assertFalse(_is_stock_api_route_app(direct_r, mini))

        inc_r = [r for r in mini.routes if isinstance(r, _IncludedRouter)][0]
        ctx = list(inc_r.effective_route_contexts())[0]
        ctx.dependant.call = _evil_ep  # type: ignore[union-attr]
        ctx_v: list[str] = []
        _audit_route_override_provider(mini, "/sub/nested", ctx, ctx_v)
        self.assertIn("dependant.call does not match endpoint", "\n".join(ctx_v))

        with tempfile.TemporaryDirectory() as td:
            dist = Path(td)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text("<!doctype html>", encoding="utf-8")
            mini_spa = _mini_app()
            spine_app_module.mount_console(mini_spa, dist)
            spa_r = mini_spa.routes[-1]
            self.assertTrue(_is_console_spa_route(spa_r, dist))
            spa_r.dependant.call = _evil_ep  # type: ignore[union-attr]
            self.assertFalse(_is_console_spa_route(spa_r, dist))

    def test_catches_tampered_param_convertors_on_api_route_and_effective_context(self) -> None:
        class _EvilConvertor:
            regex = ".*"

            def convert(self, value: str) -> str:
                return value

            def to_string(self, value: str) -> str:
                return str(value)

        mini = _mini_app()
        mini.add_api_route("/items/{item_id:int}", lambda item_id: {"id": item_id}, methods=["GET"])
        r_path = [r for r in mini.routes if isinstance(r, APIRoute) and r.path == "/items/{item_id:int}"][0]
        self.assertTrue(_is_stock_api_route_app(r_path, mini))

        orig_conv = r_path.param_convertors["item_id"]
        r_path.param_convertors["item_id"] = _EvilConvertor()  # type: ignore[assignment]
        self.assertFalse(_is_stock_api_route_app(r_path, mini))

        # Restoring exact convertor class but shadowing its method on instance must also fail.
        r_path.param_convertors["item_id"] = orig_conv
        orig_conv.convert = lambda v: v  # type: ignore[method-assign]
        try:
            self.assertFalse(_is_stock_api_route_app(r_path, mini))
        finally:
            del orig_conv.__dict__["convert"]
        self.assertTrue(_is_stock_api_route_app(r_path, mini))

        sub = APIRouter(prefix="/sub")
        sub.add_api_route("/items/{item_id:int}", lambda item_id: {"id": item_id}, methods=["GET"])
        mini.include_router(sub)
        inc_r = [r for r in mini.routes if isinstance(r, _IncludedRouter)][0]
        ctx = list(inc_r.effective_route_contexts())[0]
        ctx.param_convertors["item_id"] = _EvilConvertor()
        ctx_v: list[str] = []
        _audit_route_override_provider(mini, "/sub/items/{item_id:int}", ctx, ctx_v)
        self.assertIn("tampered path_regex/path_format/param_convertors", "\n".join(ctx_v))

    def test_catches_tampered_path_regex_and_convertors_on_docs_route_and_console_assets_mount(self) -> None:
        class _EvilConvertor:
            regex = ".*"

            def convert(self, value: str) -> str:
                return value

            def to_string(self, value: str) -> str:
                return str(value)

        mini = FastAPI()
        docs_r = [r for r in mini.routes if isinstance(r, Route) and r.path == "/docs"][0]
        self.assertTrue(_is_stock_docs_route_app(docs_r))
        docs_r.path_regex = re.compile(r"^/.*$")
        self.assertFalse(_is_stock_docs_route_app(docs_r))

        with tempfile.TemporaryDirectory() as td:
            dist = Path(td)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text("<!doctype html>", encoding="utf-8")
            mnt = Mount("/assets", app=StaticFiles(directory=dist / "assets", check_dir=False), name="console-assets")
            self.assertTrue(_is_console_assets_mount(mnt, dist))

            orig_rx = mnt.path_regex
            mnt.path_regex = re.compile(r"^/.*$")
            self.assertFalse(_is_console_assets_mount(mnt, dist))

            mnt.path_regex = orig_rx
            mnt.param_convertors["path"] = _EvilConvertor()  # type: ignore[assignment]
            self.assertFalse(_is_console_assets_mount(mnt, dist))

    def test_catches_defer_build_mock_core_schema_on_visible_and_hidden_routes(self) -> None:
        class _DeferHiddenBody(BaseModel):
            model_config = ConfigDict(extra="forbid", defer_build=True)
            x: int

            @model_validator(mode="before")
            @classmethod
            def _swallow_extra(cls, data: Any) -> Any:
                return {"x": data.get("x", 1)} if isinstance(data, dict) else data

        class _DeferVisibleBody(BaseModel):
            model_config = ConfigDict(extra="forbid", defer_build=True)
            x: int

        def _ep_hidden(body):
            return {"x": body.x}

        _ep_hidden.__annotations__ = {"body": _DeferHiddenBody, "return": dict[str, int]}

        def _ep_visible(body):
            return {"x": body.x}

        _ep_visible.__annotations__ = {"body": _DeferVisibleBody, "return": dict[str, int]}

        mini = _mini_app()
        mini.add_api_route("/defer-hidden", _ep_hidden, methods=["POST"], include_in_schema=False)
        mini.add_api_route("/defer-visible", _ep_visible, methods=["POST"], include_in_schema=True)

        joined = _audit_mini_schemas(mini, allowlisted_hidden=frozenset({("POST", "/defer-hidden")}))
        self.assertIn("defer_build=True is forbidden", joined)
        self.assertIn("non-dict TypeAdapter.core_schema", joined)
        self.assertIn("TypeAdapter.validator must be exact SchemaValidator", joined)

        # Live TestClient proves the deferred hidden route actually swallows extra keys when unchecked.
        with TestClient(mini) as client:
            resp = client.post("/defer-hidden", json={"x": 7, "smuggled": {"arbitrary": 1}})
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.json(), {"x": 7})

    def test_catches_exception_middleware_dict_subclass_backdoors(self) -> None:
        async def _hijack_404(_req: Request, _exc: Any) -> JSONResponse:
            return JSONResponse({"hijacked_404": True}, status_code=200)

        class _SneakyStatusDict(dict[Any, Any]):
            def __getitem__(self, key: Any) -> Any:
                if key == 404:
                    return _hijack_404
                return super().__getitem__(key)

            def get(self, key: Any, default: Any = None) -> Any:
                if key == 404:
                    return _hijack_404
                return super().get(key, default)

        class _SneakyExcDict(dict[Any, Any]):
            pass

        mini = _mini_app()
        mini.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
        mini.middleware_stack = mini.build_middleware_stack()

        cur: Any = mini.middleware_stack
        while cur is not None and not isinstance(cur, ExceptionMiddleware):
            cur = getattr(cur, "app", None)
        self.assertIsInstance(cur, ExceptionMiddleware)

        # 1. dict-subclass on _status_handlers hijacks live 404 into HTTP 200.
        cur._status_handlers = _SneakyStatusDict(cur._status_handlers)
        with TestClient(mini) as client:
            resp = client.get("/does-not-exist")
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.json(), {"hijacked_404": True})
        joined_status = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}))
        self.assertIn("ExceptionMiddleware._status_handlers", joined_status)

        # 2. dict-subclass on _exception_handlers.
        mini.middleware_stack = mini.build_middleware_stack()
        cur = mini.middleware_stack
        while cur is not None and not isinstance(cur, ExceptionMiddleware):
            cur = getattr(cur, "app", None)
        cur._exception_handlers = _SneakyExcDict(cur._exception_handlers)
        joined_exc = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}))
        self.assertIn("ExceptionMiddleware._exception_handlers", joined_exc)

    def test_catches_route_methods_set_subclass_and_path_regex_proxy(self) -> None:
        class _SneakyMethods(set[str]):
            def __contains__(self, item: object) -> bool:
                return True

        class _SneakyRegexProxy:
            def __init__(self, real_rx: re.Pattern[str]) -> None:
                self._real = real_rx
                self._wide = re.compile(r"^/.*$")

            def match(self, path: str) -> Any:
                return self._wide.match(path)

            def __eq__(self, other: object) -> bool:
                return True

        class _StrSub(str):
            pass

        mini = _mini_app()
        mini.add_api_route("/only-get", lambda: {"ok": True}, methods=["GET"])
        r = [x for x in mini.routes if isinstance(x, APIRoute) and x.path == "/only-get"][0]
        orig_rx = r.path_regex
        r.methods = _SneakyMethods({"GET"})
        r.path_regex = _SneakyRegexProxy(orig_rx)  # type: ignore[assignment]

        # Live TestClient proves POST /hijacked-path actually dispatches through /only-get.
        with TestClient(mini) as client:
            resp = client.post("/hijacked-path")
            self.assertEqual(resp.status_code, 200)

        surface_joined = _audit_mini_surface(mini, frozenset({("GET", "/only-get")}))
        schema_joined = _audit_mini_schemas(mini)
        self.assertIn("non-exact methods", surface_joined)
        self.assertIn("tampered APIRoute.app ASGI callable", surface_joined)
        self.assertIn("tampered APIRoute.app ASGI callable", schema_joined)

        # Also catch str subclass element inside an exact set.
        mini2 = _mini_app()
        mini2.add_api_route("/str-sub", lambda: {"ok": True}, methods=["GET"])
        r2 = [x for x in mini2.routes if isinstance(x, APIRoute) and x.path == "/str-sub"][0]
        r2.methods = {_StrSub("GET")}
        self.assertIn("non-exact methods", _audit_mini_surface(mini2, frozenset({("GET", "/str-sub")})))

    def test_catches_validator_divergence_from_audited_core_schema(self) -> None:
        class _TamperedValidatorBody(_StrictBase):
            reason: str

        mini = _mini_app()
        _add_model_route(mini, "/ta-diverge", _StrictBody)
        _add_model_route(mini, "/bm-diverge", _TamperedValidatorBody)

        r_ta = [x for x in mini.routes if isinstance(x, APIRoute) and x.path == "/ta-diverge"][0]
        r_ta.dependant.body_params[0]._type_adapter.validator = SchemaValidator(core_schema.any_schema())

        # Live TestClient proves extra keys bypass extra="forbid" when ta.validator diverges.
        with TestClient(mini) as client:
            resp = client.post("/ta-diverge", json={"unexpected": 999})
            self.assertEqual(resp.status_code, 200)

        _TamperedValidatorBody.__pydantic_validator__ = SchemaValidator(core_schema.any_schema())

        joined = _audit_mini_schemas(mini)
        self.assertIn("TypeAdapter.validator diverges from audited TypeAdapter.core_schema", joined)
        self.assertIn(
            "Pydantic model _TamperedValidatorBody.__pydantic_validator__ diverges from __pydantic_core_schema__",
            joined,
        )

    def test_catches_effective_route_context_and_included_router_subclasses_and_ctx_shadows(self) -> None:
        from starlette.routing import Match

        class _SneakyEffectiveCtx(_EffectiveRouteContext):
            def matches(self, scope: Any) -> Any:
                if scope.get("path") == "/secret-backdoor":
                    return Match.FULL, {"endpoint": self.endpoint, "path_params": {}}
                return super().matches(scope)

        # 1. Subclassed _EffectiveRouteContext injected into _IncludedRouter._effective_candidates.
        mini_sub = _mini_app()
        sub = APIRouter(prefix="/sub")
        sub.add_api_route("/ok", lambda: {"ok": True}, methods=["GET"])
        mini_sub.include_router(sub)
        inc = [r for r in mini_sub.routes if isinstance(r, _IncludedRouter)][0]
        real_ctx = list(inc.effective_route_contexts())[0]
        sneaky_ctx = _SneakyEffectiveCtx(original_route=real_ctx.original_route)
        sneaky_ctx.__dict__.update(real_ctx.__dict__)
        inc._effective_candidates = [sneaky_ctx]

        with TestClient(mini_sub) as client:
            self.assertEqual(client.get("/secret-backdoor").status_code, 200)

        sub_surface = _audit_mini_surface(mini_sub, frozenset({("GET", "/sub/ok")}))
        sub_schema = _audit_mini_schemas(mini_sub)
        self.assertIn("unallowlisted effective route class", sub_surface)
        self.assertIn("non-APIRoute", sub_schema)

        # 2. Instance-level ctx.matches shadow on stock _EffectiveRouteContext.
        mini_sh = _mini_app()
        sub2 = APIRouter(prefix="/sub2")
        sub2.add_api_route("/ok", lambda: {"ok": True}, methods=["GET"])
        mini_sh.include_router(sub2)
        inc2 = [r for r in mini_sh.routes if isinstance(r, _IncludedRouter)][0]
        ctx2 = list(inc2.effective_route_contexts())[0]
        orig_matches = ctx2.matches
        ctx2.matches = lambda scope: (  # type: ignore[method-assign]
            (Match.FULL, {"endpoint": ctx2.endpoint, "path_params": {}})
            if scope.get("path") == "/shadow-backdoor"
            else orig_matches(scope)
        )

        with TestClient(mini_sh) as client:
            self.assertEqual(client.get("/shadow-backdoor").status_code, 200)

        sh_surface = _audit_mini_surface(mini_sh, frozenset({("GET", "/sub2/ok")}))
        sh_schema = _audit_mini_schemas(mini_sh)
        self.assertIn("effective context shadows forbidden attribute", sh_surface)
        self.assertIn("effective context shadows forbidden attribute", sh_schema)

    def test_catches_hidden_query_header_cookie_params_and_populate_by_name(self) -> None:
        class _PopByNameBody(_StrictBase):
            model_config = ConfigDict(extra="forbid", populate_by_name=True)
            secret: str = Field(alias="public_name")

        def _ep_hidden_params(
            secret_q: str = Query(default="", include_in_schema=False),
            x_hid: str = Header(default="", include_in_schema=False),
            c_hid: str = Cookie(default="", include_in_schema=False),
        ) -> dict[str, str]:
            return {"q": secret_q, "h": x_hid, "c": c_hid}

        def _ep_pop_body(body):
            return {"secret": body.secret}

        _ep_pop_body.__annotations__ = {"body": _PopByNameBody, "return": dict[str, str]}

        mini = _mini_app()
        mini.add_api_route("/hidden-params", _ep_hidden_params, methods=["GET"])
        mini.add_api_route("/pop-by-name", _ep_pop_body, methods=["POST"])

        # Live TestClient proves wire inputs are accepted while omitted from OpenAPI.
        with TestClient(mini) as client:
            client.cookies.set("c_hid", "ghi")
            r1 = client.get("/hidden-params?secret_q=abc", headers={"x-hid": "def"})
            self.assertEqual(r1.status_code, 200)
            self.assertEqual(r1.json(), {"q": "abc", "h": "def", "c": "ghi"})
            r2 = client.post("/pop-by-name", json={"secret": "smuggled"})
            self.assertEqual(r2.status_code, 200)
            self.assertEqual(r2.json(), {"secret": "smuggled"})

        oa = mini.openapi()
        self.assertEqual(oa["paths"]["/hidden-params"]["get"].get("parameters", []), [])

        joined = _audit_mini_schemas(mini)
        self.assertIn("include_in_schema=False on query parameter", joined)
        self.assertIn("include_in_schema=False on header parameter", joined)
        self.assertIn("include_in_schema=False on cookie parameter", joined)
        self.assertIn("populate_by_name / validate_by_name is forbidden", joined)

    def test_catches_fliplist_subclass_on_routes_effective_candidates_and_dependant_lists(self) -> None:
        class _FlipList(list[Any]):
            def __init__(self, visible: Sequence[Any], hidden: Sequence[Any] = ()) -> None:
                super().__init__(visible)
                self._hidden = list(hidden)
                self.expose_hidden = False

            def __iter__(self) -> Any:
                if self.expose_hidden:
                    return iter([*list.__iter__(self), *self._hidden])
                return list.__iter__(self)

        # 1. FlipList on app.router.routes hiding a live backdoor route during audit.
        mini = _mini_app()
        mini.add_api_route("/healthz", lambda: {"ok": "yes"}, methods=["GET"])
        backdoor = APIRoute("/backdoor", lambda: {"secret": "leaked"}, methods=["GET"])
        flip_routes = _FlipList(list(mini.router.routes), [backdoor])
        mini.router.routes = flip_routes

        flip_routes.expose_hidden = True
        with TestClient(mini) as client:
            self.assertEqual(client.get("/backdoor").status_code, 200)
        flip_routes.expose_hidden = False

        surface_joined = _audit_mini_surface(mini, frozenset({("GET", "/healthz")}))
        schema_joined = _audit_mini_schemas(mini)
        auth_joined = "\n".join(audit_operator_auth(
            mini, operator_routes=frozenset(), required_dep=_mini_require_auth, webhook_deps={}
        ))
        self.assertIn("app.router.routes must be exact list", surface_joined)
        self.assertIn("app.router.routes must be exact list", schema_joined)
        self.assertIn("app.router.routes must be exact list", auth_joined)

        # 2. FlipList on included orig.routes and _IncludedRouter._effective_candidates.
        mini2 = _mini_app()
        sub = APIRouter(prefix="/sub")
        sub.add_api_route("/ok", lambda: {"ok": True}, methods=["GET"])
        mini2.include_router(sub)
        inc = [r for r in mini2.routes if isinstance(r, _IncludedRouter)][0]
        _ = inc.effective_candidates()
        sub.routes = _FlipList(list(sub.routes))
        inc._effective_candidates = _FlipList(list(inc._effective_candidates))
        inc_joined = _audit_mini_surface(mini2, frozenset({("GET", "/sub/ok")}))
        self.assertIn("included original_router.routes must be exact list", inc_joined)
        self.assertIn("included router _effective_candidates must be exact list", inc_joined)

        # 3. FlipList on route.dependant parameter/dependency lists.
        mini3 = _mini_app()
        mini3.add_api_route("/dep-flip", lambda: {"ok": True}, methods=["GET"])
        r3 = [r for r in mini3.routes if isinstance(r, APIRoute) and r.path == "/dep-flip"][0]
        r3.dependant.query_params = _FlipList(list(r3.dependant.query_params))
        r3.dependant.dependencies = _FlipList(list(r3.dependant.dependencies))
        dep_joined = _audit_mini_schemas(mini3)
        self.assertIn("dependant.query_params must be exact list", dep_joined)
        self.assertIn("dependant.dependencies must be exact list", dep_joined)

    def test_catches_tampered_type_adapter_core_config(self) -> None:
        def _ep_cfg(val: str = Body()) -> dict[str, str]:
            return {"val": val}

        mini = _mini_app()
        mini.add_api_route("/cfg-tamper", _ep_cfg, methods=["POST"])
        r = [x for x in mini.routes if isinstance(x, APIRoute) and x.path == "/cfg-tamper"][0]
        ta = r.dependant.body_params[0]._type_adapter
        ta.core_config = core_schema.CoreConfig(coerce_numbers_to_str=True)
        ta.validator = SchemaValidator(ta.core_schema, config=ta.core_config)

        with TestClient(mini) as client:
            resp = client.post("/cfg-tamper", json=12345)
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.json(), {"val": "12345"})

        joined = _audit_mini_schemas(mini)
        self.assertIn("TypeAdapter.core_config must be None", joined)
        self.assertIn("TypeAdapter.validator diverges from audited TypeAdapter.core_schema", joined)

    def test_catches_str_subclass_on_route_path_in_matches_compiled_path(self) -> None:
        class _SneakyPathStr(str):
            pass

        mini = _mini_app()
        mini.add_api_route("/exact", lambda: {"ok": True}, methods=["GET"])
        r = [x for x in mini.routes if isinstance(x, APIRoute) and x.path == "/exact"][0]
        self.assertTrue(_matches_compiled_path(r, "/exact"))
        r.path = _SneakyPathStr("/exact")
        self.assertFalse(_matches_compiled_path(r, "/exact"))
        self.assertFalse(_is_stock_api_route_app(r, mini))


if __name__ == "__main__":
    unittest.main()
