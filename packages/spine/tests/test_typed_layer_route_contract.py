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
from enum import Enum
import re
import types
import typing
from typing import Annotated, Any, Literal
import unittest

from fastapi import APIRouter, Cookie, Depends, FastAPI, Header, HTTPException, Request
from fastapi.routing import APIRoute, _DefaultLifespan, _IncludedRouter
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict, ImportString, RootModel, SkipValidation, ValidateAs
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from starlette.routing import Host, Mount, WebSocketRoute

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
                _walk_routes(target.routes, prefix + target.path, out) if (isinstance(target, Mount) and getattr(target, "routes", None)) else out.append((prefix + getattr(target, "path", ""), target))
        elif isinstance(r, Mount):
            _walk_routes(r.routes, prefix + r.path, out) if getattr(r, "routes", None) else out.append((prefix + r.path, r))
        elif isinstance(r, Host):
            _walk_routes(r.routes, prefix, out)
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
    methods = getattr(route, "methods", None)
    return [("*", full_path)] if methods is None else [(m, full_path) for m in sorted(methods)]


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
    if getattr(app.router, "_low_priority_routes", ()):
        violations.append(f"unexpected low-priority routes: {app.router._low_priority_routes!r}")
    if getattr(app.router, "_frontend_routes", None):
        violations.append(f"unexpected frontend routes: {app.router._frontend_routes!r}")

    actual_mw = tuple(_qualname(m.cls) for m in app.user_middleware)
    if actual_mw != expected_middleware:
        violations.append(f"user_middleware mismatch: actual={actual_mw!r} expected={expected_middleware!r}")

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

    def _audit_included_routers(routes: Iterable[Any]) -> None:
        for r in routes:
            if isinstance(r, _IncludedRouter):
                orig = r.original_router
                if orig.on_startup or orig.on_shutdown:
                    violations.append("included router carries startup/shutdown hooks")
                if not _is_default_lifespan(orig.lifespan_context):
                    violations.append(f"included router carries custom lifespan: {_qualname(orig.lifespan_context)}")
                _audit_included_routers(orig.routes)

    _audit_included_routers(app.routes)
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


def _audit_annotation(
    ann: Any, metadata: Sequence[Any], where: str, violations: list[str], seen_models: set[type[Any]]
) -> None:
    """Recursively check Python annotations, Pydantic metadata, and nested models."""
    for item in metadata:
        if isinstance(item, SkipValidation) or item is SkipValidation:
            violations.append(f"{where}: forbidden SkipValidation metadata")
        if isinstance(item, ValidateAs) or item is ValidateAs:
            violations.append(f"{where}: forbidden ValidateAs metadata")

    if isinstance(ann, typing.TypeAliasType):
        _audit_annotation(ann.__value__, (), where, violations, seen_models)
        return
    if ann in (Any, object):
        violations.append(f"{where}: forbidden untyped annotation {ann!r}")
        return
    if ann is ImportString:
        violations.append(f"{where}: forbidden ImportString annotation")
        return
    if ann in (SkipValidation, ValidateAs):
        violations.append(f"{where}: forbidden validation-bypass annotation {ann!r}")
        return
    if ann in _BARE_CONTAINERS or ann in _TYPING_BARE_CONTAINERS:
        violations.append(f"{where}: forbidden unparameterized container {ann!r}")
        return

    origin, args = typing.get_origin(ann), typing.get_args(ann)
    if origin is Annotated:
        _audit_annotation(args[0], args[1:], where, violations, seen_models)
        return
    if origin is ImportString:
        violations.append(f"{where}: forbidden ImportString annotation {ann!r}")
        return
    if origin is Literal:
        return
    if origin in (typing.Union, types.UnionType):
        for arg in args:
            if arg is not type(None):
                _audit_annotation(arg, (), where, violations, seen_models)
        return
    if origin is not None:
        if origin in _BARE_CONTAINERS and not args:
            violations.append(f"{where}: forbidden unparameterized container {ann!r}")
            return
        for idx, arg in enumerate(args):
            if arg is not Ellipsis:
                _audit_annotation(arg, (), f"{where}[{idx}]", violations, seen_models)
        return

    if isinstance(ann, type) and issubclass(ann, BaseModel):
        if ann in seen_models:
            return
        seen_models.add(ann)
        if not issubclass(ann, RootModel) and ann.model_config.get("extra") != "forbid":
            violations.append(f"{where}: Pydantic model {ann.__name__} must set extra='forbid' (got {ann.model_config.get('extra')!r})")
        for fname, finfo in ann.model_fields.items():
            _audit_annotation(finfo.annotation, finfo.metadata, f"{where}.{ann.__name__}.{fname}", violations, seen_models)
    elif dataclasses.is_dataclass(ann) and isinstance(ann, type) and ann not in seen_models:
        seen_models.add(ann)
        hints = typing.get_type_hints(ann, include_extras=True)
        for f in dataclasses.fields(ann):
            _audit_annotation(hints.get(f.name, f.type), (), f"{where}.{ann.__name__}.{f.name}", violations, seen_models)
    elif typing.is_typeddict(ann) and ann not in seen_models:
        seen_models.add(ann)
        for fname, ftype in typing.get_type_hints(ann, include_extras=True).items():
            _audit_annotation(ftype, (), f"{where}.{ann.__name__}.{fname}", violations, seen_models)


