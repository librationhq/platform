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
3. ``audit_route_schemas``: bans ``SkipValidation``, ``ValidateAs``,
   ``BeforeValidator``/``PlainValidator``/``WrapValidator``, ``is-instance``,
   ``ImportString``, ``Any``, ``object``, unparameterized containers, recursive
   mapping JSON unions, multi-``Body()``/``Body(embed=True)``, unallowlisted
   ``include_in_schema=False``, missing ``extra="forbid"``, core-schema
   ``type="any"``, untyped OpenAPI 3.1 request schemas, member-surface
   free-text ``str`` query/header/cookie params, custom ``APIRoute`` subclasses,
   hijacked docs routes, and unallowlisted raw ``Request``/``HTTPConnection``/``WebSocket`` params.
"""

from __future__ import annotations

from collections import Counter, OrderedDict, defaultdict, deque
from collections.abc import (
    Collection, Iterable, Mapping, MutableMapping,
    MutableSequence, MutableSet, Sequence, Set as AbstractSet,
)
from contextlib import asynccontextmanager
import dataclasses
from pathlib import Path
import re
import tempfile
import types
import typing
from typing import Annotated, Any, Generic, Literal, NamedTuple, NewType, TypedDict, TypeVar
import unittest

from fastapi import APIRouter, Body, Cookie, Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.routing import APIRoute, _DefaultLifespan, _EffectiveRouteContext, _IncludedRouter
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from pydantic import (
    BaseModel, BeforeValidator, ConfigDict, ImportString, Json, PlainValidator,
    RootModel, SecretStr, SkipValidation, ValidateAs, WrapValidator,
    field_validator, model_validator,
)
from pydantic_core import core_schema
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from starlette.routing import BaseRoute, Host, Mount, Route, WebSocketRoute

from packages.spine.api import app as spine_app_module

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

EXPECTED_MIDDLEWARE_CLASSES: tuple[str, ...] = (
    "packages.spine.api.ask_door.DoorPolicy",
    "packages.spine.api.body_limit.RequestBodyLimitMiddleware",
)

EXPECTED_EXCEPTION_HANDLERS: dict[str, str] = {
    "starlette.exceptions.HTTPException": "packages.spine.api.app.browser_http_error",
    "fastapi.exceptions.RequestValidationError": "packages.spine.api.app.validation_refused",
    "fastapi.exceptions.WebSocketRequestValidationError": (
        "fastapi.exception_handlers.websocket_request_validation_exception_handler"
    ),
    "builtins.Exception": "packages.spine.api.app.browser_server_error",
}

REQUIRE_OPERATOR_DEP = "packages.spine.api.session.require_operator"
STRICT_JSON_DEP = "packages.spine.api.json_strict.require_strict_json"

EXPECTED_WEBHOOK_DEPS: dict[RouteKey, tuple[str, ...]] = {
    ("POST", "/webhooks/sms/inbound"): (
        "packages.spine.api.webhook_auth.verify_sms_webhook",
        STRICT_JSON_DEP,
    ),
    ("POST", "/webhooks/email/events"): (
        "packages.spine.api.webhook_auth.verify_email_webhook",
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

# Shared dependencies intentionally reading raw ``Request`` for wire guards.
AUDITED_RAW_REQUEST_DEPENDENCIES: frozenset[str] = frozenset({
    STRICT_JSON_DEP,
    "packages.spine.api.webhook_auth.verify_sms_webhook",
    "packages.spine.api.webhook_auth.verify_email_webhook",
})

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

_UNSET: Any = object()


# -- Route Enumeration & Helpers ---------------------------------------------


def _qualname(obj: Any) -> str:
    mod = getattr(obj, "__module__", "")
    qn = getattr(obj, "__qualname__", getattr(obj, "__name__", repr(obj)))
    return f"{mod}.{qn}" if mod else qn


def _unwrap_route(route: Any) -> Any:
    return route.original_route if isinstance(route, _EffectiveRouteContext) else route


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
    return True


def _is_console_assets_mount(route: Any, console_dist: Path | None) -> bool:
    """True iff ``route`` is the exact ``/assets`` ``StaticFiles`` mount for ``console_dist``."""
    if console_dist is None or type(route) is not Mount:
        return False
    if route.path != "/assets" or route.name != "console-assets":
        return False
    if getattr(route, "routes", ()):
        return False
    sub = getattr(route, "app", None)
    if type(sub) is not StaticFiles or sub.directory is None:
        return False
    if sub.html or sub.follow_symlink:
        return False
    return Path(sub.directory).resolve() == (console_dist / "assets").resolve()


def _is_console_spa_route(route: Any, console_dist: Path | None) -> bool:
    """True iff ``route`` is the exact ``mount_console`` GET/HEAD SPA fallback for ``console_dist``."""
    if console_dist is None or not _CONSOLE_SPA_CODES:
        return False
    orig = _unwrap_route(route)
    if type(orig) is not APIRoute or orig.path != "/{spa_path:path}":
        return False
    methods = set(getattr(orig, "methods", None) or ())
    if not methods or not (methods <= {"GET", "HEAD"}):
        return False
    if getattr(orig, "include_in_schema", True) is not False:
        return False
    ep = getattr(orig, "endpoint", None)
    if not callable(ep):
        return False
    if getattr(ep, "__code__", None) not in _CONSOLE_SPA_CODES:
        return False
    if getattr(ep, "__module__", None) != spine_app_module.__name__:
        return False
    if getattr(ep, "__qualname__", None) != "mount_console.<locals>.console_spa":
        return False
    idx = getattr(ep, "_console_index", None)
    return isinstance(idx, Path) and idx.resolve() == (console_dist / "index.html").resolve()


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


def _middleware_stack_chain(stack: Any, target_router: Any) -> tuple[tuple[str, ...], bool]:
    chain: list[str] = []
    reaches_router = False
    cur, seen = stack, set()
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))
        chain.append(_qualname(type(cur)))
        if cur is target_router:
            reaches_router = True
            break
        cur = getattr(cur, "app", None)
    return tuple(chain), reaches_router


def _is_default_lifespan(lifespan_obj: Any, seen: set[int] | None = None) -> bool:
    """True iff ``lifespan_obj`` contains only FastAPI/Starlette default no-op lifespans."""
    seen = set() if seen is None else seen
    if id(lifespan_obj) in seen or isinstance(lifespan_obj, _DefaultLifespan):
        return True
    seen.add(id(lifespan_obj))
    if _qualname(lifespan_obj) == "fastapi.routing._merge_lifespan_context.<locals>.merged_lifespan":
        nested = [
            c.cell_contents for c in (getattr(lifespan_obj, "__closure__", None) or ())
            if isinstance(c.cell_contents, _DefaultLifespan) or callable(c.cell_contents)
        ]
        return bool(nested) and all(_is_default_lifespan(n, seen) for n in nested)
    return False


# -- Invariant 1: Closed-Positive Live App Surface Audit ---------------------


def _is_stock_router_middleware_stack(router: Any) -> bool:
    ms = getattr(router, "middleware_stack", None)
    return (
        type(router) is APIRouter
        and getattr(ms, "__self__", None) is router
        and getattr(ms, "__func__", None) is APIRouter.app
    )


def _audit_sub_app_surface(sub: Any, label: str, violations: list[str]) -> None:
    """Audit a mounted Starlette/FastAPI sub-app or Router for hidden hooks."""
    if getattr(sub, "user_middleware", ()):
        mw = tuple(_qualname(m.cls) for m in sub.user_middleware)
        violations.append(f"{label} carries unallowlisted user_middleware: {mw!r}")
    if getattr(sub, "dependency_overrides", None):
        violations.append(f"{label} carries non-empty dependency_overrides")
    if getattr(sub, "webhooks", None) is not None and getattr(sub.webhooks, "routes", ()):
        violations.append(f"{label} carries app.webhooks.routes")
    router = getattr(sub, "router", sub)
    if hasattr(router, "default") and hasattr(router, "not_found") and router.default != router.not_found:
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
    if hasattr(router, "middleware_stack") and hasattr(router, "app"):
        ms = router.middleware_stack
        if getattr(ms, "__self__", None) is not router or getattr(ms, "__func__", None) is not type(router).app:
            violations.append(f"{label} overrides router.middleware_stack: {_qualname(ms)}")
    if getattr(sub, "middleware_stack", None) is not None and hasattr(sub, "build_middleware_stack"):
        actual_chain = _middleware_stack_chain(sub.middleware_stack, sub.router)
        built_chain = _middleware_stack_chain(sub.build_middleware_stack(), sub.router)
        if actual_chain != built_chain or not actual_chain[1]:
            violations.append(f"{label} middleware_stack diverges from built stack")


def audit_app_surface(
    app: FastAPI,
    *,
    expected_routes: frozenset[RouteKey] = ALL_ALLOWLISTED_ROUTES,
    expected_middleware: tuple[str, ...] = EXPECTED_MIDDLEWARE_CLASSES,
    expected_exception_handlers: dict[str, str] = EXPECTED_EXCEPTION_HANDLERS,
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
        orig = _unwrap_route(route)
        callbacks = getattr(route, "callbacks", None)
        if callbacks:
            violations.append(f"route {full_path!r} declares forbidden OpenAPI callbacks: {callbacks!r}")
        if isinstance(orig, APIRoute) and type(orig) is not APIRoute:
            violations.append(f"route {full_path!r} uses custom APIRoute subclass: {_qualname(type(orig))}")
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

    if app.webhooks.routes:
        violations.append(f"app.webhooks.routes must be empty; found {len(app.webhooks.routes)} webhook(s)")
    if app.dependency_overrides:
        violations.append(f"app.dependency_overrides must be empty: {sorted(_qualname(k) for k in app.dependency_overrides)!r}")
    if app.router.default != app.router.not_found:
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

    actual_mw = tuple(_qualname(m.cls) for m in app.user_middleware)
    if actual_mw != expected_middleware:
        violations.append(f"user_middleware mismatch: actual={actual_mw!r} expected={expected_middleware!r}")
    expected_stack = (
        "starlette.middleware.errors.ServerErrorMiddleware",
        *expected_middleware,
        "starlette.middleware.exceptions.ExceptionMiddleware",
        "fastapi.middleware.asyncexitstack.AsyncExitStackMiddleware",
        "fastapi.routing.APIRouter",
    )
    built_chain = _middleware_stack_chain(app.build_middleware_stack(), app.router)
    if built_chain[0] != expected_stack or not built_chain[1]:
        violations.append(
            f"app.build_middleware_stack() diverges from expected stack: "
            f"actual={built_chain!r} expected={(expected_stack, True)!r}"
        )
    if app.middleware_stack is not None:
        actual_chain = _middleware_stack_chain(app.middleware_stack, app.router)
        if actual_chain != built_chain or not actual_chain[1]:
            violations.append(
                f"app.middleware_stack diverges from built stack: actual={actual_chain!r} expected={built_chain!r}"
            )

    actual_exc = {_qualname(k): _qualname(v) for k, v in app.exception_handlers.items()}
    if actual_exc != expected_exception_handlers:
        violations.append(
            f"exception_handlers mismatch: actual={actual_exc!r} expected={expected_exception_handlers!r}"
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
            if isinstance(r, _IncludedRouter):
                eff_lp_fn = getattr(r, "effective_low_priority_routes", None)
                if callable(eff_lp_fn):
                    eff_lp = eff_lp_fn()
                    if eff_lp:
                        violations.append(f"included router carries low-priority routes: {eff_lp!r}")
                orig = r.original_router
                if orig.on_startup or orig.on_shutdown:
                    violations.append("included router carries startup/shutdown hooks")
                if not _is_default_lifespan(orig.lifespan_context):
                    violations.append(f"included router carries custom lifespan: {_qualname(orig.lifespan_context)}")
                if orig.default != orig.not_found:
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


def _collect_dependency_post_order(dep: Any) -> list[str]:
    """Collect dependency callables in FastAPI's depth-first post-order execution sequence."""
    names: list[str] = []
    if dep is None:
        return names
    for sub in dep.dependencies:
        names.extend(_collect_dependency_post_order(sub))
        if sub.call is not None:
            names.append(_qualname(sub.call))
    return names


