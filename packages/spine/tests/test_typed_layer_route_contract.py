"""Closed-positive runtime contract audit for the live spine FastAPI app.

Verifies three runtime invariants directly against the live ``FastAPI`` app,
its resolved ``Dependant`` trees, Pydantic v2 core schemas, OpenAPI schema,
and live ``TestClient`` HTTP dispatch (zero open-ended Python AST analysis):
1. ``audit_app_surface``: exact route inventory (expanding ``_IncludedRouter``,
   ``Mount``, ``Host``, WebSockets), zero webhooks/callbacks/duplicates,
   closed allowlists for middleware, exception handlers, and default lifespan.
2. ``audit_operator_auth``: every operator route binds ``require_operator``
   before body validation and fails closed (401/403/503) under live
   unauthenticated ``TestClient`` calls; webhooks bind signature + strict JSON.
3. ``audit_route_schemas``: bans ``SkipValidation``, ``ValidateAs``,
   ``ImportString``, ``Any``, ``object``, unparameterized containers, missing
   ``extra="forbid"``, core-schema ``type="any"``, untyped OpenAPI request
   schemas, member-surface free-text ``str`` query/header/cookie params, and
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
import re
import types
import typing
from typing import Annotated, Any, Literal, NamedTuple, NewType, TypedDict
import unittest

from fastapi import APIRouter, Cookie, Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.routing import APIRoute, _DefaultLifespan, _EffectiveRouteContext, _IncludedRouter
from fastapi.testclient import TestClient
from pydantic import (
    BaseModel, ConfigDict, ImportString, Json, PlainValidator, RootModel,
    SecretStr, SkipValidation, ValidateAs, WrapValidator, model_validator,
)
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

EXPECTED_WEBHOOK_DEPS: dict[RouteKey, frozenset[str]] = {
    ("POST", "/webhooks/sms/inbound"): frozenset({
        "packages.spine.api.webhook_auth.verify_sms_webhook", STRICT_JSON_DEP,
    }),
    ("POST", "/webhooks/email/events"): frozenset({
        "packages.spine.api.webhook_auth.verify_email_webhook", STRICT_JSON_DEP,
    }),
}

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


# -- Route Enumeration & Helpers ---------------------------------------------


def _qualname(obj: Any) -> str:
    mod = getattr(obj, "__module__", "")
    qn = getattr(obj, "__qualname__", getattr(obj, "__name__", repr(obj)))
    return f"{mod}.{qn}" if mod else qn


def _walk_routes(routes: Iterable[Any], prefix: str, out: list[tuple[str, Any]]) -> None:
    for r in routes:
        if isinstance(r, _IncludedRouter):
            for ctx in r.effective_route_contexts():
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
    """Expand every mounted route (``_IncludedRouter``, ``Mount``, ``Host``, WebSocket)."""
    out: list[tuple[str, Any]] = []
    _walk_routes(app.routes, "", out)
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
) -> list[str]:
    """Audit the mounted surface of ``app`` against closed-positive allowlists."""
    violations: list[str] = []
    seen_keys: set[RouteKey] = set()

    for full_path, route in iter_effective_routes(app):
        callbacks = getattr(route, "callbacks", None)
        if callbacks:
            violations.append(f"route {full_path!r} declares forbidden OpenAPI callbacks: {callbacks!r}")
        for key in _route_keys(full_path, route):
            if key in seen_keys:
                violations.append(f"duplicate route registration: {key[0]} {key[1]}")
            seen_keys.add(key)

    for method, path in sorted(seen_keys - expected_routes):
        violations.append(f"unallowlisted route mounted: {method} {path}")
    for method, path in sorted(expected_routes - seen_keys):
        violations.append(f"allowlisted route missing from app: {method} {path}")

    if app.webhooks.routes:
        violations.append(f"app.webhooks.routes must be empty; found {len(app.webhooks.routes)} webhook(s)")
    if app.dependency_overrides:
        violations.append(f"app.dependency_overrides must be empty: {sorted(_qualname(k) for k in app.dependency_overrides)!r}")
    if app.router.default != app.router.not_found:
        violations.append(f"app.router.default overridden: {_qualname(app.router.default)}")
    if getattr(app.router, "_low_priority_routes", ()):
        violations.append(f"unexpected low-priority routes: {app.router._low_priority_routes!r}")
    if getattr(app.router, "_frontend_routes", None):
        violations.append(f"unexpected frontend routes: {app.router._frontend_routes!r}")

    actual_mw = tuple(_qualname(m.cls) for m in app.user_middleware)
    if actual_mw != expected_middleware:
        violations.append(f"user_middleware mismatch: actual={actual_mw!r} expected={expected_middleware!r}")
    if app.middleware_stack is not None:
        actual_chain = _middleware_stack_chain(app.middleware_stack, app.router)
        built_chain = _middleware_stack_chain(app.build_middleware_stack(), app.router)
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

    def _audit_containers(routes: Iterable[Any]) -> None:
        for r in routes:
            if isinstance(r, _IncludedRouter):
                orig = r.original_router
                if orig.on_startup or orig.on_shutdown:
                    violations.append("included router carries startup/shutdown hooks")
                if not _is_default_lifespan(orig.lifespan_context):
                    violations.append(f"included router carries custom lifespan: {_qualname(orig.lifespan_context)}")
                if orig.default != orig.not_found:
                    violations.append(f"included router overrides default: {_qualname(orig.default)}")
                _audit_containers(orig.routes)
            elif isinstance(r, (Mount, Host)):
                loc = getattr(r, "path", getattr(r, "host", ""))
                violations.append(f"unallowlisted {type(r).__name__} container at {loc!r}")
                sub_app = getattr(r, "app", None)
                if sub_app is not None:
                    _audit_sub_app_surface(sub_app, f"{type(r).__name__}({loc!r})", violations)
                if getattr(r, "routes", None):
                    _audit_containers(r.routes)

    _audit_containers(app.routes)
    return violations


# -- Invariant 2: Live Runtime HTTP Auth Proof + Dependency Audit ------------


def _collect_dependency_names(dep: Any) -> list[str]:
    names: list[str] = []
    if dep is None:
        return names
    for sub in dep.dependencies:
        if sub.call is not None:
            names.append(_qualname(sub.call))
        names.extend(_collect_dependency_names(sub))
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
    webhook_deps: dict[RouteKey, frozenset[str]] = EXPECTED_WEBHOOK_DEPS,
    allowed_unauth_statuses: frozenset[int] = frozenset({401, 403, 503}),
) -> list[str]:
    """Verify every operator route binds ``required_dep`` AND fails closed on
    a live unauthenticated ``TestClient`` HTTP request."""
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
        dep_names = _collect_dependency_names(getattr(route, "dependant", None))
        if required_dep not in dep_names:
            violations.append(f"operator route {key[0]} {key[1]} missing {required_dep} (has {dep_names!r})")
        elif STRICT_JSON_DEP in dep_names and dep_names.index(required_dep) > dep_names.index(STRICT_JSON_DEP):
            violations.append(f"operator route {key[0]} {key[1]} runs require_strict_json before {required_dep}")

    for key, expected_deps in sorted(webhook_deps.items()):
        route = route_by_key.get(key)
        if route is None:
            violations.append(f"webhook route missing: {key[0]} {key[1]}")
            continue
        missing_deps = sorted(expected_deps - set(_collect_dependency_names(getattr(route, "dependant", None))))
        if missing_deps:
            violations.append(f"webhook route {key[0]} {key[1]} missing dependencies: {missing_deps}")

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

    if isinstance(ann, typing.TypeAliasType):
        if id(ann) in seen_aliases:
            return
        seen_aliases.add(id(ann))
        _audit_annotation(ann.__value__, (), where, violations, seen_models, seen_aliases)
        return
    supertype = getattr(ann, "__supertype__", None)
    if supertype is not None:
        _audit_annotation(supertype, (), where, violations, seen_models, seen_aliases)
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
    if ann in (SkipValidation, ValidateAs, PlainValidator, WrapValidator):
        violations.append(f"{where}: forbidden validation-bypass annotation {ann!r}")
        return
    if ann in _BARE_CONTAINERS or ann in _TYPING_BARE_CONTAINERS:
        violations.append(f"{where}: forbidden unparameterized container {ann!r}")
        return

    origin, args = typing.get_origin(ann), typing.get_args(ann)
    if origin is Annotated:
        _audit_annotation(args[0], args[1:], where, violations, seen_models, seen_aliases)
        return
    if origin is ImportString:
        violations.append(f"{where}: forbidden ImportString annotation {ann!r}")
        return
    if origin is Literal:
        return
    if origin in (typing.Union, types.UnionType):
        for arg in args:
            if arg is not type(None):
                _audit_annotation(arg, (), where, violations, seen_models, seen_aliases)
        return
    if origin is not None:
        if origin in _BARE_CONTAINERS and not args:
            violations.append(f"{where}: forbidden unparameterized container {ann!r}")
            return
        for idx, arg in enumerate(args):
            if arg is not Ellipsis:
                _audit_annotation(arg, (), f"{where}[{idx}]", violations, seen_models, seen_aliases)
        return

    if isinstance(ann, type) and issubclass(ann, BaseModel):
        if ann in seen_models:
            return
        seen_models.add(ann)
        if not issubclass(ann, RootModel) and ann.model_config.get("extra") != "forbid":
            violations.append(f"{where}: Pydantic model {ann.__name__} must set extra='forbid' (got {ann.model_config.get('extra')!r})")
        for fname, finfo in ann.model_fields.items():
            _audit_annotation(finfo.annotation, finfo.metadata, f"{where}.{ann.__name__}.{fname}", violations, seen_models, seen_aliases)
    elif dataclasses.is_dataclass(ann) and isinstance(ann, type) and ann not in seen_models:
        seen_models.add(ann)
        hints = typing.get_type_hints(ann, include_extras=True)
        for f in dataclasses.fields(ann):
            _audit_annotation(hints.get(f.name, f.type), (), f"{where}.{ann.__name__}.{f.name}", violations, seen_models, seen_aliases)
    elif typing.is_typeddict(ann) and ann not in seen_models:
        seen_models.add(ann)
        for fname, ftype in typing.get_type_hints(ann, include_extras=True).items():
            _audit_annotation(ftype, (), f"{where}.{ann.__name__}.{fname}", violations, seen_models, seen_aliases)
    elif isinstance(ann, type) and issubclass(ann, tuple) and hasattr(ann, "_fields") and ann not in seen_models:
        seen_models.add(ann)
        hints = typing.get_type_hints(ann, include_extras=True)
        for fname in ann._fields:
            if fname not in hints:
                violations.append(f"{where}.{ann.__name__}.{fname}: untyped NamedTuple field")
            else:
                _audit_annotation(hints[fname], (), f"{where}.{ann.__name__}.{fname}", violations, seen_models, seen_aliases)


def _audit_core_schema(schema: Any, where: str, violations: list[str]) -> None:
    """Walk Pydantic v2 core schema, flagging ``any``, plain/wrap validators,
    ``import_string``, and structured types without ``extra='forbid'``."""
    if isinstance(schema, dict):
        stype = schema.get("type")
        if stype == "any":
            violations.append(f"{where}: Pydantic core schema allows untyped 'any'")
        elif stype in {"function-plain", "function-wrap"}:
            violations.append(f"{where}: forbidden Pydantic core validator {stype!r}")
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
                _audit_core_schema(v, f"{where}.{k}", violations)
    elif isinstance(schema, list):
        for idx, item in enumerate(schema):
            _audit_core_schema(item, f"{where}[{idx}]", violations)


def _core_schema_contains_free_text(
    schema: Any, defs: dict[str, Any] | None = None, seen_refs: set[str] | None = None
) -> bool:
    """True if a Pydantic v2 core schema accepts unconstrained ``str`` or ``bytes``."""
    if isinstance(schema, dict):
        stype = schema.get("type")
        if stype in {"literal", "enum"}:
            return False
        if stype in {"str", "bytes"} or (stype == "json" and schema.get("schema") is None):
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
    """Recursively audit an OpenAPI request JSON-schema node."""
    if not isinstance(node, dict):
        return

    merged_defs = dict(local_defs or {})
    if isinstance(node.get("$defs"), dict):
        for dname, dschema in node["$defs"].items():
            merged_defs[dname] = dschema
            _audit_openapi_schema_node(dschema, components, f"{where}.$defs.{dname}", violations, seen_refs, merged_defs)

    if not (_OPENAPI_CONSTRAINT_KEYS & node.keys()):
        violations.append(f"{where}: untyped OpenAPI schema without type/ref/combinator permits arbitrary JSON")
        return

    ref = node.get("$ref")
    if isinstance(ref, str):
        if ref.startswith("#/components/schemas/"):
            name = ref.split("/")[-1]
            if name not in seen_refs:
                seen_refs.add(name)
                if name in components:
                    _audit_openapi_schema_node(components[name], components, f"components.schemas.{name}", violations, seen_refs, merged_defs)
        elif ref.startswith("#/$defs/"):
            name = ref.split("/")[-1]
            def_key = f"$defs:{name}"
            if def_key not in seen_refs:
                seen_refs.add(def_key)
                if name in merged_defs:
                    _audit_openapi_schema_node(merged_defs[name], components, f"{where}.$defs.{name}", violations, seen_refs, merged_defs)
        return

    addl = node.get("additionalProperties")
    if addl is True:
        violations.append(f"{where}: OpenAPI additionalProperties=true is forbidden")
    elif isinstance(addl, dict):
        _audit_openapi_schema_node(addl, components, f"{where}.additionalProperties", violations, seen_refs, merged_defs)

    content_schema = node.get("contentSchema")
    if content_schema is True:
        violations.append(f"{where}: OpenAPI contentSchema=true is forbidden")
    elif isinstance(content_schema, dict):
        _audit_openapi_schema_node(content_schema, components, f"{where}.contentSchema", violations, seen_refs, merged_defs)

    if node.get("type") == "object":
        if "properties" not in node and "additionalProperties" not in node:
            violations.append(f"{where}: untyped OpenAPI object schema without properties")
        elif "properties" in node and node.get("additionalProperties") is not False:
            violations.append(f"{where}: OpenAPI object schema with properties must set additionalProperties=false")
        for prop_name, prop_schema in (node.get("properties") or {}).items():
            _audit_openapi_schema_node(prop_schema, components, f"{where}.properties.{prop_name}", violations, seen_refs, merged_defs)

    if node.get("type") == "array":
        if "items" not in node and "prefixItems" not in node:
            violations.append(f"{where}: untyped OpenAPI array schema without items")
        if isinstance(node.get("items"), dict):
            _audit_openapi_schema_node(node["items"], components, f"{where}.items", violations, seen_refs, merged_defs)
        for idx, pitem in enumerate(node.get("prefixItems") or ()):
            _audit_openapi_schema_node(pitem, components, f"{where}.prefixItems[{idx}]", violations, seen_refs, merged_defs)

    for combiner in ("anyOf", "oneOf", "allOf"):
        for idx, branch in enumerate(node.get(combiner) or ()):
            _audit_openapi_schema_node(branch, components, f"{where}.{combiner}[{idx}]", violations, seen_refs, merged_defs)


def _is_typed_api_route(route: Any) -> bool:
    return (
        isinstance(route, APIRoute)
        or (isinstance(route, _EffectiveRouteContext) and isinstance(route.original_route, APIRoute))
    ) and getattr(route, "dependant", None) is not None


def audit_route_schemas(
    app: FastAPI,
    *,
    member_surface_routes: frozenset[RouteKey] = MEMBER_SURFACE_ROUTES,
    audited_raw_request_routes: frozenset[RouteKey] = AUDITED_RAW_REQUEST_ROUTES,
    audited_raw_request_deps: frozenset[str] = AUDITED_RAW_REQUEST_DEPENDENCIES,
    allowlisted_member_str_params: frozenset[tuple[str, str, str, str]] = ALLOWLISTED_MEMBER_STR_PARAMS,
    framework_docs_routes: frozenset[RouteKey] = FRAMEWORK_DOCS_ROUTES,
) -> list[str]:
    """Audit Pydantic v2 models, route/dependency parameters, raw ``Request``
    surfaces, member-surface free-text params, and OpenAPI request schemas."""
    violations: list[str] = []
    seen_models: set[type[Any]] = set()
    seen_aliases: set[int] = set()
    observed_raw_routes: set[RouteKey] = set()

    for full_path, route in iter_effective_routes(app):
        keys = _route_keys(full_path, route)
        if not _is_typed_api_route(route):
            for key in keys:
                if key not in framework_docs_routes:
                    violations.append(
                        f"{key[0]} {key[1]}: non-APIRoute ({type(route).__name__}) bypasses typed schema layer"
                    )
            continue
        dep = route.dependant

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

            for kind, params in (
                ("body", d.body_params), ("query", d.query_params),
                ("header", d.header_params), ("cookie", d.cookie_params), ("path", d.path_params),
            ):
                for p in params:
                    loc = f"{route_key[0]} {route_key[1]} ({dep_label} {kind}:{p.name})"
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

    for method, path in sorted(audited_raw_request_routes - observed_raw_routes):
        violations.append(f"stale AUDITED_RAW_REQUEST_ROUTES entry (no raw Request param): {method} {path}")

    openapi = app.openapi()
    components = openapi.get("components", {}).get("schemas", {})
    seen_refs: set[str] = set()
    for path, ops in openapi.get("paths", {}).items():
        if not isinstance(ops, dict):
            continue
        for method, op in ops.items():
            if not isinstance(op, dict):
                continue
            op_prefix = f"openapi {method.upper()} {path}"
            if isinstance(op.get("requestBody"), dict):
                for mt, spec in op["requestBody"].get("content", {}).items():
                    if isinstance(spec, dict) and "schema" in spec:
                        _audit_openapi_schema_node(spec["schema"], components, f"{op_prefix}.requestBody[{mt}]", violations, seen_refs)
            for param in op.get("parameters", []):
                if isinstance(param, dict) and "schema" in param:
                    _audit_openapi_schema_node(param["schema"], components, f"{op_prefix}.param[{param.get('name', '?')}]", violations, seen_refs)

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


# -- Red-First Negative Self-Tests (Isolated Mini-FastAPI Apps) --------------


def _mini_app(**kwargs: Any) -> FastAPI:
    return FastAPI(docs_url=None, redoc_url=None, openapi_url="/openapi.json", **kwargs)

def _mini_exc_handlers(mini: FastAPI) -> dict[str, str]:
    return {_qualname(k): _qualname(v) for k, v in mini.exception_handlers.items()}

def _mini_require_auth() -> str:
    raise HTTPException(status_code=401, detail="unauthenticated")

def _audit_mini_surface(
    mini: FastAPI, expected_extra: frozenset[RouteKey], *, expected_exc: dict[str, str] | None = None
) -> str:
    base = frozenset({("GET", "/openapi.json"), ("HEAD", "/openapi.json")}) | expected_extra
    return "\n".join(audit_app_surface(
        mini, expected_routes=base, expected_middleware=(),
        expected_exception_handlers=_mini_exc_handlers(mini) if expected_exc is None else expected_exc,
    ))

def _audit_mini_schemas(mini: FastAPI, *, member_routes: frozenset[RouteKey] = frozenset()) -> str:
    return "\n".join(audit_route_schemas(
        mini, member_surface_routes=member_routes,
        audited_raw_request_routes=frozenset(), audited_raw_request_deps=frozenset(),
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


if __name__ == "__main__":
    unittest.main()