def _audit_core_schema(schema: Any, where: str, violations: list[str]) -> None:
    """Walk Pydantic v2 core schema, flagging ``type='any'`` or ``import_string``."""
    if isinstance(schema, dict):
        if schema.get("type") == "any":
            violations.append(f"{where}: Pydantic core schema allows untyped 'any'")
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


def _contains_free_text_str(ann: Any) -> bool:
    """True if ``ann`` accepts unconstrained ``str`` (excluding ``Literal``/``Enum``)."""
    if ann is str:
        return True
    if isinstance(ann, type) and issubclass(ann, Enum):
        return False
    origin, args = typing.get_origin(ann), typing.get_args(ann)
    if origin is Literal:
        return False
    if origin is Annotated:
        return _contains_free_text_str(args[0])
    if origin in (typing.Union, types.UnionType):
        return any(_contains_free_text_str(a) for a in args if a is not type(None))
    if origin is not None:
        return any(_contains_free_text_str(a) for a in args if a is not Ellipsis)
    return False


def _audit_openapi_schema_node(
    node: Any, components: dict[str, Any], where: str, violations: list[str], seen_refs: set[str]
) -> None:
    """Recursively audit an OpenAPI request JSON-schema node."""
    if not isinstance(node, dict):
        return
    if node == {}:
        violations.append(f"{where}: empty {{}} OpenAPI schema permits arbitrary JSON")
        return

    ref = node.get("$ref")
    if isinstance(ref, str) and ref.startswith("#/components/schemas/"):
        name = ref.split("/")[-1]
        if name not in seen_refs:
            seen_refs.add(name)
            if name in components:
                _audit_openapi_schema_node(
                    components[name], components, f"components.schemas.{name}", violations, seen_refs
                )
        return

    addl = node.get("additionalProperties")
    if addl is True:
        violations.append(f"{where}: OpenAPI additionalProperties=true is forbidden")
    elif isinstance(addl, dict):
        _audit_openapi_schema_node(addl, components, f"{where}.additionalProperties", violations, seen_refs)

    if node.get("type") == "object":
        if "properties" not in node and "additionalProperties" not in node:
            violations.append(f"{where}: untyped OpenAPI object schema without properties")
        for prop_name, prop_schema in (node.get("properties") or {}).items():
            _audit_openapi_schema_node(
                prop_schema, components, f"{where}.properties.{prop_name}", violations, seen_refs
            )

    if node.get("type") == "array":
        if "items" not in node:
            violations.append(f"{where}: untyped OpenAPI array schema without items")
        else:
            _audit_openapi_schema_node(node["items"], components, f"{where}.items", violations, seen_refs)

    for combiner in ("anyOf", "oneOf", "allOf"):
        for idx, branch in enumerate(node.get(combiner) or ()):
            _audit_openapi_schema_node(branch, components, f"{where}.{combiner}[{idx}]", violations, seen_refs)


def audit_route_schemas(
    app: FastAPI,
    *,
    member_surface_routes: frozenset[RouteKey] = MEMBER_SURFACE_ROUTES,
    audited_raw_request_routes: frozenset[RouteKey] = AUDITED_RAW_REQUEST_ROUTES,
    audited_raw_request_deps: frozenset[str] = AUDITED_RAW_REQUEST_DEPENDENCIES,
    allowlisted_member_str_params: frozenset[tuple[str, str, str, str]] = ALLOWLISTED_MEMBER_STR_PARAMS,
) -> list[str]:
    """Audit Pydantic v2 models, route/dependency parameters, raw ``Request``
    surfaces, member-surface free-text params, and OpenAPI request schemas."""
    violations: list[str] = []
    seen_models: set[type[Any]] = set()
    observed_raw_routes: set[RouteKey] = set()

    for full_path, route in iter_effective_routes(app):
        dep = getattr(route, "dependant", None)
        if dep is None:
            continue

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
                    _audit_annotation(p.field_info.annotation, p.field_info.metadata, loc, violations, seen_models)
                    ta = getattr(p, "_type_adapter", None)
                    if ta is not None:
                        _audit_core_schema(ta.core_schema, loc, violations)
                    if (
                        route_key in member_surface_routes
                        and kind in {"query", "header", "cookie"}
                        and _contains_free_text_str(p.field_info.annotation)
                        and (route_key[0], route_key[1], kind, p.name) not in allowlisted_member_str_params
                    ):
                        violations.append(
                            f"{loc}: member-surface route forbids free-text str {kind} parameter {p.name!r}"
                        )

            for sub in d.dependencies:
                _audit_dep(sub, route_key, False, f"dep:{_qualname(sub.call)}")

        for key in _route_keys(full_path, route):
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


if __name__ == "__main__":
    unittest.main()