def _concrete_url(path: str, route: Any) -> str:
    dep = getattr(route, "dependant", None)
    param_types = {p.name: p.field_info.annotation for p in (dep.path_params if dep else ())}
    return re.sub(
        r"\{([^}]+)\}",
        lambda m: "1" if param_types.get(m.group(1)) is int else DUMMY_UUID,
        path,
    )


def audit_operator_auth(
    app: FastAPI,
    *,
    operator_routes: frozenset[RouteKey] = OPERATOR_CONSOLE_ROUTES,
    required_dep: str = REQUIRE_OPERATOR_DEP,
    webhook_deps: dict[RouteKey, tuple[str, ...]] = EXPECTED_WEBHOOK_DEPS,
    allowed_unauth_statuses: frozenset[int] = frozenset({401}),
) -> list[str]:
    """Verify every operator route executes ``required_dep`` first in post-order
    and fails closed with exact HTTP 401 on live unauthenticated ``TestClient`` calls,
    and every webhook runs signature verification before strict JSON parsing."""
    violations: list[str] = []
    if app.dependency_overrides:
        overridden = sorted(_qualname(k) for k in app.dependency_overrides)
        violations.append(f"app.dependency_overrides must be empty: {overridden!r}")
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
        post_order = _collect_dependency_post_order(getattr(route, "dependant", None))
        if required_dep not in post_order:
            violations.append(f"operator route {key[0]} {key[1]} missing {required_dep} (has {post_order!r})")
        elif post_order[0] != required_dep:
            violations.append(
                f"operator route {key[0]} {key[1]} executes {post_order[0]} before {required_dep} "
                f"(post-order: {post_order!r})"
            )

    for key, expected_order in sorted(webhook_deps.items()):
        route = route_by_key.get(key)
        if route is None:
            violations.append(f"webhook route missing: {key[0]} {key[1]}")
            continue
        post_order = _collect_dependency_post_order(getattr(route, "dependant", None))
        missing_deps = [d for d in expected_order if d not in post_order]
        if missing_deps:
            violations.append(f"webhook route {key[0]} {key[1]} missing dependencies: {missing_deps}")
            continue
        if expected_order and post_order[0] != expected_order[0]:
            violations.append(
                f"webhook route {key[0]} {key[1]} executes {post_order[0]} before {expected_order[0]} "
                f"(post-order: {post_order!r})"
            )
        prev_idx = -1
        for dep_name in expected_order:
            idx = post_order.index(dep_name)
            if idx <= prev_idx:
                violations.append(
                    f"webhook route {key[0]} {key[1]} dependency order invalid: "
                    f"expected {expected_order!r}, got {post_order!r}"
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
        if not issubclass(ann, RootModel) and ann.model_config.get("extra") != "forbid":
            violations.append(f"{where}: Pydantic model {ann.__name__} must set extra='forbid' (got {ann.model_config.get('extra')!r})")
        for fname, finfo in ann.model_fields.items():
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
) -> None:
    """Walk Pydantic v2 core schema, flagging ``any``, plain/wrap/before validators,
    unallowlisted ``is-instance``, ``import_string``, recursive dict cycles,
    and structured types without ``extra='forbid'``."""
    if isinstance(schema, dict):
        stype = schema.get("type")
        if stype == "definitions":
            merged_defs = dict(defs or {})
            raw_defs = schema.get("definitions") or ()
            for d in raw_defs:
                if isinstance(d, dict) and isinstance(d.get("ref"), str):
                    merged_defs[d["ref"]] = d
            local_visited = set() if visited_refs is None else visited_refs
            _audit_core_schema(
                schema.get("schema"), f"{where}.schema", violations,
                allowed_is_instance_types=allowed_is_instance_types,
                defs=merged_defs, ref_stack=ref_stack, dict_depths=dict_depths,
                visited_refs=local_visited,
            )
            for idx, d in enumerate(raw_defs):
                ref = d.get("ref") if isinstance(d, dict) else None
                if not isinstance(ref, str) or ref not in local_visited:
                    _audit_core_schema(
                        d, f"{where}.definitions[{idx}]", violations,
                        allowed_is_instance_types=allowed_is_instance_types,
                        defs=merged_defs, ref_stack=ref_stack, dict_depths=dict_depths,
                        visited_refs=local_visited,
                    )
            return
        if stype == "definition-ref":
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
                    visited_refs=visited_refs,
                )
            return

        if stype == "any":
            violations.append(f"{where}: Pydantic core schema allows untyped 'any'")
        elif stype in {"function-plain", "function-wrap", "function-before"}:
            violations.append(f"{where}: forbidden Pydantic core validator {stype!r}")
        elif stype == "is-instance":
            cls_name = _qualname(schema.get("cls"))
            if cls_name not in allowed_is_instance_types:
                violations.append(f"{where}: forbidden Pydantic core schema 'is-instance' ({cls_name})")
        elif stype == "json" and schema.get("schema") is None:
            violations.append(f"{where}: Pydantic 'json' core schema without inner schema permits arbitrary JSON")
        elif stype in {"model", "typed-dict", "dataclass"} and schema.get("root_model") is not True:
            extra = schema.get("extra_behavior") or (schema.get("config") or {}).get("extra_fields_behavior")
            if extra != "forbid":
                violations.append(f"{where}: Pydantic {stype} core schema must forbid extra fields (got {extra!r})")
        fn_block = schema.get("function")
        if isinstance(fn_block, dict):
            fn = fn_block.get("function")
            if callable(fn) and _qualname(fn).endswith("import_string"):
                violations.append(f"{where}: Pydantic core schema uses import_string")
        for k, v in schema.items():
            if k != "serialization":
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
                )
    elif isinstance(schema, list):
        for idx, item in enumerate(schema):
            _audit_core_schema(
                item, f"{where}[{idx}]", violations,
                allowed_is_instance_types=allowed_is_instance_types,
                defs=defs, ref_stack=ref_stack, dict_depths=dict_depths,
                visited_refs=visited_refs,
            )


def _core_schema_contains_free_text(
    schema: Any, defs: dict[str, Any] | None = None, seen_refs: set[str] | None = None
) -> bool:
    """True if a Pydantic v2 core schema accepts unconstrained ``str``, ``bytes``,
    or an opaque pre-validator/any/is-instance schema."""
    if isinstance(schema, dict):
        stype = schema.get("type")
        if stype in {"literal", "enum"}:
            return False
        if (
            stype in {"str", "bytes", "any", "function-before", "function-plain", "function-wrap", "is-instance"}
            or (stype == "json" and schema.get("schema") is None)
        ):
            return True
        if stype == "definitions":
            merged = dict(defs or {})
            for d in schema.get("definitions") or ():
                if isinstance(d, dict) and "ref" in d:
                    merged[d["ref"]] = d
            return _core_schema_contains_free_text(schema.get("schema"), merged, seen_refs)
        if stype == "definition-ref":
            ref = schema.get("schema_ref")
            visited = set() if seen_refs is None else seen_refs
            if isinstance(ref, str) and ref in (defs or {}) and ref not in visited:
                return _core_schema_contains_free_text((defs or {})[ref], defs, visited | {ref})
            return False
        return any(
            _core_schema_contains_free_text(v, defs, seen_refs)
            for k, v in schema.items()
            if k not in {"serialization", "metadata"}
        )
    if isinstance(schema, list):
        return any(_core_schema_contains_free_text(item, defs, seen_refs) for item in schema)
    return False


def _audit_openapi_schema_node(
    node: Any,
    components: dict[str, Any],
    where: str,
    violations: list[str],
    seen_refs: set[str],
    local_defs: dict[str, Any] | None = None,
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
            _audit_openapi_schema_node(dschema, components, f"{where}.$defs.{dname}", violations, seen_refs, merged_defs)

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
            elif name not in seen_refs:
                seen_refs.add(name)
                _audit_openapi_schema_node(
                    components[name], components, f"components.schemas.{name}", violations, seen_refs, merged_defs
                )
        elif ref.startswith("#/$defs/"):
            name = ref[len("#/$defs/"):]
            if name not in merged_defs:
                violations.append(f"{where}: dangling local OpenAPI $ref {ref!r}")
            else:
                def_key = f"$defs:{id(merged_defs[name])}"
                if def_key not in seen_refs:
                    seen_refs.add(def_key)
                    _audit_openapi_schema_node(
                        merged_defs[name], components, f"{where}.$defs.{name}", violations, seen_refs, merged_defs
                    )
        else:
            violations.append(f"{where}: forbidden external or non-schema OpenAPI $ref {ref!r}")

    addl = node.get("additionalProperties")
    if addl is True:
        violations.append(f"{where}: OpenAPI additionalProperties=true is forbidden")
    elif addl is not None and addl is not False:
        _audit_openapi_schema_node(addl, components, f"{where}.additionalProperties", violations, seen_refs, merged_defs)

    uneval = node.get("unevaluatedProperties")
    if uneval is True:
        violations.append(f"{where}: OpenAPI unevaluatedProperties=true is forbidden")
    elif uneval is not None and uneval is not False:
        _audit_openapi_schema_node(uneval, components, f"{where}.unevaluatedProperties", violations, seen_refs, merged_defs)

    if "patternProperties" in node:
        violations.append(f"{where}: OpenAPI patternProperties is forbidden")

    content_schema = node.get("contentSchema")
    if content_schema is True:
        violations.append(f"{where}: OpenAPI contentSchema=true is forbidden")
    elif content_schema is not None and content_schema is not False:
        _audit_openapi_schema_node(content_schema, components, f"{where}.contentSchema", violations, seen_refs, merged_defs)

    raw_type = node.get("type")
    if isinstance(raw_type, str):
        node_types: set[str] = {raw_type}
    elif isinstance(raw_type, list):
        if not raw_type or not all(isinstance(t, str) for t in raw_type):
            violations.append(f"{where}: invalid OpenAPI type list {raw_type!r}")
            node_types = set()
        else:
            node_types = set(raw_type)
    else:
        node_types = set()

    if "object" in node_types:
        if "properties" not in node and "additionalProperties" not in node:
            violations.append(f"{where}: untyped OpenAPI object schema without properties")
        elif "properties" in node and node.get("additionalProperties") is not False:
            violations.append(f"{where}: OpenAPI object schema with properties must set additionalProperties=false")

    if "properties" in node:
        if "object" not in node_types and node.get("additionalProperties") is not False:
            violations.append(f"{where}: OpenAPI schema with properties must set additionalProperties=false")
        if isinstance(node["properties"], dict):
            for prop_name, prop_schema in node["properties"].items():
                _audit_openapi_schema_node(
                    prop_schema, components, f"{where}.properties.{prop_name}", violations, seen_refs, merged_defs
                )

    if "array" in node_types and "items" not in node and "prefixItems" not in node:
        violations.append(f"{where}: untyped OpenAPI array schema without items")
    if "prefixItems" in node and node.get("items") is not False:
        violations.append(f"{where}: OpenAPI prefixItems without items=false permits arbitrary trailing elements")
    if "items" in node and node["items"] is not False:
        _audit_openapi_schema_node(node["items"], components, f"{where}.items", violations, seen_refs, merged_defs)
    for idx, pitem in enumerate(node.get("prefixItems") or ()):
        _audit_openapi_schema_node(pitem, components, f"{where}.prefixItems[{idx}]", violations, seen_refs, merged_defs)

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
                        branch, components, f"{where}.{combiner}[{idx}]", violations, seen_refs, merged_defs
                    )


def _is_typed_api_route(route: Any) -> bool:
    orig = _unwrap_route(route)
    return type(orig) is APIRoute and getattr(route, "dependant", None) is not None


def _count_tree_body_params(dep: Any) -> int:
    if dep is None:
        return 0
    return len(dep.body_params) + sum(_count_tree_body_params(sub) for sub in dep.dependencies)


def audit_route_schemas(
    app: FastAPI,
    *,
    member_surface_routes: frozenset[RouteKey] = MEMBER_SURFACE_ROUTES,
    audited_raw_request_routes: frozenset[RouteKey] = AUDITED_RAW_REQUEST_ROUTES,
    audited_raw_request_deps: frozenset[str] = AUDITED_RAW_REQUEST_DEPENDENCIES,
    allowlisted_member_str_params: frozenset[tuple[str, str, str, str]] = ALLOWLISTED_MEMBER_STR_PARAMS,
    allowlisted_schema_hidden_routes: frozenset[RouteKey] = ALLOWLISTED_SCHEMA_HIDDEN_ROUTES,
    expected_console_dist: Any = _UNSET,
) -> list[str]:
    """Audit Pydantic v2 models, route/dependency parameters, raw ``Request``
    surfaces, member-surface free-text params, and OpenAPI request schemas."""
    violations: list[str] = []
    seen_models: set[type[Any]] = set()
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
            raw_param = d.request_param_name or d.http_connection_param_name or d.websocket_param_name
            if raw_param:
                if is_root:
                    observed_raw_routes.add(route_key)
                    if route_key not in audited_raw_request_routes:
                        violations.append(
                            f"{route_key[0]} {route_key[1]}: unallowlisted raw Request parameter {raw_param!r}"
                        )
                elif _qualname(d.call) not in audited_raw_request_deps:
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
                    _audit_annotation(
                        p.field_info.annotation, p.field_info.metadata, loc, violations, seen_models, seen_aliases
                    )
                    ta = getattr(p, "_type_adapter", None)
                    if ta is not None:
                        _audit_core_schema(ta.core_schema, loc, violations)
                    if (
                        route_key in member_surface_routes
                        and kind in {"query", "header", "cookie"}
                        and ta is not None
                        and _core_schema_contains_free_text(ta.core_schema)
                        and (route_key[0], route_key[1], kind, p.name) not in allowlisted_member_str_params
                    ):
                        violations.append(
                            f"{loc}: member-surface route forbids free-text str/bytes {kind} parameter {p.name!r}"
                        )

            for sub in d.dependencies:
                _audit_dep(sub, route_key, False, f"dep:{_qualname(sub.call)}")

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
                expected_openapi_keys.add(key)
                if total_body > 0:
                    expected_openapi_body_keys.add(key)

    for method, path in sorted(audited_raw_request_routes - observed_raw_routes):
        violations.append(f"stale AUDITED_RAW_REQUEST_ROUTES entry (no raw Request param): {method} {path}")
    for method, path in sorted(allowlisted_schema_hidden_routes - observed_hidden_routes):
        violations.append(f"stale ALLOWLISTED_SCHEMA_HIDDEN_ROUTES entry: {method} {path}")

    openapi = app.openapi()
    if not isinstance(openapi, dict) or not isinstance(openapi.get("paths"), dict):
        violations.append("app.openapi() did not return a dict with 'paths'")
        return violations

    paths_doc = openapi["paths"]
    for method, path in sorted(expected_openapi_keys):
        path_item = paths_doc.get(path)
        op = path_item.get(method.lower()) if isinstance(path_item, dict) else None
        if not isinstance(op, dict):
            violations.append(f"{method} {path}: typed route missing from app.openapi()['paths']")
        elif (method, path) in expected_openapi_body_keys and not isinstance(op.get("requestBody"), dict):
            violations.append(f"{method} {path}: typed route with Body() missing requestBody in app.openapi()")

    components = openapi.get("components", {}).get("schemas", {})
    seen_refs: set[str] = set()
    for path, ops in paths_doc.items():
        if not isinstance(ops, dict):
            continue
        for method, op in ops.items():
            if not isinstance(op, dict):
                continue
            op_prefix = f"openapi {method.upper()} {path}"
            if isinstance(op.get("requestBody"), dict):
                content = op["requestBody"].get("content")
                if not isinstance(content, dict) or not content:
                    violations.append(f"{op_prefix}.requestBody: empty or non-dict content")
                else:
                    for mt, spec in content.items():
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

def _mini_exc_handlers(mini: FastAPI) -> dict[str, str]:
    return {_qualname(k): _qualname(v) for k, v in mini.exception_handlers.items()}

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
    expected_exc: dict[str, str] | None = None,
    expected_console_dist: Any = None,
) -> str:
    base = frozenset({("GET", "/openapi.json"), ("HEAD", "/openapi.json")}) | expected_extra
    return "\n".join(audit_app_surface(
        mini, expected_routes=base, expected_middleware=(),
        expected_exception_handlers=_mini_exc_handlers(mini) if expected_exc is None else expected_exc,
        expected_console_dist=expected_console_dist,
    ))

def _audit_mini_schemas(
    mini: FastAPI,
    *,
    member_routes: frozenset[RouteKey] = frozenset(),
    allowlisted_hidden: frozenset[RouteKey] = frozenset(),
    expected_console_dist: Any = None,
) -> str:
    return "\n".join(audit_route_schemas(
        mini, member_surface_routes=member_routes,
        audited_raw_request_routes=frozenset(), audited_raw_request_deps=frozenset(),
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
        expected_exc = {k: v for k, v in _mini_exc_handlers(mini).items() if k != "builtins.ValueError"}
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
            required_dep=_qualname(_mini_require_auth),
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
            required_dep=_qualname(_mini_require_auth),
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

            # StaticFiles with html=True or follow_symlink=True must be rejected.
            self.assertFalse(_is_console_assets_mount(
                Mount("/assets", app=StaticFiles(directory=dist / "assets", html=True, check_dir=False), name="console-assets"),
                dist,
            ))
            self.assertFalse(_is_console_assets_mount(
                Mount("/assets", app=StaticFiles(directory=dist / "assets", follow_symlink=True, check_dir=False), name="console-assets"),
                dist,
            ))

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
            required_dep=_qualname(_mini_require_auth),
            webhook_deps={
                ("POST", "/webhooks/sms/inbound"): (
                    _qualname(_mini_verify_webhook),
                    _qualname(_mini_strict_json),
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


if __name__ == "__main__":
    unittest.main()
